"""SafeTown concept A ("Strip mall") on the 56 shell: all 18 shops in one strip mall on the west side, facing east.

    .venv\\Scripts\\python layouts\\safetown\\shoprow\\build_stripmall.py     # writes stripmall.json + stripmall_preview.json
    .venv\\Scripts\\python lint.py layouts\\safetown\\shoprow\\stripmall.json

The shell is layout B's palisade grown to OutpostSize 56 (interior 7992-8047 x 11782-11837): B's perimeter() runs
with the module globals OX / OY / S set to the new square, so the palisade, the four corner towers with their stairs,
decks and posts t1..t4, the SE catwalk and the defended gate come out of the same code. The gate stays at x 8017-8021
(gateStart = floor((56 - 5) / 2) = 25), so the gate towers, the gate lane and everything outside the gate are as in B.

Zoning, west to east:
- x 7992-7993: back alley behind the mall (t1 stairs foot 7992,11786, dumpsters, generator 2).
- x 7994-8003 x 11786-11821: the strip mall, one tan-brick family, flat roof exactly over the walls, 6 units of
  10 x 6 squares (Ekron-like depth), storefronts on the east wall x 8004 (pier, glass, glass, glass door, glass,
  pier: Rosewood's strip turned to face east), an awning and a parapet with the store sign over every facade.
  Units north to south: Food, Clothes, Services, Hardware, Gear, Guns. Daily needs sit by the gate, the arrival
  plaza and the bar; Services (medical) faces the crosswalk to the square; the armed trades sit at the south end
  next to the HQ and its armory, and the gun store's south wall, which the camera sees head-on, carries the vanilla
  "Barrel O' Gun" sign.
- x 8004-8005: sidewalk with the curb; x 8006-8010: 8 parking stalls (3 x 5, nose west, wheel stops);
  x 8011-8015: 5-wide drive aisle straight from the gate apron; x 8016: planted median with lamps on pillars.
- x 8017-8028: gate apron (cars turn west into the aisle or east into the carport), a planter line at y 11790 that
  keeps cars out of the pedestrian gate street, the arrival plaza with the spawn, the fire court on the axis, the
  bar terrace, the HQ (B's log cabin, unchanged), the caravan rest behind it.
- x 8029-8046: carport, B's service yard (incinerator), fuel and firewood depot, bar "Last Stop" with its back yard,
  clinic, workshop, barracks with a drill yard, the garden in the south-east corner; x 8047 = guards' path.
- South-west: a plaza in front of stores 5-6 and a picnic park with a roofed pavilion.

Store unit (x 7994 .. 8003, rows r .. r+5): back-wall units | staff aisle | counter line (the mod's 3 crates facing
E on rows r+1..r+3, a register counter on r+4, the staff gap on r+5) | walk-up column | sales floor x 7998-8002
(wall shelving on rows r and r+5, an island on row r+2, aisles r+1 / r+3 / r+4) | display window x 8003 with three
dressed mannequins on stands (r+1, r+2, r+4) and plant beds at both ends. The glass door is on r+3, so the door, the
main aisle and the middle walk-up line up.

Mannequins: one per shop counter (18), each on a Mannequin Stand in its store's window, dressed for its counter's
goods. The outfit cannot be set by sprite (docs/vanilla-refs.md), so the top-level "mannequins" list gives the mod
what to dress: store, shop id, square, sprite, script and the full item types.

Two files are written, as in B: stripmall.json (bridge file: nothing solid on the mod's reserved squares) and
stripmall_preview.json (plus the real ground round the site and the mod's own objects; renders only).
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))
sys.path.insert(0, os.path.join(HERE, "..", "b"))

from pzls import layout as L  # noqa: E402
from pzls.sprites import SpriteStore  # noqa: E402
import build_concepts as C  # noqa: E402
import build_b as B  # noqa: E402

# ------------------------------------------------------------------------------------------------- the shell
OX, OY, S = 7992, 11782, 56            # OutpostX / OutpostY / OutpostSize (B: 7998 / 11782 / 44)
B.OX, B.OY, B.S = OX, OY, S            # B.perimeter() reads these module globals
X1, Y1, X2, Y2 = OX, OY, OX + S - 1, OY + S - 1          # interior 7992-8047 x 11782-11837
G0, G1 = B.GATE                                           # 8017-8021
assert OX + (S - 5) // 2 == G0, "the gate must stay at x 8017"
GUARD_X = X2                                              # guards' path, x 8047

# ------------------------------------------------------------------------------------------------- materials
G = C.G
PAVE, BRICK_FLOOR = B.PAVE, B.BRICK
SIDEWALK = "floors_exterior_tilesandstone_01_4"           # Rosewood strip sidewalk
PATH_STONE = "floors_exterior_tilesandstone_01_0"         # garden paths
ASPHALT = ["blends_street_01_96", "blends_street_01_101", "blends_street_01_102", "blends_street_01_103"]
BRICK = dict(W="walls_exterior_house_02_48", N="walls_exterior_house_02_49", NW="walls_exterior_house_02_50",
             SE="walls_exterior_house_02_51")             # tan brick: piers, back, end and partition walls
TRIM_W = "walls_detailing_01_88"                          # pier trim (attW)
GLASS_W = "walls_commercial_01_16"                        # storefront glass, built-in pane
DOORFRAME_W = "walls_commercial_01_26"
GLASS_DOOR_W = "fixtures_doors_01_48"
AWNING_W = "roofs_03_39"                                  # one per facade square at z0
PARAPET = dict(W="walls_exterior_house_low_01_80", N="walls_exterior_house_low_01_81",
               NW="walls_exterior_house_low_01_82", SE="walls_exterior_house_low_01_83")   # z1, all round the roof
FLAT_ROOF = "floors_exterior_street_01_17"                # Rosewood strip: flat tar roof (a z1 floor)
ROOF_AC, ROOF_VENT = "rooftop_furniture_1", "rooftop_furniture_22"   # rooftop air conditioner box, round vent
ROUND_LAMP = {"E": "lighting_outdoor_01_25", "S": "lighting_outdoor_01_24"}   # radius 9
NEON = {"E": "lighting_outdoor_01_43", "S": "lighting_outdoor_01_42", "W": "lighting_outdoor_01_47"}
CURB_COL = "street_curbs_01_11"                           # curb along a column (docs/vanilla-refs.md)
LINE_N, LINE_S = "street_trafficlines_01_2", "street_trafficlines_01_6"
CROSSWALK = "street_trafficlines_01_32"                   # zebra bars along y: one per column across a N-S aisle
HEDGE = {"S": "vegetation_ornamental_01_4", "E": "vegetation_ornamental_01_5"}       # low hedge
BUSH = "vegetation_ornamental_01_8"
WHEEL_STOP_W = ["street_decoration_01_37", "street_decoration_01_36", "street_decoration_01_35"]  # +0,0 +0,1 +0,2
STAND = "location_shop_mall_01_64"                        # Mannequin Stand (white)
PLANTER, PLANTER2, BIN = B.PLANTER, B.PLANTER2, B.BIN
BENCH_E = ["furniture_seating_outdoor_01_3", "furniture_seating_outdoor_01_2"]       # Park Bench, faces E
BENCH_N = ["furniture_seating_outdoor_01_4", "furniture_seating_outdoor_01_5"]
BENCH_S = ["furniture_seating_outdoor_01_0", "furniture_seating_outdoor_01_1"]
NEWS = ["street_decoration_01_85", "street_decoration_01_89"]                         # newspaper boxes
DUMPSTER_E = ["trashcontainers_01_13", "trashcontainers_01_12"]
WOOD_POST = B.WOOD["SE"]
REGISTER_E = "location_shop_accessories_01_0"
GS = "location_shop_generic_01_%d"
MACH = "location_business_machinery_01_%d"
MIL = B.MIL
MED = B.MED

# ------------------------------------------------------------------------------------------------- the strip mall
SX1, SX2, SY1, SY2 = 7994, 8003, 11786, 11821             # interior of the mall
FX = 8004                                                 # storefront wall (WallW on x 8004)
CX, WX, WIN = 7996, 7997, 8003                            # counter line, walk-up column, display window column
UNIT_Y = [SY1 + 6 * k for k in range(6)]                  # first row of each unit
STORES = [("Food", (3, 9, 15)), ("Clothes", (12, 13, 18)), ("Services", (2, 16, 17)),
          ("Hardware", (4, 10, 11)), ("Gear", (8, 14, 5)), ("Guns", (1, 6, 7))]
STORE_FLOOR = {"Food": "floors_interior_tilesandwood_01_11", "Clothes": "floors_interior_carpet_01_3",
               "Services": "location_shop_mall_01_23", "Hardware": "floors_interior_tilesandwood_01_14",
               "Gear": "floors_interior_tilesandwood_01_31", "Guns": "floors_interior_tilesandwood_01_42"}

# mannequins: sprite -> script (IsoMannequin.getPropertiesFromSprite); pose 01 / 03 face SE, pose 02 faces S
MQ_SCRIPT = {65: "FemaleWhite01", 66: "FemaleWhite02", 67: "FemaleWhite03", 68: "MaleWhite01", 69: "MaleWhite02",
             70: "MaleWhite03", 73: "FemaleBlack01", 74: "FemaleBlack02", 75: "FemaleBlack03", 76: "MaleBlack01",
             77: "MaleBlack02", 78: "MaleBlack03"}
DRESS = {   # shop id -> (mannequin sprite, outfit item types without "Base.")
    "firearms": (68, ["Hat_Police", "Shirt_PoliceBlue", "Trousers_Police", "Vest_BulletPolice", "HolsterSimple",
                      "Shoes_BlackBoots", "Glasses_Shooting"]),
    "ammo": (73, ["Hat_Army", "Tshirt_ArmyGreen", "Trousers_ArmyService", "Vest_BulletArmy", "Shoes_ArmyBoots",
                  "Bag_ALICEpack_Army"]),
    "gunparts": (78, ["Jacket_HuntingCamo", "Trousers_HuntingCamo", "Vest_Hunting_Orange", "Shoes_HikingBoots",
                      "Glasses_Shooting", "Hat_BaseballCapArmy"]),
    "melee": (67, ["Jacket_Leather", "Shirt_Lumberjack", "Trousers_Black", "Gloves_LeatherGlovesBlack",
                   "Shoes_BlackBoots", "Hat_Beret"]),
    "armor": (76, ["Hat_RiotHelmet", "Vest_BulletSWAT", "Shirt_CamoGreen", "Trousers_CamoGreen", "Shoes_ArmyBoots",
                   "Gloves_LeatherGloves"]),
    "bags": (65, ["Bag_BigHikingBag", "Bag_FannyPackFront", "Tshirt_Sport", "Trousers_Denim", "Shoes_TrainerTINT",
                  "Hat_BaseballCap"]),
    "tools": (70, ["Hat_HardHat", "Shirt_Workman", "Trousers_Denim", "Vest_Foreman", "Gloves_LeatherGloves",
                   "Shoes_WorkBoots", "Glasses_SafetyGoggles", "Bag_ToolBag"]),
    "building": (75, ["Hat_HardHat", "Vest_HighViz", "Boilersuit", "Gloves_LeatherGloves", "Shoes_WorkBoots"]),
    "electronics": (68, ["Shirt_FormalWhite", "Vest_Waistcoat", "Trousers_Black", "Glasses_Reading", "Shoes_Fancy",
                         "Bag_Schoolbag"]),
    "food": (73, ["Hat_ChefHat", "Jacket_Chef", "Trousers_Chef", "Shoes_Black"]),   # no apron: it displaces the jacket
    "kitchen": (78, ["Apron_Leather", "Shirt_Denim", "Trousers_Denim", "Shoes_Brown", "Hat_BaseballCap"]),
    "outdoors": (67, ["Hat_StrawHat", "Shirt_Lumberjack", "Trousers_Denim", "Vest_Hunting_Camo", "Shoes_Wellies",
                      "Bag_NormalHikingBag"]),
    "clothing": (76, ["Hat_Fedora", "Suit_Jacket", "Shirt_FormalWhite", "Tie_Full", "Trousers_Suit", "Shoes_Fancy"]),
    "accessories": (65, ["Hat_Cowboy", "Glasses_Sun", "Necklace_Gold", "Scarf_StripeBlackWhite", "Shirt_HawaiianRed",
                         "Shorts_ShortDenim", "Shoes_CowboyBoots"]),
    "misc": (70, ["Jacket_Varsity", "Tshirt_Rock", "Trousers_Denim", "Shoes_TrainerTINT", "Hat_WinterHat"]),
    "medical": (75, ["Hat_SurgicalCap", "Hat_SurgicalMask", "Shirt_Scrubs", "Trousers_Scrubs", "Gloves_Surgical",
                     "Shoes_Black", "Bag_MedicalBag"]),
    "books": (68, ["Hat_Beret", "Glasses_Reading", "Shirt_FormalWhite", "Scarf_StripeBlackWhite", "Trousers_Black",
                   "Shoes_Brown"]),
    "vehicle": (73, ["Boilersuit", "Hat_BaseballCap", "Gloves_LeatherGlovesBrown", "Shoes_Black",
                     "Glasses_OldWeldingGoggles"]),
}
MQ_ROWS = (1, 2, 4)            # display-window rows (r + k) of the mannequins for the counters on r+1, r+2, r+3

# store signs per store: (first row offset from the unit's first row, cells north to south, what, z). The vanilla sign
# art for Food and Clothes hangs on a full wall, so those two units get a raised brick sign panel at z1 over their
# four storefront squares (a false front over the low parapet). Emergency and Workshop are storefront "foot" signs and
# sit on the low parapet as vanilla hangs them; the two small military plates would float over the low parapet, so they
# hang at z0 on the pier pair north of their store. None of these carries the streetlight flag (lint rule "light").
SIGNS = {
    "Food": [(1, ["location_restaurant_spiffos_02_31", "location_restaurant_spiffos_02_30"], "Spiffo's logo (lit)", 1),
             (3, ["location_restaurant_spiffos_02_55", "location_restaurant_spiffos_02_54"], "Spiffo's", 1)],
    "Clothes": [(1, ["location_shop_bargNclothes_01_23", "location_shop_bargNclothes_01_22",
                     "location_shop_bargNclothes_01_21", "location_shop_bargNclothes_01_20"], "Barg-N-Clothes", 1)],
    "Services": [(1, ["location_community_medical_01_87", "location_community_medical_01_86",
                      "location_community_medical_01_85", "location_community_medical_01_84"], "Emergency", 1)],
    "Hardware": [(1, ["location_community_police_01_74", "location_community_police_01_73",
                      "location_community_police_01_72"], "Workshop (lit)", 1)],
    "Gear": [(-1, ["location_military_generic_01_28", "location_military_generic_01_27"], "Restricted Area", 0)],
    "Guns": [(-1, ["location_military_generic_01_25", "location_military_generic_01_24"], "Army Property", 0)],
}
SIGN_PANEL = {"Food", "Clothes"}                          # raised brick panel at z1 over storefront rows r+1..r+4
MEDICAL_SIGN = "location_community_medical_01_54"         # lit MEDICAL plate, Services' south pier (z0)
# Barrel O' Gun on the gun store's south end wall (S-facing, no SpriteGridPos: cells left to right as on the map).
# It carries the streetlight flag but no light at all (no LightRadius): lint "light" warns on each cell.
GUN_SIGN_S = ["signs_one-off_06_112", "signs_one-off_06_113", "signs_one-off_06_114", "signs_one-off_06_115",
              "signs_one-off_06_116", "signs_one-off_06_117", "signs_one-off_06_120"]

# ------------------------------------------------------------------------------------------------- the lot
LOT_X1, LOT_X2 = 8006, 8010          # stalls (nose west)
AISLE_X1, AISLE_X2 = 8011, 8015      # drive aisle
MEDIAN_X = 8016
STALL_Y = [11786, 11789, 11792, 11795, 11800, 11803, 11806, 11809]
CROSS_Y = (11798, 11799)             # walkway + crosswalk to the square

SPAWNS = [(8018, 11797), (8022, 11797), (8017, 11797), (8023, 11797)]   # first = main (mod_anchors "spawn")
FIRE_AT = B.FIRE_AT                  # 8020,11806, as in B
CARAVAN_FIRE = (8020, 11828)

COL = dict(B.COL, store="#ff7a45", lot="#94a3b8", garden="#86efac", park="#4ade80", depot="#fb923c")


class PlanA(B.PlanB):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.mannequins = []
        self.reserved = []           # mod squares that must stay free of containers / solid objects

    def lamp(self, x, y, sprite, kind, face, note, z=0):
        self.put(x, y, sprite, z=z, note="%s: %s" % (kind, note))
        self.lamps.append((kind, sprite, x, y, face, note))

    def lint(self, store):
        """B's checks, plus: an object made to sit on another (IsTableTop: mannequin on its stand, register on a
        counter, tap on the bar) or to hang on the wall above it (attached*: pegboard over a workbench) is not a
        second blocking object on the square."""
        out = []
        for pr in super().lint(store):
            if pr.startswith("two blocking objects"):
                second = store.tiledefs.get(pr.split(": ", 1)[-1].split(" + ")[-1])
                if "IsTableTop" in second or any(k in second for k in ("attachedN", "attachedW", "attachedE",
                                                                       "attachedS")):
                    continue
            out.append(pr)
        return out


def asphalt(p, x1, y1, x2, y2, note):
    """Asphalt with the four Rosewood lot tiles mixed (a fixed pseudo-random pattern, last floor wins)."""
    p.fill(x1, y1, x2, y2, ASPHALT[0], note=note)
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            h = (x * 73 + y * 151) % 7
            if h < 3:
                p.fill(x, y, x, y, ASPHALT[1 + h], note=note + " (mixed asphalt)")


# ================================================================================================ ground + shell
def ground(p):
    p.fill(X1, Y1, X2, Y2, G["grass2"], note="yard ground")
    p.fill(X1 + 1, Y1 + 1, X2 - 1, Y1 + 1, G["gravel"], note="north ring lane")
    p.fill(X1 + 1, Y2 - 2, X2 - 1, Y2 - 1, G["gravel"], note="south ring lanes")
    p.fill(X1, Y1 + 2, X1 + 1, Y2 - 3, G["gravel"], note="back alley behind the strip mall (x 7992-7993)")
    p.fill(GUARD_X, Y1 + 4, GUARD_X, Y2, G["gravel"], note="guards' path along the east palisade (x 8047)")
    # = the mod's Layout.defaultRoute: PATROL_OFFSET 4 outside the wall line on every side
    p.zone("Patrol loop (ring lanes, back alley, guards' path)", X1 - 4, Y1 - 4, X2 + 4, Y2 + 4, COL["patrol"])


def clear_rects(p):
    """B's clear[] (the same classic rects: the old outpost stood inside the new square), with the natural rect and
    the farm-fence rect grown to the 56 palisade and its corner towers."""
    B.clear_areas(p)
    for r in p.d["clear"]:
        if r.get("natural"):
            r.update(x1=7986, y1=11780, x2=8053, y2=11843)
            r["note"] = ("natural only: corn rows, the tree patch at 7993-7997 x 11780-11787, bushes and tall grass "
                         "under the 56 palisade (7992-8047 x 11782-11837), its towers (to 7990 / 8049 / 11839) and 3 "
                         "squares outside, and the yard strips the 0.9.11 builder never cleared; floors stay")
        elif r["note"].startswith("farm wire fence"):
            r.update(x1=7988, x2=8051)
            r["note"] = ("farm wire fence (untagged fencing_01_21 / _17) on row 11782 under the 56 north palisade "
                         "(7992-8047) and the NW / NE tower feet (7990-7992 / 8047-8049)")


def gate(p):
    """B's gate pieces that are not in perimeter(): floods beside the gate lane, the arrival notice board, the gate
    anchor, the paved apron outside."""
    p.fill(G0, 11780, G1, 11781, PAVE, note="gate apron to the road (as B)")
    p.flood(8015, 11783, "N", "gate W (as B)")
    p.flood(8023, 11783, "N", "gate E (as B)")
    p.cells(8011, 11782, B.NOTE_S, "arrival notice board on the palisade, W of the gate tower (as B)")
    p.label(8019, 11781, "GATE (5, cars)", anchor="gate")
    p.anchor(8019, 11781, "gate (outside)", "gate")


# ================================================================================================ strip mall
def strip_shell(p):
    for (name, _), r in zip(STORES, UNIT_Y):
        p.fill(SX1, r, SX2, r + 5, STORE_FLOOR[name], note="%s floor" % name)
    p.put(SX1, SY1, BRICK["NW"], layer="wall", note="strip mall NW corner", edge="NW")
    for x in range(SX1 + 1, SX2 + 1):
        p.wall_n(x, SY1, BRICK["N"], 0, "strip mall north end wall")
    for x in range(SX1, SX2 + 1):
        p.wall_n(x, SY2 + 1, BRICK["N"], 0, "strip mall south end wall (gun store, faces the camera)")
    for y in range(SY1 + 1, SY2 + 1):
        if y in UNIT_Y:
            p.put(SX1, y, BRICK["NW"], layer="wall", note="strip mall back wall / unit partition corner", edge="NW")
        else:
            p.wall_w(SX1, y, BRICK["W"], 0, "strip mall back wall")
    for r in UNIT_Y[1:]:
        for x in range(SX1 + 1, SX2 + 1):
            p.wall_n(x, r, BRICK["N"], 0, "unit partition")
    p.put(FX, SY2 + 1, BRICK["SE"], layer="wall", note="strip mall SE corner post", edge="SE")
    # storefronts: pier | glass | glass | door | glass | pier, awning over every square, trim on the piers
    for (name, _), r in zip(STORES, UNIT_Y):
        for i in range(6):
            y = r + i
            if i in (0, 5):
                p.wall_w(FX, y, BRICK["W"], 0, "%s storefront pier" % name)
                p.put(FX, y, TRIM_W, note="%s pier trim" % name)
            elif i == 3:
                p.wall_w(FX, y, DOORFRAME_W, 0, "%s storefront door frame" % name)
                p.put(FX, y, GLASS_DOOR_W, layer="wall", note="%s glass door" % name)
            else:
                p.wall_w(FX, y, GLASS_W, 0, "%s storefront glass" % name)
            p.put(FX, y, AWNING_W, note="%s awning" % name)
        p.lamp(FX, r, ROUND_LAMP["E"], "wall lamp", "E", "%s storefront, on the north pier" % name)
        p.lamp(FX, r + 4, NEON["E"], "neon OPEN", "E", "%s storefront, in the window south of the door" % name)
    # flat tar roof exactly over the walls, a low parapet all round (the storefront side carries the signs),
    # one air conditioner and one vent per unit on the roof
    p.fill(SX1, SY1, SX2, SY2, FLAT_ROOF, z=1, note="strip mall flat roof")
    p.put(SX1, SY1, PARAPET["NW"], z=1, layer="wall", note="roof parapet NW corner", edge="NW")
    for x in range(SX1 + 1, SX2 + 1):
        p.wall_n(x, SY1, PARAPET["N"], 1, "roof parapet, north end")
    for y in range(SY1 + 1, SY2 + 1):
        p.wall_w(SX1, y, PARAPET["W"], 1, "roof parapet, back wall")
    panel = {r + i for (name, _), r in zip(STORES, UNIT_Y) if name in SIGN_PANEL for i in range(1, 5)}
    for y in range(SY1, SY2 + 1):
        if y in panel:
            p.wall_w(FX, y, BRICK["W"], 1, "raised sign panel over the storefront (false front)")
        else:
            p.wall_w(FX, y, PARAPET["W"], 1, "parapet over the storefronts")
    for x in range(SX1, SX2 + 1):
        p.wall_n(x, SY2 + 1, PARAPET["N"], 1, "parapet over the south end wall")
    p.put(FX, SY2 + 1, PARAPET["SE"], z=1, layer="wall", note="parapet SE corner post")
    for (name, _), r in zip(STORES, UNIT_Y):
        p.put(7996, r + 2, ROOF_AC, z=1, note="%s: rooftop air conditioner" % name)
        p.put(8000, r + 3, ROOF_VENT, z=1, note="%s: rooftop vent" % name)
    # store signs (parapet or pier pair) and the lit MEDICAL plate on the Services store's south pier
    for (name, _), r in zip(STORES, UNIT_Y):
        for k, cells, what, z in SIGNS[name]:
            p.multi(FX, r + k, cells, z=z, note="%s sign: %s" % (name, what), store=p.store)
            for i, c in enumerate(cells):
                if "LightRadius" in p.store.tiledefs.get(c):
                    p.lamps.append(("lit sign", c, FX, r + k + i, "E", name))
        if name == "Services":
            p.lamp(FX, r + 5, MEDICAL_SIGN, "lit sign", "E", "MEDICAL plate on the Services store's south pier")
    # the gun store's south end wall (seen head-on by the camera): Barrel O' Gun on the parapet, lamps, vending
    for i, c in enumerate(GUN_SIGN_S):
        p.put(SX1 + 2 + i, SY2 + 1, c, z=1, note="Guns sign on the south end wall: Barrel O' Gun (cell %d/7)" % (i + 1))
    p.lamp(SX1, SY2 + 1, ROUND_LAMP["S"], "wall lamp", "S", "gun store south wall, W end")
    p.lamp(SX2, SY2 + 1, ROUND_LAMP["S"], "wall lamp", "S", "gun store south wall, E end")
    p.zone("Strip mall: 6 stores x 3 shops (fronts face E)", SX1, SY1, FX + 1, SY2, COL["store"])


def store_unit(p, name, ids, r):
    """One store unit: mod counters, register counter, mannequins in the window, ceiling lights, goods."""
    for i, n in enumerate(ids):
        y = r + 1 + i
        sid = B.SHOP_IDS[n]
        p.label(CX, y, "%d %s" % (n, C.SHOPS[n]), anchor="shop %d" % n, facing="E")
        p.anchor(WX, y, "use shop %d %s" % (n, sid), "use")
        p.mod(CX, y, B.MOD_COUNTER[sid]["E"], "shop %d %s counter facing E" % (n, sid))
        p.reserved.append((CX, y, "shop %d crate" % n))
        # mannequin on a stand in the display window, dressed for this counter
        spr_n, outfit = DRESS[sid]
        my = r + MQ_ROWS[i]
        sprite = "location_shop_mall_01_%d" % spr_n
        p.put(WIN, my, STAND, note="%s: mannequin stand in the display window" % name)
        p.put(WIN, my, sprite, note="%s: mannequin %s dressed for shop %d %s (see 'mannequins')" % (
            name, MQ_SCRIPT[spr_n], n, sid))
        p.mannequins.append({"store": name, "shop": sid, "x": WIN, "y": my, "z": 0, "sprite": sprite,
                             "script": MQ_SCRIPT[spr_n], "outfit": ["Base." + o for o in outfit]})
    # plant beds close the window bays; the door square r+3 stays free
    p.put(WIN, r, PLANTER, note="%s: plant bed, north end of the display window" % name)
    p.put(WIN, r + 5, PLANTER2, note="%s: plant bed, south end of the display window" % name)
    # ceiling lights: one over the main aisle (door row), one over the staff aisle behind the counter
    p.ceiling(7999, r + 3, "x", "%s, over the main aisle (door row)" % name)
    p.ceiling(7995, r + 2, "y", "%s, over the staff aisle behind the counter" % name)
    GOODS[name](p, r)
    p.label(8000, r + 4, name.upper())
    p.zone("%s: %s" % (name, " / ".join(C.SHOPS[n] for n in ids)), SX1, r, SX2, r + 5, COL["store"])


def register(p, r, counter, note):
    p.put(CX, r, counter, note=note + ": counter end (N)", face="E")
    p.put(CX, r + 4, counter, note=note + ": register counter", face="E")
    p.put(CX, r + 4, REGISTER_E, note=note + ": cash register", face="E")


def goods_food(p, r):
    register(p, r, "fixtures_counters_01_51", "Food (oak)")
    for y in (r, r + 2):
        p.cells(7994, y, [GS % 75, GS % 74], "Food: large shop shelves on the back wall (staff side)")
    p.put(7994, r + 4, GS % 67, note="Food: cooler on the back wall", face="E")
    p.put(7994, r + 5, GS % 68, note="Food: cooler on the back wall", face="E")
    for x, n in zip(range(7998, 8003), (64, 65, 65, 65, 66)):
        p.put(x, r, GS % n, note="Food: cooled shelves along the north wall (dairy, drinks)", face="S")
    for x in (7999, 8000):
        p.put(x, r + 2, "location_shop_greenes_01_24", note="Food: produce stand (island)", face="S")
    p.cells(8001, r + 2, [GS % 34, GS % 35], "Food: bakery glass case (island)")
    for x in (7998, 8000):
        p.cells(x, r + 5, [GS % 76, GS % 77], "Food: large shop shelves along the south wall (canned goods)")
    p.put(8002, r + 5, GS % 118, note="Food: low wooden shelves (camping and fishing)", face="N")


def goods_clothes(p, r):
    register(p, r, "fixtures_counters_01_43", "Clothes (birchwood)")
    p.cells(7994, r, [GS % 58, GS % 57, GS % 56], "Clothes: open wardrobe on the back wall")
    for y in (r + 3, r + 4, r + 5):
        p.put(7994, y, GS % 53, note="Clothes: clothing shop shelves on the back wall", face="E")
    p.cells(7998, r, [GS % 40, GS % 41, GS % 42, GS % 43], "Clothes: long shelves along the north wall")
    p.put(8002, r, GS % 54, note="Clothes: clothing shop shelves", face="S")
    p.cells(7999, r + 2, [GS % 38, GS % 39], "Clothes: large clothes rack (island)")
    p.cells(8001, r + 2, [GS % 50, GS % 51], "Clothes: small clothes rack (island)")
    p.cells(7998, r + 5, ["location_shop_mall_01_38", "location_shop_mall_01_39"], "Clothes: fitting bench")
    p.put(8000, r + 5, "walls_decoration_01_27", note="Clothes: tall mirror on the south wall")
    for x in (8001, 8002):
        p.put(x, r + 5, GS % 118, note="Clothes: low shoe shelves", face="N")


def goods_services(p, r):
    register(p, r, "fixtures_counters_01_11", "Services (wood)")
    for y in (r, r + 1, r + 2):
        p.put(7994, y, "fixtures_bathroom_01_29", note="Services: medicine cabinet on the back wall")
    for y in (r + 3, r + 4, r + 5):
        p.put(7994, y, GS % 31, note="Services: tall book shelves on the back wall", face="E")
    for x in (7998, 7999, 8000, 8002):
        p.put(x, r, GS % 30, note="Services: tall book shelves along the north wall", face="S")
    p.put(8001, r, GS % 62, note="Services: low shelves (magazines)", face="S")
    p.cells(7999, r + 2, [GS % 8, GS % 9, GS % 10, GS % 11], "Services: pharmacy gondola (island)")
    for x, n in ((7998, 44), (7999, 42), (8000, 40)):
        p.put(x, r + 5, MACH % n, note="Services: tyres (vehicle parts)", face="N")
    p.cells(8001, r + 5, [GS % 76, GS % 77], "Services: large shop shelves (car parts)")


def goods_hardware(p, r):
    register(p, r, "fixtures_counters_01_11", "Hardware (wood)")
    for y in (r, r + 2, r + 4):
        p.cells(7994, y, ["furniture_shelving_01_25", "furniture_shelving_01_24"],
                "Hardware: large metal shelves on the back wall")
    p.cells(7998, r, [MACH % 16, MACH % 17], "Hardware: display workbench on the north wall")
    p.cells(7998, r, [MACH % 24, MACH % 25], "Hardware: pegboard over the workbench")
    p.cells(8000, r, ["furniture_shelving_01_26", "furniture_shelving_01_27"], "Hardware: large metal shelves")
    p.put(8002, r, MACH % 32, note="Hardware: red tool cabinet", face="S")
    p.cells(7999, r + 2, [GS % 8, GS % 9, GS % 10, GS % 11], "Hardware: gondola (island)")
    for x in (7998, 7999):
        p.put(x, r + 5, "appliances_cooking_01_46", note="Hardware: propane barbecue on display", face="N")
    p.put(8000, r + 5, MACH % 34, note="Hardware: red tool cabinet", face="N")
    p.cells(8001, r + 5, [MACH % 20, MACH % 21], "Hardware: workbench along the south wall")


def goods_gear(p, r):
    register(p, r, "fixtures_counters_01_11", "Gear (wood)")
    for y in (r, r + 1):
        p.put(7994, y, "furniture_storage_02_9", note="Gear: green wall locker on the back wall", face="E")
    for y in (r + 2, r + 3):
        p.put(7994, y, MIL % 23, note="Gear: military locker on the back wall", face="E")
    p.cells(7994, r + 4, [GS % 37, GS % 36], "Gear: large clothes rack on the back wall (army jackets)")
    p.cells(7998, r, [GS % 38, GS % 39], "Gear: large clothes rack along the north wall")
    for x in (8000, 8001):
        p.put(x, r, "furniture_storage_02_8", note="Gear: green wall locker", face="S")
    p.put(8002, r, MIL % 22, note="Gear: military locker", face="S")
    p.cells(7999, r + 2, [GS % 8, GS % 9, GS % 10, GS % 11], "Gear: gondola (island)")
    for x, n in ((7998, 0), (7999, 8), (8000, 10)):
        p.put(x, r + 5, MIL % n, note="Gear: military crate")
    p.cells(8001, r + 5, [GS % 76, GS % 77], "Gear: large shop shelves along the south wall")


def goods_guns(p, r):
    register(p, r, GS % 103, "Guns (glass display)")
    for y in (r, r + 5):
        p.put(7994, y, MIL % 23, note="Guns: military locker on the back wall", face="E")
    for y in range(r + 1, r + 5):
        p.put(7994, y, GS % 103, note="Guns: glass display counter on the back wall", face="E")
        p.put(7994, y, GS % 111, note="Guns: gun rack on the wall over the counter")
    p.put(7995, r, MIL % 68, note="Guns: silhouette target on display")
    for x in range(7998, 8002):
        p.put(x, r, GS % 97, note="Guns: glass display counter along the north wall", face="S")
        p.put(x, r, GS % 110, note="Guns: gun rack on the wall over the counter")
    p.put(8002, r, MIL % 22, note="Guns: military locker", face="S")
    for x in range(7999, 8003):
        p.put(x, r + 2, GS % 97, note="Guns: glass display counter island", face="S")
    for x, n in ((7998, 0), (7999, 2), (8000, 8), (8001, 10)):
        p.put(x, r + 5, MIL % n, note="Guns: military crate (ammunition)")
    p.put(8002, r + 5, "camping_01_21", note="Guns: mounted deer trophy on the south wall")


GOODS = {"Food": goods_food, "Clothes": goods_clothes, "Services": goods_services, "Hardware": goods_hardware,
         "Gear": goods_gear, "Guns": goods_guns}


def sidewalk(p):
    """Sidewalk x 8004-8005 from the north walk to the south walk, curb on the lot edge, street furniture on the pier
    squares (x 8004, never in front of glass or a door), the south walk along the gun store."""
    p.fill(FX, 11784, FX + 1, SY2 + 2, SIDEWALK, note="sidewalk in front of the stores")
    p.fill(X1, SY2 + 1, FX + 1, SY2 + 2, SIDEWALK, note="south walk along the gun store's end wall")
    for y in range(STALL_Y[0], STALL_Y[-1] + 3):
        if y not in CROSS_Y:
            p.put(FX + 1, y, CURB_COL, note="curb, sidewalk edge to the lot")
    p.put(FX, SY1, BIN, note="sidewalk: bin at the north end")
    p.cells(FX, 11791, BENCH_E, "sidewalk: park bench on the piers between Food and Clothes")
    p.put(FX, 11797, "street_decoration_01_9", note="sidewalk: public mail box", face="E")
    p.put(FX, 11798, NEWS[0], note="sidewalk: newspaper box")
    p.put(FX, 11803, "street_decoration_01_38", note="sidewalk: pay phone", face="E")
    p.put(FX, 11804, BIN, note="sidewalk: bin")
    p.cells(FX, 11809, BENCH_E, "sidewalk: park bench on the piers between Hardware and Gear")
    p.cells(FX, 11815, BENCH_E, "sidewalk: park bench on the piers between Gear and Guns")
    p.put(FX, SY2, NEWS[1], note="sidewalk: newspaper box, south end")
    # south walk: vending corner and the town notice board against the gun store's south wall
    p.put(SX1 + 1, SY2 + 1, "location_shop_accessories_01_17", note="vending machine (snacks), faces S", face="S")
    p.put(SX1 + 2, SY2 + 1, "location_shop_accessories_01_19", note="vending machine (soda), faces S", face="S")
    p.cells(SX1 + 5, SY2 + 1, B.NOTE_S, "town notice board on the gun store's south wall")
    p.put(SX2 - 1, SY2 + 1, BIN, note="south walk: bin")


# ================================================================================================ parking
def parking(p):
    """8 stalls (3 x 5, nose west against the sidewalk curb, wheel stops on the nose column, a line on every stall's
    north row and on the last row of each block) in two blocks either side of the walkway + crosswalk at y
    11798-11799; a 5-wide drive aisle x 8011-8015 from the gate apron, dead-ending at the south plaza (planters at y
    11812); a planted median x 8016 with lamps on pillars between the lot and the square."""
    asphalt(p, LOT_X1, STALL_Y[0], AISLE_X2, 11811, "parking lot + drive aisle")
    asphalt(p, AISLE_X1, 11784, 8028, 11789, "gate apron (cars turn W to the aisle, E to the carport)")
    asphalt(p, G0, 11782, G1, 11783, "gate lane inside the palisade")
    p.fill(LOT_X1, CROSS_Y[0], LOT_X2, CROSS_Y[1], SIDEWALK, note="walkway from the stores to the crosswalk")
    for y in STALL_Y:
        for x in range(LOT_X1, LOT_X2 + 1):
            p.put(x, y, LINE_N, note="stall line (north row of the stall)")
        for k, s in enumerate(WHEEL_STOP_W):
            p.put(LOT_X1, y + k, s, note="wheel stop, nose W (cell %d/3)" % (k + 1))
    for y in (STALL_Y[3] + 2, STALL_Y[-1] + 2):
        for x in range(LOT_X1, LOT_X2 + 1):
            p.put(x, y, LINE_S, note="stall line (last stall of the block, south row)")
    for y in CROSS_Y:
        for x in range(AISLE_X1, AISLE_X2 + 1):
            p.put(x, y, CROSSWALK, note="crosswalk over the drive aisle")
    # north end of the lot: parking sign and planters (generator 1 is on the apron's NW corner)
    p.fill(LOT_X1, 11784, LOT_X2, 11785, SIDEWALK, note="lot north end (sidewalk)")
    p.cells(LOT_X2, 11784, ["location_community_police_01_51", "location_community_police_01_50"],
            "Visitor Parking sign, faces the apron")
    p.put(LOT_X1, 11785, PLANTER, note="planter, lot north end")
    p.put(LOT_X1 + 2, 11785, PLANTER2, note="planter, lot north end")
    # median x 8016: planters, lamps, the crosswalk gap
    p.fill(MEDIAN_X, 11790, MEDIAN_X, 11811, BRICK_FLOOR, note="planted median between the lot and the square")
    lamps = {11792, 11797, 11800, 11807}
    for y in range(11790, 11812):
        if y in CROSS_Y:
            continue
        if y in lamps:
            p.pillar(MEDIAN_X, y, "W", "median, over the lot" + (" (crosswalk)" if y in (11797, 11800) else ""))
        else:
            p.put(MEDIAN_X, y, PLANTER if y % 2 else PLANTER2, note="median planter")
    # the aisle and the stalls end at the HQ walk: planters with 1-wide gaps (people pass, cars do not)
    for x in (LOT_X1 + 1, LOT_X1 + 3, AISLE_X1, AISLE_X1 + 2, AISLE_X2):
        p.put(x, 11812, PLANTER2 if x % 2 else PLANTER, note="planter, south end of the lot (cars stop here)")
    for i, y in enumerate(STALL_Y):
        p.label(LOT_X1 + 2, y + 1, "P%d" % (i + 1))
    p.zone("Parking: 8 stalls + 5-wide aisle", LOT_X1, STALL_Y[0], AISLE_X2, 11811, COL["lot"])
    p.zone("Gate apron (cars)", AISLE_X1, 11784, 8028, 11789, COL["street"])


def north_strip(p):
    """North of the mall (x 7994-8005, y 11784-11785): a walk with planters along the mall's north wall; generator 1
    on the apron's NW corner, W of the gate tower stairs (8014, 11783-11785)."""
    p.fill(SX1, 11784, FX + 1, 11785, SIDEWALK, note="walk along the mall's north end")
    for x in (SX1, SX1 + 3, SX1 + 6, SX1 + 9):
        p.put(x, 11785, PLANTER if x % 2 else PLANTER2, note="planter along the mall's north wall")
    B.pad(p, 1, AISLE_X1, 11784, AISLE_X1 + 2, 11785, (AISLE_X1 + 1, 11784), "S", (AISLE_X1, 11784),
          north=(AISLE_X1, AISLE_X1 + 1, AISLE_X1 + 2), west=((AISLE_X1, 11784), (AISLE_X1, 11785)),
          note="apron NW corner, W of the gate tower stairs")


