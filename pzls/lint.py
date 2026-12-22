"""Layout linter: rules driven by the game's tile properties (see docs/lint.md for the rule list).

    from pzls.lint import lint
    findings = lint(layout_dict, store)          # store: SpriteStore (tile properties + textures)

Each Finding has a rule id, a severity (error / warn / info), the square (x, y, z), the sprite, a one-line message
and a one-line fix hint. The fix hints use the catalog (pzls.objects.ObjectIndex): the missing cells of a multi-tile
object, the rotation that faces the right way, the corner piece that matches a wall pair.
"""
from collections import Counter, defaultdict, deque
from dataclasses import asdict, dataclass, field

from .objects import (BLOCKING_EDGE, DIR_WORD, DIRS, OPP, ObjectIndex, cells_text, display_name, edge_pieces,
                      facing, has_front, is_edge_sprite, is_seat, is_solid, is_table, is_tall,
                      is_wall_mounted, mount_side, pos_text, split_name)
from .power import (GEN_LEVELS, GEN_RANGE, generator_sprite, is_campfire, is_generator, is_powered_light,
                    is_streetlight, nearest, power_entries, powered_by, section)
from .tiledefs import layer_of

SEVERITIES = ("error", "warn", "info")
SEV_RANK = {"error": 0, "warn": 1, "info": 2}
RULES = ("multitile", "facing", "wallmount", "overlap", "support", "walls", "reach", "power", "light", "bounds",
         "sprite")

# support: an upper floor square is "held" when it is inside walls below (rays hit walls within RAY in at least
# 3 of the 4 directions) or within NEAR squares of a wall end / post below
SUPPORT_RAY = 24
SUPPORT_NEAR = 2


@dataclass
class Finding:
    rule: str
    severity: str
    x: int
    y: int
    z: int
    sprite: str
    msg: str
    fix: str = ""
    src: str = ""
    note: str = ""
    extra: dict = field(default_factory=dict)
    id: int = 0

    def line(self):
        loc = f"{self.x},{self.y},{self.z}"
        s = f"{self.id:4d} {self.severity:5s} {self.rule:9s} {loc:17s} {self.sprite or '-'}: {self.msg}"
        if self.fix:
            s += f"\n{'':39s}fix: {self.fix}"
        return s

    def as_dict(self):
        d = asdict(self)
        if not d["extra"]:
            d.pop("extra")
        return d


class Obj:
    __slots__ = ("x", "y", "z", "sprite", "props", "layer", "src", "note", "thing")

    def __init__(self, x, y, z, sprite, props, layer, src, note):
        self.x, self.y, self.z, self.sprite, self.props, self.layer, self.src, self.note = \
            x, y, z, sprite, props, layer, src, note
        self.thing = None

    @property
    def sq(self):
        return (self.x, self.y, self.z)

    def label(self):
        return f"{self.sprite} at {self.x},{self.y},{self.z}"


def side_edge(x, y, z, d):
    """The edge on side d (N/S/E/W) of square (x, y, z) as ('N'|'W', ex, ey, z)."""
    if d == "N":
        return ("N", x, y, z)
    if d == "S":
        return ("N", x, y + 1, z)
    if d == "W":
        return ("W", x, y, z)
    return ("W", x + 1, y, z)


def edge_text(e):
    side, x, y, z = e
    return f"Wall{side} on {x},{y},{z}"


class World:
    """The layout expanded into squares, objects, floors, wall edges and posts."""

    def __init__(self, layout, store, index=None):
        self.layout = layout
        self.store = store
        self.td = store.tiledefs
        self.ix = index or ObjectIndex(self.td)
        self.objs = []                      # every non-floor object (walls included)
        self.at = defaultdict(list)         # (x, y, z) -> [Obj] (non-floor)
        self.floors = {}                    # (x, y, z) -> Obj, last floor wins
        self.edges = defaultdict(list)      # ('N'|'W', x, y, z) -> [(Obj, kind)]
        self.posts = defaultdict(list)      # (x, y, z) -> [Obj] WallSE pieces (post at the square's top vertex)
        b = layout.get("bounds")
        self._load()
        if b:
            self.bounds = (b["x1"], b["y1"], b["x2"], b["y2"])
        else:
            pts = [(o.x, o.y) for o in self.objs] + [(k[0], k[1]) for k in self.floors]
            self.bounds = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts),
                           max(p[1] for p in pts)) if pts else (0, 0, 0, 0)
        self._things()

    def _add(self, item, src):
        props = self.td.get(item["sprite"])
        lay = item.get("layer") or layer_of(props)
        o = Obj(item["x"], item["y"], item.get("z", 0), item["sprite"], props, lay, src, item.get("note") or "")
        if lay == "floor":
            self.floors[o.sq] = o
            return
        if lay == "overlay":
            return
        self.objs.append(o)
        self.at[o.sq].append(o)
        for side, kind in edge_pieces(props):
            self.edges[(side, o.x, o.y, o.z)].append((o, kind))
        if "WallSE" in props:
            self.posts[o.sq].append(o)

    def _load(self):
        for fi, f in enumerate(self.layout.get("fills") or []):
            skip = f.get("skip") or []
            for y in range(f["y1"], f["y2"] + 1):
                for x in range(f["x1"], f["x2"] + 1):
                    if any(s["x1"] <= x <= s["x2"] and s["y1"] <= y <= s["y2"] for s in skip):
                        continue
                    self._add({"x": x, "y": y, "z": f["z"], "sprite": f["sprite"], "layer": f.get("layer"),
                               "note": f.get("note")}, f"fills[{fi}]")
        for ei, e in enumerate(self.layout["entries"]):
            self._add(e, f"entries[{ei}]")
        for e in power_entries(self.layout, self.td):          # generators and campfires (pzls/power.py)
            self._add(e, e["src"])

    def _things(self):
        """Group multi-tile cells into placed objects ("things"): Obj.thing = key shared by the cells of one object."""
        self.things = defaultdict(list)
        for o in self.objs:
            inst = self.ix.instance(o.sprite)
            if inst and len(self.ix.cells(inst[0])) > 1:
                iid, (gx, gy, gz) = inst
                o.thing = ("m", iid, o.x - gx, o.y - gy, o.z - gz)
            else:
                o.thing = ("s", id(o))
            self.things[o.thing].append(o)

    # -- queries
    def edge_kinds(self, e):
        return {k for _, k in self.edges.get(e, ())}

    def has_wall(self, e, kinds=("wall",)):
        return bool(self.edge_kinds(e) & set(kinds))

    def blocked(self, x, y, z, d):
        """True when a blocking edge stops walking from (x, y, z) one step in direction d."""
        return bool(self.edge_kinds(side_edge(x, y, z, d)) & BLOCKING_EDGE)

    def solids(self, sq, skip_thing=None):
        return [o for o in self.at.get(sq, ()) if is_solid(o.props) and not is_edge_sprite(o.props)
                and o.thing != skip_thing]

    def post_at_vertex(self, vx, vy, z):
        return bool(self.posts.get((vx, vy, z)))


