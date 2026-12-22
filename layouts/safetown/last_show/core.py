"""Shared core of SafeTown "The Last Show" (BUILD.md is the contract): plan class, coordinates, materials, helpers.

Every part imports only this module:

    import core as K
    def build(p):                       # p = K.LastShow
        p.building(8026, 11783, 8035, 11789, "white", floor=..., roof=K.ROOF["clinic"], doors=[("S", 8028)], note="clinic")

The old builders are imported, never edited: A = build_stripmall (importing it also moves B's shell globals to the 56
square), B = build_b, C = build_concepts.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for _d in (ROOT, os.path.join(HERE, "..", "concepts"), os.path.join(HERE, "..", "b"),
           os.path.join(HERE, "..", "shoprow"), HERE):
    if _d not in sys.path:
        sys.path.insert(0, _d)

from pzls import layout as L  # noqa: E402,F401
from pzls import power as PW  # noqa: E402
from pzls.sprites import SpriteStore  # noqa: E402,F401
import build_concepts as C  # noqa: E402
import build_stripmall as A  # noqa: E402  (sets B.OX / B.OY / B.S to the 56 shell)
import build_b as B  # noqa: E402

# ------------------------------------------------------------------------------------------------- shell
OX, OY, S = A.OX, A.OY, A.S                               # 7992, 11782, 56
X1, Y1, X2, Y2 = A.X1, A.Y1, A.X2, A.Y2                   # interior 7992-8047 x 11782-11837
G0, G1 = A.G0, A.G1                                       # gate 8017-8021
GUARD_X = A.GUARD_X                                       # 8047, guards' path
assert (OX, OY, S, B.OX, B.S, G0, G1) == (7992, 11782, 56, 7992, 56, 8017, 8021)
BOUNDS = (7980, 11768, 8058, 11846)

# mod points of the first draft (town/base.py holds the live ones)
SPAWNS = [(8018, 11797), (8016, 11797), (8020, 11797), (8018, 11799)]      # first = main
LOCKER = B.LOCKER                                         # 8020,11815, faces N, used from 8020,11814
INCINERATOR, INC_STAND = B.INCINERATOR, (8038, 11786)
WORKER_HOME = (8036, 11787)
PUMP = (8044, 11829)
assert LOCKER == (8020, 11815) and INCINERATOR == (8038, 11785)

# zones: name -> (x1, y1, x2, y2), first draft (town/base.py holds the live ones)
Z = {
    "alley": (7992, 11786, 7993, 11835), "shops": (7994, 11786, 8001, 11835), "sidewalk": (8002, 11784, 8004, 11837),
    "parking": (8005, 11782, 8013, 11796), "court": (8017, 11782, 8028, 11794), "apron": (8023, 11795, 8028, 11801),
    "clinic": (8026, 11783, 8035, 11789), "clinic_lane": (8026, 11790, 8035, 11793),
    "service": (8036, 11784, 8040, 11788), "depot": (8041, 11784, 8046, 11792), "garage": (8029, 11794, 8040, 11801),
    "garage_yard": (8041, 11793, 8046, 11812), "cinema": (8027, 11802, 8040, 11810), "fire": (8017, 11804, 8023, 11810),
    "picnic": (8007, 11802, 8014, 11813), "lockers": (8017, 11814, 8022, 11818), "diner": (8027, 11815, 8036, 11822),
    "terrace": (8026, 11811, 8036, 11814), "bar": (8037, 11815, 8045, 11822), "kitchen_lane": (8027, 11823, 8045, 11824),
    "garden": (8029, 11825, 8044, 11833), "guardhouse": (8009, 11827, 8018, 11833), "lawn": (8005, 11819, 8028, 11835),
}
SHOP_X1, SHOP_X2, SHOP_FX = 7994, 8001, 8002              # interior columns, storefront edge (WallW on x 8002)
CRATE_X, WALKUP_X = A.CX, A.WX                            # 7996 (crate, faces E), 7997 (buyer)
FURNITURE_X = 8005                                        # the only column for street furniture (y >= 11800)
CLINIC_DOOR_X = 8028                                      # clinic door: S wall (edge y 11790)
FIRE_AT = (8020, 11807)
SCREEN_X, SCREEN_Y = (8030, 8037), 11802                  # screen: WallN pieces on row 11802, z 0 and 1

# shops N to S: (name, first row, last row, ids)
SHOPS = [("Till Tomorrow", 11786, 11790, ("food", "kitchen")), ("Red Cross", 11791, 11795, ("medical",)),
         ("Second Shift", 11796, 11800, ("clothing", "accessories")),
         ("Quiet Frequency", 11801, 11805, ("books", "electronics")), ("Last Mile", 11806, 11810, ("vehicle",)),
         ("Crooked Nail", 11811, 11815, ("tools", "building")), ("Out of Town", 11816, 11820, ("outdoors", "bags")),
         ("Lost and Found", 11821, 11824, ("misc",)), ("Close Quarters", 11825, 11829, ("melee", "armor")),
         ("Gun Shop", 11830, 11835, ("firearms", "ammo", "gunparts"))]
SHOP_IDS = [B.SHOP_IDS[n] for n in sorted(B.SHOP_IDS)]     # the 18 ids in the mod's order
SHOP_NO = {v: k for k, v in B.SHOP_IDS.items()}
assert sorted(i for s in SHOPS for i in s[3]) == sorted(SHOP_IDS) and len(SHOP_IDS) == 18

# ------------------------------------------------------------------------------------------------- materials
G, KITS, P, M = C.G, C.KITS, C.P, C.M                     # ground, wall kits, single props, multi-tile props
SIDEWALK, PAVE, BRICK_FLOOR, DECK, PAD = A.SIDEWALK, A.PAVE, A.BRICK_FLOOR, B.DECK, B.PAD
PATH_STONE = A.PATH_STONE
BRICK, TRIM_W = A.BRICK, A.TRIM_W                         # the shop row's one brick family
GLASS_W, DOORFRAME_W, GLASS_DOOR_W, AWNING_W = A.GLASS_W, A.DOORFRAME_W, A.GLASS_DOOR_W, A.AWNING_W
PARAPET, FLAT_ROOF = A.PARAPET, A.FLAT_ROOF
ROOF, FLOOR, DOOR = B.ROOF, B.FLOOR, B.DOOR
GARAGE_WALL, CHAIN, PLANK, FENCE, WIRE, SAND = B.GARAGE, B.CHAIN, B.PLANK, B.FENCE, B.WIRE, B.SAND
PLANTER, PLANTER2, BIN = B.PLANTER, B.PLANTER2, B.BIN
DUMPSTER_E, NOTE_S = A.DUMPSTER_E, B.NOTE_S
BENCH, PARK_BENCH = B.BENCH, {"E": A.BENCH_E, "N": A.BENCH_N, "S": A.BENCH_S}
PILLAR, FLOOD, WALL_LAMP, ROUND_LAMP, NEON = B.PILLAR, B.FLOOD, B.WALL_LAMP, A.ROUND_LAMP, A.NEON
GS, MACH, MIL, MED = A.GS, A.MACH, A.MIL, A.MED           # "sheet_%d" name templates
# kerbs by the edge of their square they stand on
CURB = {"S": "street_curbs_01_10", "E": "street_curbs_01_11", "W": "street_curbs_01_40", "N": "street_curbs_01_41"}
LINE = {"W": "street_trafficlines_01_0", "N": "street_trafficlines_01_2", "E": "street_trafficlines_01_4",
        "S": "street_trafficlines_01_6"}
ZEBRA_X, ZEBRA_Y = "street_trafficlines_01_34", "street_trafficlines_01_32"   # bar along x / along y
WHEEL_STOP = {"N": ["street_decoration_01_%d" % n for n in (32, 33, 34)],     # nose N / S, 3 cells along x
              "S": ["street_decoration_01_%d" % n for n in (40, 41, 42)]}
# cinema (sheet location_entertainment_theatre_01, vanilla cinema)
SCREEN_WALL = dict(N="walls_interior_house_03_21", W="walls_interior_house_03_20", NW="walls_interior_house_03_22",
                   SE="walls_interior_house_03_23")       # smooth off-white wall
THEATRE = "location_entertainment_theatre_01_%d"
SEAT_RED = {"E": THEATRE % 88, "S": THEATRE % 89, "W": THEATRE % 90, "N": THEATRE % 91}
SEAT_BLUE = {"E": THEATRE % 0, "S": THEATRE % 1, "W": THEATRE % 2, "N": THEATRE % 3}
POPCORN = THEATRE % 17                                    # table top
PROJECTOR = {"S": "appliances_com_01_84", "E": "appliances_com_01_85", "W": "appliances_com_01_86",
             "N": "appliances_com_01_87"}                 # table top

COL = dict(A.COL, cinema="#f472b6", diner="#fbbf24", fire="#f97316", walk="#e5e7eb", shell="#94a3b8")
DIRS8 = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
BLOCKS = ("container", "solid", "solidtrans", "BlocksPlacement")

# helpers of the old builders, called as K.name(p, ...)
asphalt = A.asphalt          # (p, x1, y1, x2, y2, note)
raised_bed = A.raised_bed    # (p, x1, y1, x2, y2, crops, note)
roof = B.roof                # (p, x1, y1, x2, y2, sprite, note): flat roof on level 1 exactly over the walls
pad = B.pad                  # (p, n, x1, y1, x2, y2, gen_xy, face, drum_xy, north=xs, west=[(x, y)], note)


class LastShow(A.PlanA):
    """PlanA (store, reserved, mannequins, reach, power, lamps, preview, cells, pillar, ceiling, ...) plus the shop
    registry and helpers of this layout."""

    def __init__(self, store, name='SafeTown "The Last Show" 56', description=""):
        super().__init__(name, description, BOUNDS)
        self.store = store
        self.crates = {}                                  # shop id -> live_shops item
        self.parts = []
        nf, ne = len(self.d["fills"]), len(self.d["entries"])     # the real ground: preview file only
        self.terrain(clear=[(7986, 11780, 8053, 11843)])
        self.context_fills, self.context_entries = self.d["fills"][nf:], self.d["entries"][ne:]
        del self.d["fills"][nf:], self.d["entries"][ne:]

    # -- mod points
    def reserve(self, x, y, what):
        """Keep a square free of containers and solid objects (checked at the end of the build)."""
        self.reserved.append((x, y, what))

    def crate(self, sid, y, stall):
        """Register shop `sid` with its crate on (7996, y) facing E: label, buyer's reach anchor on x 7997, the mod's
        counter (preview only), reserved square, mod_config.live_shops item. Place no object on that square."""
        if sid not in SHOP_NO:
            raise ValueError("unknown shop id %r" % sid)
        if sid in self.crates:
            raise ValueError("shop %s registered twice" % sid)
        n = SHOP_NO[sid]
        self.label(CRATE_X, y, "%d %s" % (n, C.SHOPS[n]), anchor="shop %d" % n, facing="E")
        self.anchor(WALKUP_X, y, "use shop %d %s" % (n, sid), "use")
        self.mod(CRATE_X, y, B.MOD_COUNTER[sid]["E"], "shop %d %s counter facing E" % (n, sid))
        self.reserve(CRATE_X, y, "shop %d crate" % n)
        self.crates[sid] = {"id": sid, "crate": {"x": CRATE_X, "y": y, "z": 0, "facing": "E"}, "stall": stall}

    def mannequin(self, sid, x, y, stall, dir="E", stand=True, sprite=None, outfit=None, note=""):
        """Dressed mannequin: the sprite as an entry (on a Mannequin Stand unless stand=False) + a `mannequins` item.
        Defaults (sprite number of location_shop_mall_01, outfit without "Base.") come from A.DRESS[sid]."""
        n0, outfit0 = A.DRESS.get(sid, (None, None))
        n, outfit = sprite or n0, outfit or outfit0
        if n not in A.MQ_SCRIPT or not outfit:
            raise ValueError("mannequin %s: needs sprite (65-70, 73-78) and outfit" % sid)
        spr = "location_shop_mall_01_%d" % n
        if stand:
            self.put(x, y, A.STAND, note="%s: mannequin stand" % stall)
        self.put(x, y, spr, note="%s: mannequin %s, %s" % (stall, A.MQ_SCRIPT[n], note or "dressed for " + sid))
        self.mannequins.append({"store": stall, "shop": sid, "x": x, "y": y, "z": 0, "dir": dir, "sprite": spr,
                                "script": A.MQ_SCRIPT[n], "outfit": ["Base." + o for o in outfit]})

    def lockers_terminal(self):
        """The mod's lockers terminal (8020,11815, faces N): label, reach anchor on 8020,11814, reserved squares, the
        mod's object (preview only). Called by the part that builds the locker house."""
        x, y = LOCKER
        self.label(x, y, "LOCKERS terminal (mod)", anchor="locker", facing="N")
        self.mod(x, y, P["terminalN"], "lockers terminal facing N")
        self.anchor(x, y - 1, "use lockers terminal", "use")
        self.reserve(x, y, "lockers terminal")
        self.reserve(x, y - 1, "lockers terminal walk-up")

    # -- composites
    def building(self, x1, y1, x2, y2, kit, floor=None, roof=None, doors=(), windows=(), door=None, note="building"):
        """room() + a flat roof exactly over the walls + a door leaf in every door frame. doors / windows are
        ('N'|'S', x) or ('W'|'E', y); door = DOOR family name ("dark", "brown", "white", "metal")."""
        self.room(x1, y1, x2, y2, kit, floor=floor, doors=doors, windows=windows, note=note)
        if door:
            for side, at in doors:
                x, y, k = {"N": (at, y1, "N"), "S": (at, y2 + 1, "N"), "W": (x1, at, "W"), "E": (x2 + 1, at, "W")}[side]
                self.put(x, y, DOOR[door + k], layer="wall", note=note + " door")
        if roof:
            B.roof(self, x1, y1, x2, y2, roof, note)

    def screen(self, x1, x2, y, levels=(0, 1), note="cinema screen"):
        """Smooth off-white wall on the north edge of row y (faces S), one WallN piece per square and level."""
        for z in levels:
            for x in range(x1, x2 + 1):
                self.wall_n(x, y, SCREEN_WALL["N"], z, note)

    def seat(self, x, y, face, note, kit=SEAT_RED):
        """One theatre seat (a single tile showing two places) facing N / E / S / W."""
        self.put(x, y, kit[face], note=note, face=face)

    def canopy(self, x1, y1, x2, y2, sprite, note, post=B.WOOD["SE"], step=3):
        """Open rain roof on level 1 over x1..x2, y1..y2 with wooden posts at the corners and about every `step`."""
        B.roof(self, x1, y1, x2, y2, sprite, note)
        for vx in sorted(set(range(x1, x2 + 1, step)) | {x2 + 1}):
            for vy in (y1, y2 + 1):
                self.put(vx, vy, post, layer="wall", note=note + " post", edge="SE")

    def powered(self, x, y, z=0):
        """True when a generator placed so far reaches the square."""
        return bool(PW.powered_by(self.power["generators"], x, y, z))