# ================================================================================================ centre
def centre(p):
    """Planter line y 11790 (cars stop, people pass), the pedestrian gate street, the arrival plaza with the spawn and
    two flower beds, the fire court on the axis, the walk to the HQ, the east walk lamps."""
    p.fill(8017, 11790, 8028, 11812, BRICK_FLOOR, note="square: brick borders and walks")
    p.fill(8018, 11790, 8022, 11811, PAVE, note="gate street + plaza pavers (axis)")
    p.fill(FX, 11812, 8028, 11812, BRICK_FLOOR, note="HQ walk (y 11812)")
    for x in range(8017, 8028, 2):
        p.put(x, 11790, PLANTER if x % 4 == 1 else PLANTER2, note="planter line: cars stop at the apron, people pass")
    p.cells(8017, 11791, B.FLAG, "flag pole, gate street W")
    p.cells(8023, 11791, B.FLAG, "flag pole, gate street E")
    for bx0 in (8017, 8022):
        p.fill(bx0, 11799, bx0 + 1, 11801, BRICK_FLOOR, note="flower bed edging")
        for dx in range(2):
            for dy in range(3):
                mid = dy == 1
                p.put(bx0 + dx, 11799 + dy, "vegetation_ornamental_01_8" if mid else "vegetation_ornamental_01_16",
                      note="flower bed: cone bush" if mid else "flower bed")
    for (x, y) in SPAWNS:
        main = (x, y) == SPAWNS[0]
        p.label(x, y, "SPAWN (main)" if main else "spawn", anchor="spawn" if main else None)
        p.anchor(x, y, "spawn" if main else "spawn %d,%d" % (x, y), "spawn")
    fx, fy = FIRE_AT
    p.fill(fx - 2, fy - 2, fx + 2, fy + 2, BRICK_FLOOR, note="fire court")
    p.campfire(fx, fy, "fire court campfire (square)")
    for x in (fx - 2, fx + 1):
        p.cells(x, fy - 3, B.BENCH["S"], "bench N of the fire, faces S")
        p.cells(x, fy + 3, B.BENCH["N"], "bench S of the fire, faces N")
    for y in (fy - 2, fy + 1):
        p.cells(fx - 3, y, B.BENCH["E"], "bench W of the fire, faces E")
        p.cells(fx + 3, y, B.BENCH["W"], "bench E of the fire, faces W")
    for (x, y) in ((fx - 3, fy - 3), (fx + 3, fy - 3), (fx - 3, fy + 3), (fx + 3, fy + 3)):
        p.put(x, y, PLANTER, note="planter, fire court corner")
    p.pillar(8027, 11791, "W", "east walk, N of the bar terrace")
    p.pillar(8027, 11804, "W", "east walk, between the bar and the clinic")
    p.zone("Gate street + arrival plaza (people only)", 8017, 11790, 8023, 11802, COL["street"])
    p.zone("Fire court", fx - 3, fy - 3, fx + 3, fy + 3, COL["fire"])


