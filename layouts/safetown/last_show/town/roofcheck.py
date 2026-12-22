"""Which roofs the game takes away when a player stands inside: Build 42's rule for player-built houses, on the layout.

The game floods every level into regions (walls, windows, door frames, closed garage doors stop it). A region is a building,
and its roof hides, only when it is closed on all sides AND at least half of its squares have a `solidfloor` tile above.
Roof slopes (roofs_30_*) have no solidfloor. A WallSE pillar on a square makes the game ignore that square's W wall, so the
house leaks. An upper storey without a floor over it still hides together with the building below it.
"""
from collections import Counter, defaultdict, deque

WALL_N = {"cutN", "WallN", "WallNTrans", "DoorWallN", "DoorWallNTrans", "WallNW", "WallNWTrans", "WindowN", "UnbreakableWindowN",
          "UnbreakableWindowNW"}
WALL_W = {"cutW", "WallW", "WallWTrans", "DoorWallW", "DoorWallWTrans", "WallNW", "WallNWTrans", "WindowW", "UnbreakableWindowW",
          "UnbreakableWindowNW"}
BOX = (7950, 11745, 8060, 11860)                            # reaching its edge = open air
SHARE = 0.5
RAMP = [(0, 0), (1, 1), (2, 2), (3, 3), (0, 1), (1, 2), (2, 3), (1, 0), (2, 1), (3, 2)]
AROUND = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]