# ---- helpers ----------------------------------------------------------------------------------------------------

def _fmt_sq(sq):
    return f"{sq[0]},{sq[1]},{sq[2]}"


def _thing_name(o):
    n = display_name(o.props) or o.sprite
    f = facing(o.sprite, o.props)
    return f"{n} (faces {f})" if f else n


# ---- rule: multitile --------------------------------------------------------------------------------------------

def rule_multitile(w):
    out = []
    consumed = set()
    groups = [(k, objs) for k, objs in w.things.items() if k[0] == "m"]
    groups.sort(key=lambda kv: (-len(kv[1]), kv[0][2:]))
    for key, objs in groups:
        _, iid, ax, ay, az = key
        cells = w.ix.cells(iid)
        have = {(o.x - ax, o.y - ay, o.z - az): o for o in objs}
        missing = [p for p in cells if p not in have]
        live = [o for o in objs if id(o) not in consumed]
        if not missing or not live:
            continue
        rep = live[0]
        name = _thing_name(rep)
        # a stray cell of the same object standing where a missing cell belongs = wrong cell
        still = []
        for p in missing:
            sq = (ax + p[0], ay + p[1], az + p[2])
            wrong = None
            for o2 in w.at.get(sq, ()):
                inst2 = w.ix.instance(o2.sprite)
                if inst2 and inst2[0] == iid and o2.thing != key and id(o2) not in consumed:
                    wrong = o2
                    break
            if wrong is not None:
                consumed.add(id(wrong))
                gp = w.ix.instance(wrong.sprite)[1]
                out.append(Finding("multitile", "error", wrong.x, wrong.y, wrong.z, wrong.sprite,
                                   f"wrong cell of {name}: {wrong.sprite} is cell {pos_text(gp)}, this square "
                                   f"needs cell {pos_text(p)}", f"use {cells[p]} here", wrong.src, wrong.note))
            else:
                still.append(p)
        if not still:
            continue
        # a raised cell (e.g. a flag pole top, cell 0,0,+1) placed on a floor (ground or roof) while its base is
        # missing: the object was meant to stand on that floor, so lift the cells and add the base under them
        raised = [o for o in live if w.ix.instance(o.sprite)[1][2] > 0 and (o.z == 0 or o.sq in w.floors)]
        lowest_raised = min((w.ix.instance(o.sprite)[1][2] for o in raised), default=0)
        base_missing = bool(raised) and all(p[2] < lowest_raised for p in still)
        if az < 0 or base_missing:
            shift = max(-az, max((w.ix.instance(o.sprite)[1][2] for o in raised), default=0))
            fix = "; ".join([f"move {o.sprite} to {o.x},{o.y},{o.z + shift}" for o in live] +
                            [f"add {cells[p]} at {ax + p[0]},{ay + p[1]},{az + p[2] + shift}" for p in still])
            msg = (f"incomplete {name}: {len(have)} of {len(cells)} cells; the placed cell is the raised part "
                   f"({cells_text({p: cells[p] for p in have})}), the base is missing")
        else:
            fix = "; ".join(f"add {cells[p]} at {ax + p[0]},{ay + p[1]},{az + p[2]}" for p in still)
            msg = f"incomplete {name}: {len(have)} of {len(cells)} cells placed (object = {cells_text(cells)})"
        out.append(Finding("multitile", "error", rep.x, rep.y, rep.z, rep.sprite, msg, fix, rep.src, rep.note,
                           {"missing": [[ax + p[0], ay + p[1], az + p[2], cells[p]] for p in still]}))
    return out


# ---- rule: facing -----------------------------------------------------------------------------------------------

def _wall_gap(w, cells, d, own):
    """Squares between the object and the nearest wall on side d: 0 = wall on its own edge, 1 = one free square
    between, None = farther (or no wall)."""
    best = None
    for (x, y, z) in cells:
        if w.has_wall(side_edge(x, y, z, d), ("wall", "window", "trans", "tallfence")):
            return 0
        dx, dy = DIRS[d]
        n = (x + dx, y + dy, z)
        if n in own:
            continue
        if w.has_wall(side_edge(n[0], n[1], z, d), ("wall", "window", "trans", "tallfence")):
            best = 1
    return best