# ================================================================================================ east band
def carport(p):
    """Carport 8029-8033 x 11784-11789: 2 bays of 3 rows, open to the apron (W), grey block walls N / E / S,
    tools against the back (E) wall, flat roof; lane x 8034-8035 to the service yard (workers' path)."""
    x1, y1, x2, y2 = 8029, 11784, 8033, 11789
    K = B.GARAGE
    p.fill(x1, y1, x2, y2, G["concrete"], note="carport floor")
    p.fill(x2 + 1, 11783, x2 + 2, 11789, G["gravel"], note="service lane x 8034-8035 (workers' path)")
    for x in range(x1, x2 + 1):
        p.wall_n(x, y1, K["N"], 0, "carport back wall N")
        p.wall_n(x, y2 + 1, K["N"], 0, "carport wall S")
    for y in range(y1, y2 + 1):
        p.wall_w(x2 + 1, y, K["W"], 0, "carport back wall E")
    for y in (y1, y1 + 3, y2 + 1):
        p.put(x1, y, K["SE"], layer="wall", note="carport roof post (open W front)", edge="SE")
    p.put(x2 + 1, y2 + 1, K["SE"], layer="wall", note="carport SE corner post", edge="SE")
    B.roof(p, x1, y1, x2, y2, B.ROOF["carport"], "carport")
    p.cells(x2, y1, [MACH % 23, MACH % 22], "carport workbench on the back wall")
    p.put(x2, y1 + 2, MACH % 35, note="red tool cabinet", face="W")
    for y, n in ((y1 + 3, 45), (y1 + 4, 43), (y1 + 5, 41)):
        p.put(x2, y, MACH % n, note="tyres, stacked", face="W")
    p.ceiling(8031, 11785, "x", "carport bay 1")
    p.ceiling(8031, 11788, "x", "carport bay 2")
    p.label(8030, 11785, "car bay 1")
    p.label(8030, 11788, "car bay 2")
    p.zone("Carport (2 bays, open to the apron)", x1, y1, x2, y2, COL["motor"])