# ================================================================================================ checks + output
def check(p, full):
    """Problems (list of str): the plan's own lint, reserved squares, open sky, lights, mannequins, shop registry."""
    td = p.store.tiledefs
    out = p.lint(p.store) + A.check_reserved(p, p.store)
    above, at = {}, {}
    for f in p.d["fills"]:
        if f.get("z", 0) > 0:
            for x in range(f["x1"], f["x2"] + 1):
                for y in range(f["y1"], f["y2"] + 1):
                    above.setdefault((x, y), []).append((f["z"], f["sprite"]))
    for e in p.d["entries"]:
        at.setdefault((e["x"], e["y"], e.get("z", 0)), []).append(e["sprite"])
        pr = td.get(e["sprite"])
        if e.get("z", 0) > 0 and not any(k.startswith("Wall") for k in pr):       # a wall edge covers nothing
            above.setdefault((e["x"], e["y"]), []).append((e["z"], e["sprite"]))
        elif "BlockRain" in pr:
            above.setdefault((e["x"], e["y"]), []).append((e.get("z", 0) + 0.5, e["sprite"]))
    for kind in ("generators", "campfires"):
        for it in p.power[kind]:
            for z, s in above.get((it["x"], it["y"]), []):
                if z > it.get("z", 0):
                    out.append("open sky: %s at %d,%d has %s above it (z %g)" % (kind[:-1], it["x"], it["y"], s, z))
    if p.power["generators"]:
        for e in p.d["entries"]:
            pr = td.get(e["sprite"])
            if PW.is_powered_light(pr) and not p.powered(e["x"], e["y"], e.get("z", 0)):
                out.append("no power: light %s at %d,%d,%d" % (e["sprite"], e["x"], e["y"], e.get("z", 0)))
    seen, crates = set(), {(c["crate"]["x"], c["crate"]["y"]) for c in p.crates.values()}
    for m in p.mannequins:
        k = (m["x"], m["y"])
        if k in seen or k in crates:
            out.append("mannequin at %d,%d: %s" % (k + ("two on one square" if k in seen else "on a crate square",)))
        seen.add(k)
        if m.get("dir") not in DIRS8:
            out.append("mannequin at %d,%d: dir %r" % (k + (m.get("dir"),)))
        if m["sprite"] not in at.get((m["x"], m["y"], m.get("z", 0)), []):
            out.append("mannequin at %d,%d: sprite %s is not among the entries" % (k + (m["sprite"],)))
    if full:
        missing = [i for i in SHOP_IDS if i not in p.crates]
        if missing:
            out.append("SHOPS MISSING (%d of 18): %s" % (len(missing), ", ".join(missing)))
    return out