def rule_facing(w):
    out = []
    for key, objs in w.things.items():
        rep = objs[0]
        f = facing(rep.sprite, rep.props)
        if not f or is_edge_sprite(rep.props):
            continue
        seat, front = is_seat(rep.props), has_front(rep.sprite, rep.props)
        if not (seat or front):
            continue
        own = {o.sq for o in objs}
        dx, dy = DIRS[f]
        name = _thing_name(rep)

        def emit(sev, msg, want):
            hint = w.ix.describe_variant(rep.sprite, want) if want else None
            out.append(Finding("facing", sev, rep.x, rep.y, rep.z, rep.sprite, msg,
                               hint or (f"turn it to face {want}" if want else ""), rep.src, rep.note))

        # 1. front against a wall
        into = [o for o in objs if (o.x + dx, o.y + dy, o.z) not in own
                and w.has_wall(side_edge(o.x, o.y, o.z, f), ("wall", "window", "trans", "tallfence"))]
        if into:
            emit("warn", f"{name} faces straight into the {DIR_WORD[f]} wall", OPP[f])
            continue
        # 2. seats: face the table they stand at
        if seat:
            tables = []
            for o in objs:
                for d, (ex, ey) in DIRS.items():
                    n = (o.x + ex, o.y + ey, o.z)
                    if n in own or w.blocked(o.x, o.y, o.z, d):
                        continue
                    if any(is_table(t.props) for t in w.at.get(n, ())):
                        tables.append((d, n))
            if tables and f not in {d for d, _ in tables}:
                d, n = tables[0]
                emit("warn", f"{name} has its back or side to the table at {_fmt_sq(n)} ({DIR_WORD[d]} of it)", d)
            continue
        # 3. back to the nearest wall (tall furniture: lockers, wardrobes, tall shelves)
        if is_tall(rep.props):
            gaps = {d: _wall_gap(w, own, d, own) for d in DIRS}
            near = [g for g in gaps.values() if g is not None]
            if near:
                dmin = min(near)
                walls = [d for d, g in gaps.items() if g == dmin]
                if OPP[f] not in walls and f not in walls:
                    wd = walls[0]
                    # part of a run of furniture sticking out from the wall (shop aisle end): leave it
                    ox, oy = DIRS[OPP[wd]]
                    run = any(o2.thing != key and has_front(o2.sprite, o2.props)
                              and o2.props.get("GroupName") == rep.props.get("GroupName")
                              for o in objs for o2 in w.at.get((o.x + ox, o.y + oy, o.z), ()))
                    xs = {o.x for o in objs}
                    ys = {o.y for o in objs}
                    long_perp = (len(xs) > len(ys)) if wd in ("W", "E") else (len(ys) > len(xs))
                    if not run and not long_perp:
                        gap = "against" if dmin == 0 else "one square off"
                        emit("warn", f"{name} stands {gap} the {DIR_WORD[wd]} wall but faces {DIR_WORD[f]} "
                                     f"(sideways): its back should be to the wall", OPP[wd])
                        continue
        # 4. something solid right in front of it
        if front:
            blockers = []
            for o in objs:
                n = (o.x + dx, o.y + dy, o.z)
                if n in own:
                    continue
                blockers += [b for b in w.solids(n, skip_thing=key)]
            if blockers:
                b = blockers[0]
                emit("warn", f"{name}: its front square is blocked by {b.label()}", None)
                turns = [h for h in (w.ix.describe_variant(rep.sprite, d) for d in DIRS if d != f) if h]
                out[-1].fix = f"free {_fmt_sq(b.sq)}" + (f" or {turns[0]}" if turns else "")
    return out


# ---- rule: wallmount --------------------------------------------------------------------------------------------

SIGN_FOOT = 0.55        # a sign whose art starts below this share of its frame height sits at the foot of the wall
SIGN_HOLDS = {"wall", "window", "doorframe", "door"}     # what a storefront sign on z+1 can show on top of


def is_foot_sign(store, sprite, props):
    """A storefront sign (mall shop signs, the police Workshop / Visitor Entrance signs) drawn at the foot of its
    frame: vanilla hangs it one level up (z+1), where it shows on top of the wall, window or door below."""
    if props.get("CustomName") != "Sign" or store is None:
        return False
    pack = store.find(sprite)
    if not pack:
        return False
    t = pack.entries[sprite]
    return t.fh > 0 and t.oy >= SIGN_FOOT * t.fh


def rule_wallmount(w):
    out = []
    for o in w.objs:
        if not is_wall_mounted(o.props):
            continue
        side = mount_side(o.sprite, o.props)
        if side is None:
            continue
        e = side_edge(o.x, o.y, o.z, side)
        kinds = w.edge_kinds(e)
        if is_foot_sign(w.store, o.sprite, o.props):
            if o.z > 0 and w.edge_kinds(side_edge(o.x, o.y, o.z - 1, side)) & SIGN_HOLDS:
                continue        # on top of the wall / shopfront below: as vanilla places it
            if "wall" in kinds:
                out.append(Finding(
                    "wallmount", "warn", o.x, o.y, o.z, o.sprite,
                    f"storefront {_thing_name(o)} lies at the foot of its {DIR_WORD[side]} wall: its art sits at the "
                    f"bottom of the frame, vanilla hangs it one level up",
                    f"move it to {o.x},{o.y},{o.z + 1} (it then shows on top of this wall)", o.src, o.note))
                continue
        ok = "wall" in kinds
        if "WallObjectAllowDoorframe" in o.props and "doorframe" in kinds:
            ok = True
        if o.props.get("MoveType") in ("WindowObject", "Window") and "window" in kinds:
            ok = True           # curtains / blinds (WindowObject) and the glass window itself (Window) fill a frame
        if ok:
            continue
        hanging = not is_solid(o.props)
        if not hanging:
            sev, what = "info", "normally stands against a wall"
        elif kinds & {"window", "doorframe", "door"}:
            sev, what = "warn", "hangs over a window or door frame"
        else:
            sev, what = "error", "hangs in the air"
        msg = f"wall-mounted {_thing_name(o)} {what}: no wall on its {DIR_WORD[side]} side ({edge_text(e)})"
        hints = []
        for d in DIRS:
            if d != side and w.has_wall(side_edge(o.x, o.y, o.z, d)):
                h = w.ix.describe_variant(o.sprite, OPP[d])
                if h:
                    hints.append(f"{h} to hang it on the {DIR_WORD[d]} wall")
        spot = _nearest_wall_spot(w, o, side)
        if spot:
            hints.append(f"move it to {_fmt_sq(spot)} (wall on its {DIR_WORD[side]} side)")
        if not hints:
            hints.append(f"add a wall on its {DIR_WORD[side]} side or remove it")
        out.append(Finding("wallmount", sev, o.x, o.y, o.z, o.sprite, msg, "; ".join(hints[:2]), o.src, o.note))
    return out


def _nearest_wall_spot(w, o, side, radius=4):
    best = None
    for r in range(1, radius + 1):
        for yy in range(o.y - r, o.y + r + 1):
            for xx in range(o.x - r, o.x + r + 1):
                if max(abs(xx - o.x), abs(yy - o.y)) != r:
                    continue
                if w.has_wall(side_edge(xx, yy, o.z, side)) and not w.solids((xx, yy, o.z)):
                    cand = (xx, yy, o.z)
                    if best is None or abs(xx - o.x) + abs(yy - o.y) < abs(best[0] - o.x) + abs(best[1] - o.y):
                        best = cand
        if best:
            return best
    return None


# ---- rule: overlap ----------------------------------------------------------------------------------------------

