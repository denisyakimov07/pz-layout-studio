"""Generate the SafeTown zoning concepts as pzls-layout/1 JSON (schematic stage, not final furnishing).

    .venv\\Scripts\\python layouts\\safetown\\concepts\\build_concepts.py          # writes concept_*.json + lint
    .venv\\Scripts\\python render.py layouts\\safetown\\concepts\\concept_a_castrum.json -o renders\\concept_a.png --scale 0.25 --grid 10

Every concept has: the terrain the mod really sits on (road, verge, the wire-fenced corn field, decoded from the
game's map files, see docs/safetown-concepts.md), named + coloured zones, the perimeter as real wall pieces with a
gate gap, the four mod watchtowers, building footprints (walls + floors), the mod anchors as labels (gate, guard posts,
spawn, shops, lockers, incinerator, worker home) and two or three hero props per zone for scale.

The lint at the end checks: sprite exists, wall pieces sit on the edge their tile is made for, facing of every prop
placed with face=..., multi-tile objects placed whole, and no two blocking objects on one square.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

from pzls import layout as L  # noqa: E402
from pzls.sprites import SpriteStore  # noqa: E402
from pzls.tiledefs import wall_kind  # noqa: E402

# ---------------------------------------------------------------------------------------------- wall kits
# N = piece on the north edge of a square, W = west edge, NW = corner piece, SE = post at the SE corner.
KITS = {
    "metal": dict(N="constructedobjects_01_65", W="constructedobjects_01_64"),          # mod MetalWallLvl1
    "log": dict(N="carpentry_02_81", W="carpentry_02_80", NW="carpentry_02_82", SE="carpentry_02_83"),
    "wood": dict(N="walls_exterior_wooden_01_1", W="walls_exterior_wooden_01_0", NW="walls_exterior_wooden_01_2",
                 SE="walls_exterior_wooden_01_3", doorN="walls_exterior_wooden_01_6",
                 doorW="walls_exterior_wooden_01_4", winN="walls_exterior_wooden_01_9",
                 winW="walls_exterior_wooden_01_8"),
    "wood_red": dict(N="walls_exterior_wooden_01_25", W="walls_exterior_wooden_01_24",
                     NW="walls_exterior_wooden_01_26", SE="walls_exterior_wooden_01_27",
                     doorN="walls_exterior_wooden_01_35", doorW="walls_exterior_wooden_01_34",
                     winN="walls_exterior_wooden_01_33", winW="walls_exterior_wooden_01_32"),
    "prefab": dict(N="walls_garage_01_37", W="walls_garage_01_36", NW="walls_garage_01_38", SE="walls_garage_01_39",
                   doorN="walls_garage_01_47", doorW="walls_garage_01_46", winN="walls_garage_01_45",
                   winW="walls_garage_01_44"),
    "fence": dict(N="walls_exterior_wooden_01_57", W="walls_exterior_wooden_01_56",
                  NW="walls_exterior_wooden_01_58", SE="walls_exterior_wooden_01_59"),
    "chain": dict(N="fencing_01_56", W="fencing_01_58", NW="fencing_01_60"),
    "plank": dict(N="fencing_01_8", W="fencing_01_10", NW="fencing_01_12", SE="fencing_01_13"),
    "rail": dict(N="carpentry_02_49", W="carpentry_02_48"),                             # mod tower railing
}
EDGE_OK = {
    "N": {"N", "N~", "hopN", "tallN", "winN", "doorframeN", "doorN"},
    "W": {"W", "W~", "hopW", "tallW", "winW", "doorframeW", "doorW"},
    "NW": {"NW", "tallN", "hopN"},
    "SE": {"SE"},
}

# ---------------------------------------------------------------------------------------------- props
P = {
    "crate": "carpentry_01_19",               # mod shop crate (SafeTown_Outpost SPRITES.crate)
    "counterE": "location_shop_generic_01_19", "counterW": "location_shop_generic_01_23",
    "counterN": "location_shop_generic_01_17", "counterS": "location_shop_generic_01_21",
    "lampS": "carpentry_02_59", "lampN": "carpentry_02_60", "lampW": "carpentry_02_61", "lampE": "carpentry_02_62",
    "pole": "street_decoration_01_24", "poleTop": "street_decoration_01_16",
    "campfire": "camping_01_6", "incinerator": "industry_03_104", "generatorS": "appliances_misc_01_5",
    "drum": "crafted_01_24", "pallet": "construction_01_5", "barrel": "carpentry_02_52",
    "terminalN": "security_01_2", "terminalS": "security_01_0", "terminalE": "security_01_1",
    "terminalW": "security_01_3",
    "mlockerS": "location_military_generic_01_22", "mlockerE": "location_military_generic_01_23",
    "mlockerN": "location_military_generic_01_30", "mlockerW": "location_military_generic_01_31",
    "hesco": "fencing_01_96", "hesco2": "fencing_01_97", "sandN": "carpentry_02_13", "sandW": "carpentry_02_12",
    "jukeboxS": "recreational_01_1", "stoolS": "location_restaurant_bar_01_26", "roundtable": "furniture_tables_high_01_6",
    "stoolE": "crafted_02_93", "stool2S": "crafted_02_94",
    "drawersN": "location_community_medical_01_39", "drawersS": "location_community_medical_01_37",
    "drawersE": "location_community_medical_01_36", "drawersW": "location_community_medical_01_38",
    "radio": "appliances_com_01_9", "signE": "location_shop_generic_01_70", "signS": "location_shop_generic_01_71",
}
# multi-tile objects: every cell, the helper reads SpriteGridPos from the tile definitions
M = {
    "benchS": ["furniture_seating_outdoor_01_0", "furniture_seating_outdoor_01_1"],
    "benchE": ["furniture_seating_outdoor_01_3", "furniture_seating_outdoor_01_2"],
    "benchN": ["furniture_seating_outdoor_01_4", "furniture_seating_outdoor_01_5"],
    "benchW": ["furniture_seating_outdoor_01_7", "furniture_seating_outdoor_01_6"],
    "tentS": ["camping_04_%d" % i for i in range(112, 120)],       # green tent, opening south, 4 x 2
    "tentN": ["camping_04_%d" % i for i in range(120, 128)],       # green tent, opening north, 4 x 2
    "tentE": ["camping_04_%d" % i for i in range(96, 104)],        # green tent, opening east, 2 x 4
    "tentW": ["camping_04_%d" % i for i in range(104, 112)],       # green tent, opening west, 2 x 4
    "logsE": ["camping_01_24", "camping_01_25"],                   # 6-log seat, 2 x 1
    "logsS": ["camping_01_37", "camping_01_36"],                   # 6-log seat, 1 x 2
    "bedS": ["location_community_medical_01_17", "location_community_medical_01_16"],
    "bedN": ["location_community_medical_01_19", "location_community_medical_01_18"],
    "bunkS": ["furniture_bedding_01_85", "furniture_bedding_01_84"],
    "bunkE": ["furniture_bedding_01_86", "furniture_bedding_01_87"],
    "workbenchS": ["crafted_02_0", "crafted_02_1"],
    "workbenchE": ["crafted_02_3", "crafted_02_2"],
    "tableS": ["crafted_02_90", "crafted_02_91"],                  # large wooden table, 2 x 1
    "tableE": ["crafted_02_89", "crafted_02_88"],                  # large wooden table, 1 x 2
    "picnicS": ["camping_01_9", "camping_01_11", "camping_01_8", "camping_01_10"],
}
BAR = {  # dark bar counter run facing S (customers south of it), back-bar shelves facing S
    "counterS": "location_restaurant_bar_01_21", "cornerS": "location_restaurant_bar_01_20",
    "backL": "location_restaurant_bar_01_29", "back": "location_restaurant_bar_01_30",
    "backR": "location_restaurant_bar_01_31",
}

# ---------------------------------------------------------------------------------------------- ground
G = {
    "road": "blends_street_01_87", "lane": "blends_street_01_80",
    "grass": "blends_natural_01_23", "grass2": "blends_natural_01_16", "grass3": "blends_natural_01_21",
    "dirt": "blends_natural_01_71", "dirt2": "blends_natural_01_64",
    "gravel": "floors_exterior_natural_01_10", "concrete": "floors_exterior_street_01_1",
    "deck": "carpentry_02_57", "floor_in": "floors_interior_tilesandwood_01_42",
}
CROPS_W = ["vegetation_farm_01_%d" % i for i in range(32, 40)]
CROPS_E = ["vegetation_farm_01_%d" % i for i in range(0, 6)]

# The 18 catalog shops (SafeTown README "Магазины и ящики": crate index -> shop).
SHOPS = {
    1: "Firearms", 2: "Medical", 3: "Food", 4: "Tools", 5: "Bags", 6: "Ammo", 7: "Gun parts", 8: "Melee",
    9: "Drinks+kitchen", 10: "Building", 11: "Electronics", 12: "Clothing", 13: "Shoes+hats", 14: "Armor",
    15: "Farm+fish+camp", 16: "Books", 17: "Vehicle parts", 18: "Household",
}
# Six themed stalls of three counters each (the same grouping in every concept).
STALLS = [
    ("Guns", (1, 6, 7)), ("Gear", (8, 14, 5)), ("Hardware", (4, 10, 11)),
    ("Food", (3, 9, 15)), ("Clothes", (12, 13, 18)), ("Services", (2, 16, 17)),
]

COL = {
    "gate": "#ffd24a", "market": "#ff7a45", "plaza": "#f5f5f5", "clinic": "#ff5c8a", "bar": "#c084fc",
    "service": "#b0b0b0", "rest": "#4ade80", "barracks": "#60a5fa", "hq": "#22d3ee", "workshop": "#facc15",
    "parking": "#94a3b8", "patrol": "#ef4444", "zone": "#86efac", "motor": "#fb923c",
}


class Plan:
    def __init__(self, name, description, bounds):
        self.d = {"format": L.FORMAT, "name": name, "description": description,
                  "bounds": dict(zip(("x1", "y1", "x2", "y2"), bounds)), "media": [],
                  "zones": [], "labels": [], "fills": [], "entries": []}
        self.checks = []          # (entry, expected edge or facing)
        self.multi_ok = set()     # ids of entries placed as whole multi-tile objects
        self.anchors = {}         # name -> {x, y, z[, facing]}: mod anchors for the design doc / export bridge
        self.config = {}          # proposed SafeTown_Config / live-config values of this concept

    # -- primitives
    def fill(self, x1, y1, x2, y2, sprite, z=0, layer="floor", note=None, skip=None):
        f = {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "z": z, "sprite": sprite, "layer": layer}
        if note:
            f["note"] = note
        if skip:
            f["skip"] = [dict(zip(("x1", "y1", "x2", "y2"), s)) for s in skip]
        self.d["fills"].append(f)

    def put(self, x, y, sprite, z=0, layer=None, note=None, face=None, edge=None):
        e = {"x": x, "y": y, "z": z, "sprite": sprite}
        if layer:
            e["layer"] = layer
        if note:
            e["note"] = note
        self.d["entries"].append(e)
        if face:
            self.checks.append((e, "face", face))
        if edge:
            self.checks.append((e, "edge", edge))
        return e

    def obj(self, x, y, key, z=0, note=None):
        """Single-tile prop from P; facing checked when the key ends in N/E/S/W after a lower-case letter."""
        face = key[-1] if len(key) > 1 and key[-1] in "NESW" and key[-2].islower() else None
        return self.put(x, y, P[key], z=z, note=note or key, face=face)

    def multi(self, x, y, key_or_names, z=0, note=None, store=None):
        names = M[key_or_names] if isinstance(key_or_names, str) else key_or_names
        for n in names:
            gp = store.tiledefs.get(n).get("SpriteGridPos", "0,0").split(",")
            gx, gy = int(gp[0]), int(gp[1])
            gz = int(gp[2]) if len(gp) > 2 else 0
            e = self.put(x + gx, y + gy, n, z=z + gz, note=note or (key_or_names if isinstance(key_or_names, str) else "multi"))
            self.multi_ok.add(id(e))

    def wall_n(self, x, y, sprite, z=0, note=None):
        return self.put(x, y, sprite, z=z, layer="wall", note=note, edge="N")

    def wall_w(self, x, y, sprite, z=0, note=None):
        return self.put(x, y, sprite, z=z, layer="wall", note=note, edge="W")

    def zone(self, name, x1, y1, x2, y2, color):
        self.d["zones"].append({"name": name, "x1": x1, "y1": y1, "x2": x2, "y2": y2, "z": 0, "color": color})

    def label(self, x, y, text, z=0, anchor=None, facing=None):
        self.d["labels"].append({"x": x, "y": y, "z": z, "text": text})
        if anchor:
            a = {"x": x, "y": y, "z": z}
            if facing:
                a["facing"] = facing
            self.anchors[anchor] = a

    # -- composites
    def room(self, x1, y1, x2, y2, kit, floor=None, doors=(), windows=(), note="room", z=0):
        """Closed room over squares x1..x2, y1..y2. doors / windows: ('N'|'S', x) or ('W'|'E', y)."""
        K = KITS[kit]
        if floor:
            self.fill(x1, y1, x2, y2, floor, z=z, note=note + " floor")
        doors, windows = set(doors), set(windows)

        def piece(side, pos, base):
            if (side, pos) in doors:
                return K["door" + base]
            if (side, pos) in windows:
                return K["win" + base]
            return K[base]
        corner = "NW" in K and ("N", x1) not in doors | windows and ("W", y1) not in doors | windows
        for x in range(x1, x2 + 1):
            if x == x1 and corner:
                self.put(x1, y1, K["NW"], z=z, layer="wall", note=note, edge="NW")
            else:
                self.wall_n(x, y1, piece("N", x, "N"), z, note)
            self.wall_n(x, y2 + 1, piece("S", x, "N"), z, note)
        for y in range(y1, y2 + 1):
            if not (y == y1 and corner):
                self.wall_w(x1, y, piece("W", y, "W"), z, note)
            self.wall_w(x2 + 1, y, piece("E", y, "W"), z, note)
        if "SE" in K:
            self.put(x2 + 1, y2 + 1, K["SE"], z=z, layer="wall", note=note, edge="SE")

    def fence(self, x1, y1, x2, y2, kit, gaps=(), note="fence"):
        """Open-topped enclosure x1..x2, y1..y2 (same edges as room), gaps = ('N'|'S', x) / ('W'|'E', y)."""
        K = KITS[kit]
        gaps = set(gaps)
        for x in range(x1, x2 + 1):
            if ("N", x) not in gaps:
                self.wall_n(x, y1, K["N"], 0, note)
            if ("S", x) not in gaps:
                self.wall_n(x, y2 + 1, K["N"], 0, note)
        for y in range(y1, y2 + 1):
            if ("W", y) not in gaps:
                self.wall_w(x1, y, K["W"], 0, note)
            if ("E", y) not in gaps:
                self.wall_w(x2 + 1, y, K["W"], 0, note)

    def perimeter(self, ox, oy, w, h, kit, gate, note="perimeter"):
        """Mod perimeter: interior ox..ox+w-1 x oy..oy+h-1, WallN on rows oy / oy+h, WallW on cols ox / ox+w.
        gate = (x1, x2) gap in the north wall."""
        K = KITS[kit]
        for i in range(w):
            x = ox + i
            if not (gate[0] <= x <= gate[1]):
                self.wall_n(x, oy, K["N"], 0, note)
            self.wall_n(x, oy + h, K["N"], 0, note)
        for i in range(h):
            self.wall_w(ox, oy + i, K["W"], 0, note)
            self.wall_w(ox + w, oy + i, K["W"], 0, note)

    def towers(self, ox, oy, w, h, kit="metal"):
        """The mod's four 3x3 watchtowers (SafeTown_Layout.towers): deck on z 1 over the wall corner, supports
        around the outside part, railings, stairs NW / NE (north) and SW (west); SE has none."""
        K, R = KITS[kit], KITS["rail"]
        defs = [
            ("t1 NW", ox - 2, oy - 2, ("N", ox, oy)),
            ("t2 NE", ox + w - 1, oy - 2, ("N", ox + w - 1, oy)),
            ("t3 SW", ox - 2, oy + h - 1, ("W", ox, oy + h - 1)),
            ("t4 SE", ox + w - 1, oy + h - 1, None),
        ]
        for name, fx, fy, st in defs:
            tiles = {(fx + i, fy + j) for i in range(3) for j in range(3)}
            inside = {(x, y) for (x, y) in tiles if ox <= x <= ox + w - 1 and oy <= y <= oy + h - 1}
            out = tiles - inside
            for (x, y) in sorted(tiles):
                self.put(x, y, "carpentry_02_57", z=1, layer="floor", note=name + " deck")
            # supports: every edge of the outside part that is not shared with another outside tile
            for (x, y) in sorted(out):
                if (x, y - 1) not in out and not (y == oy and ox <= x <= ox + w - 1):
                    self.wall_n(x, y, K["N"], 0, name + " support")
                if (x, y + 1) not in out and not (y + 1 == oy + h and ox <= x <= ox + w - 1) and (x, y + 1) not in inside:
                    self.wall_n(x, y + 1, K["N"], 0, name + " support")
                if (x - 1, y) not in out and not (x == ox and oy <= y <= oy + h - 1):
                    self.wall_w(x, y, K["W"], 0, name + " support")
                if (x + 1, y) not in out and not (x + 1 == ox + w and oy <= y <= oy + h - 1) and (x + 1, y) not in inside:
                    self.wall_w(x + 1, y, K["W"], 0, name + " support")
            # railings round the deck, open where the stairs arrive
            land = (st[1], st[2]) if st else None
            for i in range(3):
                self.wall_n(fx + i, fy, R["N"], 1, name + " rail")
                if not (st and st[0] == "N" and (fx + i, fy + 3) == (land[0], land[1] + 1)):
                    self.wall_n(fx + i, fy + 3, R["N"], 1, name + " rail")
                self.wall_w(fx, fy + i, R["W"], 1, name + " rail")
                if not (st and st[0] == "W" and (fx + 3, fy + i) == (land[0] + 1, land[1])):
                    self.wall_w(fx + 3, fy + i, R["W"], 1, name + " rail")
            if st and st[0] == "N":
                for k, s in enumerate(("carpentry_02_96", "carpentry_02_97", "carpentry_02_98")):
                    self.put(land[0], land[1] + 3 - k, s, note=name + " stairs")
            elif st:
                for k, s in enumerate(("carpentry_02_88", "carpentry_02_89", "carpentry_02_90")):
                    self.put(land[0] + 3 - k, land[1], s, note=name + " stairs")
            self.label(fx + 1, fy + 1, name.split()[0] + " tower post", z=1, anchor="guard " + name.split()[0])

    def stall(self, x, y, facing, shops, theme, store, length=3):
        """Market stall: 3-deep wooden booth, counters (= shop crates) on the lane side facing the lane, stock
        crate at the back. facing E: booth x..x+2, counters at x+2. facing W: booth x..x+2, counters at x."""
        if facing in ("E", "W"):
            self.fill(x, y, x + 2, y + length - 1, G["deck"], note=theme + " stall floor")
            back_x = x if facing == "E" else x + 3          # the back wall edge
            for j in range(length):
                self.wall_w(back_x, y + j, KITS["fence"]["W"], 0, theme + " stall back")
            for i in range(3):
                self.wall_n(x + i, y, KITS["fence"]["N"], 0, theme + " stall side")
                self.wall_n(x + i, y + length, KITS["fence"]["N"], 0, theme + " stall side")
            cx = x + 2 if facing == "E" else x
            sx = x if facing == "E" else x + 2
            for j, n in enumerate(shops):
                self.put(cx, y + j, P["counter" + facing], note="shop %d %s" % (n, SHOPS[n]), face=facing)
                self.label(cx, y + j, "%d %s" % (n, SHOPS[n]), anchor="shop %d" % n, facing=facing)
            self.obj(sx, y, "crate", note=theme + " stock")
            self.obj(sx, y + length - 1, "pallet", note=theme + " stock")
        else:
            self.fill(x, y, x + length - 1, y + 2, G["deck"], note=theme + " stall floor")
            back_y = y if facing == "S" else y + 3
            for i in range(length):
                self.wall_n(x + i, back_y, KITS["fence"]["N"], 0, theme + " stall back")
            for j in range(3):
                self.wall_w(x, y + j, KITS["fence"]["W"], 0, theme + " stall side")
                self.wall_w(x + length, y + j, KITS["fence"]["W"], 0, theme + " stall side")
            cy = y + 2 if facing == "S" else y
            sy = y if facing == "S" else y + 2
            for i, n in enumerate(shops):
                self.put(x + i, cy, P["counter" + facing], note="shop %d %s" % (n, SHOPS[n]), face=facing)
                self.label(x + i, cy, "%d %s" % (n, SHOPS[n]), anchor="shop %d" % n, facing=facing)
            self.obj(x, sy, "crate", note=theme + " stock")
            self.obj(x + length - 1, sy, "pallet", note=theme + " stock")

    def flagpole(self, x, y, store):
        self.multi(x, y, [P["pole"], P["poleTop"]], note="flagpole", store=store)

    def terrain(self, clear, crops=True):
        """Real ground of the site (map folder "Muldraugh, KY", Rosewood, B42 cells 31,45 / 31,46, read from world_*.lotpack): E-W asphalt
        street y 11774-11779 (6 wide), grass verge 11780-11781, wire farm fence on row 11782 (x 7942-8097) and
        column 7942, grass margin to 11786, then a plowed corn field (crop rows on odd x 7951-8049, dense crops
        8055-8097; grass strip x 8051-8054, farm track y 11828-11833). N-S asphalt lane x 8029-8034 north of the
        street. clear = rects with no crops and no farm fence (the outpost, its patrol lane and kill zone)."""
        b = self.d["bounds"]
        x1, y1, x2, y2 = b["x1"], b["y1"], b["x2"], b["y2"]

        def cleared(x, y):
            return any(c[0] <= x <= c[2] and c[1] <= y <= c[3] for c in clear)
        self.fill(x1, y1, x2, min(y2, 11773), G["grass"], note="terrain: north of the street (Rosewood edge)")
        if x1 <= 8034 and x2 >= 8029 and y1 <= 11773:
            self.fill(max(x1, 8029), y1, min(x2, 8034), 11773, G["lane"], note="terrain: N-S lane to central Rosewood")
        self.fill(x1, 11774, x2, 11779, G["road"], note="terrain: E-W street (secondary)")
        self.fill(x1, 11780, x2, 11781, G["grass"], note="terrain: verge")
        self.fill(x1, 11782, x2, 11786, G["grass2"], note="terrain: field margin")
        self.fill(x1, 11787, x2, y2, G["dirt"], note="terrain: plowed field")
        if x1 <= 8054 and x2 >= 8051:
            self.fill(max(x1, 8051), 11787, min(x2, 8054), y2, G["grass3"], note="terrain: grass strip")
        if y2 >= 11828:
            self.fill(x1, 11828, x2, min(y2, 11833), G["grass3"], note="terrain: farm track")
        if not crops:
            return
        for y in range(max(y1, 11787), y2 + 1):
            if 11828 <= y <= 11833:
                continue
            for x in range(x1, x2 + 1):
                if cleared(x, y):
                    continue
                if 7951 <= x <= 8049 and x % 2 == 1:
                    self.put(x, y, CROPS_W[(x * 7 + y * 3) % len(CROPS_W)], note="terrain: corn")
                elif 8055 <= x <= 8097:
                    self.put(x, y, CROPS_E[(x * 5 + y) % len(CROPS_E)], note="terrain: crops")
        for x in range(max(x1, 7942), min(x2, 8097) + 1):
            if not cleared(x, 11782):
                self.wall_n(x, 11782, "fencing_01_17" if x % 4 == 0 else "fencing_01_21", 0, "terrain: farm fence")

    # -- output
    def lint(self, store):
        problems = []
        seen = {}
        for e in self.d["entries"]:
            n = e["sprite"]
            if n not in store:
                problems.append("missing sprite %s at %d,%d" % (n, e["x"], e["y"]))
                continue
            props = store.tiledefs.get(n)
            if "SpriteGridPos" in props and id(e) not in self.multi_ok:
                problems.append("multi-tile %s placed as a single cell at %d,%d" % (n, e["x"], e["y"]))
            if e.get("layer") in ("floor", "wall", "overlay"):
                continue
            if "BlocksPlacement" in props or "solid" in props or "solidtrans" in props:
                k = (e["x"], e["y"], e["z"])
                if k in seen:
                    problems.append("two blocking objects on %s: %s + %s" % (k, seen[k], n))
                seen[k] = n
        for e, kind, want in self.checks:
            props = store.tiledefs.get(e["sprite"])
            if kind == "face" and props.get("Facing") != want:
                problems.append("%s at %d,%d faces %s, wanted %s" % (e["sprite"], e["x"], e["y"], props.get("Facing"), want))
            if kind == "edge" and wall_kind(props) not in EDGE_OK[want]:
                problems.append("%s at %d,%d is a %r piece, placed on a %s edge" % (e["sprite"], e["x"], e["y"], wall_kind(props), want))
        return problems

    def save(self, path):
        anchors = dict(sorted(self.anchors.items(), key=lambda kv: (not kv[0].startswith("shop"),
                                                                    int(kv[0].split()[1]) if kv[0].startswith("shop") else 0, kv[0])))
        self.d["mod_anchors"] = anchors  # not "anchors": that key is the list of reach-check anchors (docs/layout.md)
        self.d["mod_config"] = self.config
        L.validate(self.d, path)
        L.save(self.d, path)


# ================================================================================================ concept A
def concept_a(store):
    """A - Castrum 40: the mod's current 40x40 walls and towers kept, a cross plan inside."""
    ox, oy, S = 8000, 11782, 40
    gate = (8018, 8020)                      # SafeTown_Layout.geometry: gateStart = floor((40 - 3) / 2) = 18
    p = Plan("SafeTown concept A - Castrum 40 (current walls, cross plan)",
             "Schematic. Interior 8000-8039 x 11782-11821 (mod default OutpostX/Y/Size, gate 3). Main street N-S "
             "from the gate to the HQ, cross street E-W through the plaza (spawn). 6 stalls x 3 shops line the main "
             "street. Service yard with the incinerator next to the gate. Car park outside, east of the gate.",
             (7984, 11768, 8060, 11832))
    p.terrain(clear=[(7988, 11780, 8058, 11831)])
    # ground inside: trampled grass, gravel lanes, concrete plaza
    p.fill(ox, oy, ox + S - 1, oy + S - 1, G["grass2"], note="yard ground")
    p.fill(8001, 11783, 8038, 11785, G["gravel"], note="gate court")
    p.fill(8017, 11786, 8021, 11799, G["gravel"], note="main street (market lane)")
    p.fill(8011, 11786, 8013, 11800, G["gravel"], note="west alley")
    p.fill(8025, 11786, 8027, 11800, G["gravel"], note="east alley")
    p.fill(8001, 11801, 8038, 11803, G["gravel"], note="cross street")
    p.fill(8011, 11804, 8013, 11821, G["gravel"], note="south-west lane")
    p.fill(8027, 11804, 8027, 11821, G["gravel"], note="south-east lane")
    p.fill(8001, 11817, 8038, 11821, G["gravel"], note="south ring lane")
    p.fill(8014, 11800, 8026, 11808, G["concrete"], note="plaza")
    # perimeter + towers (mod)
    p.perimeter(ox, oy, S, S, "metal", gate)
    p.towers(ox, oy, S, S, "metal")
    # gate: mod sandbag chicane on y 11780 + HESCO bastions, lamps inside
    for x in (8016, 8017, 8021, 8022):
        p.put(x, 11780, P["sandN"], layer="wall", note="chicane (mod)", edge="N")
    for x in (8013, 8014, 8024, 8025):
        p.obj(x, 11781, "hesco", note="HESCO bastion")
    p.obj(8016, 11784, "lampE")
    p.obj(8022, 11784, "lampW")
    p.label(8019, 11781, "GATE (3)", anchor="gate")
    p.label(8017, 11783, "g1", anchor="guard g1")
    p.label(8021, 11783, "g2", anchor="guard g2")
    # market: 3 stalls each side of the main street, counters facing the street
    ys = (11787, 11791, 11795)
    for (theme, shops), y in zip(STALLS[:3], ys):
        p.stall(8014, y, "E", shops, theme, store)
    for (theme, shops), y in zip(STALLS[3:], ys):
        p.stall(8022, y, "W", shops, theme, store)
    # plaza: spawn points (mod: centre and +-2), flagpoles at the HQ door, benches, lamps
    for (x, y) in ((8020, 11802), (8018, 11802), (8022, 11802), (8020, 11804)):
        p.label(x, y, "spawn" if (x, y) != (8020, 11802) else "SPAWN (centre)",
                anchor="spawn" if (x, y) == (8020, 11802) else None)
    p.flagpole(8018, 11808, store)
    p.flagpole(8022, 11808, store)
    p.multi(8014, 11804, "benchE", store=store)
    p.multi(8026, 11804, "benchW", store=store)
    p.obj(8014, 11800, "lampS")
    p.obj(8026, 11800, "lampS")
    # NW: clinic by the gate court, bar "Last Stop" with porch on the cross street
    p.room(8003, 11786, 8010, 11791, "wood", floor=G["floor_in"], doors=[("E", 11789)], windows=[("N", 8005), ("N", 8008)], note="clinic")
    p.multi(8004, 11787, "bedS", store=store)
    p.multi(8006, 11787, "bedS", store=store)
    p.obj(8009, 11787, "drawersS")
    p.room(8002, 11792, 8010, 11798, "wood_red", floor=G["deck"], doors=[("S", 8006)], windows=[("S", 8003), ("S", 8009)], note="bar")
    for i, s in enumerate((BAR["backL"], BAR["back"], BAR["back"], BAR["backR"])):
        p.put(8004 + i, 11792, s, note="back bar", face="S")
    for i in range(4):
        p.put(8004 + i, 11794, BAR["counterS"], note="bar counter", face="S")
        p.obj(8004 + i, 11795, "stoolS")
    p.obj(8009, 11792, "jukeboxS")
    p.fill(8002, 11799, 8010, 11800, G["deck"], note="bar porch")
    p.obj(8003, 11800, "roundtable")
    p.obj(8009, 11800, "roundtable")
    # NE: service yard right of the gate (workers, incinerator), caravan rest on the cross street
    p.fill(8028, 11786, 8037, 11791, G["gravel"], note="service yard")
    p.fence(8028, 11786, 8037, 11791, "chain", gaps=[("N", 8029), ("N", 8030)], note="service yard fence")
    p.obj(8035, 11788, "incinerator")
    p.label(8035, 11788, "INCINERATOR", anchor="incinerator")
    p.label(8034, 11788, "stand", anchor="incinerator stand")
    p.obj(8036, 11790, "generatorS")
    p.obj(8037, 11790, "drum")
    p.obj(8037, 11789, "drum")
    p.multi(8028, 11791, "logsE", store=store)
    p.label(8030, 11789, "workers home w1/w2", anchor="worker home")
    p.multi(8028, 11793, "tentS", store=store)
    p.multi(8034, 11793, "tentS", store=store)
    p.obj(8032, 11797, "campfire")
    p.multi(8030, 11798, "logsE", store=store)
    p.multi(8033, 11798, "logsE", store=store)
    # SW: barracks (guards), SE: workshop + garden, south: HQ with the locker hall
    p.room(8003, 11805, 8010, 11814, "prefab", floor=G["floor_in"], doors=[("N", 8006)], windows=[("W", 11808), ("W", 11812)], note="barracks")
    for x in (8003, 8005, 8007, 8009):
        p.multi(x, 11812, "bunkS", store=store)
    p.obj(8003, 11806, "mlockerS")
    p.obj(8004, 11806, "mlockerS")
    p.room(8014, 11809, 8026, 11815, "prefab", floor=G["floor_in"], doors=[("N", 8020)], windows=[("N", 8016), ("N", 8024), ("E", 11811), ("W", 11811)], note="HQ")
    for x in range(8014, 8027):
        if x not in (8016, 8024):
            p.wall_n(x, 11813, KITS["prefab"]["N"], 0, "HQ inner wall")
        else:
            p.wall_n(x, 11813, KITS["prefab"]["doorN"], 0, "HQ inner door")
    p.obj(8020, 11811, "terminalN")
    p.label(8020, 11811, "LOCKERS terminal", anchor="locker")
    for x in (8014, 8015, 8025, 8026):
        p.obj(x, 11809, "mlockerS")
    p.multi(8019, 11814, "tableS", store=store)
    p.obj(8023, 11815, "radio")
    p.obj(8020, 11818, "generatorS")
    p.fill(8029, 11805, 8036, 11809, G["deck"], note="workshop deck")
    p.multi(8030, 11805, "workbenchS", store=store)
    p.obj(8033, 11805, "barrel")
    p.obj(8035, 11806, "pallet")
    p.fill(8029, 11811, 8036, 11815, G["dirt"], note="garden beds")
    for y in (11811, 11813, 11815):
        for x in range(8029, 8036):
            p.put(x, y, CROPS_W[(x + y) % 8], note="garden")
    p.obj(8036, 11813, "barrel")
    # outside: car park east of the gate, reached from the street
    p.fill(8045, 11780, 8056, 11791, G["gravel"], note="car park")
    p.obj(8045, 11785, "lampE")
    p.obj(8056, 11791, "drum")
    # zones
    p.zone("Gate court", 8001, 11783, 8038, 11785, COL["gate"])
    p.zone("Market lane: 6 stalls x 3 shops", 8014, 11786, 8024, 11798, COL["market"])
    p.zone("Plaza + spawn", 8014, 11800, 8026, 11808, COL["plaza"])
    p.zone("Clinic", 8003, 11786, 8010, 11791, COL["clinic"])
    p.zone("Bar Last Stop", 8002, 11792, 8010, 11800, COL["bar"])
    p.zone("Service yard", 8028, 11786, 8037, 11791, COL["service"])
    p.zone("Caravan rest", 8028, 11793, 8037, 11800, COL["rest"])
    p.zone("Barracks", 8003, 11805, 8010, 11814, COL["barracks"])
    p.zone("HQ + lockers", 8014, 11809, 8026, 11815, COL["hq"])
    p.zone("Workshop + garden", 8029, 11805, 8036, 11815, COL["workshop"])
    p.zone("Car park", 8045, 11780, 8056, 11791, COL["parking"])
    p.zone("Patrol loop", 7996, 11778, 8043, 11825, COL["patrol"])
    p.label(8031, 11784, "worker path gate -> incinerator", anchor=None)
    p.zone("worker path", 8019, 11784, 8029, 11784, COL["service"])
    p.config = {"OutpostX": ox, "OutpostY": oy, "OutpostZ": 0, "OutpostSize": S, "GateWidth": 3,
                "ZoneX1": 7985, "ZoneY1": 11764, "ZoneX2": 8058, "ZoneY2": 11837,
                "IncineratorX": 8035, "IncineratorY": 11788, "IncineratorZ": 0,
                "WorkerHomeX": 8030, "WorkerHomeY": 11789, "WorkerHomeZ": 0,
                "LockerX": 8020, "LockerY": 11811, "LockerZ": 0, "GuardCount": 6, "Towers": True, "PatrolCount": 4}
    return p


