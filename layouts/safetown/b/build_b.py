"""SafeTown B ("Town square 44"): zone 1 in detail, the rest of the compound at concept level.

    .venv\\Scripts\\python layouts\\safetown\\b\\build_b.py            # writes safetown_b.json + safetown_b_preview.json
    .venv\\Scripts\\python lint.py layouts\\safetown\\b\\safetown_b.json

Zone 1 = the gate street (gate -> square), the 15x15 market square with the campfire, the 6 market stalls (3 shops
each) facing it, and the HQ facade that closes the square. Everything else (palisade, towers, bar, motor pool,
clinic, barracks, caravan rest, garden, workshop, HQ interior) is the concept B schematic from
layouts/safetown/concepts/build_concepts.py, unchanged except where it would touch zone 1.

Two files are written:

- safetown_b.json: the layout for the game bridge (docs/game-bridge.md). It places NO container or solid object on
  the mod's reserved squares (the 18 shop crates, the lockers terminal, the incinerator): the mod puts its own
  objects there.
- safetown_b_preview.json: the same plus what the mod places on those squares (shop counters turned to face their
  lane, the terminal facing the HQ door, the incinerator), for renders only. Never apply it.

Mod key points are in "mod_anchors" (dict), reach-check anchors in "anchors" (list, docs/layout.md).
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
AXIS = 8020                            # gate, spawn, campfire and HQ door all sit on x 8020

# ------------------------------------------------------------------------------------------------- materials
PAVE = "floors_exterior_tilesandstone_01_7"      # grey herringbone pavers: street + square (the one paving)
BRICK = "floors_exterior_tilesandstone_01_1"     # red brick: sidewalks, walks, borders, fire court
DECK = "carpentry_02_57"                         # plank deck: stall floors
WOOD = dict(N="walls_exterior_wooden_01_25", W="walls_exterior_wooden_01_24",     # stall wood family
            NW="walls_exterior_wooden_01_26", SE="walls_exterior_wooden_01_27")
LOGS = dict(N="walls_logs_1", W="walls_logs_0", NW="walls_logs_2", SE="walls_logs_3",  # HQ log cabin
            doorN="walls_logs_11", doorW="walls_logs_10", winN="walls_logs_9", winW="walls_logs_8")
C.KITS["logs"] = LOGS

LAMP = "lighting_outdoor_01_3"                   # black antique street lamp, one type for the whole zone
PLANTER = "vegetation_indoor_01_8"               # raised wooden plant bed
PLANTER2 = "vegetation_indoor_01_16"             # the same bed, other plant
BIN = "trashcontainers_01_21"                    # public garbage bin
FIRE = "camping_01_6"                            # the SafeTown campfire tile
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
# one row south (11799/11803/11807) so the stall block is centred on the square (y 11797-11811, centre 11804 =
# spawn row) with 2 free rows at both ends. Shop order inside a stall is unchanged.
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
SPAWNS = [(8020, 11804), (8018, 11804), (8022, 11804), (8020, 11806)]
FIRE_AT = (8020, 11808)

COL = dict(C.COL, street="#ffd24a", stall="#ff7a45", fire="#f97316")


class PlanB(C.Plan):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.reach = []          # reach-check anchors (docs/layout.md)
        self.preview = []        # mod-placed objects, preview file only
        self.lights = []         # lamp squares -> proposed lights.points

    def anchor(self, x, y, name, role=None, z=0):
        a = {"x": x, "y": y, "z": z, "name": name}
        if role:
            a["role"] = role
        self.reach.append(a)

    def lamp(self, x, y, note):
        self.put(x, y, LAMP, note="lamp: " + note)
        self.lights.append([x, y, 0])

    def cells(self, x, y, names, note):
        """Multi-tile object, every cell at its SpriteGridPos offset."""
        self.multi(x, y, names, note=note, store=self.store)

    def mod(self, x, y, sprite, note, z=0):
        self.preview.append({"x": x, "y": y, "z": z, "sprite": sprite, "note": "MOD (preview only): " + note})

    def drop_entries(self, pred):
        self.d["entries"] = [e for e in self.d["entries"] if not pred(e)]


# ================================================================================================ zone 1
def gate_street(p):
    """Gate (8017-8021) -> square. 5-wide paved carriageway on the axis, 2-wide brick sidewalks, a driveway into the
    motor pool (cars turn east at y 11789), lamps in pairs, planters at the gate."""
    p.fill(8017, 11780, 8021, 11781, PAVE, note="gate apron to the road")
    p.fill(8015, 11782, 8023, 11796, BRICK, note="gate street: sidewalks")
    p.fill(8017, 11782, 8021, 11796, PAVE, note="gate street: carriageway (axis)")
    p.fill(8022, 11788, 8023, 11790, PAVE, note="driveway into the motor pool")
    p.fill(8024, 11788, 8024, 11790, PAVE, note="driveway into the motor pool")
    # the gate: lamps against the palisade either side of the opening, planters outside them, guards behind
    p.lamp(8016, 11782, "gate W")
    p.lamp(8022, 11782, "gate E")
    p.cells(8013, 11782, NOTE_S, "arrival notice board on the palisade, W of the gate (faces the street)")
    p.put(8015, 11782, PLANTER, note="gate planter W")
    p.put(8023, 11782, PLANTER, note="gate planter E")
    # street lamps, pairs every 5 squares
    for y in (11787, 11792):
        p.lamp(8015, y, "street W")
        p.lamp(8023, y, "street E")
    for y in (11789, 11790):
        p.put(8015, y, PLANTER2, note="street planter")
    p.label(8019, 11781, "GATE (5, cars)", anchor="gate")
    p.label(8016, 11783, "g1", anchor="guard g1")
    p.label(8022, 11783, "g2", anchor="guard g2")
    p.anchor(8019, 11781, "gate (outside)", "gate")
    p.anchor(8016, 11783, "guard g1")
    p.anchor(8022, 11783, "guard g2")
    p.zone("Gate street", 8015, 11782, 8023, 11794, COL["street"])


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
    p.cells(bx, r0, ["location_community_police_01_74", "location_community_police_01_73",
                     "location_community_police_01_72"], "Hardware sign: Workshop")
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
    p.cells(8029, r0, ["location_community_medical_01_80", "location_community_medical_01_81"],
            "Services sign: Blue Cross, on the north partition")
    p.put(bx, r0, "location_business_machinery_01_43", note="Services (hero): stacked tyres")
    p.put(bx, r0 + 1, "constructedobjects_01_45", note="Services: metal parts crate")
    p.put(bx, r0 + 2, "location_business_machinery_01_41", note="Services: tyres")


GOODS = {"Guns": goods_guns, "Gear": goods_gear, "Hardware": goods_hardware,
         "Food": goods_food, "Clothes": goods_clothes, "Services": goods_services}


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
    p.fill(8018, 11806, 8022, 11810, BRICK, note="fire court")
    # stalls
    stall_walls(p, "W")
    stall_walls(p, "E")
    for row, ((tw, sw), (te, se), r0) in enumerate(zip(W_STALLS, E_STALLS, STALL_ROWS), start=1):
        stall(p, "W", tw, sw, r0, row)
        stall(p, "E", te, se, r0, row)
    # niches between stalls: lamp at the front, bin at the back
    for y in (11802, 11806):
        p.lamp(8012, y, "market row W niche")
        p.lamp(8028, y, "market row E niche")
        p.put(8010, y, BIN, note="bin, market row W niche")
        p.put(8030, y, BIN, note="bin, market row E niche")
    # row ends: planters at the north ends, notice boards on the south partitions (face the HQ walk)
    for x in (8011, 8012, 8028, 8029):
        p.put(x, 11798, PLANTER2 if x in (8012, 8028) else PLANTER, note="planter, market row end")
    p.cells(8029, 11810, BENCH["S"], "bench against the south end of market row E, faces the HQ walk")
    p.put(8030, 11810, "location_business_office_generic_01_7", note="notice board, small, above the bench at the south end of market row E")
    p.cells(8010, 11810, BENCH["S"], "bench against the south end of market row W, faces the HQ walk")
    p.put(8012, 11811, BIN, note="bin, market row W south end")
    p.put(8028, 11811, BIN, note="bin, market row E south end")
    # square corner lamps
    for (x, y) in ((8013, 11797), (8027, 11797), (8013, 11811), (8027, 11811)):
        p.lamp(x, y, "square corner")
    # campfire court: fire on the axis, 8 benches facing it with gaps on the axes, planters at the corners
    fx, fy = FIRE_AT
    p.put(fx, fy, FIRE, note="campfire")
    p.lights.append([fx, fy, 0])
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
    # spawn (mod: yard centre + 3)
    for (x, y) in SPAWNS:
        main = (x, y) == SPAWNS[0]
        p.label(x, y, "SPAWN (centre)" if main else "spawn", anchor="spawn" if main else None)
        p.anchor(x, y, "spawn" if main else "spawn %d,%d" % (x, y), "spawn")
    p.zone("Market square (15x15)", 8013, 11797, 8027, 11811, COL["plaza"])
    p.zone("Market row W: Guns / Gear / Hardware", 8010, 11799, 8012, 11809, COL["stall"])
    p.zone("Market row E: Food / Clothes / Services", 8028, 11799, 8030, 11809, COL["stall"])
    p.zone("Fire court", 8017, 11805, 8023, 11811, COL["fire"])


def hq(p, store):
    """HQ: a log cabin 8013-8027 x 11813-11819 (concept B footprint, door N on the axis). Facade dressing on the
    south walk (y 11812): flag poles either side of the door, planters at the ends (the square's corner lamps
    light the walk), symmetric about x 8020. The
    interior stays at concept level; the lockers terminal square 8020,11815 is left free (the mod places it)."""
    p.room(8013, 11813, 8027, 11819, "logs", floor=C.G["floor_in"], doors=[("N", 8020)],
           windows=[("N", 8015), ("N", 8017), ("N", 8023), ("N", 8025), ("W", 11815), ("E", 11815)], note="HQ")
    p.put(8020, 11813, "walls_logs_41", layer="wall", note="HQ front door")
    # inner wall at 11817; where it meets the west wall the two pieces become one corner piece
    p.drop_entries(lambda e: (e["x"], e["y"], e["sprite"]) == (8013, 11817, LOGS["W"]))
    p.put(8013, 11817, LOGS["NW"], layer="wall", note="HQ inner wall / west wall corner", edge="NW")
    for x in range(8014, 8028):
        p.wall_n(x, 11817, LOGS["doorN"] if x in (8015, 8025) else LOGS["N"], 0, "HQ inner wall")
    p.cells(8019, 11812, FLAG, "HQ flag pole W of the door")
    p.cells(8021, 11812, FLAG, "HQ flag pole E of the door")
    p.put(8014, 11812, PLANTER, note="HQ planter W")
    p.put(8026, 11812, PLANTER, note="HQ planter E")
    p.label(LOCKER[0], LOCKER[1], "LOCKERS terminal (mod)", anchor="locker", facing="N")
    p.mod(LOCKER[0], LOCKER[1], "security_01_2", "lockers terminal facing N (the mod places security_01_0, S)")
    p.anchor(8020, 11813, "HQ door", "door")
    p.anchor(LOCKER[0], LOCKER[1] - 1, "use lockers terminal", "use")
    # interior, concept level (lockers along the north wall face S, table, radio)
    for x in (8013, 8014, 8026, 8027):
        p.obj(x, 11813, "mlockerS")
    p.multi(8019, 11818, "tableS", store=store)
    p.obj(8023, 11819, "radio")
    p.zone("HQ facade", 8013, 11812, 8027, 11813, COL["hq"])


# ================================================================================================ the rest
def concept_rest(p, store):
    """Concept B outside zone 1, as in build_concepts.concept_b (same coordinates), minus what zone 1 replaces."""
    G, P = C.G, C.P
    p.terrain(clear=[(7988, 11780, 8052, 11835)])
    p.fill(OX, OY, OX + S - 1, OY + S - 1, G["grass2"], note="yard ground")
    p.fill(7999, 11783, 8040, 11783, G["gravel"], note="north ring lane")
    p.fill(8008, 11794, 8009, 11824, G["gravel"], note="west alley")
    p.fill(8031, 11795, 8032, 11824, G["gravel"], note="east alley")
    p.fill(7999, 11823, 8040, 11824, G["gravel"], note="south ring lane")
    p.perimeter(OX, OY, S, S, "log", GATE)
    p.towers(OX, OY, S, S, "log")
    for x in (8014, 8015, 8023, 8024):
        p.put(x, 11780, P["sandN"], layer="wall", note="chicane", edge="N")
    # NW: bar "Last Stop" with a terrace on the gate street
    p.room(8000, 11785, 8010, 11792, "wood_red", floor=G["deck"], doors=[("E", 11789)],
           windows=[("N", 8003), ("N", 8007), ("S", 8002), ("S", 8008), ("W", 11788)], note="bar")
    for i, s_ in enumerate((C.BAR["backL"], C.BAR["back"], C.BAR["back"], C.BAR["backR"])):
        p.put(8002 + i, 11785, s_, note="back bar", face="S")
    for i in range(4):
        p.put(8002 + i, 11787, C.BAR["counterS"], note="bar counter", face="S")
        p.obj(8002 + i, 11788, "stoolS")
    p.obj(8009, 11785, "jukeboxS")
    for x in (8002, 8005, 8008):
        p.obj(x, 11791, "roundtable")
    p.fill(8011, 11785, 8014, 11794, G["deck"], note="bar terrace")
    p.multi(8012, 11786, "picnicS", store=store)
    p.multi(8012, 11790, "picnicS", store=store)
    # NE: motor pool + service corner with the incinerator
    p.fill(8025, 11784, 8039, 11793, G["gravel"], note="motor pool")
    for x in range(8024, 8040):
        p.wall_n(x, 11794, C.KITS["plank"]["N"], 0, "motor pool fence")
    for i, x in enumerate((8025, 8029, 8033)):
        p.label(x + 1, 11790, "car bay %d" % (i + 1))
    p.multi(8025, 11793, "workbenchS", store=store)
    p.obj(8028, 11793, "drum")
    p.obj(8029, 11793, "drum")
    p.fence(8035, 11784, 8039, 11788, "chain", gaps=[("W", 11785), ("W", 11786)], note="service corner fence")
    p.label(8038, 11785, "INCINERATOR (mod)", anchor="incinerator")
    p.mod(INCINERATOR[0], INCINERATOR[1], C.P["incinerator"], "incinerator")
    p.label(8038, 11786, "stand", anchor="incinerator stand")
    p.anchor(8038, 11786, "incinerator stand", "use")
    p.obj(8039, 11788, "generatorS")
    p.multi(8036, 11788, "logsE", store=store)
    p.label(8036, 11787, "workers home w1/w2", anchor="worker home")
    p.anchor(8036, 11787, "worker home")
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
            p.put(x, y, C.CROPS_W[(x + y) % 8], note="garden")
    p.obj(8006, 11813, "barrel")
    p.obj(8006, 11817, "barrel")
    # HQ back yard (concept)
    p.obj(8020, 11821, "generatorS")
    p.obj(8021, 11821, "drum")
    # E: caravan rest, SE workshop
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
    p.zone("Bar Last Stop + terrace", 8000, 11785, 8014, 11794, COL["bar"])
    p.zone("Motor pool", 8024, 11784, 8039, 11793, COL["motor"])
    p.zone("Service corner", 8035, 11784, 8039, 11788, COL["service"])
    p.zone("Clinic", 8000, 11795, 8006, 11800, COL["clinic"])
    p.zone("Barracks", 8000, 11803, 8006, 11810, COL["barracks"])
    p.zone("Caravan rest", 8033, 11797, 8040, 11810, COL["rest"])
    p.zone("Garden", 8000, 11813, 8006, 11821, COL["workshop"])
    p.zone("Workshop", 8033, 11813, 8040, 11821, COL["workshop"])
    p.zone("Patrol loop", 7994, 11778, 8045, 11829, COL["patrol"])


# ================================================================================================ build
def build(store):
    p = PlanB("SafeTown B - Town square 44, zone 1 detailed (gate street, market square, stalls, HQ facade)",
              "Concept B with zone 1 in detail: the gate street (paved axis, sidewalks, lamps), the 15x15 market "
              "square (pavers framed by brick, campfire court with 8 benches, spawn plaza), two wooden market rows "
              "of 3 stalls x 3 shops facing the square, the log-cabin HQ facade. The rest is the concept B "
              "schematic. Mod key points in mod_anchors; reach anchors in anchors. No container / solid object on "
              "the mod's reserved squares (shop crates, lockers terminal, incinerator).",
              (7982, 11768, 8058, 11836))
    p.store = store
    concept_rest(p, store)
    gate_street(p)
    market_square(p)
    hq(p, store)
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
                "live_shops": shops, "live_lights_points": p.lights}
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
    pv["entries"] = pv["entries"] + copy.deepcopy(p.preview)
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