def service_yard(p):
    """B's service yard 8036-8040 x 11784-11788, unchanged: chain-link fence (workers' entrance W at y 11785-11786),
    the mod's incinerator (left free), its stand, the workers' home, firewood and fuel."""
    CH = B.CHAIN
    sx1, sy1, sx2, sy2 = 8036, 11784, 8040, 11788
    p.fill(sx1, sy1, sx2, sy2, G["gravel"], note="service yard ground")
    p.put(sx1, sy1, CH["NW"], layer="wall", note="service yard fence NW corner", edge="NW")
    for x in range(sx1 + 1, sx2 + 1):
        p.wall_n(x, sy1, CH["N"], 0, "service yard fence N")
    for x in range(sx1, sx2 + 1):
        p.wall_n(x, sy2 + 1, CH["N"], 0, "service yard fence S")
    for y in (11787, 11788):
        p.wall_w(sx1, y, CH["W"], 0, "service yard fence W (gap y 11785-11786 = workers' entrance)")
    for y in range(sy1, sy2 + 1):
        p.wall_w(sx2 + 1, y, CH["W"], 0, "service yard fence E")
    p.put(sx2 + 1, sy2 + 1, "fencing_01_43", layer="wall", note="service yard fence SE corner post", edge="SE")
    ix, iy = B.INCINERATOR
    p.label(ix, iy, "INCINERATOR (mod)", anchor="incinerator")
    p.mod(ix, iy, C.P["incinerator"], "incinerator")
    p.reserved.append((ix, iy, "incinerator"))
    p.label(8038, 11786, "stand", anchor="incinerator stand")
    p.anchor(8038, 11786, "incinerator stand", "use")
    p.label(8036, 11787, "workers home w1/w2", anchor="worker home")
    p.anchor(8036, 11787, "worker home")
    p.cells(8040, 11786, C.M["logsS"], "firewood for the incinerator")
    p.put(8040, 11784, C.P["drum"], note="incinerator fuel drum")
    p.put(8040, 11785, C.P["drum"], note="incinerator fuel drum")
    p.zone("Service yard (incinerator, as B)", sx1, sy1, sx2, sy2, COL["service"])