# ================================================================================================ concept B
def concept_b(store):
    """B - Town square 44: palisade yard, shops face a central square with the campfire, services round it,
    a motor pool for cars right inside a 5-wide gate."""
    ox, oy, S = 7998, 11782, 44
    gate = (8017, 8021)                      # GateWidth 5: gateStart = floor((44 - 5) / 2) = 19
    p = Plan("SafeTown concept B - Town square 44 (palisade, market square, motor pool)",
             "Schematic. Interior 7998-8041 x 11782-11825 (OutpostX/Y 7998/11782, Size 44, gate 5 for cars). An entry "
             "street from the gate to a market square: 6 stalls x 3 shops face the square from W and E, the HQ + "
             "lockers closes it to the south, campfire and benches in the middle (spawn = yard centre 8020,11804). "
             "Bar with a terrace on the entry street, motor pool + service corner (incinerator) right of the gate.",
             (7982, 11768, 8058, 11836))
    p.terrain(clear=[(7988, 11780, 8052, 11835)])
    p.fill(ox, oy, ox + S - 1, oy + S - 1, G["grass2"], note="yard ground")
    p.fill(7999, 11783, 8040, 11783, G["gravel"], note="north ring lane")
    p.fill(8015, 11783, 8023, 11796, G["gravel"], note="entry street")
    p.fill(8008, 11795, 8032, 11796, G["gravel"], note="square north walk")
    p.fill(8008, 11794, 8009, 11824, G["gravel"], note="west alley")
    p.fill(8031, 11795, 8032, 11824, G["gravel"], note="east alley")
    p.fill(8008, 11812, 8032, 11812, G["gravel"], note="square south walk")
    p.fill(7999, 11823, 8040, 11824, G["gravel"], note="south ring lane")
    p.fill(8013, 11797, 8027, 11811, G["concrete"], note="market square")
    p.perimeter(ox, oy, S, S, "log", gate)
    p.towers(ox, oy, S, S, "log")
    for x in (8014, 8015, 8023, 8024):
        p.put(x, 11780, P["sandN"], layer="wall", note="chicane", edge="N")
    p.obj(8014, 11784, "lampE")
    p.obj(8024, 11784, "lampW")
    p.label(8019, 11781, "GATE (5, cars)", anchor="gate")
    p.label(8016, 11783, "g1", anchor="guard g1")
    p.label(8022, 11783, "g2", anchor="guard g2")
    # NW: bar "Last Stop" with a terrace on the entry street
    p.room(8000, 11785, 8010, 11792, "wood_red", floor=G["deck"], doors=[("E", 11789)],
           windows=[("N", 8003), ("N", 8007), ("S", 8002), ("S", 8008), ("W", 11788)], note="bar")
    for i, s_ in enumerate((BAR["backL"], BAR["back"], BAR["back"], BAR["backR"])):
        p.put(8002 + i, 11785, s_, note="back bar", face="S")
    for i in range(4):
        p.put(8002 + i, 11787, BAR["counterS"], note="bar counter", face="S")
        p.obj(8002 + i, 11788, "stoolS")
    p.obj(8009, 11785, "jukeboxS")
    for x in (8002, 8005, 8008):
        p.obj(x, 11791, "roundtable")
    p.fill(8011, 11785, 8014, 11794, G["deck"], note="bar terrace")
    p.multi(8012, 11786, "picnicS", store=store)
    p.multi(8012, 11790, "picnicS", store=store)
    p.obj(8014, 11793, "lampE")
    # NE: motor pool for cars (in through the 5-wide gate, first right), service corner with the incinerator
    p.fill(8024, 11784, 8039, 11793, G["gravel"], note="motor pool")
    for x in range(8024, 8040):
        p.wall_n(x, 11794, KITS["plank"]["N"], 0, "motor pool fence")
    for i, x in enumerate((8025, 8029, 8033)):
        p.label(x + 1, 11790, "car bay %d" % (i + 1))
    p.multi(8025, 11793, "workbenchS", store=store)
    p.obj(8028, 11793, "drum")
    p.obj(8029, 11793, "drum")
    p.fence(8035, 11784, 8039, 11788, "chain", gaps=[("W", 11785), ("W", 11786)], note="service corner fence")
    p.obj(8038, 11785, "incinerator")
    p.label(8038, 11785, "INCINERATOR", anchor="incinerator")
    p.label(8038, 11786, "stand", anchor="incinerator stand")
    p.obj(8039, 11788, "generatorS")
    p.multi(8036, 11788, "logsE", store=store)
    p.label(8036, 11787, "workers home w1/w2", anchor="worker home")
    p.label(8027, 11785, "worker path gate -> incinerator")
    # market square: 3 stalls W (facing E), 3 stalls E (facing W); campfire + benches; HQ to the south
    ys = (11798, 11802, 11806)
    for (theme, shops), y in zip(STALLS[:3], ys):
        p.stall(8010, y, "E", shops, theme, store)
    for (theme, shops), y in zip(STALLS[3:], ys):
        p.stall(8028, y, "W", shops, theme, store)
    for (x, y) in ((8020, 11804), (8018, 11804), (8022, 11804), (8020, 11806)):
        p.label(x, y, "SPAWN (centre)" if (x, y) == (8020, 11804) else "spawn",
                anchor="spawn" if (x, y) == (8020, 11804) else None)
    p.obj(8020, 11809, "campfire")
    p.multi(8019, 11807, "benchS", store=store)
    p.multi(8019, 11811, "benchN", store=store)
    p.multi(8017, 11808, "benchE", store=store)
    p.multi(8023, 11808, "benchW", store=store)
    for (x, y, k) in ((8013, 11797, "lampS"), (8027, 11797, "lampS"), (8013, 11811, "lampN"), (8027, 11811, "lampN")):
        p.obj(x, y, k)
    p.flagpole(8018, 11812, store)
    p.flagpole(8022, 11812, store)
    p.room(8013, 11813, 8027, 11819, "prefab", floor=G["floor_in"], doors=[("N", 8020)],
           windows=[("N", 8015), ("N", 8017), ("N", 8023), ("N", 8025), ("W", 11815), ("E", 11815)], note="HQ")
    for x in range(8013, 8028):
        p.wall_n(x, 11817, KITS["prefab"]["doorN"] if x in (8015, 8025) else KITS["prefab"]["N"], 0, "HQ inner wall")
    p.obj(8020, 11815, "terminalN")
    p.label(8020, 11815, "LOCKERS terminal", anchor="locker")
    for x in (8013, 8014, 8026, 8027):
        p.obj(x, 11813, "mlockerS")
    p.multi(8019, 11818, "tableS", store=store)
    p.obj(8023, 11819, "radio")
    p.obj(8020, 11821, "generatorS")
    p.obj(8021, 11821, "drum")
    # W: clinic + barracks off the west alley, garden in the SW corner
    p.room(8000, 11795, 8006, 11800, "wood", floor=G["floor_in"], doors=[("E", 11798)],
           windows=[("W", 11797), ("N", 8003)], note="clinic")
    for x in (8000, 8002, 8004):
        p.multi(x, 11796, "bedS", store=store)
    p.obj(8006, 11795, "drawersS")
    p.room(8000, 11803, 8006, 11810, "prefab", floor=G["floor_in"], doors=[("E", 11806)],
           windows=[("W", 11805), ("W", 11808)], note="barracks")
    for x in (8000, 8002, 8004, 8006):
        p.multi(x, 11809, "bunkS", store=store)
    p.obj(8000, 11803, "mlockerS")
    p.obj(8001, 11803, "mlockerS")
    p.fill(8000, 11813, 8006, 11821, G["dirt"], note="garden beds")
    for y in (11814, 11816, 11818, 11820):
        for x in range(8000, 8006):
            p.put(x, y, CROPS_W[(x + y) % 8], note="garden")
    p.obj(8006, 11813, "barrel")
    p.obj(8006, 11817, "barrel")
    # E: caravan rest (tents open toward the square), SE workshop
    for y in (11797, 11802, 11807):
        p.multi(8038, y, "tentW", store=store)
    p.multi(8034, 11799, "picnicS", store=store)
    p.multi(8034, 11804, "logsS", store=store)
    p.obj(8035, 11808, "barrel")
    p.fill(8033, 11813, 8040, 11821, G["deck"], note="workshop deck")
    p.multi(8034, 11813, "workbenchS", store=store)
    p.multi(8037, 11813, "workbenchS", store=store)
    p.obj(8040, 11817, "pallet")
    p.obj(8040, 11818, "pallet")
    p.obj(8034, 11820, "barrel")
    # zones
    p.zone("Entry street", 8015, 11783, 8023, 11796, COL["gate"])
    p.zone("Bar Last Stop + terrace", 8000, 11785, 8014, 11794, COL["bar"])
    p.zone("Motor pool", 8024, 11784, 8039, 11793, COL["motor"])
    p.zone("Service corner", 8035, 11784, 8039, 11788, COL["service"])
    p.zone("Market square: 6 stalls x 3 shops", 8010, 11797, 8030, 11811, COL["market"])
    p.zone("Clinic", 8000, 11795, 8006, 11800, COL["clinic"])
    p.zone("Barracks", 8000, 11803, 8006, 11810, COL["barracks"])
    p.zone("HQ + lockers", 8013, 11813, 8027, 11819, COL["hq"])
    p.zone("Caravan rest", 8033, 11797, 8040, 11810, COL["rest"])
    p.zone("Garden", 8000, 11813, 8006, 11821, COL["workshop"])
    p.zone("Workshop", 8033, 11813, 8040, 11821, COL["workshop"])
    p.zone("Patrol loop", 7994, 11778, 8045, 11829, COL["patrol"])
    p.zone("worker path", 8019, 11785, 8034, 11785, COL["service"])
    p.zone("car route", 8019, 11789, 8026, 11789, COL["motor"])
    p.config = {"OutpostX": ox, "OutpostY": oy, "OutpostZ": 0, "OutpostSize": S, "GateWidth": 5,
                "ZoneX1": ox - 15, "ZoneY1": oy - 18, "ZoneX2": ox + S + 15, "ZoneY2": oy + S + 15,
                "IncineratorX": 8038, "IncineratorY": 11785, "IncineratorZ": 0,
                "WorkerHomeX": 8036, "WorkerHomeY": 11787, "WorkerHomeZ": 0,
                "LockerX": 8020, "LockerY": 11815, "LockerZ": 0, "GuardCount": 6, "Towers": True, "PatrolCount": 4}
    return p