def config(p):
    """mod_config: proposed SafeTown_Config values (keys as in stripmall.json, plus spawnPoints)."""
    return {"OutpostX": OX, "OutpostY": OY, "OutpostZ": 0, "OutpostSize": S, "GateWidth": 5,
            "ZoneX1": OX - 15, "ZoneY1": OY - 18, "ZoneX2": OX + S + 15, "ZoneY2": OY + S + 15,
            "ZoneNote": "proposed NonPvp zone for the 56 shell; the mod's zone, patrol, protectArea and workers.area "
                        "must follow",
            "IncineratorX": INCINERATOR[0], "IncineratorY": INCINERATOR[1], "IncineratorZ": 0,
            "WorkerHomeX": WORKER_HOME[0], "WorkerHomeY": WORKER_HOME[1], "WorkerHomeZ": 0,
            "LockerX": LOCKER[0], "LockerY": LOCKER[1], "LockerZ": 0, "LockerFacing": "N",
            "GuardCount": 6, "Towers": True, "PatrolCount": 4,
            "spawnPoints": [{"x": x, "y": y, "z": 0} for x, y in SPAWNS],
            "live_shops": [p.crates[i] for i in SHOP_IDS if i in p.crates]}


def write(p, path):
    """Write <path> (bridge file) and <path minus .json>_preview.json (real ground + mod objects, renders only)."""
    import copy
    p.config = config(p)
    p.d["power"], p.d["anchors"], p.d["mannequins"] = p.power, p.reach, p.mannequins
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    p.save(path)
    pv = copy.deepcopy(p.d)
    pv["name"] = p.d["name"] + " - PREVIEW with mod objects (render only, never apply)"
    pv["fills"] = copy.deepcopy(p.context_fills) + pv["fills"]
    pv["entries"] = copy.deepcopy(p.context_entries) + pv["entries"] + copy.deepcopy(p.preview)
    ppath = os.path.splitext(path)[0] + "_preview.json"
    L.validate(pv, ppath)
    L.save(pv, ppath)
    return ppath