def rule_overlap(w):
    out = []
    for sq, objs in w.at.items():
        solid_things = {}
        for o in objs:
            if is_solid(o.props) and not is_edge_sprite(o.props):
                solid_things.setdefault(o.thing, o)
        if len(solid_things) >= 2:
            a, b = list(solid_things.values())[:2]
            out.append(Finding("overlap", "error", b.x, b.y, b.z, b.sprite,
                               f"two solid objects on one square: {a.sprite} ({a.note or a.src}) and {b.sprite} "
                               f"({b.note or b.src})", f"move {b.sprite} ({b.src}) to a free square", b.src, b.note))
        c = Counter(o.sprite for o in objs)
        for name, n in c.items():
            if n > 1:
                dup = [o for o in objs if o.sprite == name]
                srcs = ", ".join(o.src for o in dup[1:])
                sev = "info" if is_edge_sprite(dup[0].props) else "warn"
                out.append(Finding("overlap", sev, sq[0], sq[1], sq[2], name,
                                   f"{name} listed {n} times on this square", f"remove {srcs}", dup[1].src,
                                   dup[1].note))
    return out


# ---- rule: support ----------------------------------------------------------------------------------------------

def _components(squares):
    left = set(squares)
    comps = []
    while left:
        s = left.pop()
        comp, q = [s], [s]
        while q:
            x, y = q.pop()
            for dx, dy in DIRS.values():
                n = (x + dx, y + dy)
                if n in left:
                    left.remove(n)
                    comp.append(n)
                    q.append(n)
        comps.append(comp)
    return comps


def rule_support(w):
    out = []
    levels = sorted({k[2] for k in w.floors if k[2] > 0})
    for z in levels:
        zb = z - 1
        verts = set()
        for (side, x, y, zz) in w.edges:
            if zz == zb:
                verts.add((x, y))
                verts.add((x + 1, y) if side == "N" else (x, y + 1))
        for (x, y, zz) in w.posts:
            if zz == zb:
                verts.add((x, y))

        def supp(e):
            side, x, y, _ = e
            if w.edges.get((side, x, y, zb)):
                return True
            a, b = (x, y), ((x + 1, y) if side == "N" else (x, y + 1))
            return w.post_at_vertex(a[0], a[1], zb) or w.post_at_vertex(b[0], b[1], zb)

        def ray_hit(x, y, d):
            dx, dy = DIRS[d]
            cx, cy = x, y
            for _ in range(SUPPORT_RAY):
                if w.edges.get(side_edge(cx, cy, zb, d)):
                    return True
                cx, cy = cx + dx, cy + dy
            return False

        def held(x, y):
            for vx in range(x - SUPPORT_NEAR, x + SUPPORT_NEAR + 2):
                for vy in range(y - SUPPORT_NEAR, y + SUPPORT_NEAR + 2):
                    if (vx, vy) in verts:
                        return True
            return sum(ray_hit(x, y, d) for d in DIRS) >= 3

        squares = [(k[0], k[1]) for k in w.floors if k[2] == z]
        for comp in _components(squares):
            cs = set(comp)
            xs, ys = [p[0] for p in comp], [p[1] for p in comp]
            bbox = f"{min(xs)},{min(ys)}..{max(xs)},{max(ys)}"
            rep = w.floors[(min(comp)[0], min(comp)[1], z)]
            loose = [p for p in comp if not held(*p)]
            if len(loose) == len(comp):
                out.append(Finding("support", "error", min(xs), min(ys), z, rep.sprite,
                                   f"level {z} floor ({len(comp)} squares, {bbox}) has no wall or post below it",
                                   f"build walls/posts on level {zb} under it or delete it", rep.src, rep.note))
                continue
            if len(loose) >= 4:
                lx, ly = [p[0] for p in loose], [p[1] for p in loose]
                out.append(Finding("support", "warn", min(lx), min(ly), z, rep.sprite,
                                   f"{len(loose)} of {len(comp)} level {z} floor squares are more than "
                                   f"{SUPPORT_NEAR} tiles from any wall or post below "
                                   f"({min(lx)},{min(ly)}..{max(lx)},{max(ly)})",
                                   "shrink the floor to the building below it or add walls/posts", rep.src,
                                   rep.note, {"squares": len(loose)}))
            # edges: overhang by one tile / one tile short of the wall, per straight run of edge squares
            for d in DIRS:
                dx, dy = DIRS[d]
                lines = defaultdict(list)
                for p in comp:
                    if (p[0] + dx, p[1] + dy) not in cs:
                        lines[p[0] if d in ("E", "W") else p[1]].append(p[1] if d in ("E", "W") else p[0])
                for fixed, vals in lines.items():
                    for run in _runs(vals):
                        if len(run) < 2:
                            continue
                        sqs = [(fixed, v) if d in ("E", "W") else (v, fixed) for v in run]
                        out += _edge_support(w, rep, z, zb, d, sqs, supp)
    return out


def _runs(vals):
    """Contiguous runs of a list of integers: [[1, 2, 3], [7, 8]]."""
    runs = []
    for v in sorted(set(vals)):
        if runs and v == runs[-1][-1] + 1:
            runs[-1].append(v)
        else:
            runs.append([v])
    return runs


def _edge_support(w, rep, z, zb, d, sqs, supp):
    """Findings for one straight run of edge squares on side d of an upper floor."""
    dx, dy = DIRS[d]
    stat = Counter()
    for (x, y) in sqs:
        if supp(side_edge(x, y, zb, d)):
            stat["ok"] += 1
        elif supp(side_edge(x, y, zb, OPP[d])):
            stat["over"] += 1
        elif supp(side_edge(x + dx, y + dy, zb, d)):
            stat["short"] += 1
    n = len(sqs)
    ex, ey = sqs[0]
    if d in ("E", "W"):
        line = f"x={ex}, y {sqs[0][1]}..{sqs[-1][1]}"
    else:
        line = f"y={ey}, x {sqs[0][0]}..{sqs[-1][0]}"
    if stat["over"] >= 2 and stat["over"] * 2 >= n and stat["ok"] * 2 < n:
        shrink = {"E": f"x2 -> {ex - 1}", "W": f"x1 -> {ex + 1}", "S": f"y2 -> {ey - 1}", "N": f"y1 -> {ey + 1}"}[d]
        return [Finding("support", "warn", ex, ey, z, rep.sprite,
                        f"level {z} floor overhangs the walls/posts below by one tile on its {DIR_WORD[d]} edge "
                        f"({line}; {stat['over']} of {n} edge squares)",
                        f"shrink the floor ({shrink}) or move the walls/posts out to the edge", rep.src, rep.note)]
    if stat["short"] >= 2 and stat["short"] * 2 >= n and stat["ok"] * 2 < n:
        grow = {"E": f"x2 -> {ex + 1}", "W": f"x1 -> {ex - 1}", "S": f"y2 -> {ey + 1}", "N": f"y1 -> {ey - 1}"}[d]
        return [Finding("support", "warn", ex, ey, z, rep.sprite,
                        f"level {z} floor stops one tile short of the wall below on its {DIR_WORD[d]} edge ({line})",
                        f"extend the floor ({grow})", rep.src, rep.note)]
    return []