def depot(p):
    """Fuel and firewood depot 8042-8046 x 11784-11792 (gravel, open air; x 8041 = path along the service yard's
    fence); the service lane y 11790-11792 between the carport / service yard and the bar."""
    p.fill(8041, 11784, 8046, 11792, G["gravel"], note="depot yard")
    p.fill(8029, 11790, 8040, 11792, G["gravel"], note="service lane S of the carport (to the depot and the bar back)")
    for (x, y) in ((8044, 11784), (8045, 11784), (8046, 11784), (8045, 11785), (8046, 11785)):
        p.put(x, y, C.P["drum"], note="fuel store: drum")
    p.cells(8042, 11787, ["camping_01_28", "camping_01_29"], "firewood: log stack")
    p.cells(8042, 11788, ["camping_01_30", "camping_01_31"], "firewood: log stack")
    p.cells(8044, 11787, ["camping_01_28", "camping_01_29"], "firewood: log stack")
    p.put(8046, 11787, C.P["pallet"], note="pallet stock")
    p.put(8046, 11788, C.P["pallet"], note="pallet stock")
    for (x, y, n) in ((8042, 11790, 0), (8043, 11790, 2), (8042, 11791, 8)):
        p.put(x, y, MIL % n, note="depot: military crate")
    p.put(8045, 11790, "carpentry_02_104", note="depot: crate")
    p.put(8045, 11791, "carpentry_02_104", note="depot: crate")
    p.put(8029, 11790, MACH % 52, note="tyres, 4 stacked, against the carport S wall")
    p.put(8030, 11790, MACH % 51, note="tyres, 3 stacked")
    p.put(8032, 11790, MACH % 50, note="tyres, stacked")
    p.pillar(8040, 11792, "N", "service lane, against the bar's north wall")
    p.label(8044, 11789, "fuel + firewood depot")
    p.zone("Fuel + firewood depot", 8041, 11784, 8046, 11792, COL["depot"])