class Roofs:
    def __init__(self, layout, td):
        self.at = defaultdict(list)                         # square -> sprites, overlays left out
        for f in layout["fills"]:
            skip = f.get("skip") or []
            for x in range(f["x1"], f["x2"] + 1):
                for y in range(f["y1"], f["y2"] + 1):
                    if f.get("layer") != "overlay" and not any(k["x1"] <= x <= k["x2"] and k["y1"] <= y <= k["y2"] for k in skip):
                        self.at[x, y, f.get("z", 0)].append(f["sprite"])
        for e in layout["entries"]:
            if e.get("layer") != "overlay":
                self.at[e["x"], e["y"], e.get("z", 0)].append(e["sprite"])
        self.props = {q: {k for s in v for k in td.get(s)} for q, v in self.at.items()}
        self.top = max(q[2] for q in self.at)
        self.up = defaultdict(list)
        for q in self.at:
            if q[2] > 0:
                self.up[q[:2]].append(q)
        self._regions()
        self._buildings()

    def floor(self, q):
        return "solidfloor" in self.props.get(q, ())

    def stairs(self, q):
        return any(s.startswith("fixtures_stairs") for s in self.at.get(q, ()))

    def _regions(self):
        x1, y1, x2, y2 = BOX
        cells = {}                                          # square -> (wall N, wall W, floor, stairs)
        for z in range(self.top + 1):
            for x in range(x1, x2 + 1):
                for y in range(y1, y2 + 1):
                    p = self.props.get((x, y, z), set())
                    cells[x, y, z] = (bool(p & WALL_N), bool(p & WALL_W) and "WallSE" not in p, z == 0 or "solidfloor" in p,
                                      self.stairs((x, y, z)))
        self.region, self.regions = {}, []
        for start in cells:
            if start in self.region:
                continue
            i = len(self.regions)
            r = dict(sq=[], closed=True, beside=set(), roof=0)
            self.regions.append(r)
            self.region[start] = i
            todo = deque([start])
            while todo:
                x, y, z = c = todo.popleft()
                r["sq"].append(c)
                for dx, dy in ((0, -1), (-1, 0), (0, 1), (1, 0)):
                    n = (x + dx, y + dy, z)
                    if n not in cells:
                        r["closed"] = False
                    elif cells[c][0] if dy == -1 else cells[c][1] if dx == -1 else cells[n][0] if dy == 1 else cells[n][1]:
                        r["beside"].add(n)
                    elif n not in self.region:
                        self.region[n] = i
                        todo.append(n)
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                roof = cells[x, y, self.top][2]
                for z in range(self.top - 1, -1, -1):
                    c, r = cells[x, y, z], self.regions[self.region[x, y, z]]
                    if not (any(c) or r["closed"]):
                        roof = False
                        continue
                    roof = roof or c[3]
                    if roof:
                        r["roof"] += 1
                        roof = not r["closed"]
                    roof = roof or c[2]
        for r in self.regions:
            r["share"] = r["roof"] / len(r["sq"])
            r["ok"] = r["closed"] and r["share"] >= SHARE

    def _buildings(self):
        """Closed regions that touch, sideways or a level apart, are one building."""
        self.parent = {i: i for i, r in enumerate(self.regions) if r["ok"]}
        column = defaultdict(set)
        for i in self.parent:
            for n in self.regions[i]["beside"]:
                if self.region[n] in self.parent:
                    self.parent[self._root(self.region[n])] = self._root(i)
            for x, y, _ in self.regions[i]["sq"]:
                column[x, y].add(i)
        for (x, y), here in list(column.items()):
            for i, j in AROUND:
                for a in here:
                    for b in column.get((x + i, y + j), ()):
                        if self.regions[a]["sq"][0][2] != self.regions[b]["sq"][0][2]:
                            self.parent[self._root(a)] = self._root(b)
        self.near = defaultdict(set)                        # x, y -> buildings on it or beside it
        for i in self.parent:
            for x, y, _ in self.regions[i]["sq"]:
                for dx, dy in AROUND:
                    self.near[x + dx, y + dy].add(self._root(i))
        self._loose = {}

    def _root(self, i):
        while self.parent[i] != i:
            i = self.parent[i]
        return i

    def building(self, q):
        i = self.region.get(q)
        return self._root(i) if i in self.parent else None

    def loose(self, q):
        """A floor or stair above the ground that belongs to no building (the game treats these as one more group)."""
        if q not in self._loose:
            x, y, z = q
            part = lambda s: self.floor(s) and self.building(s) is None or self.stairs(s)                       # noqa: E731
            r = False
            if q in self.region and z > 0 and not self.near.get((x, y)) and all(self.building((x, y, k)) is None for k in range(z + 1)):
                r = part(q)
                beside = [(x, y - 1, z), (x - 1, y, z)] + [(x - 1, y - 1, z)] * ("WallSE" in self.props.get(q, ()))
                r = r or any(self.building(n) is None and (part(n) or self.stairs((n[0], n[1], z - 1))) for n in beside)
            self._loose[q] = r
        return self._loose[q]

    def seen_from(self, x, y, z):
        """Buildings the game hides for a player on this square, and whether it hides loose floors too."""
        out, loose = set(), False
        for a, b, c in ((x, y, z), (x + 2, y + 2, z + 1), (x + 1, y + 1, z + 1)):
            for i, j in RAMP:
                px, py = a + i, b + j
                for k in range(c, self.top + 2):
                    hit = next((g for g in (self.building((px, py, h)) for h in range(k, -1, -1)) if g is not None), None)
                    if hit is not None:
                        out.add(hit)
                    elif k > 0 and self.floor((px, py, k)):
                        loose = True
                    px, py = px + 3, py + 3
        return out, loose

    def room(self, x1, y1, x2, y2, z):
        """(closed, share of floor above, share of the tiles overhead that stay drawn from the worst square)."""
        here = Counter(self.region[x, y, z] for x in range(x1, x2 + 1) for y in range(y1, y2 + 1))
        parts = [self.regions[i] for i, n in here.items() if n > 1]
        over = [q for x in range(x1, x2 + 1) for y in range(y1, y2 + 1) for q in self.up.get((x, y), ()) if q[2] > z]
        left = 0
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                hide, loose = self.seen_from(x, y, z)
                n = sum(not (self.near[q[:2]] & hide if self.near.get(q[:2]) else
                             loose and any(self.loose((q[0] + i, q[1] + j, q[2])) for i, j in AROUND)) for q in over)
                left = max(left, n / len(over) if over else 0)
        return all(r["closed"] for r in parts), min(r["share"] for r in parts), left