# ================================================================================================ concept C
def concept_c(store):
    """C - Main street 64x22: a long walled strip along the road, one E-W street, everything on it."""
    ox, oy, W, H = 7988, 11782, 64, 22
    gate = (8018, 8020)                      # centred 3-wide gap: floor((64 - 3) / 2) = 30
    p = Plan("SafeTown concept C - Main street 64x22 (plank wall, linear)",
             "Schematic. Interior 7988-8051 x 11782-11803 (needs OutpostW/H instead of OutpostSize). The gate street "
             "meets one E-W main street at a small square (spawn 8020,11793) in front of the HQ. North side: barracks, "
             "bar, clinic, service yard, caravan rest. South side: 3 + 3 stalls either side of the HQ, traders' tents "
             "behind them, workshop and garden at the ends.",
             (7978, 11768, 8062, 11812))
    p.terrain(clear=[(7980, 11780, 8060, 11811)])
    p.fill(ox, oy, ox + W - 1, oy + H - 1, G["grass2"], note="yard ground")
    p.fill(7989, 11783, 8050, 11783, G["gravel"], note="north ring lane")
    p.fill(8017, 11783, 8021, 11789, G["gravel"], note="gate street")
    p.fill(7989, 11790, 8050, 11795, G["gravel"], note="main street")
    p.fill(8013, 11790, 8027, 11796, G["concrete"], note="square")
    p.perimeter(ox, oy, W, H, "plank", gate)
    p.towers(ox, oy, W, H, "plank")
    for x in (8016, 8017, 8021, 8022):
        p.put(x, 11780, P["sandN"], layer="wall", note="chicane (mod)", edge="N")
    p.obj(8016, 11784, "lampE")
    p.obj(8022, 11784, "lampW")
    p.label(8019, 11781, "GATE (3)", anchor="gate")
    p.label(8017, 11783, "g1", anchor="guard g1")
    p.label(8021, 11783, "g2", anchor="guard g2")
    # north side, doors on the main street
    p.room(7990, 11784, 7999, 11789, "prefab", floor=G["floor_in"], doors=[("S", 7994)],
           windows=[("S", 7991), ("S", 7997), ("W", 11786)], note="barracks")
    for x in (7990, 7992, 7994, 7996, 7998):
        p.multi(x, 11784, "bunkS", store=store)
    p.obj(7999, 11788, "mlockerW")
    p.room(8002, 11784, 8012, 11789, "wood_red", floor=G["deck"], doors=[("S", 8007)],
           windows=[("S", 8004), ("S", 8010), ("E", 11786)], note="bar")
    for i, s_ in enumerate((BAR["backL"], BAR["back"], BAR["back"], BAR["backR"])):
        p.put(8004 + i, 11784, s_, note="back bar", face="S")
    for i in range(4):
        p.put(8004 + i, 11786, BAR["counterS"], note="bar counter", face="S")
        p.obj(8004 + i, 11787, "stoolS")
    p.obj(8011, 11784, "jukeboxS")
    p.obj(8003, 11788, "roundtable")
    p.obj(8010, 11788, "roundtable")
    p.fill(8013, 11784, 8016, 11789, G["deck"], note="bar terrace")
    p.multi(8014, 11785, "picnicS", store=store)
    p.room(8023, 11784, 8030, 11789, "wood", floor=G["floor_in"], doors=[("S", 8026)],
           windows=[("S", 8024), ("S", 8029), ("W", 11786)], note="clinic")
    for x in (8024, 8026, 8028):
        p.multi(x, 11784, "bedS", store=store)
    p.obj(8030, 11784, "drawersS")
    p.fill(8032, 11784, 8040, 11789, G["gravel"], note="service yard")
    p.fence(8032, 11784, 8040, 11789, "chain", gaps=[("N", 8033), ("S", 8035), ("S", 8036)], note="service yard fence")
    p.obj(8038, 11786, "incinerator")
    p.label(8038, 11786, "INCINERATOR", anchor="incinerator")
    p.label(8037, 11786, "stand", anchor="incinerator stand")
    p.obj(8040, 11789, "generatorS")
    p.multi(8033, 11788, "logsE", store=store)
    p.label(8034, 11787, "workers home w1/w2", anchor="worker home")
    p.label(8026, 11783, "worker path gate -> incinerator")
    p.multi(8042, 11784, "tentS", store=store)
    p.multi(8047, 11784, "tentS", store=store)
    p.obj(8046, 11788, "campfire")
    p.multi(8043, 11788, "logsE", store=store)
    p.multi(8048, 11788, "logsE", store=store)
    # square + spawn in front of the HQ
    for (x, y) in ((8020, 11793), (8018, 11793), (8022, 11793), (8020, 11795)):
        p.label(x, y, "SPAWN (centre)" if (x, y) == (8020, 11793) else "spawn",
                anchor="spawn" if (x, y) == (8020, 11793) else None)
    p.multi(8014, 11795, "benchN", store=store)
    p.multi(8025, 11795, "benchN", store=store)
    p.obj(8013, 11790, "lampS")
    p.obj(8027, 11790, "lampS")
    p.flagpole(8018, 11796, store)
    p.flagpole(8022, 11796, store)
    # south side: stalls facing N on the main street, HQ in the middle, traders' tents behind the stalls
    for (theme, shops), x in zip(STALLS[:3], (8001, 8005, 8009)):
        p.stall(x, 11796, "N", shops, theme, store)
    for (theme, shops), x in zip(STALLS[3:], (8029, 8033, 8037)):
        p.stall(x, 11796, "N", shops, theme, store)
    p.multi(8001, 11800, "tentS", store=store)
    p.multi(8006, 11800, "tentS", store=store)
    p.multi(8029, 11800, "tentS", store=store)
    p.multi(8034, 11800, "tentS", store=store)
    p.room(8013, 11797, 8027, 11802, "prefab", floor=G["floor_in"], doors=[("N", 8020)],
           windows=[("N", 8015), ("N", 8017), ("N", 8023), ("N", 8025)], note="HQ")
    for x in range(8013, 8028):
        p.wall_n(x, 11800, KITS["prefab"]["doorN"] if x in (8015, 8025) else KITS["prefab"]["N"], 0, "HQ inner wall")
    p.obj(8020, 11798, "terminalN")
    p.label(8020, 11798, "LOCKERS terminal", anchor="locker")
    for x in (8013, 8014, 8026, 8027):
        p.obj(x, 11797, "mlockerS")
    p.multi(8019, 11801, "tableS", store=store)
    p.obj(8023, 11802, "radio")
    p.fill(7990, 11796, 7999, 11801, G["deck"], note="workshop deck")
    p.multi(7991, 11796, "workbenchS", store=store)
    p.multi(7995, 11796, "workbenchS", store=store)
    p.obj(7999, 11800, "pallet")
    p.fill(8041, 11797, 8050, 11802, G["dirt"], note="garden beds")
    for y in (11798, 11800, 11802):
        for x in range(8042, 8050):
            p.put(x, y, CROPS_W[(x + y) % 8], note="garden")
    p.obj(8041, 11797, "barrel")
    # zones
    p.zone("Gate street", 8017, 11783, 8021, 11789, COL["gate"])
    p.zone("Main street + square", 7989, 11790, 8050, 11795, COL["plaza"])
    p.zone("Barracks", 7990, 11784, 7999, 11789, COL["barracks"])
    p.zone("Bar Last Stop + terrace", 8002, 11784, 8016, 11789, COL["bar"])
    p.zone("Clinic", 8023, 11784, 8030, 11789, COL["clinic"])
    p.zone("Service yard", 8032, 11784, 8040, 11789, COL["service"])
    p.zone("Caravan rest", 8042, 11784, 8050, 11789, COL["rest"])
    p.zone("Stalls W (9 shops)", 8001, 11796, 8011, 11798, COL["market"])
    p.zone("Stalls E (9 shops)", 8029, 11796, 8039, 11798, COL["market"])
    p.zone("Traders' tents", 8001, 11799, 8011, 11802, COL["rest"])
    p.zone("Traders' tents", 8029, 11799, 8039, 11802, COL["rest"])
    p.zone("HQ + lockers", 8013, 11797, 8027, 11802, COL["hq"])
    p.zone("Workshop", 7990, 11796, 7999, 11801, COL["workshop"])
    p.zone("Garden", 8041, 11797, 8050, 11802, COL["workshop"])
    p.zone("Patrol loop", 7984, 11778, 8055, 11807, COL["patrol"])
    p.zone("worker path", 8022, 11783, 8032, 11783, COL["service"])
    p.config = {"OutpostX": ox, "OutpostY": oy, "OutpostZ": 0, "OutpostW (new)": W, "OutpostH (new)": H,
                "GateWidth": 3, "ZoneX1": ox - 15, "ZoneY1": oy - 18, "ZoneX2": ox + W + 15, "ZoneY2": oy + H + 15,
                "IncineratorX": 8038, "IncineratorY": 11786, "IncineratorZ": 0,
                "WorkerHomeX": 8034, "WorkerHomeY": 11787, "WorkerHomeZ": 0,
                "LockerX": 8020, "LockerY": 11798, "LockerZ": 0, "GuardCount": 6, "Towers": True, "PatrolCount": 4}
    return p


def main():
    store = SpriteStore()
    out = {}
    for key, fn in (("concept_a_castrum", concept_a), ("concept_b_square", concept_b), ("concept_c_mainstreet", concept_c)):
        p = fn(store)
        probs = p.lint(store)
        path = os.path.join(HERE, key + ".json")
        p.save(path)
        out[key] = p
        print("%s: %d entries, %d fills, %d zones, %d labels -> %s" % (
            key, len(p.d["entries"]), len(p.d["fills"]), len(p.d["zones"]), len(p.d["labels"]), path))
        for pr in probs:
            print("  LINT", pr)
        if "--anchors" in sys.argv:
            for k, a in p.anchors.items():
                print("   %-18s %d,%d,%d %s" % (k, a["x"], a["y"], a["z"], a.get("facing", "")))
    return out


if __name__ == "__main__":
    main()