def bar(p):
    """Bar "Last Stop" 8029-8040 x 11793-11802 (red wood, flat roof), front door W (y 11798) onto the terrace on the
    east walk, kitchen back door E (y 11794) to the back yard. Inside: piano and jukebox NW, back bar and kitchen
    along the north wall, the bar counter on row 11795 with stools, two booths along the south wall (W), the pool
    table (E) and a high table by the east wall. Back yard 8041-8046: dumpster, bins, crates, staff table, smoker,
    generator 4."""
    x1, y1, x2, y2 = 8029, 11793, 8040, 11802
    p.room(x1, y1, x2, y2, "wood_red", floor=B.FLOOR["bar"], doors=[("W", 11798), ("E", 11794)],
           windows=[("S", 8030), ("S", 8033), ("S", 8036), ("S", 8039), ("W", 11795), ("W", 11801), ("E", 11798),
                    ("E", 11800)], note="bar")
    p.fill(8037, y1, x2, y1 + 1, B.FLOOR["kitchen"], note="bar kitchen floor (tiles)")
    p.put(x1, 11798, B.DOOR["darkW"], layer="wall", note="bar front door")
    p.put(x2 + 1, 11794, B.DOOR["brownW"], layer="wall", note="bar back door (kitchen)")
    B.roof(p, x1, y1, x2, y2, B.ROOF["bar"], "bar")
    p.cells(8029, y1, ["recreational_01_8", "recreational_01_9"], "western piano")
    p.put(8031, y1, "recreational_01_1", note="jukebox, faces S", face="S")
    for i, n in enumerate((29, 30, 30, 31)):
        p.put(8032 + i, y1, "location_restaurant_bar_01_%d" % n, note="back bar", face="S")
    p.put(8036, y1, "appliances_refrigeration_01_22", note="drinks fridge (glass door)")
    p.put(8037, y1, "fixtures_counters_01_37", note="kitchen: steel counter")
    p.put(8037, y1, "appliances_cooking_01_56", note="kitchen: coffee machine on the counter")
    p.put(8038, y1, "fixtures_counters_01_37", note="kitchen: steel counter")
    p.put(8038, y1, "fixtures_sinks_01_5", note="kitchen: sink on the counter")
    p.put(8039, y1, "appliances_cooking_01_21", note="kitchen: industrial stove")
    p.put(8040, y1, "appliances_refrigeration_01_8", note="kitchen: steel fridge")
    for x in range(8032, x2 + 1):
        p.put(x, 11795, "location_restaurant_bar_01_5", note="bar counter (gap at x 8031 lets the barman out)",
              face="S")
    for x in (8034, 8037):
        p.put(x, 11795, "location_restaurant_bar_01_35", note="beer tap on the bar counter")
    for x in range(8032, 8040):
        p.put(x, 11796, "location_restaurant_bar_01_26", note="bar stool")
    for bx in (8030, 8033):
        p.cells(bx, 11800, ["location_restaurant_bar_01_14", "location_restaurant_bar_01_15"], "booth seat, faces S")
        p.cells(bx, 11801, ["furniture_tables_high_01_0", "furniture_tables_high_01_1"], "booth table (dark oak)")
        p.cells(bx, 11802, ["location_restaurant_bar_01_8", "location_restaurant_bar_01_9"], "booth seat, faces N")
    p.cells(8037, 11800, ["recreational_01_2", "recreational_01_3"], "pool table")
    p.put(8040, 11802, "recreational_01_47", note="pool cue stand on the south wall")
    p.put(8040, 11798, "furniture_tables_high_01_6", note="high table by the east window")
    p.put(8040, 11797, "furniture_seating_indoor_02_0", note="chair, faces S (table)", face="S")
    p.put(8040, 11799, "furniture_seating_indoor_02_2", note="chair, faces N (table)", face="N")
    p.ceiling(8036, 11795, "x", "bar, over the counter", kind="bar")
    p.ceiling(8037, 11800, "x", "bar, over the pool table", kind="bar")
    p.ceiling(8032, 11798, "x", "bar, over the aisle from the front door")
    p.lamp(8035, y2 + 1, NEON["S"], "neon OPEN", "S", "bar south facade (seen by the camera)")
    # terrace on the east walk, in front of the door
    p.fill(8026, y1, 8028, y2, B.DECK, note="bar terrace deck")
    F = B.FENCE
    p.put(8026, y1, F["NW"], layer="wall", note="terrace fence NW corner", edge="NW")
    for x in (8027, 8028):
        p.wall_n(x, y1, F["N"], 0, "terrace fence N")
    for x in (8026, 8027, 8028):
        p.wall_n(x, y2 + 1, F["N"], 0, "terrace fence S")
    for y in range(y1 + 1, y2 + 1):
        if y not in (11797, 11798):
            p.wall_w(8026, y, F["W"], 0, "terrace fence W (gap y 11797-11798 = entrance from the east walk)")
    p.cells(8027, 11794, C.M["picnicS"], "terrace picnic table")
    p.cells(8027, 11800, C.M["picnicS"], "terrace picnic table")
    p.label(8035, 11798, "BAR Last Stop")
    p.label(8027, 11797, "terrace")
    p.anchor(x1, 11798, "bar front door (inside)", "use")
    p.anchor(8038, 11794, "bar kitchen", "use")
    p.zone("Bar Last Stop + terrace", 8026, y1, x2, y2, COL["bar"])
    # back yard (E)
    p.fill(x2 + 1, 11793, 8046, 11802, G["gravel"], note="bar back yard")
    p.cells(x2 + 1, 11796, DUMPSTER_E, "dumpster against the bar's east wall")
    p.put(x2 + 1, 11801, BIN, note="bin behind the bar")
    p.put(x2 + 1, 11802, "trashcontainers_01_17", note="green garbage bin behind the bar")
    for (x, y) in ((8043, 11793), (8044, 11793), (8043, 11794)):
        p.put(x, y, "carpentry_02_104", note="bar back yard: crate (bottles)")
    p.put(8044, 11794, C.P["pallet"], note="bar back yard: pallet")
    B.pad(p, 3, 8044, 11797, 8046, 11798, (8045, 11798), "S", (8046, 11797), north=(8044, 8045, 8046),
          west=((8044, 11797), (8044, 11798)), note="bar back yard")
    p.cells(8043, 11800, C.M["picnicS"], "bar back yard: staff table")
    p.put(8046, 11801, "appliances_cooking_01_35", note="bar back yard: charcoal smoker")
    p.zone("Bar back yard", x2 + 1, 11793, 8046, 11802, COL["service"])


def clinic(p):
    """Clinic 8030-8040 x 11805-11812 in white siding, door W (y 11808) onto the east walk (x 8029 paved in front of
    it; the 2-wide gap x 8028-8029 between the HQ and the clinic leads into the barracks alley). Waiting chairs by the
    door, the reception desk facing it, a ward of four beds along the north wall, a treatment corner along the south
    wall, medicine shelves on the east wall; a lit MEDICAL sign on the south wall (seen by the camera)."""
    x1, y1, x2, y2 = 8030, 11805, 8040, 11812
    p.fill(x1 - 1, y1, x1 - 1, y2, BRICK_FLOOR, note="walk in front of the clinic door")
    p.room(x1, y1, x2, y2, "white", floor="floors_interior_tilesandwood_01_16", doors=[("W", 11808)],
           windows=[("S", 8032), ("S", 8035), ("S", 8038), ("W", 11806), ("W", 11811), ("E", 11807), ("E", 11811)],
           note="clinic")
    p.put(x1, 11808, B.DOOR["whiteW"], layer="wall", note="clinic door")
    B.roof(p, x1, y1, x2, y2, B.ROOF["clinic"], "clinic")
    p.lamp(8031, y2 + 1, MED % 55, "lit sign", "S", "MEDICAL sign on the clinic's south wall")
    p.cells(x1, 11805, [MED % 57, MED % 56], "waiting chairs, face E")
    p.cells(x1, 11810, [MED % 57, MED % 56], "waiting chairs, face E")
    p.cells(8032, 11808, ["location_business_office_generic_01_14", "location_business_office_generic_01_13"],
            "reception desk, faces W to the door")
    p.put(8033, 11808, "furniture_seating_indoor_01_48", note="receptionist's chair, faces W to the desk", face="W")
    p.put(x1, 11812, MED % 12, note="organs poster on the W wall")
    for x in (8033, 8035, 8037, 8039):
        p.cells(x, y1, [MED % 17, MED % 16], "ward: medical bed")
    for x in (8034, 8036, 8038):
        p.put(x, y1, MED % 37, note="ward: bedside drawers", face="S")
    p.put(8040, y1, MED % 25, note="ward: IV stand")
    p.put(8040, y1 + 1, MED % 9, note="scales")
    p.put(8036, y1, MED % 29, note="eye test poster on the N wall")
    p.cells(8034, y2, [MED % 74, MED % 75], "exam bed")
    p.put(8036, y2, MED % 51, note="tool trolley, faces N", face="N")
    p.put(8037, y2, MED % 39, note="drawers, face N", face="N")
    for y in (11808, 11809, 11810):
        p.put(x2, y, "furniture_shelving_01_30", note="medicine shelves on the E wall, face W")
    p.ceiling(8032, 11809, "x", "clinic, waiting / reception")
    p.ceiling(8037, 11808, "x", "clinic, ward / treatment")
    p.label(8035, 11809, "CLINIC")
    p.anchor(x1, 11808, "clinic door (inside)", "use")
    p.zone("Clinic", x1, y1, x2, y2, COL["clinic"])


def workshop(p):
    """Workshop 8041-8046 x 11803-11813 on a plank deck: an open-front shed 8042-8045 x 11806-11808 (red wood walls
    N / W / E, posts along the open south edge, flat roof) with a workbench and pegboard, a primitive forge, an anvil,
    a tool cabinet and wall shelves; the deck in front for sawing and stock."""
    p.fill(8041, 11803, 8046, 11813, B.DECK, note="workshop deck")
    K = B.WOOD_RED
    x1, y1, x2, y2 = 8042, 11806, 8045, 11808
    p.put(x1, y1, K["NW"], layer="wall", note="workshop shed NW corner", edge="NW")
    for x in range(x1 + 1, x2 + 1):
        p.wall_n(x, y1, K["N"], 0, "workshop shed back wall")
    for y in range(y1 + 1, y2 + 1):
        p.wall_w(x1, y, K["W"], 0, "workshop shed W wall")
    for y in range(y1, y2 + 1):
        p.wall_w(x2 + 1, y, K["W"], 0, "workshop shed E wall")
    for x in (x1, 8044, x2 + 1):
        p.put(x, y2 + 1, K["SE"], layer="wall", note="workshop shed roof post (open front)", edge="SE")
    B.roof(p, x1, y1, x2, y2, B.ROOF["shed"], "workshop shed")
    p.cells(x1, y1, C.M["workbenchS"], "workshop workbench")
    p.cells(x1, y1, [MACH % 24, MACH % 25], "pegboard over the workbench")
    p.put(8044, y1, "crafted_01_45", note="primitive forge")
    p.put(8045, y1, MACH % 32, note="red tool cabinet", face="S")
    p.put(8044, y1 + 1, "crafted_01_18", note="blacksmith anvil", face="S")
    p.put(x2, y1 + 2, "furniture_shelving_01_30", note="metal wall shelves on the shed's E wall, face W")
    p.ceiling(8043, y1 + 1, "x", "workshop shed")
    p.cells(8042, 11810, [MACH % 16, MACH % 17], "deck workbench")
    p.cells(8044, 11812, ["camping_01_28", "camping_01_29"], "log stack")
    p.cells(8044, 11813, ["camping_01_30", "camping_01_31"], "log stack")
    p.put(8046, 11810, C.P["pallet"], note="pallet stock")
    p.put(8046, 11811, C.P["pallet"], note="pallet stock")
    p.put(8041, 11811, C.P["barrel"], note="rain collector barrel")
    p.put(8041, 11812, MIL % 15, note="dark green barrel")
    p.put(8041, 11813, C.P["drum"], note="metal drum")
    p.put(8042, 11813, "carpentry_02_104", note="crate")
    p.pillar(8046, 11813, "W", "workshop deck")
    p.label(8044, 11810, "workshop")
    p.zone("Workshop (open shed + deck)", 8041, 11803, 8046, 11813, COL["workshop"])


