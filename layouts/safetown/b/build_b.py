"""SafeTown B ("Town square 44"): the whole compound in detail.

    .venv\\Scripts\\python layouts\\safetown\\b\\build_b.py            # writes safetown_b.json + safetown_b_preview.json
    .venv\\Scripts\\python lint.py layouts\\safetown\\b\\safetown_b.json

Zone 1 = the gate street (gate -> square), the 15x15 market square with the campfire, the 6 market stalls (3 shops
each, a flat red tin roof on posts over each, stall_roofs()) facing it, and the HQ facade that closes the square.
Then, one function each: perimeter() (log palisade, the mod's 4 corner towers on posts, the defended gate with two
gate towers, guard posts and a low outside funnel), bar(),
motor_pool() (carport + the incinerator's service yard), hq() (interior), clinic(), barracks(), caravan_rest(),
workshop(), garden(). Every building has walls, doors, windows (glass, glaze()), a floor and a flat roof exactly over
its walls. concept_rest() keeps only the ground and the lanes from the concept B schematic
(layouts/safetown/concepts/build_concepts.py). clear_areas() lists what the old builders left in the new footprint.
power() puts up four open-air generator pads; every light runs on them (vanilla power, see "Power and light" below).

Two files are written:

- safetown_b.json: the layout for the game bridge (docs/game-bridge.md). It places NO container or solid object on
  the mod's reserved squares (the 18 shop crates, the lockers terminal, the incinerator): the mod puts its own
  objects there.
- safetown_b_preview.json: the same plus what the mod places on those squares (shop counters turned to face their
  lane, the terminal facing the HQ door, the incinerator), for renders only. Never apply it.

Mod key points are in "mod_anchors" (dict), reach-check anchors in "anchors" (list, docs/layout.md).

Power and light (vanilla mechanics, pzls/power.py): four yellow generators in the layout's "power" section, each on a
concrete pad in the open air (no roof, deck or awning over it) with a low wire fence on its back sides and a fuel
drum. A generator powers every square within 20 squares (straight line) and 3 levels, so the four cover the whole
yard and every tower deck. The SafeTown mod (0.9.15+) builds the generators and the two campfires from "power",
keeps the generators fuelled and running and the campfires burning. Every light is a vanilla lamp that takes generator
power: Lamps on Pillars along the lanes, two flood lights at the gate, Antique wall lamps at the bar, clinic, barracks
and HQ doors, the lit shop signs. No street lamp posts (their streetlight flag never takes generator power) and no
mod-side fake lights.

Light inside: walls stop lamp light (vanilla IsoLightSource needs a clear line from the lamp to the square), so the
outdoor lamps leave every roofed building dark at night. A layout-built building has no IsoRoom either, so a vanilla
wall light switch (no lightR) has no room lights to switch. Every roofed building therefore gets its own ceiling
lights (CEIL, PlanB.ceiling): a 3-cell fluorescent tube (lighting_indoor_03_16-21, radius 8 per cell) along the
middle of each room, 1-2 per room by size (HQ hall 2, commander 1, armory 1, clinic 1, barracks 2, each market stall 1
along its walk-in column, carport 2, workshop shed 1), and in the bar two black hanging bar lamps (lighting_indoor_03_8-13,
radius 12) over the counter and the pool table. Each cell of a lamp tile with lightR is placed as an IsoLightSwitch
with its own light source, no room needed; it takes generator power like the outdoor lamps (all within 20 squares of
a generator, lint rule "light") and the SafeTown mod keeps it switched on with a bulb and locked (SafeTown_Power.lua).
The fixtures hang at ceiling height and are not solid: they may hang over furniture and never block an aisle.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))

from pzls import layout as L  # noqa: E402
from pzls.sprites import SpriteStore  # noqa: E402
import build_concepts as C  # noqa: E402

OX, OY, S = 7998, 11782, 44            # OutpostX / OutpostY / OutpostSize (concept B)
GATE = (8017, 8021)                    # GateWidth 5: gateStart = floor((44 - 5) / 2) = 19
AXIS = 8020                            # gate, campfire and HQ door all sit on x 8020

# ------------------------------------------------------------------------------------------------- materials
PAVE = "floors_exterior_tilesandstone_01_7"      # grey herringbone pavers: street + square (the one paving)
BRICK = "floors_exterior_tilesandstone_01_1"     # red brick: sidewalks, walks, borders, fire court
DECK = "carpentry_02_57"                         # plank deck: stall floors
WOOD = dict(N="walls_exterior_wooden_01_25", W="walls_exterior_wooden_01_24",     # stall wood family
            NW="walls_exterior_wooden_01_26", SE="walls_exterior_wooden_01_27")
LOGS = dict(N="walls_logs_1", W="walls_logs_0", NW="walls_logs_2", SE="walls_logs_3",  # HQ log cabin
            doorN="walls_logs_11", doorW="walls_logs_10", winN="walls_logs_9", winW="walls_logs_8")
C.KITS["logs"] = LOGS

PILLAR = {"S": "carpentry_02_59", "N": "carpentry_02_60", "W": "carpentry_02_61", "E": "carpentry_02_62"}  # Lamp on Pillar
FLOOD = {"E": "lighting_outdoor_01_48", "S": "lighting_outdoor_01_49", "W": "lighting_outdoor_01_50",
         "N": "lighting_outdoor_01_51"}                                   # flood lights on a tripod
WALL_LAMP = {"S": "lighting_outdoor_01_26", "E": "lighting_outdoor_01_27", "N": "lighting_outdoor_01_30",
             "W": "lighting_outdoor_01_31"}                               # Antique outdoor wall lamp
# ceiling lights, 3 cells each (every cell is a lamp of its own): "S" runs west-east (cells +0..2,0), "E" north-south
CEIL = {"tube": {"S": ["lighting_indoor_03_16", "lighting_indoor_03_18", "lighting_indoor_03_17"],   # fluorescent
                 "E": ["lighting_indoor_03_20", "lighting_indoor_03_21", "lighting_indoor_03_19"]},  # LightRadius 8
        "bar": {"S": ["lighting_indoor_03_11", "lighting_indoor_03_13", "lighting_indoor_03_12"],    # black hanging
                "E": ["lighting_indoor_03_9", "lighting_indoor_03_10", "lighting_indoor_03_8"]}}     # bar, radius 12
CEIL_SPRITES = {s for kind in CEIL.values() for cells in kind.values() for s in cells}
PLANTER = "vegetation_indoor_01_8"               # raised wooden plant bed
PLANTER2 = "vegetation_indoor_01_16"             # the same bed, other plant
BIN = "trashcontainers_01_21"                    # public garbage bin
NOTE_S = ["location_business_office_generic_01_38", "location_business_office_generic_01_39"]  # big cork, S
BENCH = {  # Fancy Outdoors Bench, cells from SpriteGridPos
    "S": ["furniture_seating_outdoor_01_11", "furniture_seating_outdoor_01_10"],
    "N": ["furniture_seating_outdoor_01_12", "furniture_seating_outdoor_01_13"],
    "E": ["furniture_seating_outdoor_01_9", "furniture_seating_outdoor_01_8"],
    "W": ["furniture_seating_outdoor_01_15", "furniture_seating_outdoor_01_14"],
}
FLAG = ["street_decoration_01_24", "street_decoration_01_16"]        # flag pole base + flag (z+1)

# striped awnings, mirrored pairs across the square (row 1 green, row 2 red, row 3 blue)
CANOPY = {1: {"E": "walls_decoration_01_161", "W": "walls_decoration_01_164"},
          2: {"E": "walls_decoration_01_101", "W": "walls_decoration_01_109"},
          3: {"E": "walls_decoration_01_85", "W": "walls_decoration_01_93"}}

# ------------------------------------------------------------------------------------------------- the plan
# Shop crate squares (= mod counters). Concept B had the stall rows at y 11798/11802/11806; here every stall moved
# one row south (11799/11803/11807) so the stall block is centred on the square (y 11797-11811, centre 11804)
# with 2 free rows at both ends. Shop order inside a stall is unchanged.
W_X, E_X = 8012, 8028                   # counter columns: W stalls face E, E stalls face W
STALL_ROWS = (11799, 11803, 11807)
W_STALLS = [("Guns", (1, 6, 7)), ("Gear", (8, 14, 5)), ("Hardware", (4, 10, 11))]
E_STALLS = [("Food", (3, 9, 15)), ("Clothes", (12, 13, 18)), ("Services", (2, 16, 17))]
SHOP_IDS = {1: "firearms", 2: "medical", 3: "food", 4: "tools", 5: "bags", 6: "ammo", 7: "gunparts", 8: "melee",
            9: "kitchen", 10: "building", 11: "electronics", 12: "clothing", 13: "accessories", 14: "armor",
            15: "outdoors", 16: "books", 17: "vehicle", 18: "misc"}
# What SafeTown_Shops.dressCounter puts on each crate (COUNTERS), turned to the stall's facing. Preview only.
# None = the object has no facing (same sprite for every side).
MOD_COUNTER = {
    "firearms": {"E": "location_military_generic_01_23", "W": "location_military_generic_01_31"},   # S 22
    "medical": {"E": "location_community_medical_01_36", "W": "location_community_medical_01_38"},  # E 36
    "food": {"E": "location_shop_greenes_01_25", "W": "location_shop_greenes_01_26"},               # S 24
    "tools": {"E": "location_business_machinery_01_33", "W": "location_business_machinery_01_35"},  # S 32
    "bags": {"E": "location_shop_generic_01_63", "W": "location_shop_generic_01_119"},              # S 62
    "ammo": {"E": "location_military_generic_01_0", "W": "location_military_generic_01_0"},         # no facing
    "gunparts": {"E": "location_shop_generic_01_103", "W": "location_shop_generic_01_99"},          # S 97
    "melee": {"E": "location_shop_generic_01_109", "W": None},                                      # S 108, no W
    "kitchen": {"E": "fixtures_counters_01_35", "W": "fixtures_counters_01_39"},                    # N 33
    "building": {"E": "carpentry_02_4", "W": "carpentry_02_6"},                                     # E 4
    "electronics": {"E": "location_shop_generic_01_120", "W": "location_shop_generic_01_123"},      # E 120
    "clothing": {"E": "location_shop_generic_01_52", "W": "location_shop_generic_01_52"},           # no facing
    "accessories": {"E": "location_shop_generic_01_103", "W": "location_shop_generic_01_99"},       # S 97
    "armor": {"E": "furniture_storage_02_1", "W": "furniture_storage_02_3"},                        # S 0
    "outdoors": {"E": "furniture_storage_02_29", "W": "furniture_storage_02_31"},                   # S 28
    "books": {"E": "location_shop_generic_01_26", "W": "location_shop_generic_01_104"},             # S 24
    "vehicle": {"E": "location_business_machinery_01_33", "W": "location_business_machinery_01_35"},  # S 32
    "misc": {"E": "location_shop_generic_01_87", "W": "location_shop_generic_01_117"},              # S 86
}
LOCKER = (8020, 11815)                  # lockers terminal (concept B), faces N toward the HQ door 8020,11813
INCINERATOR = (8038, 11785)
# New-player spawn squares: the plaza's north edge, in the lee of the two flower beds (row 11798, the beds below
# them at 11799-11801), so a fresh player blocks nobody. Kept free on purpose: the axis lane (x 8017-8023, gate
# carriageway + the lane between the beds) and the stall-lane entrances (x 8013-8014 / 8026-8027, corner lamps at
# 11797). First = the main point (mod_anchors "spawn" -> portal outpost.spawn); the mod (SafeTown_Spawn.lua) spawns at
# that one centre +-2 x / +2 y, so the whole list needs a mod change before it is used.
SPAWNS = [(8016, 11798), (8024, 11798), (8015, 11798), (8025, 11798)]
FIRE_AT = (8020, 11806)                 # fire court 8017-8023 x 11803-11809: 1 row to the flower beds, 2 to the HQ walk
CARAVAN_FIRE = (8036, 11803)

COL = dict(C.COL, street="#ffd24a", stall="#ff7a45", fire="#f97316")


class PlanB(C.Plan):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.reach = []          # reach-check anchors (docs/layout.md)
        self.preview = []        # mod-placed objects, preview file only
        self.power = {"generators": [], "campfires": []}   # the layout's "power" section (pzls/power.py)
        self.lamps = []          # (kind, sprite, x, y, facing, note) of every light put up

    def anchor(self, x, y, name, role=None, z=0):
        a = {"x": x, "y": y, "z": z, "name": name}
        if role:
            a["role"] = role
        self.reach.append(a)

    def pillar(self, x, y, face, note):
        """Lamp on Pillar (generator-powered, light radius 24), arm toward `face`."""
        self.put(x, y, PILLAR[face], note="lamp on pillar, faces %s: %s" % (face, note), face=face)
        self.lamps.append(("pillar", PILLAR[face], x, y, face, note))

    def flood(self, x, y, face, note):
        """Flood lights on a tripod (generator-powered, radius 24), lamps toward `face`."""
        self.put(x, y, FLOOD[face], note="flood lights, face %s: %s" % (face, note), face=face)
        self.lamps.append(("flood", FLOOD[face], x, y, face, note))

    def wall_lamp(self, x, y, face, note):
        """Antique outdoor wall lamp (generator-powered, radius 8) facing `face`: it hangs on the wall behind it
        (faces E = on its square's west wall, faces N = on the north wall of the square south of it)."""
        self.put(x, y, WALL_LAMP[face], note="wall lamp, faces %s: %s" % (face, note))
        self.lamps.append(("wall lamp", WALL_LAMP[face], x, y, face, note))

    def ceiling(self, x, y, run, note, kind="tube"):
        """Ceiling light inside a building (generator-powered), centred on (x, y): 3 cells running west-east
        (run "x") or north-south (run "y"). It hangs at ceiling height and is not solid, so it may sit over furniture
        and aisles; it needs a roof over it, not walls."""
        face = "S" if run == "x" else "E"
        x0, y0 = (x - 1, y) if run == "x" else (x, y - 1)
        self.cells(x0, y0, CEIL[kind][face], "ceiling light (%s): %s" % (kind, note))
        self.lamps.append(("ceiling " + kind, CEIL[kind][face][0], x, y, face, note))

    def generator(self, x, y, face, note):
        self.power["generators"].append({"x": x, "y": y, "z": 0, "facing": face, "item": "Base.Generator_Yellow",
                                         "note": note})

    def campfire(self, x, y, note):
        self.power["campfires"].append({"x": x, "y": y, "z": 0, "note": note})

    def cells(self, x, y, names, note):
        """Multi-tile object, every cell at its SpriteGridPos offset."""
        self.multi(x, y, names, note=note, store=self.store)

    def mod(self, x, y, sprite, note, z=0):
        self.preview.append({"x": x, "y": y, "z": z, "sprite": sprite, "note": "MOD (preview only): " + note})

    def drop_entries(self, pred):
        self.d["entries"] = [e for e in self.d["entries"] if not pred(e)]

    def lint(self, store):
        """The concept builder's checks, minus ceiling lights: they carry BlocksPlacement but hang at ceiling
        height, so sharing a square with furniture below is how they are meant to be used. The one high neighbour,
        the E stalls' W-facing canopy on the middle column, is drawn one square west over the counter."""
        out = []
        for pr in super().lint(store):
            if pr.startswith("two blocking objects") and any(s in CEIL_SPRITES for s in pr.split(": ", 1)[-1].split(" + ")):
                continue
            out.append(pr)
        return out


# ================================================================================================ zone 1
def gate_street(p):
    """Gate (8017-8021) -> square. 5-wide paved carriageway on the axis, 2-wide brick sidewalks, a driveway into the
    motor pool (cars turn east at y 11789), lamps in pairs, planters at the gate."""
    p.fill(8017, 11780, 8021, 11781, PAVE, note="gate apron to the road")
    p.fill(8015, 11782, 8023, 11796, BRICK, note="gate street: sidewalks")
    p.fill(8017, 11782, 8021, 11796, PAVE, note="gate street: carriageway (axis)")
    p.fill(8022, 11789, 8024, 11791, PAVE, note="driveway into the motor pool (3 wide)")
    p.fill(8014, 11786, 8014, 11796, BRICK, note="gate street: W sidewalk widened along the bar terrace")
    # the gate itself (gate towers with the guard posts g1 / g2 on their decks, barriers) is in perimeter(); flood
    # lights beside the gate lane light it and the approach outside
    p.flood(8015, 11783, "N", "gate W (beside the old ground post g1)")
    p.flood(8023, 11783, "N", "gate E (beside the old ground post g2)")
    p.cells(8011, 11782, NOTE_S, "arrival notice board on the palisade, W of the gate tower (faces the street)")
    # one pair of lamps on the sidewalk edges, the square's corner lamps take over from y 11797
    p.pillar(8015, 11787, "E", "gate street W")
    p.pillar(8023, 11787, "W", "gate street E")
    for y in (11788, 11791):
        p.put(8015, y, PLANTER2, note="street planter, frames the bar terrace entrance")
    p.label(8019, 11781, "GATE (5, cars)", anchor="gate")
    p.anchor(8019, 11781, "gate (outside)", "gate")
    p.zone("Gate street", 8015, 11782, 8023, 11794, COL["street"])


# ================================================================================================ perimeter
PAL = dict(N="carpentry_02_81", W="carpentry_02_80", NW="carpentry_02_82", SE="carpentry_02_83")   # log palisade
RAIL = dict(N="carpentry_02_49", W="carpentry_02_48")                                            # tower railing
STAIRS_N = ("carpentry_02_96", "carpentry_02_97", "carpentry_02_98")   # bottom, mid, top: climb north
STAIRS_W = ("carpentry_02_88", "carpentry_02_89", "carpentry_02_90")   # bottom, mid, top: climb west
SAND = dict(N="carpentry_02_13", W="carpentry_02_12")
HESCO = ("fencing_01_96", "fencing_01_100", "fencing_01_102")          # filled barrier baskets
WIRE_N = "fencing_01_108"                                              # razor wire on a north edge
JERSEY_N = "street_decoration_01_28"                                   # concrete road block on a north edge
JERSEY_W = "street_decoration_01_29"                                   # the same on a west edge


def tower(p, name, fx, fy, land=None, open_edges=(), post=None):
    """A 3x3 watchtower deck on level 1 over fx..fx+2, fy..fy+2 on four log posts (no walls under it, so no
    walled-in pocket), railings round the deck except at the stairs landing. land = (x, y) deck square the stairs
    arrive at; open_edges = rail edges left open there ('N'|'S'|'W'|'E', x or y)."""
    p.fill(fx, fy, fx + 2, fy + 2, DECK, z=1, note=name + " deck")
    for (vx, vy) in ((fx, fy), (fx + 3, fy), (fx, fy + 3), (fx + 3, fy + 3)):
        p.put(vx, vy, PAL["SE"], layer="wall", note=name + " log post", edge="SE")
    for i in range(3):
        p.wall_n(fx + i, fy, RAIL["N"], 1, name + " rail")
        if ("S", fx + i) not in open_edges:
            p.wall_n(fx + i, fy + 3, RAIL["N"], 1, name + " rail")
        p.wall_w(fx, fy + i, RAIL["W"], 1, name + " rail")
        if ("E", fy + i) not in open_edges:
            p.wall_w(fx + 3, fy + i, RAIL["W"], 1, name + " rail")
    if post:
        p.label(post[0], post[1], post[2], z=1, anchor=post[3])


def stairs_n(p, x, y_land, note):
    """Stairs climbing north onto the level-1 square (x, y_land): bottom on y_land+3, top on y_land+1."""
    for k, s in enumerate(STAIRS_N):
        p.put(x, y_land + 3 - k, s, note=note + " stairs")


def stairs_w(p, x_land, y, note):
    """Stairs climbing west onto the level-1 square (x_land, y): bottom on x_land+3, top on x_land+1."""
    for k, s in enumerate(STAIRS_W):
        p.put(x_land + 3 - k, y, s, note=note + " stairs")


def perimeter(p):
    """Log palisade round the 44x44 yard, the mod's four corner towers, and a defended 5-wide gate: two gate towers
    straddle the palisade either side of the opening with log wing walls along the gate lane (a short barbican),
    the guard posts g1 / g2 on the gate-tower decks (2026-12-21; they stood on the ground just inside before, their
    sandbags stay), a line of concrete blocks, filled barrier baskets and razor wire in
    front of the palisade either side. The gate lane (x 8017-8021, y 11779-11783, SafeTown_Layout.gate) stays free."""
    x1, y1, x2, y2 = OX, OY, OX + S - 1, OY + S - 1          # interior 7998-8041 x 11782-11825
    g0, g1 = GATE
    # palisade: NW corner piece, N wall with the gate gap, S wall, W and E walls, SE post
    p.put(x1, y1, PAL["NW"], layer="wall", note="palisade NW corner", edge="NW")
    for x in range(x1 + 1, x2 + 1):
        if not g0 <= x <= g1:
            p.wall_n(x, y1, PAL["N"], 0, "palisade N")
    for x in range(x1, x2 + 1):
        p.wall_n(x, y2 + 1, PAL["N"], 0, "palisade S")
    for y in range(y1 + 1, y2 + 1):
        p.wall_w(x1, y, PAL["W"], 0, "palisade W")
    for y in range(y1, y2 + 1):
        p.wall_w(x2 + 1, y, PAL["W"], 0, "palisade E")
    p.put(x2 + 1, y2 + 1, PAL["SE"], layer="wall", note="palisade SE corner post", edge="SE")
    # corner towers = SafeTown_Layout.towers (NW tile ox-2,oy-2 / ox+S-1,oy-2 / ox-2,oy+S-1 / ox+S-1,oy+S-1),
    # guard posts on the deck centres, stairs NW / NE north, SW west as in the mod
    tower(p, "t1 NW tower", x1 - 2, y1 - 2, open_edges={("S", x1)}, post=(x1 - 1, y1 - 1, "t1 post", "guard t1 NW"))
    stairs_n(p, x1, y1, "t1 NW tower")
    tower(p, "t2 NE tower", x2, y1 - 2, open_edges={("S", x2)}, post=(x2 + 1, y1 - 1, "t2 post", "guard t2 NE"))
    stairs_n(p, x2, y1, "t2 NE tower")
    tower(p, "t3 SW tower", x1 - 2, y2, open_edges={("E", y2)}, post=(x1 - 1, y2 + 1, "t3 post", "guard t3 SW"))
    stairs_w(p, x1, y2, "t3 SW tower")
    # SE: the mod gives it no stairs (its only inside square is the corner). Stairs up the east palisade onto a short
    # catwalk: stairs x 8040 y 11822-11824 (climb north), landing 8040,11821, catwalk 8041 x 11821-11824 to the deck.
    tower(p, "t4 SE tower", x2, y2, open_edges={("N", x2)}, post=(x2 + 1, y2 + 1, "t4 post", "guard t4 SE"))
    # the tower's north rail is open at x2 (the catwalk arrives there): open_edges uses 'S' for the south rail only,
    # so drop the north rail piece over x2 by hand
    p.drop_entries(lambda e: e.get("z") == 1 and (e["x"], e["y"], e["sprite"]) == (x2, y2, RAIL["N"]))
    p.fill(x2 - 1, y2 - 4, x2, y2 - 4, DECK, z=1, note="t4 catwalk landing")
    p.fill(x2, y2 - 3, x2, y2 - 1, DECK, z=1, note="t4 catwalk along the east palisade")
    stairs_n(p, x2 - 1, y2 - 4, "t4 SE catwalk")
    for y in range(y2 - 3, y2):                                   # catwalk rail on its west side (over the stairs)
        p.wall_w(x2, y, RAIL["W"], 1, "t4 catwalk rail")
    for y in range(y2 - 4, y2):                                   # and on its east side, over the palisade
        p.wall_w(x2 + 1, y, RAIL["W"], 1, "t4 catwalk rail")
    p.wall_n(x2 - 1, y2 - 4, RAIL["N"], 1, "t4 catwalk rail")
    p.wall_n(x2, y2 - 4, RAIL["N"], 1, "t4 catwalk rail")
    p.wall_w(x2 - 1, y2 - 4, RAIL["W"], 1, "t4 catwalk rail")
    for (vx, vy) in ((x2 - 1, y2 - 4), (x2 - 1, y2 - 3)):
        p.put(vx, vy, PAL["SE"], layer="wall", note="t4 catwalk log post", edge="SE")
    # gate towers: 3x3 decks either side of the gate, half outside the palisade; log wing walls line the gate lane
    # outside the palisade; stairs inside climb north onto the far corner (x 8014 / 8024)
    tower(p, "gate tower W", g0 - 3, y1 - 2, open_edges={("S", g0 - 3)})
    stairs_n(p, g0 - 3, y1, "gate tower W")
    tower(p, "gate tower E", g1 + 1, y1 - 2, open_edges={("S", g1 + 3)})
    stairs_n(p, g1 + 3, y1, "gate tower E")
    for y in (y1 - 2, y1 - 1):
        p.wall_w(g0, y, PAL["W"], 0, "gate wing wall W (lines the gate lane)")
        p.wall_w(g1 + 1, y, PAL["W"], 0, "gate wing wall E (lines the gate lane)")
    p.put(g0, y1, PAL["SE"], layer="wall", note="gate post W", edge="SE")
    p.put(g1 + 1, y1, PAL["SE"], layer="wall", note="gate post E", edge="SE")
    # the old ground guard posts (mod built-in: gateStart-1 / gateEnd+1, oy+1; g1 / g2 are on the gate-tower decks
    # since 2026-12-21): their sandbags on the lane side and the south side stay
    for (gx, lane_edge_x) in ((g0 - 1, g0), (g1 + 1, g1 + 1)):
        p.wall_w(lane_edge_x, y1 + 1, SAND["W"], 0, "guard post sandbags, gate lane side")
        p.wall_n(gx, y1 + 2, SAND["N"], 0, "guard post sandbags, south side")
    # outside: one low, vaultable line on the north edge of row 11779 (the road edge), the patrol row 11778 and the
    # gate lane left free. It funnels traffic: the mouth is 7 wide (x 8016-8022) on the road edge, then a concrete
    # step narrows it to the 5-wide lane at the tower line. Concrete road blocks next to the lane, sandbag bays
    # (fighting positions, open toward the gate towers) beyond them, razor wire further out; barrier baskets on the
    # verge in front of the palisade as a second line.
    yo = y1 - 3                                                   # 11779: road edge row (outer gate-lane row)
    for x in (g0 - 3, g0 - 2):                                    # 8014-8015 / 8023-8024
        p.wall_n(x, yo, JERSEY_N, 0, "funnel: concrete road block on the road edge")
    for x in (g1 + 2, g1 + 3):
        p.wall_n(x, yo, JERSEY_N, 0, "funnel: concrete road block on the road edge")
    p.wall_w(g0 - 1, yo, JERSEY_W, 0, "funnel: concrete step toward the lane")      # between 8015 and 8016
    p.wall_w(g1 + 2, yo, JERSEY_W, 0, "funnel: concrete step toward the lane")      # between 8022 and 8023
    p.wall_n(g0 - 1, y1 - 2, JERSEY_N, 0, "funnel: concrete road block at the lane mouth")   # 8016, tower line
    p.wall_n(g1 + 1, y1 - 2, JERSEY_N, 0, "funnel: concrete road block at the lane mouth")   # 8022
    for x in range(g0 - 6, g0 - 3):                               # sandbag bays 8011-8013 / 8025-8027
        p.wall_n(x, yo, SAND["N"], 0, "sandbag bay on the road edge")
    for x in range(g1 + 4, g1 + 7):
        p.wall_n(x, yo, SAND["N"], 0, "sandbag bay on the road edge")
    p.wall_w(g0 - 6, yo, SAND["W"], 0, "sandbag bay, outer side")
    p.wall_w(g1 + 7, yo, SAND["W"], 0, "sandbag bay, outer side")
    for x in list(range(g0 - 12, g0 - 6)) + list(range(g1 + 7, g1 + 13)):
        p.wall_n(x, yo, WIRE_N, 0, "razor wire on the road edge")
    for i, x in enumerate(list(range(g0 - 6, g0 - 3)) + list(range(g1 + 4, g1 + 7))):
        p.put(x, y1 - 1, HESCO[i % 3], note="barrier basket in front of the palisade")
    # guard posts g1 / g2 on the gate-tower deck centres (2026-12-21, were on the ground at 8016 / 8022 x 11783):
    # SafeTown's portal preset makes a g* post above the ground a "tower" post (deck leash, like t1..t4); the reach
    # anchors check the stairs lead up to them
    p.label(g0 - 2, y1 - 1, "gate tower W: g1 post", z=1, anchor="guard g1")
    p.label(g1 + 2, y1 - 1, "gate tower E: g2 post", z=1, anchor="guard g2")
    p.anchor(g0 - 2, y1 - 1, "guard g1", z=1)
    p.anchor(g1 + 2, y1 - 1, "guard g2", z=1)
    p.zone("Gate + gate towers", g0 - 3, y1 - 2, g1 + 3, y1 + 1, COL["gate"])


def clear_areas(p):
    """clear[] for the game bridge (docs/game-bridge.md): what the old builders left inside the new footprint. Each
    rect says what it is for. The bridge never removes containers holding items, Shops and Traders store links, the
    locker terminal, the incinerator, fire, players / NPCs / vehicles / world items, or other layouts' objects, so
    no rect relies on clearing those (the old linked shop crates and the old terminal / incinerator are mod-side).
    No classic rect covers the live locker terminal or the incinerator square.

    Order: the bridge runs every rect that covers a square, in list order, and counts a skip per rect. The classic
    rects come first, so an old piece is gone before the fence / natural rects see it, and the status reason
    "SafeTown object (clear needs classic)" counts only pieces that really stay (the first apply on 2026-12-20
    reported 266 there: mostly the per-rect count of pieces the classic rects removed a moment later).

    The classic rects reach one square past the old 40x40 walls (x 8042, y 11824, level-1 row 11783): the 0.9.11
    towers stood on 3x3 posts outside the wall corners, and their outer faces (12 metal walls on level 0, 16 railings
    on level 1, one wall on the north edge of the SE catwalk stairs foot 8040,11824) survived the first apply.

    The level-1 plank floor (untagged ceilings_01_0, 1362 squares over the old 40x40 outpost on 2026-12-20) needs
    "floors": true, which only SafeTown 0.9.14+ reads; older bridges ignore the key and clear nothing there."""
    def rect(x1, y1, x2, y2, note, z=0, natural=False, classic=False, floors=False):
        r = {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "z": z, "note": note}
        if natural:
            r["natural"] = True
        if classic:
            r["classic"] = True
        if floors:
            r["floors"] = True
        p.d.setdefault("clear", []).append(r)
    ix, iy = INCINERATOR
    rect(7998, 11780, 8042, iy - 1,
         "classic 0.9.11 outpost, north: metal N wall (row 11782), gate posts, NW / NE tower supports and their outer "
         "faces (column 8042), stairs (x 8000 / 8039, y 11783-11784), the sandbag chicane at 8016-8017 / 8021-8022 x "
         "11780", classic=True)
    rect(7998, iy, ix - 1, iy, "classic 0.9.11 outpost, north: NW / NE stairs feet on row %d (west of the "
         "incinerator)" % iy, classic=True)
    rect(ix + 1, iy, 8042, iy, "classic 0.9.11 outpost, north: row %d east of the incinerator" % iy, classic=True)
    rect(8000, 11786, 8000, 11821, "classic 0.9.11 outpost: metal W wall (column 8000)", classic=True)
    rect(8040, 11786, 8040, 11821, "classic 0.9.11 outpost: metal E wall (column 8040)", classic=True)
    rect(7998, 11821, 8042, 11824,
         "classic 0.9.11 outpost, south: metal S wall (row 11822), SW / SE tower supports and their outer faces "
         "(column 8042, row 11824: one on the north edge of the SE catwalk stairs foot 8040,11824), SW stairs "
         "(8001-8003 x 11821)", classic=True)
    rect(7998, 11780, 8042, 11783, "classic 0.9.11 NW / NE tower decks and railings (level 1, outer faces on row "
         "11783 / column 8042)", z=1, classic=True)
    rect(7998, 11821, 8042, 11824, "classic 0.9.11 SW / SE tower decks and railings (level 1, outer faces on row "
         "11824 / column 8042)", z=1, classic=True)
    rect(8000, 11782, 8040, 11824, "old level-1 plank floor over the 0.9.11 outpost (untagged ceilings_01_0); "
         "\"floors\" (SafeTown 0.9.14+) removes untagged upper-level floors, this layout's own roofs and decks stay",
         z=1, floors=True)
    rect(8004, 11788, 8004, 11790, "classic interior sandbag cover W (x ox+4, rows oy+6..8)", classic=True)
    rect(8036, 11788, 8036, 11790, "classic interior sandbag cover E (x ox+S-4, rows oy+6..8)", classic=True)
    rect(8018, 11808, 8030, 11808,
         "classic market crate row (shops 6-18): only EMPTY, UNLINKED crates go; linked ones stay (mod migration)",
         classic=True)
    rect(8026, 11812, 8030, 11812,
         "classic base crate row (shops 1-5): only EMPTY, UNLINKED crates go; linked ones stay (mod migration)",
         classic=True)
    rect(8006, 11790, 8033, 11814,
         "classic v0.9.9 yard (SafeTown_Yard: Last Stop bar 8006-8015 x 11790-11797, caravan rest 8025-8033 x "
         "11791-11795, market stalls and decks 8017-8031 x 11805-11811, props 8026-8030 x 11814); its deck floors "
         "get their ground back", classic=True)
    rect(7996, 11782, 8043, 11782,
         "farm wire fence (untagged fencing_01_21 / _17) on row 11782 under the new north palisade and tower feet")
    rect(7988, 11780, 8052, 11835,
         "natural only: corn rows, the tree patch at 7993-7997 x 11780-11787, bushes and tall grass under the new "
         "palisade, the towers, the yard strips the 0.9.11 builder never cleared and the kill zone round the walls "
         "(the area the renders draw without crops); floors stay", natural=True)


def stall_walls(p, side):
    """One wooden market row: a continuous back wall, partitions between the stalls, 1-row niches between stalls.
    W row: x 8010-8012, back wall = WallW on x 8010. E row: x 8028-8030, back wall = WallW on x 8031."""
    xs = range(8010, 8013) if side == "W" else range(8028, 8031)
    back_x = 8010 if side == "W" else 8031
    parts = (11799, 11802, 11803, 11806, 11807, 11810)          # WallN rows (stall sides)
    corner = set(parts[:-1]) if side == "W" else set()
    for y in range(11799, 11810):
        if y in corner:
            p.put(back_x, y, WOOD["NW"], layer="wall", note="market row %s back wall + partition" % side, edge="NW")
        else:
            p.wall_w(back_x, y, WOOD["W"], 0, "market row %s back wall" % side)
    for y in parts:
        for x in xs:
            if side == "W" and x == 8010 and y in corner:
                continue
            p.wall_n(x, y, WOOD["N"], 0, "market row %s partition" % side)
    if side == "E":
        p.put(8031, 11810, WOOD["SE"], layer="wall", note="market row E outer corner post", edge="SE")


def stall(p, side, theme, shops, r0, row):
    """Counters (mod) on the lane side, awning over them, goods at the back, sign. side W = faces E."""
    face = "E" if side == "W" else "W"
    cx = W_X if side == "W" else E_X
    bx = 8010 if side == "W" else 8030
    mx = 8011 if side == "W" else 8029
    # The E-facing canopy art covers its own square; the W-facing one (attachedE, hangs on the wall east of its
    # square) is drawn one square further west. So the W canopy goes one square east of the counter to cover it.
    awn_x = cx if side == "W" else cx + 1
    for i, n in enumerate(shops):
        y = r0 + i
        sid = SHOP_IDS[n]
        p.put(awn_x, y, CANOPY[row][face], note="%s awning over the counter" % theme)
        p.label(cx, y, "%d %s" % (n, C.SHOPS[n]), anchor="shop %d" % n, facing=face)
        lane_x = cx + 1 if side == "W" else cx - 1
        p.anchor(lane_x, y, "use shop %d %s" % (n, sid), "use")
        spr = MOD_COUNTER[sid][face]
        if spr:
            p.mod(cx, y, spr, "shop %d %s counter facing %s" % (n, sid, face))
    g = GOODS[theme]
    g(p, bx, mx, r0)
    # the partitions shade a stall from the square's corner lamps: its own lamp over the free middle column
    p.ceiling(mx, r0 + 1, "y", "%s stall, along the walk-in column" % theme)


# ----- goods per stall. Rules (from test renders): one object per square; nothing in front of a facing object; a
# wall sign never shares its square with wall shelving and never has a tall object on its square or the square south
# of it (both are drawn over it); the middle column stays free (walk-in space).
# W stalls (face E): sign on the back wall x 8010, seen straight on from the square; tall and wall-mounted goods on
#   the stall's north partition (face S); only low goods under the sign.
# E stalls (face W): the camera sees them from behind, so everything between the camera and the counters (the back
#   column x 8030 and the middle column) stays low, waist height or less; the one tall item (mannequin) stands in
#   the NE corner against the north partition, where it hides no counter. The sign goes on the north partition
#   (faces S) at x 8029-8030: the back wall x 8031 is cut away while a player stands in the square.
def goods_guns(p, bx, mx, r0):
    p.put(8010, r0, "location_shop_generic_01_110", note="Guns: gun rack on the north partition")
    p.put(8011, r0, "location_military_generic_01_68", note="Guns: silhouette target on the north partition")
    p.cells(bx, r0 + 1, ["location_military_generic_01_25", "location_military_generic_01_24"], "Guns sign: Army Property")
    p.put(bx, r0 + 2, "location_military_generic_01_1", note="Guns: ammo crate")


def goods_gear(p, bx, mx, r0):
    p.put(8010, r0, "location_military_generic_01_22", note="Gear: armour locker against the north partition")
    p.put(8011, r0, "location_shop_generic_01_54", note="Gear: bag hooks on the north partition")
    p.cells(bx, r0 + 1, ["location_military_generic_01_28", "location_military_generic_01_27"], "Gear sign: Restricted Area")
    p.put(bx, r0 + 2, "location_military_generic_01_15", note="Gear: barrel")


def goods_hardware(p, bx, mx, r0):
    p.cells(8010, r0, ["location_business_machinery_01_24", "location_business_machinery_01_25"],
            "Hardware: tool pegboard on the north partition")
    # The Workshop sign is a storefront sign: its art sits at the foot of the frame, so vanilla hangs it on the level
    # above (z+1, over the wall below). On z 0 it lay on the floor along the back wall (seen in game).
    p.multi(bx, r0, ["location_community_police_01_74", "location_community_police_01_73",
                     "location_community_police_01_72"], z=1, note="Hardware sign: Workshop, on top of the back wall",
            store=p.store)
    p.put(bx, r0 + 1, "construction_01_5", note="Hardware: pallet")
    p.put(bx, r0 + 2, "construction_01_5", note="Hardware: pallet")


def goods_food(p, bx, mx, r0):
    p.cells(8029, r0, ["location_restaurant_generic_01_56", "location_restaurant_generic_01_57"],
            "Food sign: Cafe, on the north partition")
    p.put(bx, r0, "location_shop_greenes_01_26", note="Food (hero): produce display against the north partition")
    p.put(bx, r0 + 1, "location_shop_greenes_01_35", note="Food: small crate")
    p.put(bx, r0 + 1, "location_shop_greenes_01_37", note="Food: vegetable basket on the crate")
    p.put(bx, r0 + 2, "carpentry_02_104", note="Food: crate")


def goods_clothes(p, bx, mx, r0):
    p.put(8029, r0, "lighting_outdoor_01_42", note="Clothes sign: neon Open, high on the north partition")
    p.put(bx, r0, "location_shop_mall_01_65", note="Clothes (hero): mannequin against the north partition")
    p.put(bx, r0 + 1, "furniture_storage_01_44", note="Clothes: low chest of drawers")
    p.put(bx, r0 + 2, "trashcontainers_01_26", note="Clothes: cardboard box")


def goods_services(p, bx, mx, r0):
    # lit MEDICAL sign (the Blue Cross sign _80/_81 carries the streetlight flag: it never lights on generator power)
    p.put(8029, r0, "location_community_medical_01_55", note="Services sign: lit MEDICAL, on the north partition")
    p.put(bx, r0, "location_business_machinery_01_43", note="Services (hero): stacked tyres")
    p.put(bx, r0 + 1, "constructedobjects_01_45", note="Services: metal parts crate")
    p.put(bx, r0 + 2, "location_business_machinery_01_41", note="Services: tyres")


GOODS = {"Guns": goods_guns, "Gear": goods_gear, "Hardware": goods_hardware,
         "Food": goods_food, "Clothes": goods_clothes, "Services": goods_services}


def stall_roofs(p):
    """A flat red tin roof over each stall (3x3, level 1) exactly over its walls: the back wall and the two partitions
    hold three sides; the open front gets a post (WallSE) at both partition ends, so every front edge square has a
    post at a corner. The 1-row niches between stalls stay open to the sky. The striped awnings hang under the front
    edge. Note: the E row is seen from behind, so with its back wall cut away the roofs hide part of the E counters
    from the camera (renders --walls cut); check in game."""
    for side, (x1, x2, vx) in (("W", (8010, 8012, 8013)), ("E", (8028, 8030, 8028))):
        for r0 in STALL_ROWS:
            roof(p, x1, r0, x2, r0 + 2, ROOF["stall"], "market row %s stall y %d-%d" % (side, r0, r0 + 2))
            for y in (r0, r0 + 3):
                p.put(vx, y, WOOD["SE"], layer="wall", edge="SE",
                      note="market row %s stall roof post at the partition end (open front)" % side)


def market_square(p):
    """The 15x15 square 8013-8027 x 11797-11811: pavers framed by brick, the stall rows either side, the campfire
    court in the south half, the arrival plaza (spawn) in the north half."""
    p.fill(8008, 11795, 8032, 11796, BRICK, note="square north walk")
    p.fill(8017, 11795, 8021, 11796, PAVE, note="axis pavers across the north walk")
    p.fill(8010, 11797, 8030, 11811, BRICK, note="square border + stall row ends")
    p.fill(8014, 11797, 8026, 11811, PAVE, note="market square pavers")
    p.fill(8010, 11799, 8012, 11809, DECK, note="market row W deck")
    p.fill(8028, 11799, 8030, 11809, DECK, note="market row E deck")
    p.fill(8008, 11812, 8032, 11812, BRICK, note="square south walk (HQ front)")
    p.fill(FIRE_AT[0] - 2, FIRE_AT[1] - 2, FIRE_AT[0] + 2, FIRE_AT[1] + 2, BRICK, note="fire court")
    # stalls
    stall_walls(p, "W")
    stall_walls(p, "E")
    for row, ((tw, sw), (te, se), r0) in enumerate(zip(W_STALLS, E_STALLS, STALL_ROWS), start=1):
        stall(p, "W", tw, sw, r0, row)
        stall(p, "E", te, se, r0, row)
    stall_roofs(p)
    # niches between stalls: a bin at the back (the square's corner lamps light the stalls)
    for y in (11802, 11806):
        p.put(8010, y, BIN, note="bin, market row W niche")
        p.put(8030, y, BIN, note="bin, market row E niche")
    # row ends: planters at the north ends, notice boards on the south partitions (face the HQ walk)
    for x in (8011, 8012, 8028, 8029):
        p.put(x, 11798, PLANTER2 if x in (8012, 8028) else PLANTER, note="planter, market row end")
    p.cells(8029, 11810, BENCH["S"], "bench against the south end of market row E, faces the HQ walk")
    p.put(8030, 11810, "location_business_office_generic_01_7", note="notice board, small, above the bench at the south end of market row E")
    p.cells(8010, 11810, BENCH["S"], "bench against the south end of market row W, faces the HQ walk")
    # no bins at the row ends (8012 / 8028, 11811): next to the corner lamps they blocked the walk to the HQ
    # square corner lamps, arms toward the square
    for (x, y, face) in ((8013, 11797, "E"), (8027, 11797, "W"), (8013, 11811, "E"), (8027, 11811, "W")):
        p.pillar(x, y, face, "square corner")
    # campfire court: fire on the axis (power section: the mod keeps it burning), 8 benches facing it with gaps on
    # the axes, planters at the corners
    fx, fy = FIRE_AT
    p.campfire(fx, fy, "fire court campfire (market square)")
    for x in (fx - 2, fx + 1):
        p.cells(x, fy - 3, BENCH["S"], "bench N of the fire, faces S")
        p.cells(x, fy + 3, BENCH["N"], "bench S of the fire, faces N")
    for y in (fy - 2, fy + 1):
        p.cells(fx - 3, y, BENCH["E"], "bench W of the fire, faces E")
        p.cells(fx + 3, y, BENCH["W"], "bench E of the fire, faces W")
    for (x, y) in ((fx - 3, fy - 3), (fx + 3, fy - 3), (fx - 3, fy + 3), (fx + 3, fy + 3)):
        p.put(x, y, PLANTER, note="planter, fire court corner")
    # arrival plaza (north half): two formal flower beds, symmetric about the axis, the 5-wide axis lane kept open
    for bx0 in (8015, 8023):
        p.fill(bx0, 11799, bx0 + 2, 11801, BRICK, note="flower bed edging")
        for dx in range(3):
            for dy in range(3):
                centre = dx == 1 and dy == 1
                p.put(bx0 + dx, 11799 + dy, "vegetation_ornamental_01_8" if centre else "vegetation_ornamental_01_16",
                      note="flower bed: cone bush" if centre else "flower bed")
    # new-player spawn squares (SPAWNS; the first is the mod's main point)
    for (x, y) in SPAWNS:
        main = (x, y) == SPAWNS[0]
        p.label(x, y, "SPAWN (main)" if main else "spawn", anchor="spawn" if main else None)
        p.anchor(x, y, "spawn" if main else "spawn %d,%d" % (x, y), "spawn")
    p.zone("Market square (15x15)", 8013, 11797, 8027, 11811, COL["plaza"])
    p.zone("Market row W: Guns / Gear / Hardware", 8010, 11799, 8012, 11809, COL["stall"])
    p.zone("Market row E: Food / Clothes / Services", 8028, 11799, 8030, 11809, COL["stall"])
    p.zone("Fire court", FIRE_AT[0] - 3, FIRE_AT[1] - 3, FIRE_AT[0] + 3, FIRE_AT[1] + 3, COL["fire"])


def hq(p, store):
    """HQ: a log cabin 8013-8027 x 11813-11819 (concept B footprint, door N on the axis), flat roof. Facade dressing
    on the south walk (y 11812): flag poles either side of the door, planters at the ends (the square's corner lamps
    light the walk), symmetric about x 8020.
    Inside: the front hall 8013-8027 x 11813-11816 is the lockers-terminal room. The mod's terminal stands on
    8020,11815 (left free) facing the front door; the axis 8019-8021 x 11813-11814 stays clear. The hall has a
    briefing corner (W: whiteboard, table, 4 chairs), a radio desk (E: desk, army radio, office chair, filing cabinet),
    a notice board by the front door, military lockers against the inner wall either side of the terminal, a water dispenser.
    Behind the inner wall (y 11817, doors at x 8015 and 8025): the commander's room W (8013-8020: bed, desk,
    wardrobe locker, cabinet) and the armory E (8021-8027: metal shelves, military crates, lockers). Windows every 3-4
    squares on the south and east facades (the sides the camera sees), none behind a locker or shelves."""
    x1, y1, x2, y2 = 8013, 11813, 8027, 11819
    p.room(x1, y1, x2, y2, "logs", floor=C.G["floor_in"], doors=[("N", 8020)],
           windows=[("N", 8015), ("N", 8017), ("N", 8023), ("N", 8025), ("W", 11818), ("E", 11814), ("E", 11818),
                    ("S", 8015), ("S", 8018), ("S", 8022), ("S", 8025)],
           note="HQ")
    p.put(8020, 11813, "walls_logs_41", layer="wall", note="HQ front door")
    roof(p, x1, y1, x2, y2, ROOF["hq"], "HQ")
    # inner wall at 11817 (doors 8015 / 8025); where it meets the west wall the two pieces become one corner piece,
    # same where the back rooms' divider (W edge of x 8021) starts
    p.drop_entries(lambda e: (e["x"], e["y"], e["sprite"]) == (8013, 11817, LOGS["W"]))
    p.put(8013, 11817, LOGS["NW"], layer="wall", note="HQ inner wall / west wall corner", edge="NW")
    for x in range(8014, 8028):
        if x == 8021:
            p.put(x, 11817, LOGS["NW"], layer="wall", note="HQ inner wall / back rooms divider corner", edge="NW")
        else:
            p.wall_n(x, 11817, LOGS["doorN"] if x in (8015, 8025) else LOGS["N"], 0, "HQ inner wall")
    for y in (11818, 11819):
        p.wall_w(8021, y, LOGS["W"], 0, "HQ back rooms divider")
    p.put(8015, 11817, DOOR["brownN"], layer="wall", note="HQ door: commander's room")
    p.put(8025, 11817, DOOR["brownN"], layer="wall", note="HQ door: armory")
    p.cells(8019, 11812, FLAG, "HQ flag pole W of the door")
    p.cells(8021, 11812, FLAG, "HQ flag pole E of the door")
    p.put(8014, 11812, PLANTER, note="HQ planter W")
    p.wall_lamp(8022, 11812, "N", "HQ front door, on the north facade E of the door")
    p.put(8026, 11812, PLANTER, note="HQ planter E")
    p.label(LOCKER[0], LOCKER[1], "LOCKERS terminal (mod)", anchor="locker", facing="N")
    p.mod(LOCKER[0], LOCKER[1], "security_01_2", "lockers terminal facing N (the mod places security_01_0, S)")
    p.anchor(8020, 11813, "HQ door", "door")
    p.anchor(LOCKER[0], LOCKER[1] - 1, "use lockers terminal", "use")
    # hall W: briefing corner
    p.cells(8013, 11813, ["location_business_office_generic_01_52", "location_business_office_generic_01_51",
                          "location_business_office_generic_01_50"], "briefing whiteboard on the W wall")
    p.cells(8014, 11814, C.M["tableS"], "briefing table")
    for x in (8014, 8015):
        p.put(x, 11813, "furniture_seating_indoor_02_0", note="briefing chair, faces S", face="S")
        p.put(x, 11815, "furniture_seating_indoor_02_2", note="briefing chair, faces N", face="N")
    # hall E: radio desk under the NE window, cork board, filing cabinet, water
    p.cells(8026, 11813, ["location_business_office_generic_01_5", "location_business_office_generic_01_6"],
            "radio desk")
    p.put(8027, 11813, "appliances_com_01_8", note="army radio on the desk")
    p.put(8026, 11814, "furniture_seating_indoor_01_51", note="office chair at the radio desk, faces N", face="N")
    p.put(8027, 11815, "location_business_office_generic_01_25", note="filing cabinet, faces W", face="W")
    p.cells(8021, 11813, ["location_business_office_generic_01_38", "location_business_office_generic_01_39"],
            "notice board (cork) on the N wall E of the front door")
    p.put(8013, 11816, "location_business_office_generic_01_48", note="water dispenser", face="E")
    # military lockers against the inner wall either side of the terminal, face N into the hall
    for x in (8017, 8018, 8022, 8023):
        p.put(x, 11816, "location_military_generic_01_30", note="military locker, faces N", face="N")
    # commander's room 8013-8020 x 11817-11819
    p.cells(8013, 11818, ["furniture_bedding_01_32", "furniture_bedding_01_33"], "commander's bed")
    p.put(8013, 11817, "location_military_generic_01_23", note="commander's locker, faces E", face="E")
    p.cells(8018, 11819, ["location_business_office_generic_01_8", "location_business_office_generic_01_10"],
            "commander's desk, faces N")
    p.put(8018, 11818, "furniture_seating_indoor_01_50", note="office chair, faces S to the desk", face="S")
    p.put(8020, 11819, "location_business_office_generic_01_24", note="filing cabinet, faces N", face="N")
    p.put(8013, 11819, "location_military_generic_01_15", note="dark green barrel in the corner")
    # armory 8021-8027 x 11817-11819
    p.cells(8021, 11817, ["furniture_shelving_01_26", "furniture_shelving_01_27"], "armory: large metal shelves")
    p.put(8023, 11817, "location_military_generic_01_22", note="military locker, faces S", face="S")
    for x in (8021, 8022, 8023, 8024):
        p.put(x, 11819, "location_military_generic_01_%d" % (0 if x % 2 else 2), note="military crate")
    p.put(8027, 11817, "location_military_generic_01_31", note="military locker, faces W", face="W")
    p.put(8027, 11819, "location_military_generic_01_31", note="military locker, faces W", face="W")
    # ceiling lights: two in the hall over free floor, symmetric about the axis (x 8016-8018 / 8022-8024, the axis
    # 8019-8021 stays clear), one along the middle row of each back room
    p.ceiling(8017, 11814, "x", "HQ hall W, between the briefing corner and the axis")
    p.ceiling(8023, 11814, "x", "HQ hall E, between the axis and the radio desk")
    p.ceiling(8016, 11818, "x", "HQ commander's room")
    p.ceiling(8024, 11818, "x", "HQ armory")
    p.label(8016, 11814, "briefing")
    p.label(8025, 11815, "radio")
    p.label(8016, 11818, "commander")
    p.label(8024, 11818, "armory")
    p.zone("HQ (lockers-terminal hall, commander, armory)", 8013, 11812, 8027, 11819, COL["hq"])


# ================================================================================================ bar
WOOD_RED = C.KITS["wood_red"]
FENCE = C.KITS["fence"]                                 # low wooden fence (vaultable)
ROOF = {"bar": "roofs_01_54", "clinic": "roofs_01_22", "barracks": "roofs_05_22", "hq": "roofs_02_22",
        "carport": "roofs_05_54", "shed": "roofs_03_22", "stall": "roofs_04_22"}   # flat roof tiles (level 1),
#                                                     one colour per building; "stall" = red tin over each market stall
FLOOR = {"bar": "floors_interior_tilesandwood_01_46", "kitchen": "floors_interior_tilesandwood_01_0"}
DOOR = {"darkW": "fixtures_doors_01_8", "darkN": "fixtures_doors_01_9", "brownW": "fixtures_doors_01_4",
        "brownN": "fixtures_doors_01_5", "whiteW": "fixtures_doors_01_44", "whiteN": "fixtures_doors_01_45",
        "metalW": "fixtures_doors_01_52", "metalN": "fixtures_doors_01_53"}


def roof(p, x1, y1, x2, y2, sprite, note):
    """Flat roof on level 1 exactly over the walls of a room x1..x2, y1..y2 (no overhang, no short edge)."""
    p.fill(x1, y1, x2, y2, sprite, z=1, note=note + " roof")


def bar(p):
    """Bar "Last Stop" 8000-8010 x 11785-11792 (red wood walls, flat roof) and its terrace 8011-8013 x 11785-11793 on
    the gate street. Inside, north to south: kitchen corner (NW) + back bar along the north wall, the bar counter on
    row 11787 with 7 stools, the aisle from the front door (E, y 11789), two booths along the south wall (W half),
    the pool table (E half) and a high table by the door. Back door W (kitchen, y 11786); piano in the NE nook."""
    x1, y1, x2, y2 = 8000, 11785, 8010, 11792
    p.room(x1, y1, x2, y2, "wood_red", floor=FLOOR["bar"], doors=[("E", 11789), ("W", 11786)],
           windows=[("S", 8001), ("S", 8004), ("S", 8007), ("E", 11787), ("E", 11791), ("W", 11790)], note="bar")
    p.fill(8000, 11785, 8003, 11786, FLOOR["kitchen"], note="bar kitchen floor (tiles)")
    p.put(x2 + 1, 11789, DOOR["darkW"], layer="wall", note="bar front door")
    p.put(x1, 11786, DOOR["brownW"], layer="wall", note="bar back door (kitchen)")
    roof(p, x1, y1, x2, y2, ROOF["bar"], "bar")
    # kitchen corner on the north wall, faces S
    p.put(8000, 11785, "appliances_refrigeration_01_8", note="kitchen: steel fridge")
    p.put(8001, 11785, "appliances_cooking_01_21", note="kitchen: industrial stove")
    p.put(8002, 11785, "fixtures_counters_01_37", note="kitchen: steel counter")
    p.put(8002, 11785, "fixtures_sinks_01_5", note="kitchen: sink on the counter")
    p.put(8003, 11785, "fixtures_counters_01_37", note="kitchen: steel counter")
    p.put(8003, 11785, "appliances_cooking_01_56", note="kitchen: coffee machine on the counter")
    # back bar (shelves) and the drinks fridge on the north wall
    for i, n in enumerate((29, 30, 30, 31)):
        p.put(8004 + i, 11785, "location_restaurant_bar_01_%d" % n, note="back bar", face="S")
    p.put(8008, 11785, "appliances_refrigeration_01_22", note="drinks fridge (glass door)")
    # bar counter row 11787, x 8000-8007, faces S; the gap at x 8008 lets the barman out; taps on top; stools S
    for x in range(8000, 8008):
        p.put(x, 11787, "location_restaurant_bar_01_5", note="bar counter", face="S")
    for x in (8004, 8006):
        p.put(x, 11787, "location_restaurant_bar_01_35", note="beer tap on the bar counter")
    for x in range(8001, 8008):
        p.put(x, 11788, "location_restaurant_bar_01_26", note="bar stool")
    # NE nook: western piano against the north wall; jukebox at the W end of the aisle
    p.cells(8009, 11785, ["recreational_01_8", "recreational_01_9"], "western piano")
    p.put(8000, 11789, "recreational_01_0", note="jukebox, faces E down the aisle")
    # two booths (W half): booth S, table, booth N, against the south wall
    for bx in (8000, 8003):
        p.cells(bx, 11790, ["location_restaurant_bar_01_14", "location_restaurant_bar_01_15"], "booth seat, faces S")
        p.cells(bx, 11791, ["furniture_tables_high_01_0", "furniture_tables_high_01_1"], "booth table (dark oak)")
        p.cells(bx, 11792, ["location_restaurant_bar_01_8", "location_restaurant_bar_01_9"], "booth seat, faces N")
    # pool table (E half), cue stand on the south wall; a high table with two chairs by the front door
    p.cells(8007, 11791, ["recreational_01_2", "recreational_01_3"], "pool table")
    p.put(8008, 11792, "recreational_01_47", note="pool cue stand on the south wall")
    p.put(8010, 11791, "furniture_tables_high_01_6", note="high table by the front door")
    p.put(8010, 11790, "furniture_seating_indoor_02_0", note="chair, faces S (table)", face="S")
    p.put(8010, 11792, "furniture_seating_indoor_02_2", note="chair, faces N (table)", face="N")
    # two black hanging bar lamps: over the bar counter (x 8003-8005) and over the pool table (x 8006-8008)
    p.ceiling(8004, 11787, "x", "bar, over the counter", kind="bar")
    p.ceiling(8007, 11791, "x", "bar, over the pool table", kind="bar")
    # front: neon OPEN on the east facade (between the window and the door), the terrace
    p.put(x2 + 1, 11788, "lighting_outdoor_01_43", note="neon OPEN sign on the bar's east facade")
    p.fill(8011, 11785, 8013, 11793, DECK, note="bar terrace deck")
    for x in range(8011, 8014):
        p.wall_n(x, 11785, FENCE["N"], 0, "terrace fence N")
        p.wall_n(x, 11794, FENCE["N"], 0, "terrace fence S")
    for y in range(11785, 11794):
        if y not in (11789, 11790):
            p.wall_w(8014, y, FENCE["W"], 0, "terrace fence E (gap = entrance from the street)")
    p.put(8014, 11794, FENCE["SE"], layer="wall", note="terrace fence corner post", edge="SE")
    p.cells(8012, 11786, C.M["picnicS"], "terrace picnic table")
    p.cells(8012, 11791, C.M["picnicS"], "terrace picnic table")
    p.put(8011, 11785, PLANTER2, note="terrace planter")
    p.put(8011, 11793, PLANTER, note="terrace planter")
    p.wall_lamp(x2 + 1, 11790, "E", "bar front door, on the east facade S of the door (lights the terrace)")
    # behind the kitchen door: bins
    p.put(7999, 11787, BIN, note="kitchen bin behind the bar")
    p.put(7999, 11788, "trashcontainers_01_26", note="cardboard box behind the bar")
    p.label(8005, 11789, "BAR Last Stop")
    p.label(8012, 11789, "terrace")
    p.anchor(8010, 11789, "bar front door (inside)", "use")
    p.anchor(8001, 11786, "bar kitchen", "use")
    p.zone("Bar Last Stop + terrace", 8000, 11785, 8013, 11794, COL["bar"])


# ================================================================================================ motor pool
GARAGE = dict(N="walls_commercial_03_33", W="walls_commercial_03_32", NW="walls_commercial_03_34",
              SE="walls_commercial_03_35")             # grey block walls
CHAIN = C.KITS["chain"]
PLANK = C.KITS["plank"]


def motor_pool(p):
    """Motor pool E of the gate street, 8025-8040 x 11784-11793: a 3-bay carport (garage walls on three sides,
    open to the south, flat roof on posts) with the tools against its back wall, a gravel apron, the fuel corner,
    a plank fence to the square, the driveway gap (y 11789-11791) from the street. Service yard 8036-8040 x
    11784-11788 (chain-link fence, gaps W at y 11785-11786) round the mod's incinerator (8038,11785, left free),
    its stand (8038,11786) and the workers' home (8036-8037,11787). Workers walk from the gate along the north ring
    lane and down the 2-wide lane x 8034-8035 between the carport and the service yard."""
    G = C.G
    p.fill(8025, 11784, 8041, 11793, G["gravel"], note="motor pool apron + the guards' path to the NE tower (x 8041)")
    p.fill(8025, 11784, 8033, 11788, G["concrete"], note="carport floor (concrete)")
    # carport 8025-8033 x 11784-11788: back wall N, side walls W / E, posts along the open south edge, roof
    x1, y1, x2, y2 = 8025, 11784, 8033, 11788
    p.put(x1, y1, GARAGE["NW"], layer="wall", note="carport NW corner", edge="NW")
    for x in range(x1 + 1, x2 + 1):
        p.wall_n(x, y1, GARAGE["N"], 0, "carport back wall")
    for y in range(y1 + 1, y2 + 1):
        p.wall_w(x1, y, GARAGE["W"], 0, "carport W wall")
    for y in range(y1, y2 + 1):
        p.wall_w(x2 + 1, y, GARAGE["W"], 0, "carport E wall")
    for x in (x1, 8028, 8031, x2 + 1):
        p.put(x, y2 + 1, GARAGE["SE"], layer="wall", note="carport roof post (open front)", edge="SE")
    roof(p, x1, y1, x2, y2, ROOF["carport"], "carport")
    for i, bx in enumerate((8025, 8028, 8031)):
        p.label(bx + 1, 11787, "car bay %d" % (i + 1))
    # bay 1: workbench + pegboard + tool cabinet; bay 2: tyres; bay 3: workbench + pegboard + metal shelves
    p.cells(8025, y1, ["location_business_machinery_01_16", "location_business_machinery_01_17"], "carport workbench")
    p.cells(8025, y1, ["location_business_machinery_01_24", "location_business_machinery_01_25"], "pegboard over the workbench")
    p.put(8027, y1, "location_business_machinery_01_32", note="red tool cabinet", face="S")
    p.put(8028, y1, "location_business_machinery_01_52", note="tyres, 4 stacked")
    p.put(8029, y1, "location_business_machinery_01_51", note="tyres, 3 stacked")
    p.put(8030, y1, "location_business_machinery_01_48", note="tyre")
    p.cells(8031, y1, ["location_business_machinery_01_16", "location_business_machinery_01_17"], "carport workbench")
    p.cells(8031, y1, ["location_business_machinery_01_24", "location_business_machinery_01_25"], "pegboard over the workbench")
    p.put(8033, y1, "location_business_machinery_01_32", note="red tool cabinet", face="S")
    p.ceiling(8027, 11786, "x", "carport, W (bays 1-2)")
    p.ceiling(8031, 11786, "x", "carport, E (bays 2-3)")
    # apron: W fence with the driveway gap, plank fence to the square, fuel corner, tyres, a lamp
    for y in (11792, 11793):
        p.wall_w(8025, y, PLANK["W"], 0, "motor pool fence W (driveway gap y 11789-11791)")
    for x in range(8025, 8041):
        p.wall_n(x, 11794, PLANK["N"], 0, "motor pool fence S (to the square; x 8041 open = guards' path)")
    for (x, y) in ((8039, 11793), (8040, 11793), (8040, 11792)):
        p.put(x, y, C.P["drum"], note="fuel corner: drum")
    p.put(8026, 11793, "location_business_machinery_01_50", note="tyres, stacked")
    p.put(8027, 11793, "location_business_machinery_01_48", note="tyre")
    p.pillar(8034, 11789, "S", "motor pool apron, at the mouth of the service lane")
    # service yard 8036-8040 x 11784-11788
    sx1, sy1, sx2, sy2 = 8036, 11784, 8040, 11788
    p.put(sx1, sy1, CHAIN["NW"], layer="wall", note="service yard fence NW corner", edge="NW")
    for x in range(sx1 + 1, sx2 + 1):
        p.wall_n(x, sy1, CHAIN["N"], 0, "service yard fence N")
    for x in range(sx1, sx2 + 1):
        p.wall_n(x, sy2 + 1, CHAIN["N"], 0, "service yard fence S")
    for y in (11787, 11788):
        p.wall_w(sx1, y, CHAIN["W"], 0, "service yard fence W (gap y 11785-11786 = workers' entrance)")
    for y in range(sy1, sy2 + 1):
        p.wall_w(sx2 + 1, y, CHAIN["W"], 0, "service yard fence E")
    p.put(sx2 + 1, sy2 + 1, "fencing_01_43", layer="wall", note="service yard fence SE corner post", edge="SE")
    p.label(INCINERATOR[0], INCINERATOR[1], "INCINERATOR (mod)", anchor="incinerator")
    p.mod(INCINERATOR[0], INCINERATOR[1], C.P["incinerator"], "incinerator")
    p.label(8038, 11786, "stand", anchor="incinerator stand")
    p.anchor(8038, 11786, "incinerator stand", "use")
    p.label(8036, 11787, "workers home w1/w2", anchor="worker home")
    p.anchor(8036, 11787, "worker home")
    p.cells(8040, 11786, C.M["logsS"], "firewood for the incinerator")
    p.put(8040, 11784, C.P["drum"], note="incinerator fuel drum")
    p.put(8040, 11785, C.P["drum"], note="incinerator fuel drum")
    p.zone("Motor pool (3-bay carport)", 8025, 11784, 8040, 11793, COL["motor"])
    p.zone("Service yard (incinerator)", 8036, 11784, 8040, 11788, COL["service"])


# ================================================================================================ clinic
WHITE = dict(N="walls_exterior_house_01_33", W="walls_exterior_house_01_32", NW="walls_exterior_house_01_34",
             SE="walls_exterior_house_01_35", doorN="walls_exterior_house_01_43", doorW="walls_exterior_house_01_42",
             winN="walls_exterior_house_01_41", winW="walls_exterior_house_01_40")   # white siding (clinic)
C.KITS["white"] = WHITE
MED = "location_community_medical_01_%d"


def clinic(p):
    """Clinic 8000-8006 x 11795-11800 in white siding with a flat roof, door E (y 11798) onto the west alley, a
    lit MEDICAL sign beside it. Ward along the north wall: three medical beds with bedside drawers, an IV stand and
    the scales. Treatment corner along the south wall: exam bed, tool trolley, drawers; the medic's desk by the door.
    Windows every 2-3 squares on the S and E facades (the sides the camera sees)."""
    x1, y1, x2, y2 = 8000, 11795, 8006, 11800
    p.room(x1, y1, x2, y2, "white", floor="floors_interior_tilesandwood_01_16", doors=[("E", 11798)],
           windows=[("N", 8003), ("W", 11797), ("E", 11796), ("E", 11800), ("S", 8001), ("S", 8004)], note="clinic")
    p.put(x2 + 1, 11798, DOOR["whiteW"], layer="wall", note="clinic door")
    roof(p, x1, y1, x2, y2, ROOF["clinic"], "clinic")
    p.put(x2 + 1, 11797, MED % 54, note="MEDICAL sign (lit) on the clinic's east facade")
    p.wall_lamp(x2 + 1, 11799, "E", "clinic door, on the east facade S of the door")
    # ward
    for x in (8000, 8002, 8004):
        p.cells(x, 11795, [MED % 17, MED % 16], "ward: medical bed")
    for x in (8001, 8003):
        p.put(x, 11795, MED % 37, note="ward: bedside drawers", face="S")
    p.put(8005, 11795, MED % 25, note="ward: IV stand")
    p.put(8006, 11795, MED % 9, note="scales")
    p.put(8006, 11795, MED % 29, note="eye test poster on the N wall")
    # treatment corner + medic's desk
    p.cells(8000, 11800, [MED % 74, MED % 75], "exam bed")
    p.put(8000, 11798, MED % 12, note="organs poster on the W wall")
    p.put(8002, 11800, MED % 51, note="tool trolley, faces N", face="N")
    p.put(8003, 11800, MED % 39, note="drawers, face N", face="N")
    p.cells(8006, 11799, ["location_business_office_generic_01_14", "location_business_office_generic_01_13"],
            "medic's desk, faces W")
    p.put(8005, 11799, "furniture_seating_indoor_01_49", note="medic's chair, faces E to the desk", face="E")
    p.ceiling(8003, 11797, "x", "clinic, middle of the room")
    p.label(8003, 11797, "CLINIC")
    p.anchor(8006, 11798, "clinic door (inside)", "use")
    p.zone("Clinic", x1, y1, x2, y2, COL["clinic"])


# ================================================================================================ barracks
BUNK_S = ["furniture_bedding_01_85", "furniture_bedding_01_84"]          # bunk beds, 1 x 2, heads north
MIL = "location_military_generic_01_%d"


def barracks(p):
    """Barracks 8000-8006 x 11803-11810 in grey prefab panels with a flat roof, door E (y 11806) onto the west
    alley. Six bunk beds (12 sleeping places), three along the north wall and three along the south wall, with a
    military locker between each pair; the middle is a mess table with four chairs between two aisles (rows 11805 and
    11808). East end: metal shelves, a coat rack by the door, a water dispenser, footlocker crates."""
    x1, y1, x2, y2 = 8000, 11803, 8006, 11810
    p.room(x1, y1, x2, y2, "prefab", floor="floors_interior_tilesandwood_01_41", doors=[("E", 11806)],
           windows=[("N", 8002), ("W", 11805), ("W", 11808), ("E", 11804), ("E", 11809), ("S", 8002), ("S", 8005)],
           note="barracks")
    p.put(x2 + 1, 11806, DOOR["metalW"], layer="wall", note="barracks door")
    p.wall_lamp(x2 + 1, 11807, "E", "barracks door, on the east facade S of the door")
    roof(p, x1, y1, x2, y2, ROOF["barracks"], "barracks")
    for x in (8000, 8002, 8004):
        p.cells(x, 11803, BUNK_S, "bunk beds (N row)")
        p.cells(x, 11809, BUNK_S, "bunk beds (S row)")
    for x in (8001, 8003):
        p.put(x, 11803, MIL % 22, note="military locker, faces S", face="S")
        p.put(x, 11810, MIL % 30, note="military locker, faces N", face="N")
    # mess table in the middle
    p.cells(8002, 11806, ["furniture_tables_high_01_3", "furniture_tables_high_01_2"], "mess table")
    for y in (11806, 11807):
        p.put(8001, y, "furniture_seating_indoor_02_1", note="chair, faces E (table)", face="E")
        p.put(8003, y, "furniture_seating_indoor_02_3", note="chair, faces W (table)", face="W")
    # east end
    p.cells(8005, 11803, ["furniture_shelving_01_26", "furniture_shelving_01_27"], "metal shelves")
    p.put(8006, 11805, "location_community_school_01_39", note="coat rack on the E wall by the door", face="W")
    p.put(8006, 11808, "location_business_office_generic_01_56", note="water dispenser, faces W", face="W")
    p.put(8005, 11810, MIL % 0, note="footlocker crate")
    p.put(8006, 11810, MIL % 2, note="footlocker crate")
    # ceiling lights over the two aisles either side of the mess table
    p.ceiling(8003, 11805, "x", "barracks, N aisle")
    p.ceiling(8003, 11808, "x", "barracks, S aisle")
    p.label(8003, 11808, "BARRACKS")
    p.anchor(8006, 11806, "barracks door (inside)", "use")
    p.zone("Barracks", x1, y1, x2, y2, COL["barracks"])


# ================================================================================================ zone 7
def caravan_rest(p):
    """Caravan rest 8033-8040 x 11795-11810, off the east alley: three big tents along the east palisade (opening
    west), a campfire ring with three log seats, two small improvised tents, a picnic table with a barbecue, rain
    collectors, two lamps. Column 8041 stays free (the guards' path from the motor pool to the SE tower) and so do
    rows 11811-11812 (path to the workshop)."""
    G = C.G
    p.fill(8034, 11801, 8038, 11805, G["dirt"], note="caravan rest: campfire ring ground")
    p.campfire(CARAVAN_FIRE[0], CARAVAN_FIRE[1], "caravan rest campfire")
    p.cells(8035, 11801, C.M["logsE"], "log seat N of the fire")
    p.cells(8036, 11805, C.M["logsE"], "log seat S of the fire")
    p.cells(8034, 11802, C.M["logsS"], "log seat W of the fire")
    for y in (11796, 11801, 11806):
        p.cells(8039, y, C.M["tentW"], "caravan tent (opens W)")
    for x in (8034, 8036):
        p.cells(x, 11808, ["camping_03_25", "camping_03_24"], "small improvised tent")
    p.cells(8033, 11796, C.M["picnicS"], "caravan rest picnic table")
    p.put(8036, 11796, "appliances_cooking_01_35", note="charcoal barbecue")
    p.put(8033, 11810, C.P["barrel"], note="rain collector barrel")
    p.put(8038, 11810, C.P["barrel"], note="rain collector barrel")
    p.pillar(8037, 11799, "W", "caravan rest, toward the east alley")
    p.label(8036, 11800, "caravan rest")
    p.zone("Caravan rest (tents, campfire)", 8033, 11795, 8040, 11810, COL["rest"])


def workshop(p):
    """Workshop 8033-8040 x 11813-11821 on a plank deck off the east alley: an open-front shed 8033-8038 x
    11813-11815 (brown wood walls on three sides, posts along the open south edge, flat roof) with a workbench and
    pegboard, a primitive forge, an anvil, a tool cabinet and metal shelves; the open deck in front for sawing and
    stock: a second workbench, log stacks, pallets, a rain barrel, a lamp. The SE tower stairs (x 8040, y
    11822-11824) and their landing stay clear."""
    p.fill(8033, 11813, 8040, 11821, DECK, note="workshop deck")
    K = WOOD_RED
    x1, y1, x2, y2 = 8033, 11813, 8038, 11815
    p.put(x1, y1, K["NW"], layer="wall", note="workshop shed NW corner", edge="NW")
    for x in range(x1 + 1, x2 + 1):
        p.wall_n(x, y1, K["N"], 0, "workshop shed back wall")
    for y in range(y1 + 1, y2 + 1):
        p.wall_w(x1, y, K["W"], 0, "workshop shed W wall")
    for y in range(y1, y2 + 1):
        p.wall_w(x2 + 1, y, K["W"], 0, "workshop shed E wall")
    for x in (x1, 8036, x2 + 1):
        p.put(x, y2 + 1, K["SE"], layer="wall", note="workshop shed roof post (open front)", edge="SE")
    roof(p, x1, y1, x2, y2, ROOF["shed"], "workshop shed")
    p.cells(8033, y1, C.M["workbenchS"], "workshop workbench")
    p.cells(8033, y1, ["location_business_machinery_01_24", "location_business_machinery_01_25"],
            "pegboard over the workbench")
    p.put(8035, y1, "crafted_01_45", note="primitive forge")
    p.put(8036, y1, "location_business_machinery_01_32", note="red tool cabinet", face="S")
    p.cells(8037, y1, ["furniture_shelving_01_26", "furniture_shelving_01_27"], "workshop metal shelves")
    p.put(8035, 11814, "crafted_01_18", note="blacksmith anvil", face="S")
    p.ceiling(8037, 11814, "x", "workshop shed, E of the anvil")
    # open deck
    p.cells(8035, 11818, ["location_business_machinery_01_16", "location_business_machinery_01_17"],
            "deck workbench")
    p.cells(8033, 11820, ["camping_01_28", "camping_01_29"], "log stack")
    p.cells(8033, 11821, ["camping_01_30", "camping_01_31"], "log stack")
    p.put(8038, 11820, C.P["pallet"], note="pallet stock")
    p.put(8038, 11821, C.P["pallet"], note="pallet stock")
    p.put(8033, 11817, C.P["barrel"], note="rain collector barrel")
    p.pillar(8039, 11817, "W", "workshop deck")
    p.label(8036, 11816, "workshop")
    p.zone("Workshop (open shed + deck)", 8033, 11813, 8040, 11821, COL["workshop"])


def garden(p):
    """Garden 8000-8006 x 11813-11821 in the SW corner: four crop rows (x 8000-8005: tomatoes, potatoes,
    cabbages, corn) on tilled ground with paths
    between, a scarecrow, a low wooden fence round it with a wooden gate east (y 11817) to the west alley, rain
    collectors and a composter in the east column."""
    G = C.G
    p.fill(8000, 11813, 8006, 11821, G["dirt"], note="garden beds")
    rows = {11814: (69, 70, "tomatoes"), 11816: (85, 86, "potatoes"), 11818: (93, 94, "cabbages"),
            11820: (117, 118, "corn")}                    # vegetation_farming_01, ripe stages
    for y, (a, b, what) in rows.items():
        for x in range(8000, 8006):
            if (x, y) != (8003, 11818):
                p.put(x, y, "vegetation_farming_01_%d" % (a if (x + y) % 2 else b), note="garden: " + what)
    p.put(8003, 11818, "location_farm_accesories_01_36", note="scarecrow")
    p.put(8000, 11813, FENCE["NW"], layer="wall", note="garden fence NW corner", edge="NW")
    for x in range(8001, 8007):
        p.wall_n(x, 11813, FENCE["N"], 0, "garden fence N")
    for x in range(8000, 8007):
        p.wall_n(x, 11822, FENCE["N"], 0, "garden fence S")
    for y in range(11814, 11822):
        p.wall_w(8000, y, FENCE["W"], 0, "garden fence W")
    for y in range(11813, 11822):
        if y != 11817:
            p.wall_w(8007, y, FENCE["W"], 0, "garden fence E (gate at y 11817)")
    p.put(8007, 11817, "fixtures_doors_fences_01_4", layer="wall", note="garden gate (wooden, opens W)")
    p.put(8007, 11822, FENCE["SE"], layer="wall", note="garden fence SE post", edge="SE")
    p.put(8006, 11813, C.P["barrel"], note="rain collector barrel")
    p.put(8006, 11821, C.P["barrel"], note="rain collector barrel")
    p.put(8006, 11815, "carpentry_02_116", note="composter")
    p.pillar(8007, 11815, "E", "west alley, beside the garden gate")
    p.label(8003, 11817, "garden")
    p.zone("Garden", 8000, 11813, 8006, 11821, COL["workshop"])


# ================================================================================================ power
PAD = "floors_exterior_street_01_1"              # concrete slab
WIRE = dict(N="fencing_01_24", W="fencing_01_27", NW="fencing_01_28")   # low wire mesh fence (vaultable)
FUEL = C.P["drum"]                               # crafted_01_24 metal drum


def pad(p, n, x1, y1, x2, y2, gen, face, drum, north=(), west=(), note=""):
    """Generator pad n: a concrete slab x1..x2, y1..y2 in the open air, a low wire fence on the edges listed (north =
    x of the WallN pieces on row y1, west = (x, y) of WallW pieces; a square in both gets the corner piece), one fuel
    drum, the generator (layout "power" section, the mod builds it) on `gen` facing `face`."""
    p.fill(x1, y1, x2, y2, PAD, note="generator pad %d: concrete slab (%s)" % (n, note))
    west = set(west)
    for x in north:
        if (x, y1) in west:
            p.put(x, y1, WIRE["NW"], layer="wall", note="generator pad %d: wire fence corner" % n, edge="NW")
        else:
            p.wall_n(x, y1, WIRE["N"], 0, "generator pad %d: wire fence" % n)
    for (x, y) in sorted(west):
        if not (y == y1 and x in north):
            p.wall_w(x, y, WIRE["W"], 0, "generator pad %d: wire fence" % n)
    p.put(drum[0], drum[1], FUEL, note="generator pad %d: fuel drum" % n)
    p.generator(gen[0], gen[1], face, "generator %d: %s" % (n, note))
    p.label(gen[0], gen[1], "G%d" % n)


def power(p):
    """Four generator pads (vanilla yellow generators, kept running by the mod), chosen so that every square of the
    yard and every tower deck is within 20 squares of one of them (at least 1.4 squares to spare: the gate tower E
    deck, the SW tower deck and the gate lane are the tightest spots). Each pad is open air (pzls lint rule "power"),
    its fences on the back sides (north / west, behind it from the camera), open toward the lane it is serviced from.

    1 motor pool, against the apron's south fence W of the fuel corner, serviced from the walkway x 8038
    2 behind the HQ, W end (no window over it), between the west alley and the HQ's back yard
    3 in the alley between the bar and the clinic, open to the west alley (the alley's W half stays reachable from
      the strip behind the bar)
    4 on the workshop deck E of the shed, against the shed's east wall (its west side) with the fence on its north
      side only: nothing of the pad stands on the guards' path x 8041 or on its edge, so the walk between the NE and
      the SE towers along the east palisade stays open"""
    pad(p, 1, 8035, 11792, 8037, 11793, (8036, 11792), "E", (8035, 11792),
        north=(8035, 8036, 8037), west=((8035, 11792), (8035, 11793)), note="motor pool, by the fuel corner")
    pad(p, 2, 8011, 11820, 8013, 11821, (8012, 11820), "S", (8011, 11820),
        north=(8011, 8012), west=((8011, 11820), (8011, 11821)), note="behind the HQ")
    pad(p, 3, 8005, 11793, 8007, 11794, (8006, 11793), "E", (8005, 11793),
        west=((8005, 11793), (8005, 11794)), note="alley between the bar and the clinic")
    pad(p, 4, 8039, 11813, 8040, 11815, (8040, 11814), "S", (8039, 11813),
        north=(8039, 8040), note="workshop deck")


# window panes: every window frame a room() put up gets a closable glass window (the bridge makes an IsoWindow of
# it); without one the frame is an open hole anyone can climb through
WINDOW_OBJ = {"N": "fixtures_windows_01_1", "W": "fixtures_windows_01_0"}


def glaze(p):
    frames = {}
    for kit in C.KITS.values():
        for side in ("N", "W"):
            if "win" + side in kit:
                frames[kit["win" + side]] = side
    for e in list(p.d["entries"]):
        side = frames.get(e["sprite"])
        if side:
            p.put(e["x"], e["y"], WINDOW_OBJ[side], z=e.get("z", 0), layer="wall", note="window (glass)")


# ================================================================================================ the rest
def concept_rest(p, store):
    """Concept B outside zone 1, as in build_concepts.concept_b (same coordinates), minus what zone 1 replaces."""
    G, P = C.G, C.P
    p.fill(OX, OY, OX + S - 1, OY + S - 1, G["grass2"], note="yard ground")
    p.fill(7999, 11783, 8040, 11783, G["gravel"], note="north ring lane")
    p.fill(8008, 11794, 8009, 11824, G["gravel"], note="west alley")
    p.fill(8031, 11795, 8032, 11824, G["gravel"], note="east alley")
    p.fill(7999, 11823, 8040, 11824, G["gravel"], note="south ring lane")
    p.zone("Patrol loop", 7994, 11778, 8045, 11829, COL["patrol"])


# ================================================================================================ build
def build(store):
    p = PlanB("SafeTown B - Town square 44 (concept B in detail)",
              "Concept B in detail: the log palisade with 4 corner towers and a defended 5-wide gate, the gate "
              "street, the 15x15 market square with the campfire, two market rows of 3 stalls x 3 shops, the "
              "log-cabin HQ (lockers-terminal hall, commander, armory), the bar with its terrace, the motor pool "
              "and the incinerator's service yard, the clinic, the barracks, the caravan rest, the workshop and the "
              "garden. Mod key points in mod_anchors; reach anchors in anchors. No container / solid object on "
              "the mod's reserved squares (shop crates, lockers terminal, incinerator).",
              (7982, 11768, 8058, 11836))
    p.store = store
    # the real ground round the site (street, verge, field, corn, farm fence): render context only. It goes into
    # the preview file, never into the bridge file (applying it would re-floor the street and the field and put a
    # second farm fence and corn on top of the real ones)
    nf, ne = len(p.d["fills"]), len(p.d["entries"])
    p.terrain(clear=[(7988, 11780, 8052, 11835)])
    p.context_fills, p.context_entries = p.d["fills"][nf:], p.d["entries"][ne:]
    del p.d["fills"][nf:], p.d["entries"][ne:]
    clear_areas(p)
    concept_rest(p, store)
    perimeter(p)
    gate_street(p)
    bar(p)
    motor_pool(p)
    market_square(p)
    hq(p, store)
    clinic(p)
    barracks(p)
    caravan_rest(p)
    workshop(p)
    garden(p)
    power(p)
    glaze(p)
    shops = []
    for side, stalls in (("W", W_STALLS), ("E", E_STALLS)):
        for (theme, ids), r0 in zip(stalls, STALL_ROWS):
            for i, n in enumerate(ids):
                shops.append({"id": SHOP_IDS[n], "crate": {"x": W_X if side == "W" else E_X, "y": r0 + i, "z": 0,
                                                           "facing": "E" if side == "W" else "W"}, "stall": theme})
    shops.sort(key=lambda s: [k for k, v in SHOP_IDS.items() if v == s["id"]][0])
    p.config = {"OutpostX": OX, "OutpostY": OY, "OutpostZ": 0, "OutpostSize": S, "GateWidth": 5,
                "ZoneX1": OX - 15, "ZoneY1": OY - 18, "ZoneX2": OX + S + 15, "ZoneY2": OY + S + 15,
                "IncineratorX": INCINERATOR[0], "IncineratorY": INCINERATOR[1], "IncineratorZ": 0,
                "WorkerHomeX": 8036, "WorkerHomeY": 11787, "WorkerHomeZ": 0,
                "LockerX": LOCKER[0], "LockerY": LOCKER[1], "LockerZ": 0, "LockerFacing": "N",
                "GuardCount": 6, "Towers": True, "PatrolCount": 4,
                "live_shops": shops}
    p.d["power"] = p.power
    p.d["anchors"] = p.reach
    return p


def main():
    store = SpriteStore()
    p = build(store)
    probs = p.lint(store)
    path = os.path.join(HERE, "safetown_b.json")
    p.save(path)
    pv = copy.deepcopy(p.d)
    pv["name"] = p.d["name"] + " - PREVIEW with mod objects (render only, never apply)"
    pv["fills"] = copy.deepcopy(p.context_fills) + pv["fills"]
    pv["entries"] = copy.deepcopy(p.context_entries) + pv["entries"] + copy.deepcopy(p.preview)
    ppath = os.path.join(HERE, "safetown_b_preview.json")
    L.validate(pv, ppath)
    L.save(pv, ppath)
    print("%d entries, %d fills, %d zones, %d labels, %d anchors, %d mod objects (preview) -> %s" % (
        len(p.d["entries"]), len(p.d["fills"]), len(p.d["zones"]), len(p.d["labels"]), len(p.reach),
        len(p.preview), path))
    for pr in probs:
        print("  CHECK", pr)


if __name__ == "__main__":
    main()