# ---- rule: walls ------------------------------------------------------------------------------------------------

STRUCT = {"wall", "window", "doorframe", "trans", "tallfence"}


def _se_piece(w, wall_sprite):
    """A WallSE post from the same tileset as wall_sprite (nearest index)."""
    ts, idx = split_name(wall_sprite)
    t = w.td.tilesets.get(ts)
    if not t or idx is None:
        return None
    cands = [i for i, p in enumerate(t.tiles) if "WallSE" in p]
    if not cands:
        return None
    return f"{ts}_{min(cands, key=lambda i: abs(i - idx))}"


def _stub_finding(segs, c, z, joint, kind):
    """A wall-stub finding for edge c = (side, x, y) with a fix that keeps the rest of a corner piece."""
    pieces = segs[c]
    o = pieces[0][0]
    other = "W" if c[0] == "N" else "N"
    fixes = []
    for p, _ in pieces:
        if "WallNW" in p.props:
            keep = p.props.get("CornerWestWall" if c[0] == "N" else "CornerNorthWall")
            other_edge = segs.get((other, c[1], c[2]), [])
            if any(q is not p for q, _ in other_edge):
                fixes.append(f"remove {p.sprite} ({p.src}): the Wall{other} edge already has its own piece")
            elif keep:
                fixes.append(f"replace {p.sprite} with {keep} on {p.x},{p.y},{z} (keep only the Wall{other} edge)")
            else:
                fixes.append(f"replace the corner {p.sprite} with a single Wall{other} piece")
        else:
            fixes.append(f"remove {p.sprite} ({p.src})")
    return Finding("walls", "warn", c[1], c[2], z, o.sprite,
                   f"wall stub: Wall{c[0]} on {c[1]},{c[2]},{z} {kind} at {joint[0]},{joint[1]}",
                   "; ".join(dict.fromkeys(fixes)), o.src, o.note)


def rule_walls(w):
    out = []
    by_z = defaultdict(dict)        # z -> {(side, x, y): [(obj, kind)]}
    for (side, x, y, z), pieces in w.edges.items():
        by_z[z][(side, x, y)] = pieces
    for z, edges in by_z.items():
        segs = {k: v for k, v in edges.items() if any(kind in STRUCT for _, kind in v)}

        def ends(k):
            side, x, y = k
            return ((x, y), (x + 1, y)) if side == "N" else ((x, y), (x, y + 1))

        deg = defaultdict(set)
        for k in segs:
            for v in ends(k):
                deg[v].add(k)
        # connected components of the segment graph
        seen = set()
        for k in segs:
            if k in seen:
                continue
            comp, q = [], [k]
            seen.add(k)
            while q:
                c = q.pop()
                comp.append(c)
                for v in ends(c):
                    for k2 in deg[v]:
                        if k2 not in seen:
                            seen.add(k2)
                            q.append(k2)
            if len(comp) <= 2:
                o = segs[comp[0]][0][0]
                what = "piece" if len(comp) == 1 else "corner"
                out.append(Finding("walls", "warn", o.x, o.y, z, o.sprite,
                                   f"stray wall {what}: {len(comp)} edge(s) connected to nothing",
                                   f"remove {o.sprite} ({o.src}) or extend it into a wall", o.src, o.note))
                continue
            # stubs: a single edge with a free end whose other end runs into a corner (overrun past the corner)
            # or into the middle of a straight wall (a one-tile spur)
            for c in comp:
                a, b = ends(c)
                for free, joint in ((a, b), (b, a)):
                    if len(deg[free]) != 1 or len(deg[joint]) < 2:
                        continue
                    perp = [k2 for k2 in deg[joint] if k2[0] != c[0]]
                    straight = [k2 for k2 in deg[joint] if k2[0] == c[0] and k2 != c]
                    # a corner needs a perpendicular wall that goes somewhere (not another one-tile stub)
                    real_perp = [k2 for k2 in perp if len(deg[[v for v in ends(k2) if v != joint][0]]) > 1]
                    if not (real_perp and straight) and len(perp) < 2:
                        continue
                    kind = "sticks out one tile past the corner" if straight else "is a one-tile spur off the wall"
                    out.append(_stub_finding(segs, c, z, joint, kind))
        # gaps of 1-2 edges in an otherwise straight run (no door, frame or window there)
        for side in ("N", "W"):
            lines = defaultdict(list)
            for (s, x, y) in edges:
                if s == side:
                    lines[y if side == "N" else x].append(x if side == "N" else y)
            for fixed, vals in lines.items():
                vals = sorted(set(vals))
                runs = []
                for v in vals:
                    if runs and v == runs[-1][1] + 1:
                        runs[-1][1] = v
                    else:
                        runs.append([v, v])
                for r1, r2 in zip(runs, runs[1:]):
                    gap = r2[0] - r1[1] - 1
                    if gap > 2 or r1[1] - r1[0] < 1 or r2[1] - r2[0] < 1:
                        continue
                    g0 = r1[1] + 1
                    gx, gy = (g0, fixed) if side == "N" else (fixed, g0)
                    k1 = (side, r1[1], fixed) if side == "N" else (side, fixed, r1[1])
                    o = edges[k1][0][0]
                    rng = f"{g0}" if gap == 1 else f"{g0}..{g0 + 1}"
                    axis = "x" if side == "N" else "y"
                    out.append(Finding("walls", "warn" if gap == 1 else "info", gx, gy, z, o.sprite,
                                       f"{gap}-tile gap in a Wall{side} run ({axis} {rng}) with no door frame",
                                       f"close it with {o.sprite} or put a door frame there", o.src, o.note))
        # corners built from separate N + W pieces, double pieces on one edge, missing SE posts
        squares = {(x, y) for (_, x, y) in edges}
        for (x, y) in squares:
            n = [o for o, k in edges.get(("N", x, y), ()) if k == "wall"]
            wl = [o for o, k in edges.get(("W", x, y), ()) if k == "wall"]
            nw = [o for o in n if "WallNW" in o.props]
            if n and wl and not nw:
                a, b = n[0], wl[0]
                cp = w.ix.corner_piece(a.sprite, b.sprite)
                if cp:
                    out.append(Finding("walls", "info", x, y, z, a.sprite,
                                       f"corner built from two pieces ({a.sprite} + {b.sprite}) instead of the "
                                       f"corner piece", f"replace both with {cp}", a.src, a.note))
            for side, lst in (("N", n), ("W", wl)):
                sprites = list(dict.fromkeys(o.sprite for o in lst))
                # a corner piece plus its own matching single piece draws the same pixels: harmless, skip
                corner_parts = {o.props.get("CornerNorthWall" if side == "N" else "CornerWestWall")
                                for o in lst if "WallNW" in o.props}
                sprites_x = [sp for sp in sprites if sp not in corner_parts]
                if len(sprites_x) >= 2:
                    extra = [o for o in lst if "WallNW" not in o.props] or lst[1:]
                    o = extra[0]
                    out.append(Finding("walls", "warn", x, y, z, o.sprite,
                                       f"two different wall pieces on one Wall{side} edge: {', '.join(sprites)}",
                                       f"remove {o.sprite} ({o.src})", o.src, o.note))
        for (vx, vy), ks in deg.items():
            west = ("N", vx - 1, vy) in ks
            north = ("W", vx, vy - 1) in ks
            east = ("N", vx, vy) in ks
            south = ("W", vx, vy) in ks
            if west and north and not east and not south and not w.post_at_vertex(vx, vy, z):
                ref = segs[("N", vx - 1, vy)][0][0]
                se = _se_piece(w, ref.sprite)
                out.append(Finding("walls", "info", vx, vy, z, ref.sprite,
                                   f"outer corner at {vx},{vy} has no WallSE post: the corner shows a notch",
                                   f"add {se} at {vx},{vy},{z}" if se else "add a WallSE post there", ref.src,
                                   ref.note))
    return out