def barracks(p):
    """Barracks 8030-8040 x 11815-11823 in grey prefab panels, door W (y 11819) onto the alley by the HQ. Ten bunk
    beds (20 sleeping places) along the north and south walls with a military locker between each pair, two mess
    tables in the middle, a water dispenser and footlockers by the door."""
    x1, y1, x2, y2 = 8030, 11815, 8040, 11823
    p.fill(8028, 11813, 8029, 11823, G["gravel"], note="alley between the HQ and the barracks")
    p.room(x1, y1, x2, y2, "prefab", floor="floors_interior_tilesandwood_01_41", doors=[("W", 11819)],
           windows=[("S", 8032), ("S", 8035), ("S", 8038), ("E", 11817), ("E", 11821), ("W", 11816), ("W", 11822)],
           note="barracks")
    p.put(x1, 11819, B.DOOR["metalW"], layer="wall", note="barracks door")
    B.roof(p, x1, y1, x2, y2, B.ROOF["barracks"], "barracks")
    for x in (8031, 8033, 8035, 8037, 8039):
        p.cells(x, y1, B.BUNK_S, "bunk beds (N row)")
        p.cells(x, y2 - 1, B.BUNK_S, "bunk beds (S row)")
    for x in (8030, 8032, 8034, 8036, 8038, 8040):
        p.put(x, y1, MIL % 22, note="military locker, faces S", face="S")
    for x in (8032, 8034, 8036, 8038):
        p.put(x, y2, MIL % 30, note="military locker, faces N", face="N")
    for tx in (8034, 8037):
        p.cells(tx, 11818, ["furniture_tables_high_01_3", "furniture_tables_high_01_2"], "mess table")
        for y in (11818, 11819):
            p.put(tx - 1, y, "furniture_seating_indoor_02_1", note="chair, faces E (table)", face="E")
            p.put(tx + 1, y, "furniture_seating_indoor_02_3", note="chair, faces W (table)", face="W")
    p.put(x1, 11818, "location_business_office_generic_01_48", note="water dispenser by the door, faces E", face="E")
    p.put(x1, y2, MIL % 0, note="footlocker crate")
    p.put(x2, 11819, MIL % 2, note="footlocker crate")
    p.put(x2, 11820, MIL % 0, note="footlocker crate")
    p.ceiling(8035, 11817, "x", "barracks, N aisle")
    p.ceiling(8035, 11821, "x", "barracks, S aisle")
    p.label(8035, 11820, "BARRACKS")
    p.anchor(x1, 11819, "barracks door (inside)", "use")
    p.zone("Barracks (20 bunks)", x1, y1, x2, y2, COL["barracks"])


def drill_yard(p):
    """Drill yard 8041-8046 x 11814-11823 E of the barracks: targets along the north edge, a sandbag firing line,
    a flag pole, footlockers, generator 5 in the SE corner."""
    p.fill(8041, 11814, 8046, 11823, G["dirt"], note="drill yard")
    for x in range(8041, 8047):
        p.wall_n(x, 11815, B.PLANK["N"], 0, "range backstop (plank fence) behind the targets, from the barracks NE corner")
    for x, n in ((8042, 68), (8044, 69), (8046, 68)):
        p.put(x, 11815, MIL % n, note="target on the backstop, faces S")
    for x in range(8042, 8047):
        p.wall_n(x, 11819, B.SAND["N"], 0, "sandbag firing line")
    B.pad(p, 4, 8044, 11822, 8046, 11823, (8045, 11823), "S", (8046, 11822), north=(8044, 8045, 8046),
          west=((8044, 11822), (8044, 11823)), note="drill yard, SE corner")
    p.cells(8041, 11822, B.FLAG, "flag pole, drill yard")
    p.put(8042, 11823, MIL % 8, note="footlocker crate")
    p.put(8042, 11822, MIL % 10, note="footlocker crate")
    p.pillar(8041, 11820, "E", "drill yard")
    p.label(8044, 11817, "drill yard")
    p.zone("Drill yard", 8041, 11814, 8046, 11823, COL["barracks"])


BED_FRAME = "location_community_park_01_%d"
SOIL = ["blends_natural_01_80", "blends_natural_01_85", "blends_natural_01_86", "blends_natural_01_87"]


def raised_bed(p, x1, y1, x2, y2, crops, note):
    """Raised bed x1..x2, y1..y2: soil, crops (one kind per row), plank frame per the R7 recipe."""
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            p.fill(x, y, x, y, SOIL[(x * 3 + y) % 4], note=note + ": soil")
            a, b, what = crops[(y - y1) % len(crops)]
            p.put(x, y, "vegetation_farming_01_%d" % (a if (x + y) % 2 else b), note="%s: %s" % (note, what))
    p.put(x1 - 1, y1 - 1, BED_FRAME % 25, note=note + ": frame corner")
    for x in range(x1, x2):
        p.put(x, y1 - 1, BED_FRAME % 28, note=note + ": frame")
        p.put(x, y2, BED_FRAME % 28, note=note + ": frame")
    p.put(x2, y1 - 1, BED_FRAME % 27, note=note + ": frame end")
    for y in range(y1, y2):
        p.put(x1 - 1, y, BED_FRAME % 29, note=note + ": frame")
        p.put(x2, y, BED_FRAME % 29, note=note + ": frame")
    p.put(x1 - 1, y2, BED_FRAME % 26, note=note + ": frame end")
    p.put(x2, y2, BED_FRAME % 24, note=note + ": frame corner")


def garden(p):
    """Garden 8029-8044 x 11825-11833 in the SE corner: four raised beds (R7 recipe) on stone paths, a scarecrow,
    composters and rain barrels, a water pump, a bench; low wooden fence with a gate W (y 11829) to the caravan
    rest; the t4 stairs (x 8046) and the ring lanes stay clear."""
    x1, y1, x2, y2 = 8029, 11825, 8044, 11833
    p.fill(x1, y1, x2, y2, PATH_STONE, note="garden paths")
    raised_bed(p, 8031, 11827, 8036, 11828, [(69, 70, "tomatoes"), (45, 46, "potatoes")], "bed A")
    raised_bed(p, 8031, 11831, 8036, 11832, [(22, 23, "cabbages"), (94, 95, "kale")], "bed B")
    raised_bed(p, 8039, 11827, 8043, 11828, [(78, 79, "corn"), (85, 86, "soybeans")], "bed C")
    raised_bed(p, 8039, 11831, 8043, 11832, [(37, 38, "carrots"), (125, 126, "onions")], "bed D")
    p.drop_entries(lambda e: (e["x"], e["y"]) == (8034, 11827) and e["sprite"].startswith("vegetation_farming"))
    p.put(8034, 11827, "location_farm_accesories_01_36", note="scarecrow in bed A")
    F = B.FENCE
    p.put(x1, y1, F["NW"], layer="wall", note="garden fence NW corner", edge="NW")
    for x in range(x1 + 1, x2 + 1):
        p.wall_n(x, y1, F["N"], 0, "garden fence N")
    for x in range(x1, x2 + 1):
        p.wall_n(x, y2 + 1, F["N"], 0, "garden fence S")
    for y in range(y1 + 1, y2 + 1):
        if y != 11829:
            p.wall_w(x1, y, F["W"], 0, "garden fence W (gate at y 11829)")
    for y in range(y1, y2 + 1):
        p.wall_w(x2 + 1, y, F["W"], 0, "garden fence E")
    p.put(x2 + 1, y2 + 1, F["SE"], layer="wall", note="garden fence SE post", edge="SE")
    p.put(x1, 11829, "fixtures_doors_fences_01_4", layer="wall", note="garden gate (wooden, opens W)")
    p.put(x2, y1, "carpentry_02_116", note="composter")
    p.put(x2, y1 + 1, "carpentry_02_117", note="composter")
    p.put(x2, 11829, "camping_01_64", note="water pump (infinite water: gameplay item, owner decides)")
    p.put(x2, 11830, "boulders_10", note="stone by the pump")
    p.put(x2, y2, "carpentry_02_126", note="rain collector barrel")
    p.put(x1, y2, "carpentry_02_126", note="rain collector barrel")
    p.cells(8031, y2, BENCH_N, "garden bench, faces the beds")
    p.pillar(8028, 11826, "E", "garden gate / caravan rest")
    p.label(8037, 11829, "garden")
    p.zone("Garden (4 raised beds)", x1, y1, x2, y2, COL["garden"])


# ================================================================================================ south
def caravan_rest(p):
    """Caravan rest 8013-8028 x 11820-11834 behind the HQ, symmetric about the axis x 8020: a cookout strip along the
    HQ's back wall (two picnic tables with a bin each, a propane grill on the axis), campfire 2 in a dirt ring with
    four log seats, three big tents in a row along the south edge (equal 1-square gaps) opening north to the fire,
    lamps in the tent gaps; paths from the picnic park (W, y 11828) and to the garden gate (E, y 11829)."""
    fx, fy = CARAVAN_FIRE
    p.fill(8013, 11820, 8027, 11820, BRICK_FLOOR, note="HQ back walk")
    p.fill(8013, 11828, fx - 4, 11828, G["gravel"], note="path from the picnic park to the fire ring")
    p.fill(fx + 4, 11829, 8028, 11829, G["gravel"], note="path from the fire ring to the garden gate")
    p.fill(fx - 3, fy - 3, fx + 3, fy + 3, G["dirt"], note="caravan rest: campfire ring ground")
    p.campfire(fx, fy, "caravan rest campfire")
    p.cells(fx - 1, fy - 2, C.M["logsE"], "log seat N of the fire")
    p.cells(fx, fy + 2, C.M["logsE"], "log seat S of the fire")
    p.cells(fx - 2, fy - 1, C.M["logsS"], "log seat W of the fire")
    p.cells(fx + 2, fy, C.M["logsS"], "log seat E of the fire")
    for tx in (8014, 8019, 8024):
        p.cells(tx, 11832, C.M["tentN"], "caravan tent (row of 3, opens N to the fire)")
    for x in (8018, 8023):
        p.pillar(x, 11833, "N", "caravan rest, in the gap between the tents")
    for tx, bx in ((8015, 8014), (8024, 8026)):
        p.cells(tx, 11822, C.M["picnicS"], "cookout picnic table behind the HQ")
        p.put(bx, 11822, BIN, note="bin beside the picnic table")
    p.put(fx, 11822, "appliances_cooking_01_44", note="propane grill between the picnic tables", face="S")
    p.label(fx, 11825, "caravan rest")
    p.zone("Caravan rest (cookout, campfire 2, tents)", 8013, 11821, 8028, 11834, COL["rest"])