# ---- rule: reach ------------------------------------------------------------------------------------------------

def _walkable(w, sq):
    if sq[2] > 0 and sq not in w.floors:
        return False
    return not w.solids(sq)


def rule_reach(w):
    out = []
    x1, y1, x2, y2 = w.bounds
    levels = sorted({0} | {k[2] for k in w.floors})
    stairs = {}
    for o in w.objs:
        if "stairsTN" in o.props:
            stairs[o.sq] = (o.x, o.y - 1, o.z + 1)
        elif "stairsTW" in o.props:
            stairs[o.sq] = (o.x - 1, o.y, o.z + 1)
    links = defaultdict(list)
    for a, b in stairs.items():
        links[a].append(b)
        links[b].append(a)

    def inside(sq):
        return x1 <= sq[0] <= x2 and y1 <= sq[1] <= y2

    walk_cache = {}

    def walk(sq):
        v = walk_cache.get(sq)
        if v is None:
            v = inside(sq) and _walkable(w, sq)
            walk_cache[sq] = v
        return v

    anchors = w.layout.get("anchors") or []
    gates = [a for a in anchors if a.get("role") in ("gate", "spawn")
             or (a.get("role") is None and str(a.get("name", "")).lower().startswith("gate"))]
    if anchors:
        src = [(a["x"], a["y"], a.get("z", 0)) for a in (gates or anchors[:1])]
    else:
        src = [(x, y, 0) for x in range(x1, x2 + 1) for y in (y1, y2)] + \
              [(x, y, 0) for y in range(y1, y2 + 1) for x in (x1, x2)]
    reached = set()
    q = deque()
    for s in src:
        if walk(s) and s not in reached:
            reached.add(s)
            q.append(s)
    while q:
        x, y, z = q.popleft()
        for d, (dx, dy) in DIRS.items():
            n = (x + dx, y + dy, z)
            if n in reached or not walk(n) or w.blocked(x, y, z, d):
                continue
            reached.add(n)
            q.append(n)
        for n in links.get((x, y, z), ()):
            if n not in reached and walk(n):
                reached.add(n)
                q.append(n)
    for a in anchors:
        sq = (a["x"], a["y"], a.get("z", 0))
        name = a.get("name", "?")
        if not walk(sq):
            what = ", ".join(o.sprite for o in w.solids(sq)) or ("no floor" if sq[2] > 0 else "outside bounds")
            out.append(Finding("reach", "error", *sq, "", f"anchor '{name}' stands on a blocked square ({what})",
                               "move the anchor to the free square where a player stands", "anchors", name))
        elif sq not in reached:
            out.append(Finding("reach", "error", *sq, "",
                               f"anchor '{name}' cannot be reached from {'the gate' if gates else 'the start'}",
                               "open a path (door frame, gap in the wall, move furniture) or move the anchor",
                               "anchors", name))
    # enclosed pockets
    for z in levels:
        if z == 0:
            free = {(x, y) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)
                    if (x, y, 0) not in reached and walk((x, y, 0))}
        else:
            free = {(k[0], k[1]) for k in w.floors if k[2] == z and k not in reached and walk(k)}
        if not free:
            continue
        # components respecting walls
        left = set(free)
        while left:
            s = left.pop()
            comp, qq = [s], [s]
            while qq:
                x, y = qq.pop()
                for d, (dx, dy) in DIRS.items():
                    n = (x + dx, y + dy)
                    if n in left and not w.blocked(x, y, z, d):
                        left.remove(n)
                        comp.append(n)
                        qq.append(n)
            xs, ys = [p[0] for p in comp], [p[1] for p in comp]
            bbox = f"{min(xs)},{min(ys)}..{max(xs)},{max(ys)}"
            if z == 0:
                sev = "warn" if len(comp) >= 4 else "info"
                msg = f"enclosed pocket: {len(comp)} walkable square(s) ({bbox}) that no one can walk into"
                fix = "add a door frame / gap, or fill it in"
            else:
                sev = "info"
                msg = f"level {z} area of {len(comp)} squares ({bbox}) is not reachable (no stairs up to it)"
                fix = "add stairs or a ladder if players should get there"
            px, py = min(comp)
            out.append(Finding("reach", sev, px, py, z, "", msg, fix, "", "", {"squares": len(comp)}))
    return out


# ---- rules: power / light --------------------------------------------------------------------------------------

# edges that close a room for the generator exhaust check: walls, windows, door frames and doors. Fences (low or
# tall) leave a pad open air. A closed area bigger than ENCLOSED_MAX squares is a walled yard, not a shed.
ENCLOSING_EDGE = {"wall", "window", "doorframe", "door"}
ENCLOSED_MAX = 400


def _gen_json(g):
    return (f'{{"x": {g["x"]}, "y": {g["y"]}, "z": {g["z"]}, "facing": "{g["facing"]}", '
            f'"item": "{g["item"]}"}}')


def _enclosed(w, x, y, z):
    """The squares of the closed walled area around (x, y, z), or None when it is open (reaches the layout bounds
    or grows past ENCLOSED_MAX squares)."""
    bx1, by1, bx2, by2 = w.bounds
    seen = {(x, y)}
    todo = [(x, y)]
    while todo:
        cx, cy = todo.pop()
        for d, (dx, dy) in DIRS.items():
            if w.edge_kinds(side_edge(cx, cy, z, d)) & ENCLOSING_EDGE:
                continue
            n = (cx + dx, cy + dy)
            if n in seen:
                continue
            if not (bx1 <= n[0] <= bx2 and by1 <= n[1] <= by2) or len(seen) >= ENCLOSED_MAX:
                return None
            seen.add(n)
            todo.append(n)
    return seen


def _cover(w, x, y, z):
    """What keeps the rain off square (x, y, z): floors / roofs on any level above it, rain-blocking tiles on its
    own level or above, an awning (Canopy) on the square. List of (Obj, what)."""
    out = []
    for (fx, fy, fz), f in w.floors.items():
        if (fx, fy) == (x, y) and fz > z:
            out.append((f, f"floor / roof on level {fz}"))
    for (ox, oy, oz), objs in w.at.items():
        if (ox, oy) != (x, y) or oz < z:
            continue
        for o in objs:
            if "BlockRain" in o.props or ("solidfloor" in o.props and oz > z):
                out.append((o, f"rain-blocking tile on level {oz}"))
            elif oz == z and o.props.get("CustomName") in ("Canopy", "Awning"):
                out.append((o, "awning over the square"))
    return sorted(out, key=lambda t: (t[0].z, t[0].sprite))


def shed_faults(w, x, y, z):
    """None when (x, y, z) is not a generator shed: one ground-level square closed by walls, with a door. Else the list
    of what stands too close to it; empty = a good shed.

    Build 42 makes every closed roofed area a "building", merges it with a neighbour that shares a wall or corner,
    and marks the whole building toxic while a generator runs in it. So all 8 squares round the shed must be free of
    roofs, floors above and awnings, and no other wall may meet the shed's corners (fences may)."""
    if z != 0 or _enclosed(w, x, y, z) != {(x, y)}:
        return None
    if not any(w.edge_kinds(side_edge(x, y, z, d)) & {"doorframe", "door"} for d in DIRS):
        return None
    out = []
    for nx in (x - 1, x, x + 1):
        for ny in (y - 1, y, y + 1):
            if (nx, ny) != (x, y):
                out += [f"{what} at {nx},{ny}: {o.sprite}" for o, what in _cover(w, nx, ny, z)[:1]]
    for side, ex, ey in [("N", a, b) for a in (x - 1, x + 1) for b in (y, y + 1)] + \
                        [("W", a, b) for a in (x, x + 1) for b in (y - 1, y + 1)]:
        out += [f"wall at {ex},{ey}: {o.sprite}" for o, k in w.edges.get((side, ex, ey, z), ()) if k in ENCLOSING_EDGE][:1]
    return out


def rule_power(w):
    """Generators and campfires belong in the layout's `power` section; generator pads must be open air, or stand in
    a 1x1 shed of their own (shed_faults)."""
    out = []
    gens, fires = section(w.layout)
    for o in w.objs:
        if o.src.startswith("power."):
            continue
        if is_generator(o.props):
            g = {"x": o.x, "y": o.y, "z": o.z, "facing": facing(o.sprite, o.props) or "S",
                 "item": o.props.get("CustomItem") or "Base.Generator_Yellow"}
            out.append(Finding("power", "error", o.x, o.y, o.z, o.sprite,
                               "generator placed as a layout object: the bridge builds generators only from the "
                               "'power' section (a placed generator tile gets no fuel or power logic, the moveables "
                               "path adds it twice)",
                               f"move it to power.generators: {_gen_json(g)}", o.src, o.note))
        elif is_campfire(o.props):
            out.append(Finding("power", "error", o.x, o.y, o.z, o.sprite,
                               "campfire placed as a layout object: the game replaces placed campfire tiles on "
                               "chunk load (the bridge keeps 'power' campfires lit and fuelled)",
                               f'move it to power.campfires: {{"x": {o.x}, "y": {o.y}, "z": {o.z}}}', o.src, o.note))
    for kind, items in (("generators", gens), ("campfires", fires)):
        for i, g in enumerate(items):
            src = f"power.{kind}[{i}]"
            me = [o for o in w.at.get((g["x"], g["y"], g["z"]), ()) if o.src == src]
            sprite = me[0].sprite if me else ""
            what = f"generator {i + 1}" if kind == "generators" else f"campfire {i + 1}"
            if kind == "generators" and not generator_sprite(g["item"], g["facing"], w.td):
                out.append(Finding("power", "error", g["x"], g["y"], g["z"], sprite,
                                   f"{what}: no generator sprite for item {g['item']} facing {g['facing']}",
                                   "use Base.Generator_Yellow (or _Old, _Blue, Base.Generator) and N/E/S/W", src))
            if g["z"] > 0 and (g["x"], g["y"], g["z"]) not in w.floors:
                out.append(Finding("power", "error", g["x"], g["y"], g["z"], sprite,
                                   f"{what} on level {g['z']} has no floor under it", "add a floor or move it", src))
            taken = [o for o in w.at.get((g["x"], g["y"], g["z"]), ())
                     if o.src != src and not is_edge_sprite(o.props) and o.layer == "object"
                     and ("BlocksPlacement" in o.props or is_solid(o.props))]
            if taken:
                out.append(Finding("power", "error", g["x"], g["y"], g["z"], sprite,
                                   f"{what} shares its square with {', '.join(o.sprite for o in taken)}",
                                   "move it to a free square (or move the object)", src))
            if kind != "generators":
                continue
            cover = _cover(w, g["x"], g["y"], g["z"])
            faults = shed_faults(w, g["x"], g["y"], g["z"])
            if faults is not None and all(o.z == g["z"] + 1 for o, _ in cover):      # its own low roof only
                if faults:
                    out.append(Finding("power", "error", g["x"], g["y"], g["z"], sprite,
                                       f"{what}: its shed touches something ({'; '.join(faults[:3])}): the game joins "
                                       "them into one building and the exhaust poisons all of it",
                                       "move the shed: 1 free square on every side, diagonals too", src, "",
                                       {"faults": faults}))
                continue
            if cover:
                o, why = cover[0]
                out.append(Finding("power", "error", g["x"], g["y"], g["z"], sprite,
                                   f"{what} is not in the open air ({why}: {o.sprite}): its exhaust poisons the "
                                   "square (vanilla: only an exterior square vents it)",
                                   "move the pad out from under the roof / deck / awning, or give it a 1x1 shed "
                                   "with a door, 1 free square from every building", src, "",
                                   {"cover": [c[0].sprite for c in cover]}))
            room = _enclosed(w, g["x"], g["y"], g["z"])
            if room is not None:
                xs, ys = [p[0] for p in room], [p[1] for p in room]
                out.append(Finding("power", "error", g["x"], g["y"], g["z"], sprite,
                                   f"{what} stands in a closed walled area of {len(room)} square(s) "
                                   f"({min(xs)},{min(ys)}..{max(xs)},{max(ys)}): the exhaust has nowhere to go",
                                   "put the pad outside, open a side (low fences are fine), or use a 1x1 shed with a "
                                   "door, 1 free square from every building", src, "",
                                   {"squares": len(room)}))
    return out