def south_plaza(p):
    """Plaza 8006-8012 x 11813-11823 at the south end of the lot, in front of stores 5-6: picnic tables, sale signs,
    a bin, generator 5 by the HQ's west wall."""
    p.fill(LOT_X1, 11813, 8012, SY2 + 2, BRICK_FLOOR, note="south plaza")
    p.cells(8007, 11814, C.M["picnicS"], "south plaza picnic table")
    p.cells(8007, 11817, C.M["picnicS"], "south plaza picnic table")
    p.put(LOT_X1, 11813, "location_shop_generic_01_70", note="SALE sign (floor stand), faces E")
    p.put(LOT_X1, 11820, "location_shop_greenes_01_45", note="99 cent sale sign (floor stand), faces E")
    p.put(8009, 11816, BIN, note="bin between the picnic tables")
    B.pad(p, 5, 8010, 11820, 8012, 11821, (8011, 11821), "S", (8012, 11820), north=(8010, 8011, 8012),
          west=((8010, 11820), (8010, 11821)), note="south plaza, by the HQ's W wall")
    p.zone("South plaza", LOT_X1, 11813, 8012, SY2 + 2, COL["plaza"])


def sw_park(p):
    """Picnic park 7994-8012 x 11824-11834 in the SW corner: a pavilion 8000-8005 x 11826-11829 (dark green roof on
    six posts, two picnic tables, a light) inside a brick path ring, spokes north to the south walk, south through the
    hedge to the ring lane and east to the caravan rest's fire; benches facing the pavilion with bins beside them, a
    grill W of it, planters at the north spoke, bush groups in the four lawn corners; a low hedge along the west and
    south edges. The t3 stairs (7993-7995 x 11837) and the ring lanes stay clear."""
    p.fill(SX1, SY2 + 3, 8012, 11834, G["grass2"], note="picnic park lawn")
    x1, y1, x2, y2 = 8000, 11826, 8005, 11829
    p.fill(x1 - 1, y1 - 1, x2 + 1, y2 + 1, BRICK_FLOOR, note="brick path ring round the pavilion")
    p.fill(8002, SY2 + 3, 8003, y1 - 1, BRICK_FLOOR, note="park spoke N (to the south walk)")
    p.fill(8002, y2 + 1, 8003, 11834, BRICK_FLOOR, note="park spoke S (through the hedge to the ring lane)")
    p.fill(x2 + 2, 11828, 8012, 11828, BRICK_FLOOR, note="park spoke E (to the caravan rest)")
    p.fill(x1, y1, x2, y2, B.DECK, note="pavilion deck")
    B.roof(p, x1, y1, x2, y2, B.ROOF["barracks"], "pavilion (dark green, as the barracks)")
    for (x, y) in ((x1, y1), (8003, y1), (x2 + 1, y1), (x1, y2 + 1), (8003, y2 + 1), (x2 + 1, y2 + 1)):
        p.put(x, y, WOOD_POST, layer="wall", note="pavilion roof post", edge="SE")
    p.cells(8000, 11827, C.M["picnicS"], "pavilion picnic table")
    p.cells(8004, 11827, C.M["picnicS"], "pavilion picnic table")
    p.ceiling(8003, 11828, "x", "pavilion")
    for bx, binx in ((8000, 7999), (8004, 8006)):
        p.cells(bx, y2 + 2, BENCH_N, "park bench S of the pavilion, faces it")
        p.put(binx, y2 + 2, BIN, note="bin beside the bench")
    p.put(x1 - 2, 11828, "appliances_cooking_01_35", note="charcoal grill W of the pavilion")
    p.put(x1 - 2, 11827, BIN, note="bin beside the grill")
    for x in (8001, 8004):
        p.put(x, SY2 + 3, PLANTER, note="planter at the north spoke")
    for (bx, by) in ((7995, 11825), (7995, 11831), (8009, 11825), (8009, 11831)):
        for dx in (0, 1):
            for dy in (0, 1):
                p.put(bx + dx, by + dy, BUSH, note="bush group in the lawn corner")
    for y in range(SY2 + 3, 11834):
        p.put(SX1, y, HEDGE["E"], note="low hedge along the park's west edge")
    for x in range(SX1, 8013):
        if x not in (8002, 8003):
            p.put(x, 11834, HEDGE["S"], note="low hedge along the park's south edge (gap = spoke S)")
    p.pillar(x2 + 2, 11827, "W", "picnic park, at the east spoke")
    p.label(8003, 11830, "pavilion")
    p.zone("Picnic park + pavilion", SX1, SY2 + 3, 8012, 11834, COL["park"])


def back_alley(p):
    """Back alley x 7992-7993: dumpsters and bins against the mall's back wall (x 7993), generator 2, the walking
    lane x 7992 kept free (t1 stairs foot 7992,11786)."""
    for y in (11792, 11810):
        p.cells(7993, y, DUMPSTER_E, "dumpster behind the mall")
    for y in (11789, 11797, 11815, 11819):
        p.put(7993, y, BIN if y % 2 else "trashcontainers_01_17", note="bin behind the mall")
    B.pad(p, 2, 7993, 11802, 7993, 11804, (7993, 11803), "W", (7993, 11802), north=(7993,), note="back alley")
    p.zone("Back alley (service)", X1, SY1, X1 + 1, 11834, COL["service"])


# ================================================================================================ build
def check_reserved(p, store):
    """Every mod square stays free of containers and solid objects (floors, walls and labels are fine), and every
    walk-up square of a shop counter is free of solid objects."""
    out = []
    at = {}
    for e in p.d["entries"]:
        at.setdefault((e["x"], e["y"], e.get("z", 0)), []).append(e)
    for (x, y, what) in p.reserved:
        for e in at.get((x, y, 0), []):
            if e.get("layer") in ("floor", "wall"):
                continue
            pr = store.tiledefs.get(e["sprite"])
            if any(k in pr for k in ("container", "solid", "solidtrans", "BlocksPlacement")):
                out.append("reserved %s at %d,%d holds %s" % (what, x, y, e["sprite"]))
    for a in p.reach:
        if a["name"].startswith("use shop"):
            for e in at.get((a["x"], a["y"], 0), []):
                pr = store.tiledefs.get(e["sprite"])
                if e.get("layer") != "floor" and any(k in pr for k in ("solid", "solidtrans", "BlocksPlacement")):
                    out.append("walk-up %s holds %s" % (a["name"], e["sprite"]))
    return out


def build(sprites):
    p = PlanA("SafeTown A - Strip mall 56 (all shops in one row, facing E)",
              "Concept A on the 56 shell: B's palisade, towers and gate grown to OutpostSize 56 (interior 7992-8047 "
              "x 11782-11837, gate unchanged at 8017-8021). All 18 shops in one strip mall of 6 stores on the west "
              "side, storefronts facing east over a sidewalk and an 8-stall parking lot reached straight from the "
              "gate; each store has its 3 counters with walk-ups, shelving and three dressed mannequins in its display "
              "window. Centre: arrival plaza, fire court, B's HQ. East: carport, B's service yard, fuel depot, bar "
              "Last Stop, clinic, workshop, barracks + drill yard, garden. South: caravan rest, plaza, picnic park. "
              "Mod key points in mod_anchors; reach anchors in anchors; mannequin outfits in mannequins.",
              (7980, 11768, 8058, 11846))
    p.store = sprites
    nf, ne = len(p.d["fills"]), len(p.d["entries"])
    p.terrain(clear=[(7986, 11780, 8053, 11843)])
    p.context_fills, p.context_entries = p.d["fills"][nf:], p.d["entries"][ne:]
    del p.d["fills"][nf:], p.d["entries"][ne:]
    clear_rects(p)
    ground(p)
    B.perimeter(p)
    gate(p)
    parking(p)
    north_strip(p)
    strip_shell(p)
    for (name, ids), r in zip(STORES, UNIT_Y):
        store_unit(p, name, ids, r)
    sidewalk(p)
    centre(p)
    B.hq(p, sprites)
    carport(p)
    service_yard(p)
    depot(p)
    bar(p)
    clinic(p)
    workshop(p)
    barracks(p)
    drill_yard(p)
    garden(p)
    caravan_rest(p)
    south_plaza(p)
    sw_park(p)
    back_alley(p)
    B.glaze(p)
    shops = []
    for (name, ids), r in zip(STORES, UNIT_Y):
        for i, n in enumerate(ids):
            shops.append({"id": B.SHOP_IDS[n], "crate": {"x": CX, "y": r + 1 + i, "z": 0, "facing": "E"},
                          "stall": name})
    shops.sort(key=lambda s: [k for k, v in B.SHOP_IDS.items() if v == s["id"]][0])
    p.reserved.append((B.LOCKER[0], B.LOCKER[1], "lockers terminal"))
    p.config = {"OutpostX": OX, "OutpostY": OY, "OutpostZ": 0, "OutpostSize": S, "GateWidth": 5,
                "ZoneX1": OX - 15, "ZoneY1": OY - 18, "ZoneX2": OX + S + 15, "ZoneY2": OY + S + 15,
                "ZoneNote": "proposed NonPvp zone for the 56 shell (today 7983..8057 x 11764..11841); the mod's zone, "
                            "patrol, protectArea and workers.area must follow",
                "IncineratorX": B.INCINERATOR[0], "IncineratorY": B.INCINERATOR[1], "IncineratorZ": 0,
                "WorkerHomeX": 8036, "WorkerHomeY": 11787, "WorkerHomeZ": 0,
                "LockerX": B.LOCKER[0], "LockerY": B.LOCKER[1], "LockerZ": 0, "LockerFacing": "N",
                "GuardCount": 6, "Towers": True, "PatrolCount": 4,
                "live_shops": shops}
    p.d["power"] = p.power
    p.d["anchors"] = p.reach
    p.d["mannequins"] = p.mannequins
    return p


def main():
    sprites = SpriteStore()
    p = build(sprites)
    probs = p.lint(sprites) + check_reserved(p, sprites)
    path = os.path.join(HERE, "stripmall.json")
    p.save(path)
    pv = copy.deepcopy(p.d)
    pv["name"] = p.d["name"] + " - PREVIEW with mod objects (render only, never apply)"
    pv["fills"] = copy.deepcopy(p.context_fills) + pv["fills"]
    pv["entries"] = copy.deepcopy(p.context_entries) + pv["entries"] + copy.deepcopy(p.preview)
    ppath = os.path.join(HERE, "stripmall_preview.json")
    L.validate(pv, ppath)
    L.save(pv, ppath)
    print("%d entries, %d fills, %d zones, %d labels, %d anchors, %d mannequins, %d generators, %d mod objects "
          "(preview) -> %s" % (len(p.d["entries"]), len(p.d["fills"]), len(p.d["zones"]), len(p.d["labels"]),
                               len(p.reach), len(p.mannequins), len(p.power["generators"]), len(p.preview), path))
    for pr in probs:
        print("  CHECK", pr)


if __name__ == "__main__":
    main()