def rule_light(w):
    """Every powered light (lightswitch) needs a generator in range; street lights never take generator power."""
    out = []
    gens, _ = section(w.layout)
    for o in w.objs:
        if is_streetlight(o.props):
            out.append(Finding("light", "warn", o.x, o.y, o.z, o.sprite,
                               "street light (streetlight flag): it never lights on generator power",
                               "use a generator-powered lamp: carpentry_02_59..62 (Lamp on Pillar, faces S/N/W/E) "
                               "or lighting_outdoor_01_48..51 (flood light)", o.src, o.note))
        elif is_powered_light(o.props) and not powered_by(gens, o.x, o.y, o.z):
            near = nearest(gens, o.x, o.y, o.z)
            far = (f"; nearest: generator {near[0] + 1} at {gens[near[0]]['x']},{gens[near[0]]['y']} "
                   f"({near[1]:.1f} squares)") if near else ""
            out.append(Finding("light", "warn", o.x, o.y, o.z, o.sprite,
                               f"{_thing_name(o)} gets no power: no generator within {GEN_RANGE} squares and "
                               f"{GEN_LEVELS} levels{far}",
                               "add a generator in power.generators within range, or move the light", o.src, o.note))
    return out


# ---- rule: bounds / sprite --------------------------------------------------------------------------------------

def rule_bounds(w):
    out = []
    b = w.layout.get("bounds")
    if not b:
        return out
    x1, y1, x2, y2 = b["x1"], b["y1"], b["x2"], b["y2"]
    for i, e in enumerate(w.layout["entries"]):
        if not (x1 <= e["x"] <= x2 and y1 <= e["y"] <= y2):
            out.append(Finding("bounds", "warn", e["x"], e["y"], e.get("z", 0), e["sprite"],
                               f"outside the layout bounds {x1},{y1}..{x2},{y2}",
                               "move it inside or widen 'bounds'", f"entries[{i}]", e.get("note") or ""))
    for i, f in enumerate(w.layout.get("fills") or []):
        if f["x1"] < x1 or f["y1"] < y1 or f["x2"] > x2 or f["y2"] > y2:
            out.append(Finding("bounds", "info", f["x1"], f["y1"], f["z"], f["sprite"],
                               f"fill {f['x1']},{f['y1']}..{f['x2']},{f['y2']} reaches outside the bounds",
                               "clip the fill to the bounds", f"fills[{i}]", f.get("note") or ""))
    return out


def rule_sprite(w):
    out = []
    seen = {}
    for i, e in enumerate(w.layout["entries"]):
        seen.setdefault(e["sprite"], (e, f"entries[{i}]"))
    for i, f in enumerate(w.layout.get("fills") or []):
        seen.setdefault(f["sprite"], (f, f"fills[{i}]"))
    for name, (e, src) in seen.items():
        x, y = e.get("x", e.get("x1")), e.get("y", e.get("y1"))
        if w.store.packs and name not in w.store:
            out.append(Finding("sprite", "error", x, y, e.get("z", 0), name, "no texture in any pack (renders magenta)",
                               f"check the name: catalog.py search {split_name(name)[0]}", src, e.get("note") or ""))
        elif name not in w.td:
            out.append(Finding("sprite", "info", x, y, e.get("z", 0), name,
                               "not in the loaded .tiles: no properties, the linter cannot check it",
                               "add the mod's media folder (layout 'media' or --media)", src, e.get("note") or ""))
    return out


RULE_FUNCS = {
    "multitile": rule_multitile, "facing": rule_facing, "wallmount": rule_wallmount, "overlap": rule_overlap,
    "support": rule_support, "walls": rule_walls, "reach": rule_reach, "power": rule_power, "light": rule_light,
    "bounds": rule_bounds, "sprite": rule_sprite,
}


def lint(layout, store, rules=None, index=None, region=None, min_severity="info"):
    """Run the rules on a validated layout dict. Returns findings sorted by severity, rule and position, numbered
    from 1. region: (x1, y1, x2, y2) keeps only findings inside it."""
    w = World(layout, store, index)
    out = []
    for r in rules or RULES:
        out += RULE_FUNCS[r](w)
    lim = SEV_RANK[min_severity]
    out = [f for f in out if SEV_RANK[f.severity] <= lim]
    if region:
        rx1, ry1, rx2, ry2 = region
        out = [f for f in out if rx1 <= f.x <= rx2 and ry1 <= f.y <= ry2]
    out.sort(key=lambda f: (SEV_RANK[f.severity], RULES.index(f.rule), f.z, f.y, f.x, f.sprite))
    for i, f in enumerate(out, 1):
        f.id = i
    return out


def summary(findings):
    """{rule: Counter(severity)} plus totals."""
    per = defaultdict(Counter)
    for f in findings:
        per[f.rule][f.severity] += 1
    return per
