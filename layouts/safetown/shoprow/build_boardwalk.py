"""SafeTown shop row, concept B: "Main street with a boardwalk" on the 56 shell.

    .venv\\Scripts\\python layouts\\safetown\\shoprow\\build_boardwalk.py     # writes boardwalk.json + boardwalk_preview.json
    .venv\\Scripts\\python lint.py layouts\\safetown\\shoprow\\boardwalk.json

The owner's brief (2026-12-21): every shop in ONE row on the west side ("side 1"), shop fronts facing east toward the
square and the default camera; every other building and the garden on the east side ("side 2"); a marked car park
right inside the gate; vanilla objects only; a dressed mannequin per shop. The owner then allowed a bigger yard:
OutpostX 7992, OutpostY 11782, OutpostSize 56 (interior 7992-8047 x 11782-11837). The gate stays at x 8017-8021
(gateStart = floor((56 - 5) / 2) = 25), so the gate towers, the gate lane and everything outside the gate are B's.

Zoning, west to east:
- back lane x 7992-7993 (dumpsters, bins; generator 2 in the alley behind Hardware / Food);
- six separate 12 x 7 shop buildings x 7994-8005, rows 11786 + 8k (1-row alleys between), each in its own wall
  family: a 3-deep stock room (back door to the lane) and a 9-deep sales room with back shelves, the counter line
  (3 mod crates facing E with the till north of them), walk-up squares, two display islands, wall shelving, and the
  display window with 3 mannequins on stands. Storefront glass, a glass door, a canvas awning over the glass and the
  door, and on level 1 a raised sign panel with the shop sign on the east facade (x 8006), the side the default
  camera sees;
- one continuous open boardwalk x 8006-8008 along all six fronts: plank deck, the awnings over the storefront squares
  (glass, doors and window mannequins stay visible to the camera), a wall lamp on every north pier, and on the deck
  edge lamps on posts at every alley mouth, a bench per front facing the square, newspaper boxes and bins;
- the arrival plaza (spawns, map, notice board, flag) between the boardwalk and the gate street, the gate street, the
  square with the fire court and two flower beds in front of the boardwalk, the HQ (B's log cabin, unchanged) and
  south of it a public park (pavilion, caravan rest with its campfire and tents, lawn, bird bath) so all six fronts
  face open public space;
- east of the gate: the vehicle area (B's 3-bay carport and service yard + incinerator, unchanged; a 5-wide aisle
  straight off the gate street; 7 marked stalls with wheel stops, a curb, a sidewalk with lamps, a hedge margin and a
  planted island at the gate street; fuel depot) and the east band:
  bar "Last Stop" (front door W onto the square), the workshop (open shed + yard, opening W), the barracks and the
  clinic (doors W onto the east alley), and the garden in the SE block. The guards' path is x 8047 along the east
  palisade, the t4 stairs x 8046 y 11834-11836.

Like B: two files are written. boardwalk.json places NO container or solid object on the mod's reserved squares
(18 shop crates, the lockers terminal, the incinerator); boardwalk_preview.json adds the real ground round the site
and what the mod puts on those squares, for renders only. "mannequins" lists the 18 window mannequins with the
outfit each should wear (dressing them is a later mod change: vanilla gives a shop mannequin a random outfit).
"""
import copy
import math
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

# ================================================================================================ the 56 shell
B.OX, B.OY, B.S = 7992, 11782, 56          # B's perimeter() reads these module globals at call time
OX, OY, S = B.OX, B.OY, B.S
X1, Y1, X2, Y2 = OX, OY, OX + S - 1, OY + S - 1      # interior 7992-8047 x 11782-11837
GATE, AXIS = B.GATE, B.AXIS
assert OX + (S - 5) // 2 == GATE[0] == 8017

PAVE, BRICK, DECK = B.PAVE, B.BRICK, B.DECK
G = C.G
PILLAR, FLOOD = B.PILLAR, B.FLOOD
PLANTER, PLANTER2, BIN, BENCH, FLAG = B.PLANTER, B.PLANTER2, B.BIN, B.BENCH, B.FLAG
DOOR, MED, MIL = B.DOOR, B.MED, B.MIL
COL = dict(B.COL, shop="#ff7a45", boardwalk="#d6a35c", park="#86efac", garden="#a3e635", lot="#94a3b8")
PARK_BENCH = {"N": ["furniture_seating_outdoor_01_4", "furniture_seating_outdoor_01_5"],      # Park Bench
              "E": ["furniture_seating_outdoor_01_3", "furniture_seating_outdoor_01_2"],
              "S": ["furniture_seating_outdoor_01_0", "furniture_seating_outdoor_01_1"],
              "W": ["furniture_seating_outdoor_01_7", "furniture_seating_outdoor_01_6"]}
ASPHALT = ["blends_street_01_96", "blends_street_01_101", "blends_street_01_102", "blends_street_01_103"]
SIDEWALK = "floors_exterior_tilesandstone_01_4"     # R1 sidewalk
STONE_PATH = "floors_exterior_tilesandstone_01_0"   # R7 garden path
MANNEQUIN_SPRITES = {"location_shop_mall_01_%d" % i for i in list(range(64, 71)) + list(range(72, 79))}
STAND = "location_shop_mall_01_64"                  # white Mannequin Stand (low table block, the mannequin on top)
PLANTBED = "vegetation_indoor_01_8"                 # Raised Plantbed: closes each display window (R3)

# ================================================================================================ the shop row
STORE_X1, STORE_X2 = 7994, 8005          # 12 deep: stock room 7994-7996, sales room 7997-8005
PART_X = 7997                            # partition (WallW) between stock room and sales room, door on row r+3
FACADE_X = 8006                          # storefront wall (WallW on x 8006): the camera sees its east face
ROW0, PITCH = 11786, 8                   # shop k: rows ROW0 + 8k .. +6, 1-row alleys between
SHELF_X, CLERK_X, COUNTER_X, WALKUP_X, ISLAND_X, WINDOW_X = 7997, 7998, 7999, 8000, 8002, 8005
DECK_X1, DECK_X2 = 8006, 8008            # boardwalk deck: x 8006 under the awnings, 8007 walking lane, 8008 the edge
WALK_Y1, WALK_Y2 = 11785, 11833          # deck rows (one row past the end fronts)
# One small canvas awning per shop over its windows and door (z0, E-facing canopy art covers its own square, as B's
# market stalls). The small fabric canopies are used on purpose: the big / domed ones (B's CANOPY 85 / 101 / 161) hang
# so low in front of the glass that the camera sees only the legs of the window mannequins (render check 2026-12-21).
# A porch roof on level 1 was tried first and hid every storefront from the default camera.
AWNING = {"Guns": "walls_decoration_01_113", "Gear": "walls_decoration_01_115", "Hardware": "walls_decoration_01_71",
          "Food": "walls_decoration_01_123", "Clothes": "walls_decoration_01_69", "Services": "walls_decoration_01_121"}
PANEL = {"Food": "walls_exterior_wooden_01_24"}    # raised sign panel when not the kit wall: dark planks behind the pale letters

# shop theme, crate ids (north to south = rows r+2, r+3, r+4), building family, storefront, parapet, wall lamp
STORES = [
    dict(theme="Guns", shops=(1, 6, 7), roof="roofs_05_54", floor="floors_interior_tilesandwood_01_31",
         kit=dict(N="walls_commercial_03_33", W="walls_commercial_03_32", NW="walls_commercial_03_34",
                  SE="walls_commercial_03_35", doorN="walls_commercial_03_43", doorW="walls_commercial_03_42",
                  winN="walls_commercial_03_41", winW="walls_commercial_03_40"),
         glass="walls_commercial_01_40", frame="walls_commercial_01_42", door="fixtures_doors_01_52",
         parapet=("walls_exterior_house_low_01_56", "walls_exterior_house_low_01_59"), lamp="lighting_outdoor_01_33",
         back_door=DOOR["metalW"]),
    dict(theme="Gear", shops=(8, 14, 5), roof="roofs_05_22", floor="floors_interior_tilesandwood_01_41",
         kit=dict(N="walls_exterior_house_02_97", W="walls_exterior_house_02_96", NW="walls_exterior_house_02_98",
                  SE="walls_exterior_house_02_99", doorN="walls_exterior_house_02_107",
                  doorW="walls_exterior_house_02_106", winN="walls_exterior_house_02_105",
                  winW="walls_exterior_house_02_104"),
         glass="walls_commercial_01_0", frame="walls_commercial_01_8", door="fixtures_doors_01_28",
         parapet=("walls_exterior_house_low_01_128", "walls_exterior_house_low_01_131"), lamp="lighting_outdoor_01_27",
         back_door=DOOR["brownW"]),
    dict(theme="Hardware", shops=(4, 10, 11), roof="roofs_01_54", floor="floors_interior_tilesandwood_01_14",
         kit=dict(N="walls_exterior_house_02_65", W="walls_exterior_house_02_64", NW="walls_exterior_house_02_66",
                  SE="walls_exterior_house_02_67", doorN="walls_exterior_house_02_75",
                  doorW="walls_exterior_house_02_74", winN="walls_exterior_house_02_73",
                  winW="walls_exterior_house_02_72"),
         glass="walls_commercial_01_32", frame="walls_commercial_01_42", door="fixtures_doors_01_48",
         parapet=("walls_exterior_house_low_01_104", "walls_exterior_house_low_01_107"), lamp="lighting_outdoor_01_25",
         back_door=DOOR["metalW"]),
    dict(theme="Food", shops=(3, 9, 15), roof="roofs_03_54", floor="floors_interior_tilesandwood_01_11",
         kit=dict(N="walls_exterior_house_02_81", W="walls_exterior_house_02_80", NW="walls_exterior_house_02_82",
                  SE="walls_exterior_house_02_83", doorN="walls_exterior_house_02_91",
                  doorW="walls_exterior_house_02_90", winN="walls_exterior_house_02_89",
                  winW="walls_exterior_house_02_88"),
         glass="walls_commercial_01_64", frame="walls_commercial_01_74", door="fixtures_doors_01_36",
         parapet=("walls_exterior_house_low_01_84", "walls_exterior_house_low_01_87"), lamp="lighting_outdoor_01_35",
         back_door=DOOR["brownW"]),
    dict(theme="Clothes", shops=(12, 13, 18), roof="roofs_04_54", floor="floors_interior_carpet_01_3",
         kit=dict(N="walls_exterior_house_02_33", W="walls_exterior_house_02_32", NW="walls_exterior_house_02_34",
                  SE="walls_exterior_house_02_35", doorN="walls_exterior_house_02_43",
                  doorW="walls_exterior_house_02_42", winN="walls_exterior_house_02_41",
                  winW="walls_exterior_house_02_40"),
         glass="walls_commercial_01_16", frame="walls_commercial_01_26", door="fixtures_doors_01_48",
         parapet=("walls_exterior_house_low_01_60", "walls_exterior_house_low_01_63"), lamp="lighting_outdoor_01_35",
         back_door=DOOR["brownW"]),
    dict(theme="Services", shops=(2, 16, 17), roof="roofs_01_22", floor="location_shop_mall_01_23",
         kit=dict(N="walls_exterior_house_01_1", W="walls_exterior_house_01_0", NW="walls_exterior_house_01_2",
                  SE="walls_exterior_house_01_3", doorN="walls_exterior_house_01_11",
                  doorW="walls_exterior_house_01_10", winN="walls_exterior_house_01_9",
                  winW="walls_exterior_house_01_8"),
         glass="walls_commercial_01_96", frame="walls_commercial_01_106", door="fixtures_doors_01_44",
         parapet=("walls_exterior_house_low_01_8", "walls_exterior_house_low_01_11"), lamp="lighting_outdoor_01_33",
         back_door=DOOR["whiteW"]),
]
SHOP_IDS, MOD_COUNTER = B.SHOP_IDS, B.MOD_COUNTER

# window mannequins: (sprite, script) per shop id. Sprite -> script and facing from the game code (docs/vanilla-refs.md
# section 3): _65-67 FemaleWhite01-03, _68-70 MaleWhite01-03, _73-75 FemaleBlack01-03, _76-78 MaleBlack01-03; pose 02
# (_66 / _69 / _74 / _77) faces S, the others SE (toward the boardwalk and the camera), so only those are used.
MANNEQUIN = {
    "firearms": ("location_shop_mall_01_68", "MaleWhite01"), "ammo": ("location_shop_mall_01_76", "MaleBlack01"),
    "gunparts": ("location_shop_mall_01_67", "FemaleWhite03"), "melee": ("location_shop_mall_01_70", "MaleWhite03"),
    "armor": ("location_shop_mall_01_75", "FemaleBlack03"), "bags": ("location_shop_mall_01_65", "FemaleWhite01"),
    "tools": ("location_shop_mall_01_78", "MaleBlack03"), "building": ("location_shop_mall_01_68", "MaleWhite01"),
    "electronics": ("location_shop_mall_01_73", "FemaleBlack01"), "food": ("location_shop_mall_01_67", "FemaleWhite03"),
    "kitchen": ("location_shop_mall_01_76", "MaleBlack01"), "outdoors": ("location_shop_mall_01_70", "MaleWhite03"),
    "clothing": ("location_shop_mall_01_68", "MaleWhite01"), "accessories": ("location_shop_mall_01_65", "FemaleWhite01"),
    "misc": ("location_shop_mall_01_73", "FemaleBlack01"), "medical": ("location_shop_mall_01_75", "FemaleBlack03"),
    "books": ("location_shop_mall_01_76", "MaleBlack01"), "vehicle": ("location_shop_mall_01_78", "MaleBlack03"),
}
OUTFIT = {   # coordinator's list (2026-12-21), full item types
    "firearms": "Hat_Police Shirt_PoliceBlue Trousers_Police Vest_BulletPolice HolsterSimple Shoes_BlackBoots Glasses_Shooting",
    "ammo": "Hat_Army Tshirt_ArmyGreen Trousers_ArmyService Vest_BulletArmy Shoes_ArmyBoots Bag_ALICEpack_Army",
    "gunparts": "Jacket_HuntingCamo Trousers_HuntingCamo Vest_Hunting_Orange Shoes_HikingBoots Glasses_Shooting Hat_BaseballCapArmy",
    "melee": "Jacket_Leather Shirt_Lumberjack Trousers_Black Gloves_LeatherGlovesBlack Shoes_BlackBoots Hat_Beret",
    "armor": "Hat_RiotHelmet Vest_BulletSWAT Shirt_CamoGreen Trousers_CamoGreen Shoes_ArmyBoots Gloves_LeatherGloves",
    "bags": "Bag_BigHikingBag Bag_FannyPackFront Tshirt_Sport Trousers_Denim Shoes_TrainerTINT Hat_BaseballCap",
    "tools": "Hat_HardHat Shirt_Workman Trousers_Denim Vest_Foreman Gloves_LeatherGloves Shoes_WorkBoots Glasses_SafetyGoggles Bag_ToolBag",
    "building": "Hat_HardHat Vest_HighViz Boilersuit Gloves_LeatherGloves Shoes_WorkBoots",
    "electronics": "Shirt_FormalWhite Vest_Waistcoat Trousers_Black Glasses_Reading Shoes_Fancy Bag_Schoolbag",
    "food": "Hat_ChefHat Jacket_Chef Trousers_Chef Shoes_Black",
    "kitchen": "Apron_Leather Shirt_Denim Trousers_Denim Shoes_Brown Hat_BaseballCap",
    "outdoors": "Hat_StrawHat Shirt_Lumberjack Trousers_Denim Vest_Hunting_Camo Shoes_Wellies Bag_NormalHikingBag",
    "clothing": "Hat_Fedora Suit_Jacket Shirt_FormalWhite Tie_Full Trousers_Suit Shoes_Fancy",
    "accessories": "Hat_Cowboy Glasses_Sun Necklace_Gold Scarf_StripeBlackWhite Shirt_HawaiianRed Shorts_ShortDenim Shoes_CowboyBoots",
    "misc": "Jacket_Varsity Tshirt_Rock Trousers_Denim Shoes_TrainerTINT Hat_WinterHat",
    "medical": "Hat_SurgicalCap Hat_SurgicalMask Shirt_Scrubs Trousers_Scrubs Gloves_Surgical Shoes_Black Bag_MedicalBag",
    "books": "Hat_Beret Glasses_Reading Shirt_FormalWhite Scarf_StripeBlackWhite Trousers_Black Shoes_Brown",
    "vehicle": "Boilersuit Hat_BaseballCap Gloves_LeatherGlovesBrown Shoes_Black Glasses_OldWeldingGoggles",
}

# other fixed points
LOCKER, INCINERATOR = B.LOCKER, B.INCINERATOR
SPAWNS = [(8012, 11791), (8011, 11791), (8013, 11791), (8012, 11792)]   # arrival plaza; first = the mod's point
FIRE_AT = (8012, 11807)                  # fire court in front of the boardwalk (Hardware / Food fronts)
CARAVAN_FIRE = (8024, 11824)             # caravan rest campfire in the park


class PlanS(B.PlanB):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.mannequins = []

    def lint(self, store):
        """B's checks, minus two pairs that share a square by design: a mannequin on its stand (vanilla R3), and a
        table-top object on a table (a cash register on a counter, a basket on a crate, the HQ radio on its desk)."""
        out = []
        for pr in super().lint(store):
            if pr.startswith("two blocking objects"):
                a, b = pr.split(": ", 1)[-1].split(" + ")
                if a in MANNEQUIN_SPRITES and b in MANNEQUIN_SPRITES:
                    continue
                pa, pb = store.tiledefs.get(a) or {}, store.tiledefs.get(b) or {}
                if ("IsTable" in pa and "IsTableTop" in pb) or ("IsTable" in pb and "IsTableTop" in pa):
                    continue
            out.append(pr)
        return out

    def bench(self, x, y, face, note, park=False):
        self.cells(x, y, (PARK_BENCH if park else BENCH)[face], "bench, faces %s: %s" % (face, note))


# ================================================================================================ ground
def ground(p):
    """Yard ground and the fixed lanes on the 56 shell (B's concept_rest moved to the new walls)."""
    p.fill(X1, Y1, X2, Y2, G["grass2"], note="yard ground")
    p.fill(X1 + 1, Y1 + 1, X2 - 1, Y1 + 1, G["gravel"], note="north ring lane (row 11783)")
    p.fill(X1 + 1, Y2 - 2, X2 - 1, Y2 - 1, G["gravel"], note="south ring lanes (rows 11835-11836)")
    p.fill(X1, Y1 + 2, X1 + 1, Y2 - 3, G["gravel"], note="back lane behind the shop row (x 7992-7993)")
    p.fill(STORE_X1, Y1 + 2, STORE_X2, ROW0 - 1, G["gravel"], note="service strip north of the shop row")
    p.fill(STORE_X1, ROW0 + 6 * PITCH - 1, STORE_X2, Y2 - 3, G["gravel"], note="service strip south of the shop row")
    for k in range(5):
        y = ROW0 + PITCH * k + 7
        p.fill(STORE_X1, y, STORE_X2, y, G["gravel"], note="alley between shop %d and shop %d" % (k + 1, k + 2))
    p.fill(X2, Y1 + 2, X2, Y2 - 3, G["gravel"], note="guards' path along the east palisade (x 8047)")
    p.zone("Patrol loop", OX - 4, OY - 4, X2 + 4, Y2 + 4, COL["patrol"])


def clear_rects(p):
    """B's clear[] rects, with the natural rect and the farm-fence row grown to the 56 shell (walls + 3 squares)."""
    B.clear_areas(p)
    for r in p.d["clear"]:
        if r.get("natural"):
            r.update(x1=X1 - 6, y1=Y1 - 2, x2=X2 + 6, y2=Y2 + 6)
            r["note"] = ("natural only: corn rows, trees, bushes and tall grass under the 56-square palisade, the "
                         "towers, the yard and 3+ squares round the walls (the area the renders draw without crops); "
                         "floors stay")
        elif r["note"].startswith("farm wire fence"):
            r.update(x1=X1 - 3, x2=X2 + 4)
            r["note"] = ("farm wire fence (untagged fencing_01_21 / _17) on row 11782 under the 56-square north "
                         "palisade and the t1 / t2 tower feet")


# ================================================================================================ shop row
def store_rows(k):
    r = ROW0 + PITCH * k
    return r, r + 6


def store_shell(p, k, s):
    """One shop building x 7994-8005, rows r..r+6: walls in its own family, back door W, partition with a door,
    storefront on the east wall, flat roof, half-height parapet over the front."""
    r, r2 = store_rows(k)
    K, name = s["kit"], s["theme"]
    p.fill(STORE_X1, r, PART_X - 1, r2, G["concrete"], note="%s stock room floor (concrete)" % name)
    p.fill(PART_X, r, STORE_X2, r2, s["floor"], note="%s sales floor" % name)
    # north wall: NW corner, a corner piece where the partition meets it
    p.put(STORE_X1, r, K["NW"], layer="wall", edge="NW", note="%s NW corner" % name)
    for x in range(STORE_X1 + 1, STORE_X2 + 1):
        if x == PART_X:
            p.put(x, r, K["NW"], layer="wall", edge="NW", note="%s north wall / partition corner" % name)
        else:
            p.wall_n(x, r, K["N"], 0, "%s north wall" % name)
    for x in range(STORE_X1, STORE_X2 + 1):
        p.wall_n(x, r2 + 1, K["N"], 0, "%s south wall" % name)
    # back wall (back door on the middle row) and the partition (door on the middle row)
    for y in range(r + 1, r2 + 1):
        p.wall_w(STORE_X1, y, K["doorW"] if y == r + 3 else K["W"], 0, "%s back wall" % name)
        p.wall_w(PART_X, y, K["doorW"] if y == r + 3 else K["W"], 0, "%s partition" % name)
    p.put(STORE_X1, r + 3, s["back_door"], layer="wall", note="%s back door (to the back lane)" % name)
    p.put(PART_X, r + 3, DOOR["brownW"], layer="wall", note="%s stock-room door" % name)
    # storefront: pier, glass, glass, door, glass, glass, pier
    for y in range(r, r2 + 1):
        dy = y - r
        if dy in (0, 6):
            p.wall_w(FACADE_X, y, K["W"], 0, "%s storefront pier" % name)
        elif dy == 3:
            p.wall_w(FACADE_X, y, s["frame"], 0, "%s front door frame" % name)
            p.put(FACADE_X, y, s["door"], layer="wall", note="%s front door (glass)" % name)
        else:
            p.wall_w(FACADE_X, y, s["glass"], 0, "%s display window (storefront glass)" % name)
    p.put(FACADE_X, r2 + 1, K["SE"], layer="wall", edge="SE", note="%s SE corner post" % name)
    B.roof(p, STORE_X1, r, STORE_X2, r2, s["roof"], "%s shop" % name)
    # level 1 over the storefront: a raised sign panel (a false front in the shop's own wall) over the five
    # awning squares, the shop sign hangs on it; the half-height parapet over the two piers
    for y in range(r, r2 + 1):
        if r + 1 <= y <= r + 5:
            p.wall_w(FACADE_X, y, PANEL.get(name, K["W"]), 1, "%s raised sign panel over the storefront (false front)" % name)
        else:
            p.wall_w(FACADE_X, y, s["parapet"][0], 1, "%s parapet over the pier" % name)
    p.put(FACADE_X, r2 + 1, s["parapet"][1], z=1, layer="wall", edge="SE", note="%s parapet end post" % name)
    # lights: a tube over the customer floor, one in the stock room
    p.ceiling(ISLAND_X, r + 3, "y", "%s sales room" % name)
    p.ceiling(STORE_X1 + 1, r + 3, "y", "%s stock room" % name)
    p.zone("Shop %d: %s (%s)" % (k + 1, name, ", ".join(SHOP_IDS[n] for n in s["shops"])),
           STORE_X1, r, STORE_X2, r2, COL["shop"])
    p.label(8002, r + 3, name.upper())


def counters(p, k, s, cfg):
    """The three mod crates (counter line x 7999, rows r+2..r+4, facing E toward the door) with their walk-up squares,
    and the 3 window mannequins on their stands (x 8005; the door square r+3 and the walk-ups stay free)."""
    r, _ = store_rows(k)
    windows = (r + 1, r + 2, r + 5) if k % 2 == 0 else (r + 1, r + 4, r + 5)
    for i, n in enumerate(s["shops"]):
        y = r + 2 + i
        sid = SHOP_IDS[n]
        p.label(COUNTER_X, y, "%d %s" % (n, C.SHOPS[n]), anchor="shop %d" % n, facing="E")
        p.anchor(WALKUP_X, y, "use shop %d %s" % (n, sid), "use")
        p.mod(COUNTER_X, y, MOD_COUNTER[sid]["E"], "shop %d %s counter facing E" % (n, sid))
        cfg.append({"id": sid, "crate": {"x": COUNTER_X, "y": y, "z": 0, "facing": "E"}, "stall": s["theme"]})
        wy = windows[i]
        spr, script = MANNEQUIN[sid]
        p.put(WINDOW_X, wy, STAND, note="%s display window: mannequin stand (%s)" % (s["theme"], sid))
        p.put(WINDOW_X, wy, spr, note="%s display window: mannequin for shop %d %s (%s)" % (s["theme"], n, sid, script))
        p.mannequins.append({"store": s["theme"], "shop": sid, "shop_n": n, "x": WINDOW_X, "y": wy, "z": 0,
                             "sprite": spr, "stand": STAND, "script": script, "direction": "E",
                             "outfit": ["Base." + t for t in OUTFIT[sid].split()]})
    p.put(WINDOW_X, r, PLANTBED, note="%s display window, north end: plant bed" % s["theme"])
    p.put(WINDOW_X, r + 6, PLANTBED, note="%s display window, south end: plant bed" % s["theme"])
    return [y for y in (r + 1, r + 2, r + 4, r + 5) if y not in windows][0]   # 4th window square: goods display


def till(p, x, y, counter, note):
    p.put(x, y, counter, note=note + ": counter", face="E")
    p.put(x, y, "location_shop_accessories_01_0", note=note + ": cash register", face="E")


def put_e(p, x, y, sprite, note):
    p.put(x, y, sprite, note=note, face="E")


# ----- goods per shop. The sales room (rows r..r+6):
#   x 7997 back shelves (face E, against the partition; r+3 = stock-room door, free)
#   x 7998 clerk aisle; x 7999 counter line: till r+1, crates r+2..r+4 (mod), counter r+5; (7998-8000, r+6) free
#   x 8000 walk-up squares (r+2..r+4); x 8001 / 8003-8004 aisles; x 8002 two display islands (r+1..r+2, r+4..r+5)
#   row r: wall shelving facing S (north wall); row r+6: shelving facing N (south wall), x 8001-8004
#   x 8005 display window: 3 mannequins on stands + 1 goods display, plant beds at both ends
def goods_guns(p, r, disp):
    n = "Guns"
    for y in (r + 1, r + 2, r + 4, r + 5):     # gun wall behind the counter: glass display + gun rack (R2)
        put_e(p, SHELF_X, y, "location_shop_generic_01_103", n + ": glass display counter, back wall")
        put_e(p, SHELF_X, y, "location_shop_generic_01_111", n + ": gun shelves over the display")
    put_e(p, SHELF_X, r, "location_military_generic_01_23", n + ": military locker")
    put_e(p, SHELF_X, r + 6, "location_military_generic_01_23", n + ": military locker")
    till(p, COUNTER_X, r + 1, "location_shop_generic_01_103", n + " till")
    put_e(p, COUNTER_X, r + 5, "location_shop_generic_01_103", n + ": glass display counter")
    for x in (8000, 8003, 8004):
        p.put(x, r, "location_shop_generic_01_97", note=n + ": glass display counter, north wall", face="S")
        p.put(x, r, "location_shop_generic_01_110", note=n + ": gun shelves over the display", face="S")
    p.put(8001, r, "location_military_generic_01_68", note=n + ": silhouette target on the north wall", face="S")
    p.put(8002, r, "camping_01_18", note=n + ": mounted deer trophy on the north wall (over the island)", face="S")
    p.put(8001, r + 6, "location_military_generic_01_30", note=n + ": military locker", face="N")
    p.put(8002, r + 6, MIL % 8, note=n + ": military crate")
    p.put(8003, r + 6, "location_military_generic_01_30", note=n + ": military locker", face="N")
    p.put(8004, r + 6, "furniture_storage_02_10", note=n + ": green wall locker", face="N")
    for y in (r + 1, r + 2):
        put_e(p, ISLAND_X, y, "location_shop_generic_01_103", n + ": glass display island")
    p.cells(ISLAND_X, r + 4, ["location_shop_generic_01_75", "location_shop_generic_01_74"], n + ": ammo shelves")
    p.put(WINDOW_X, disp, MIL % 1, note=n + " window: ammo crate on display")
    # stock room
    p.cells(STORE_X1, r, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + " stock: large metal shelves")
    p.cells(STORE_X1, r + 5, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + " stock: large metal shelves")
    put_e(p, STORE_X1, r + 2, "location_military_generic_01_23", n + " stock: military locker")
    for (x, y, a) in ((7996, r, 0), (7996, r + 1, 8), (7996, r + 5, 1), (7996, r + 6, 0)):
        p.put(x, y, MIL % a, note=n + " stock: military crate")


def goods_gear(p, r, disp):
    n = "Gear"
    for y in (r, r + 1, r + 2):
        put_e(p, SHELF_X, y, "furniture_storage_02_9", n + ": green wall locker, back wall")
    for y in (r + 4, r + 5):
        put_e(p, SHELF_X, y, "location_shop_generic_01_53", n + ": clothing shelves (bags), back wall")
    put_e(p, SHELF_X, r + 6, "location_military_generic_01_23", n + ": military locker")
    till(p, COUNTER_X, r + 1, "fixtures_counters_01_11", n + " till")
    put_e(p, COUNTER_X, r + 5, "fixtures_counters_01_11", n + ": wooden counter")
    for x in (8000, 8001):
        p.put(x, r, "location_shop_generic_01_54", note=n + ": clothing shelves (bags), north wall", face="S")
    p.cells(8002, r, ["location_business_machinery_01_24", "location_business_machinery_01_25"],
            n + ": pegboard with blades, north wall")
    for x in (8002, 8003):
        p.put(x, r, "location_shop_generic_01_108", note=n + ": low shelves (melee)", face="S")
    p.put(8004, r, "location_military_generic_01_22", note=n + ": military locker (armour)", face="S")
    for x in (8001, 8002, 8003, 8004):
        p.put(x, r + 6, "location_shop_generic_01_118", note=n + ": wooden shelves, south wall", face="N")
    p.cells(ISLAND_X, r + 1, ["location_shop_generic_01_37", "location_shop_generic_01_36"], n + ": large clothes rack (vests)")
    p.cells(ISLAND_X, r + 4, ["location_shop_generic_01_49", "location_shop_generic_01_48"], n + ": small clothes rack (bags)")
    p.put(WINDOW_X, disp, "location_shop_generic_01_52", note=n + " window: clothes stand")
    p.cells(STORE_X1, r, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + " stock: large metal shelves")
    p.cells(STORE_X1, r + 5, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + " stock: large metal shelves")
    for (x, y) in ((7996, r), (7996, r + 6)):
        p.put(x, y, "trashcontainers_01_25", note=n + " stock: cardboard box", face="E")
    put_e(p, STORE_X1, r + 2, "location_military_generic_01_23", n + " stock: military locker, back wall")


def goods_hardware(p, r, disp):
    n = "Hardware"
    p.cells(SHELF_X, r, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + ": large metal shelves, back wall")
    p.cells(SHELF_X, r + 5, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + ": large metal shelves, back wall")
    for y in (r + 2, r + 4):
        put_e(p, SHELF_X, y, "furniture_shelving_01_29", n + ": metal wall shelves, back wall")
    till(p, COUNTER_X, r + 1, "fixtures_counters_01_11", n + " till")
    put_e(p, COUNTER_X, r + 5, "fixtures_counters_01_11", n + ": wooden counter")
    p.cells(8000, r, ["location_business_machinery_01_24", "location_business_machinery_01_25"], n + ": pegboard, north wall")
    p.put(8000, r, "location_business_machinery_01_32", note=n + ": red tool cabinet", face="S")
    p.cells(8002, r, ["location_business_machinery_01_16", "location_business_machinery_01_17"], n + ": workbench display")
    p.cells(8003, r, ["location_business_machinery_01_24", "location_business_machinery_01_25"], n + ": pegboard, north wall")
    p.put(8004, r, "location_business_machinery_01_32", note=n + ": red tool cabinet", face="S")
    p.put(8001, r + 6, "location_business_machinery_01_34", note=n + ": red tool cabinet", face="N")
    p.cells(8002, r + 6, ["location_business_machinery_01_20", "location_business_machinery_01_21"], n + ": workbench")
    p.put(8004, r + 6, "appliances_cooking_01_46", note=n + ": propane barbecue", face="N")
    p.cells(ISLAND_X, r + 1, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + ": metal shelves island")
    p.cells(ISLAND_X, r + 4, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + ": metal shelves island")
    p.put(WINDOW_X, disp, "appliances_cooking_01_35", note=n + " window: charcoal grill on display")
    for y in (r, r + 1, r + 5, r + 6):
        p.put(7996, y, "construction_01_5", note=n + " stock: pallet")
    p.cells(STORE_X1, r, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + " stock: large metal shelves")
    p.cells(STORE_X1, r + 5, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + " stock: large metal shelves")


def goods_food(p, r, disp):
    n = "Food"
    for i, y in enumerate((r, r + 1, r + 2, r + 4, r + 5, r + 6)):
        put_e(p, SHELF_X, y, "location_shop_generic_01_%d" % (67 + i % 3), n + ": cooled shelves (fridge), back wall")
    till(p, COUNTER_X, r + 1, "fixtures_counters_01_51", n + " till")
    put_e(p, COUNTER_X, r + 5, "fixtures_counters_01_51", n + ": oak counter")
    for i, x in enumerate((8000, 8001)):
        p.put(x, r, "location_shop_generic_01_%d" % (64 + i), note=n + ": cooled shelves, north wall", face="S")
    for y in (r, r + 6):                       # behind the islands: produce crates (no front to keep free)
        p.put(8002, y, "location_shop_greenes_01_35", note=n + ": small crate behind the island")
        p.put(8002, y, "location_shop_greenes_01_37", note=n + ": vegetable basket on the crate")
    for x in (8003, 8004):
        p.put(x, r, "location_shop_greenes_01_24", note=n + ": produce stand, north wall", face="S")
    for x in (8001, 8003):
        p.put(x, r + 6, "location_shop_greenes_01_27", note=n + ": produce stand, south wall", face="N")
    p.put(8004, r + 6, "location_shop_generic_01_118", note=n + ": wooden shelves, south wall", face="N")
    p.cells(ISLAND_X, r + 1, ["location_shop_generic_01_75", "location_shop_generic_01_74"], n + ": large shop shelves")
    for y in (r + 4, r + 5):
        put_e(p, ISLAND_X, y, "location_shop_greenes_01_25", n + ": produce stand island")
    p.put(WINDOW_X, disp, "location_shop_greenes_01_35", note=n + " window: small crate")
    p.put(WINDOW_X, disp, "location_shop_greenes_01_37", note=n + " window: vegetable basket on the crate")
    for x in (7994, 7995, 7996):
        p.put(x, r, "appliances_refrigeration_01_8", note=n + " stock: steel fridge")
    for (x, y) in ((7996, r + 6), (7995, r + 6)):
        p.put(x, y, "carpentry_02_104", note=n + " stock: crate")
    p.put(7994, r + 6, "trashcontainers_01_25", note=n + " stock: cardboard box", face="E")


def goods_clothes(p, r, disp):
    n = "Clothes"
    for y in (r, r + 1, r + 2):
        put_e(p, SHELF_X, y, "location_shop_generic_01_53", n + ": clothing shelves, back wall")
    p.cells(SHELF_X, r + 4, ["location_shop_generic_01_58", "location_shop_generic_01_57", "location_shop_generic_01_56"],
            n + ": open wardrobe, back wall")
    till(p, COUNTER_X, r + 1, "fixtures_counters_01_43", n + " till")
    put_e(p, COUNTER_X, r + 5, "fixtures_counters_01_43", n + ": birchwood counter")
    for x in (8000, 8001, 8003, 8004):
        p.put(x, r, "location_shop_generic_01_54", note=n + ": clothing shelves, north wall", face="S")
    p.put(8002, r, "walls_decoration_01_9", note=n + ": tall mirror on the north wall", face="S")
    for x in (8001, 8002, 8003, 8004):
        p.put(x, r + 6, "location_shop_generic_01_52", note=n + ": clothes stand, south wall")
    p.cells(ISLAND_X, r + 1, ["location_shop_generic_01_37", "location_shop_generic_01_36"], n + ": large clothes rack")
    p.cells(ISLAND_X, r + 4, ["location_shop_generic_01_37", "location_shop_generic_01_36"], n + ": large clothes rack")
    p.put(WINDOW_X, disp, "location_shop_generic_01_52", note=n + " window: clothes stand")
    for (x, y) in ((7994, r), (7995, r), (7996, r), (7996, r + 6)):
        p.put(x, y, "trashcontainers_01_24", note=n + " stock: cardboard box", face="S")
    p.cells(STORE_X1, r + 4, ["location_shop_generic_01_58", "location_shop_generic_01_57", "location_shop_generic_01_56"],
            n + " stock: open wardrobe")


def goods_services(p, r, disp):
    n = "Services"
    put_e(p, SHELF_X, r, "fixtures_bathroom_01_29", n + ": medicine cabinet, back wall")
    for y in (r + 1, r + 2):
        put_e(p, SHELF_X, y, MED % 36, n + ": medical drawers, back wall")
    put_e(p, SHELF_X, r + 4, "location_shop_generic_01_26", n + ": magazine stand")
    put_e(p, SHELF_X, r + 5, "location_shop_generic_01_0", n + ": comics shelves")
    put_e(p, SHELF_X, r + 6, "location_shop_generic_01_3", n + ": magazine shelves")
    till(p, COUNTER_X, r + 1, "fixtures_counters_01_11", n + " till")
    put_e(p, COUNTER_X, r + 5, "fixtures_counters_01_11", n + ": wooden counter")
    for x in (8000, 8001):
        p.put(x, r, "location_shop_generic_01_2", note=n + ": magazine shelves (books), north wall", face="S")
    p.put(8002, r, "vegetation_indoor_01_12", note=n + ": potted ficus behind the book island")
    p.put(8003, r, "location_shop_generic_01_1", note=n + ": comics shelves, north wall", face="S")
    p.put(8004, r, MED % 37, note=n + ": medical drawers", face="S")
    p.put(8001, r + 6, "location_business_machinery_01_44", note=n + ": tyres, 4 stacked", face="N")
    p.put(8002, r + 6, "vegetation_indoor_01_10", note=n + ": snake plant behind the parts island")
    p.put(8003, r + 6, "location_business_machinery_01_42", note=n + ": tyres, 3 stacked", face="N")
    p.put(8004, r + 6, "location_business_machinery_01_34", note=n + ": red tool cabinet (car parts)", face="N")
    p.cells(ISLAND_X, r + 1, ["location_shop_generic_01_75", "location_shop_generic_01_74"], n + ": book shelves")
    p.cells(ISLAND_X, r + 4, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + ": car-parts shelves")
    p.put(WINDOW_X, disp, "location_business_machinery_01_52", note=n + " window: tyres, 4 stacked", face="S")
    p.cells(STORE_X1, r, ["furniture_shelving_01_25", "furniture_shelving_01_24"], n + " stock: large metal shelves")
    for (x, y, spr) in ((7996, r, "location_business_machinery_01_50"), (7996, r + 6, "location_business_machinery_01_52"),
                        (7995, r + 6, "location_business_machinery_01_51")):
        p.put(x, y, spr, note=n + " stock: tyres", face="S")


GOODS = {"Guns": goods_guns, "Gear": goods_gear, "Hardware": goods_hardware, "Food": goods_food,
         "Clothes": goods_clothes, "Services": goods_services}


def signs(p, k, s):
    """Shop sign on the parapet (level 1, over the storefront). None of these vanilla signs carries the streetlight
    flag (every mall / gun / sport brand sign does: lint rule light), so each shop gets the closest unflagged sign.
    Letter signs: one cell per square, the first letters at the south end (an east face reads south to north)."""
    r, _ = store_rows(k)
    t = s["theme"]

    def letters(cells, y0, note):
        for i, spr in enumerate(cells):
            p.put(FACADE_X, y0 + i, spr, z=1, note="%s sign: %s" % (t, note))
    if t == "Guns":
        p.multi(FACADE_X, r + 1, ["location_military_generic_01_25", "location_military_generic_01_24"], z=1,
                note="Guns sign: Army Property plaque", store=p.store)
        p.multi(FACADE_X, r + 4, ["location_military_generic_01_28", "location_military_generic_01_27"], z=1,
                note="Guns sign: Restricted Area plaque", store=p.store)
    elif t == "Gear":
        letters(["signs_one-off_08_%d" % i for i in (335, 334, 333, 332)], r + 1, "BLACKSMITH SHOP (blades, armour)")
    elif t == "Hardware":
        p.multi(FACADE_X, r + 2, ["location_community_police_01_74", "location_community_police_01_73",
                                  "location_community_police_01_72"], z=1, note="Hardware sign: Workshop (lit)",
                store=p.store)
    elif t == "Food":
        letters(["signs_one-off_08_%d" % i for i in (212, 211, 210, 209, 208)], r + 1, "GROCERIES")
    elif t == "Clothes":
        p.multi(FACADE_X, r + 1, ["location_shop_bargNclothes_01_23", "location_shop_bargNclothes_01_22",
                                  "location_shop_bargNclothes_01_21", "location_shop_bargNclothes_01_20"], z=1,
                note="Clothes sign: Barg n Clothes", store=p.store)
    elif t == "Services":
        letters(["signs_one-off_08_%d" % i for i in (331, 330, 329, 328)], r + 1, "USED AUTO PARTS")
        p.put(FACADE_X, r + 6, MED % 54, note="Services sign: lit MEDICAL on the south pier")


def shop_row(p, shops_cfg):
    for k, s in enumerate(STORES):
        store_shell(p, k, s)
        disp = counters(p, k, s, shops_cfg)
        GOODS[s["theme"]](p, store_rows(k)[0], disp)
        signs(p, k, s)


EDGE_ITEM = ["street_decoration_01_84", BIN, "street_decoration_01_80", BIN, "trashcontainers_01_16", BIN]


def boardwalk(p):
    """The boardwalk along the six fronts: plank deck x 8006-8008, open to the sky. Over each shop's windows and door
    (rows r+1..r+5) a canvas awning on the facade, one colour per shop: it shades the deck square in front of the glass
    and leaves the glass, the door and the window mannequins visible. A wall lamp on every north pier. The deck squares
    under the awnings stay free (window shopping, the doors). On the outer edge (x 8008): a lamp on a post at every
    alley mouth and both ends (every 8 rows), a bench per shop facing the square north of the door axis, a newspaper
    box or bin south of it. Mail box and newspaper box at the north end, a pay phone on the Guns north pier, the lit
    MEDICAL sign on the Services south pier (signs())."""
    p.fill(DECK_X1, WALK_Y1, DECK_X2, WALK_Y2, DECK, note="boardwalk deck")
    for k, s in enumerate(STORES):
        r, r2 = store_rows(k)
        for y in range(r + 1, r + 6):
            p.put(FACADE_X, y, AWNING[s["theme"]], note="%s awning over the storefront" % s["theme"])
        p.put(FACADE_X, r, s["lamp"], note="wall lamp on the %s north pier (faces E)" % s["theme"])
        p.lamps.append(("wall lamp", s["lamp"], FACADE_X, r, "E", s["theme"] + " pier"))
        p.bench(DECK_X2, r + 1, "E", "boardwalk edge, %s front, faces the square" % s["theme"], park=True)
        p.put(DECK_X2, r + 5, EDGE_ITEM[k], note="boardwalk edge, %s front" % s["theme"])
    for y in range(WALK_Y1, WALK_Y2 + 1, PITCH):
        p.pillar(DECK_X2, y, "W", "boardwalk edge (alley mouth)")
    p.put(FACADE_X, WALK_Y1, "street_decoration_01_9", note="public mail box, boardwalk north end", face="E")
    p.put(FACADE_X + 1, WALK_Y1, "street_decoration_01_80", note="newspaper box, boardwalk north end")
    p.put(FACADE_X, ROW0, "street_decoration_01_38", face="E",           # a south-pier object hides the south window
          note="pay phone on the Guns north pier, under its lamp")
    p.zone("Boardwalk (x 8006-8008, awnings over the fronts)", DECK_X1, WALK_Y1, DECK_X2, WALK_Y2, COL["boardwalk"])


def back_lane(p):
    """Behind the shops: dumpsters and bins by the back doors, pallets; the alleys stay open."""
    for k in (0, 2, 4):
        r, _ = store_rows(k)
        p.cells(X1, r + 1, ["trashcontainers_01_13", "trashcontainers_01_12"], "dumpster behind the shops")
    for k in (1, 3, 5):
        r, _ = store_rows(k)
        p.put(X1, r + 1, BIN, note="bin behind the shops")
        p.put(X1, r + 5, "construction_01_5", note="pallet behind the shops")


# ================================================================================================ center
def gate_and_plaza(p):
    """Gate apron, the gate street (carriageway x 8017-8021; cars turn east into the car park at rows 11789-11794,
    planters across its end at row 11800 keep them off the square), and the arrival plaza x 8009-8016 between the
    boardwalk and the street: notice board on the palisade (B's), map board, flag, benches, a flower bed with a bird
    bath, the spawns."""
    p.fill(8017, 11780, 8021, 11781, PAVE, note="gate apron to the road")
    p.fill(8009, 11782, 8016, 11800, BRICK, note="arrival plaza + gate street W sidewalk (brick)")
    p.fill(8022, 11782, 8023, 11788, BRICK, note="gate street E sidewalk")
    p.fill(8017, 11782, 8021, 11800, PAVE, note="gate street: carriageway (axis)")
    p.flood(8015, 11783, "N", "gate W")
    p.flood(8023, 11783, "N", "gate E")
    p.cells(8011, 11782, B.NOTE_S, "arrival notice board on the palisade, W of the gate tower (faces the street)")
    p.label(8019, 11781, "GATE (5, cars)", anchor="gate")
    p.anchor(8019, 11781, "gate (outside)", "gate")
    for x in (8017, 8019, 8021):
        p.put(x, 11800, PLANTER2, note="planter across the gate street end (no cars on the square)")
    for y in range(11791, 11798):
        p.put(8016, y, "vegetation_ornamental_01_5", note="low hedge between the plaza and the car lane")
    p.pillar(8016, 11790, "E", "gate street W, at the car-park turn")
    p.pillar(8016, 11798, "E", "gate street W, at the square")
    p.put(8012, 11784, "location_shop_mall_01_46", note="map board of the safe zone (faces arrivals)", face="S")
    p.put(8013, 11784, BIN, note="bin by the map board")
    p.cells(8009, 11784, FLAG, "flag pole at the plaza's NW corner")
    for (x, y) in ((8011, 11796), (8012, 11796), (8013, 11796), (8011, 11797), (8013, 11797),
                   (8011, 11798), (8012, 11798), (8013, 11798)):
        p.put(x, y, "vegetation_ornamental_01_16", note="plaza flower bed")
    p.put(8012, 11797, "vegetation_ornamental_01_50", note="bird bath in the plaza flower bed")
    p.bench(8010, 11796, "E", "plaza, faces the bird bath", park=True)
    p.bench(8014, 11796, "W", "plaza, faces the bird bath", park=True)
    for x in (8010, 8014):
        p.put(x, 11798, "vegetation_ornamental_01_8", note="ornamental bush at the bench end")
    for (x, y) in SPAWNS:
        main = (x, y) == SPAWNS[0]
        p.label(x, y, "SPAWN (main)" if main else "spawn", anchor="spawn" if main else None)
        p.anchor(x, y, "spawn" if main else "spawn %d,%d" % (x, y), "spawn")
    p.zone("Gate street", 8017, 11782, 8021, 11800, COL["street"])
    p.zone("Arrival plaza (spawns)", 8009, 11782, 8016, 11800, COL["plaza"])


def square(p):
    """The square x 8009-8029 x 11801-11811: grey pavers, the fire court right in front of the boardwalk (Hardware /
    Food fronts), two flower beds either side of the axis, the bar terrace by the bar door, lamps; the axis
    (x 8017-8021) open from the gate street to the HQ door."""
    p.fill(8009, 11801, 8029, 11811, PAVE, note="square pavers")
    p.fill(8009, 11812, 8029, 11812, BRICK, note="HQ walk")
    fx, fy = FIRE_AT
    p.fill(fx - 2, fy - 2, fx + 2, fy + 2, BRICK, note="fire court")
    p.campfire(fx, fy, "fire court campfire (square, in front of the boardwalk)")
    for x in (fx - 2, fx + 1):
        p.cells(x, fy - 3, BENCH["S"], "bench N of the fire, faces S")
        p.cells(x, fy + 3, BENCH["N"], "bench S of the fire, faces N")
    for y in (fy - 2, fy + 1):
        p.cells(fx - 3, y, BENCH["E"], "bench W of the fire, faces E")
        p.cells(fx + 3, y, BENCH["W"], "bench E of the fire, faces W")
    for (x, y) in ((fx - 3, fy - 3), (fx + 3, fy - 3), (fx - 3, fy + 3), (fx + 3, fy + 3)):
        p.put(x, y, "vegetation_ornamental_01_8", note="ornamental bush, fire court corner")
    for bx0 in (8014, 8024):                        # flower beds symmetric about the axis (x 8020)
        for dx in range(3):
            for dy in range(3):
                centre = dx == 1 and dy == 1
                p.put(bx0 + dx, 11801 + dy, "vegetation_ornamental_01_8" if centre else "vegetation_ornamental_01_16",
                      note="flower bed: ornamental bush" if centre else "flower bed")
    p.cells(8025, 11806, C.M["picnicS"], "bar terrace picnic table")
    p.cells(8025, 11809, C.M["picnicS"], "bar terrace picnic table")
    p.put(8028, 11805, PLANTER2, note="bar terrace planter")
    p.put(8028, 11809, PLANTER2, note="bar terrace planter")
    for (x, y, face) in ((8016, 11811, "E"), (8024, 11811, "W"), (8028, 11801, "W")):
        p.pillar(x, y, face, "square")
    p.zone("Square + fire court", 8009, 11801, 8029, 11811, COL["plaza"])
    p.zone("Fire court", fx - 3, fy - 3, fx + 3, fy + 3, COL["fire"])


def west_walk(p):
    """Walk between the boardwalk and the HQ's west wall (x 8009-8012, rows 11812-11819), in front of the Clothes shop."""
    p.fill(8009, 11812, 8012, 11819, BRICK, note="walk W of the HQ (Clothes front)")
    for y in (11814, 11817):
        p.put(8012, y, PLANTER, note="planter at the bench end, against the HQ west wall")
    p.bench(8012, 11815, "W", "W of the HQ, faces the Clothes front", park=True)


# ================================================================================================ park
def park(p):
    """Public park south of the HQ, x 8009-8027 x 11820-11834, in front of shops 5-6: brick paths, a pavilion with
    two picnic tables, the caravan rest (campfire with log seats, two tents, barbecue), a lawn with a bird bath,
    flower beds and benches, lamps at the path crossings."""
    p.fill(8009, 11820, 8027, 11834, G["grass2"], note="park lawn")
    p.fill(8009, 11820, 8009, 11834, BRICK, note="park walk along the boardwalk")
    p.fill(8010, 11827, 8027, 11827, BRICK, note="park path E-W")
    p.fill(8018, 11820, 8018, 11834, BRICK, note="park path N-S")
    p.fill(8010, 11834, 8027, 11834, BRICK, note="park walk along the south ring lane")
    # pavilion 8011-8015 x 11821-11825: flat roof on 6 posts, two picnic tables, a bin
    x1, y1, x2, y2 = 8011, 11821, 8015, 11825
    p.fill(x1, y1, x2, y2, DECK, note="pavilion deck")
    B.roof(p, x1, y1, x2, y2, "roofs_02_22", "pavilion")
    for (vx, vy) in ((x1, y1), (x2 + 1, y1), (x1, y2 + 1), (x2 + 1, y2 + 1), (8013, y1), (8013, y2 + 1)):
        p.put(vx, vy, "walls_exterior_wooden_01_3", layer="wall", edge="SE", note="pavilion post")
    p.cells(8011, 11822, C.M["picnicS"], "pavilion picnic table")
    p.cells(8014, 11822, C.M["picnicS"], "pavilion picnic table")
    p.put(8013, 11825, BIN, note="pavilion bin")
    p.ceiling(8013, 11824, "x", "pavilion")
    # caravan rest: campfire ring with four log seats, two tents opening N to the path, barbecue, rain barrel
    cx, cy = CARAVAN_FIRE
    p.fill(cx - 2, cy - 2, cx + 2, cy + 2, G["dirt"], note="caravan rest: campfire ring ground")
    p.campfire(cx, cy, "caravan rest campfire (park)")
    p.cells(cx - 1, cy - 2, C.M["logsE"], "log seat N of the fire")
    p.cells(cx - 1, cy + 2, C.M["logsE"], "log seat S of the fire")
    p.cells(cx - 2, cy - 1, C.M["logsS"], "log seat W of the fire")
    p.cells(cx + 2, cy - 1, C.M["logsS"], "log seat E of the fire")
    for tx in (8019, 8024):
        p.cells(tx, 11829, C.M["tentN"], "caravan tent (opens N to the path)")
    p.put(8027, 11821, "appliances_cooking_01_35", note="charcoal barbecue")
    p.put(8027, 11825, C.P["barrel"], note="rain collector barrel")
    # lawn SW: bird bath, flower bed, benches facing it, bushes
    for (x, y) in ((8012, 11830), (8013, 11830), (8014, 11830), (8012, 11831), (8014, 11831),
                   (8012, 11832), (8013, 11832), (8014, 11832)):
        p.put(x, y, "vegetation_ornamental_01_16", note="park flower bed")
    p.put(8013, 11831, "vegetation_ornamental_01_50", note="bird bath")
    p.bench(8010, 11830, "E", "park lawn, faces the bird bath", park=True)
    p.bench(8016, 11830, "W", "park lawn, faces the bird bath", park=True)
    for (x, y) in ((8010, 11829), (8016, 11829), (8010, 11833), (8016, 11833)):
        p.put(x, y, "vegetation_ornamental_01_8", note="ornamental bush")
    for (x, y, face) in ((8017, 11826, "E"), (8019, 11833, "W"), (8010, 11826, "E")):
        p.pillar(x, y, face, "park path")
    p.label(8013, 11823, "pavilion")
    p.label(cx, cy - 3, "caravan rest")
    p.zone("Park (pavilion, caravan rest, lawn)", 8009, 11820, 8027, 11834, COL["park"])


# ================================================================================================ vehicles
def vehicle_area(p):
    """B's motor pool kept where it was (3-bay carport 8025-8033 x 11784-11788, service yard 8036-8040 with the
    incinerator, its stand and the workers' home: no mod anchor moves), its gravel apron replaced by the car park
    (R2 proportions: a 5-wide aisle, one row of 3 x 5 stalls). Asphalt only where cars drive and park: the aisle
    (rows 11789-11793) straight off the gate street, serving the carport bays, the fuel depot and 7 stalls nose S
    (x 8026-8046, rows 11794-11798) with bright stall lines and a concrete wheel stop on every stall. A curb between the
    stall noses and the 2-row sidewalk (11799-11800), lamps on posts on the sidewalk, a grass strip along the bar and
    barracks walls; between the lot and the gate street a planted island (low hedge along the street, flower bed, an
    ornamental bush, a lamp, a bin, the stop sign at the aisle exit)."""
    B.motor_pool(p)
    drop = ("motor pool fence", "fuel corner", "tyre")
    p.d["fills"] = [f for f in p.d["fills"] if not f.get("note", "").startswith("motor pool apron")]
    p.drop_entries(lambda e: e.get("note", "").startswith(drop) and e["y"] >= 11789)
    p.drop_entries(lambda e: e.get("note", "").startswith("lamp on pillar") and (e["x"], e["y"]) == (8034, 11789))
    p.lamps = [lp for lp in p.lamps if (lp[2], lp[3]) != (8034, 11789)]
    p.d["zones"] = [z for z in p.d["zones"] if not z["name"].startswith("Motor pool")]
    p.fill(8034, 11784, X2 - 1, 11788, G["gravel"], note="workers' lane, service yard and fuel depot (gravel)")
    p.fill(8024, 11784, 8024, 11788, BRICK, note="sidewalk by the gate tower E stairs")
    lx1, ay1, ay2, sy1, sy2 = 8026, 11789, 11793, 11794, 11798       # stalls from x 8026, aisle and stall rows
    for y in range(ay1, sy2 + 1):
        for x in range(8022 if y <= ay2 else lx1, X2):
            p.put(x, y, ASPHALT[(x * 7 + y * 13) % 4], layer="floor", note="car park asphalt")
    p.fill(lx1, sy2 + 1, X2 - 1, sy2 + 2, SIDEWALK, note="car park sidewalk")
    # grass strip along the bar's and barracks' north walls (no hedge: the walls hide anything this low from the camera)
    p.fill(8030, sy2 + 3, 8037, sy2 + 3, G["grass"], note="grass strip along the bar's north wall")
    p.fill(8040, sy2 + 3, X2 - 1, sy2 + 3, G["grass"], note="grass strip along the barracks' north wall")
    stalls = list(range(lx1, X2, 3))                  # 8026, 8029, ..., 8044: 7 stalls
    for i, x0 in enumerate(stalls):
        for y in range(sy1, sy2 + 1):
            p.put(x0, y, "street_trafficlines_01_8", layer="overlay", note="stall line (W edge, bright)")
        for dx, spr in enumerate((40, 41, 42)):          # one square short of the curb, as on a real lot
            p.put(x0 + dx, sy2 - 1, "street_decoration_01_%d" % spr, note="wheel stop, nose S, stall %d" % (i + 1))
        p.label(x0 + 1, 11796, "P%d" % (i + 1))
    for y in range(sy1, sy2 + 1):
        p.put(X2 - 1, y, "street_trafficlines_01_12", layer="overlay", note="stall line (E edge of the last stall)")
    for x in range(lx1, X2):
        p.put(x, sy2, "street_curbs_01_8", layer="overlay", note="curb between the stall noses and the sidewalk")
    # planted island between the gate street and the first stall (x 8022-8025, rows 11794-11800)
    p.fill(8022, sy1, lx1 - 1, sy2 + 2, G["grass"], note="car park island (grass)")
    p.put(8022, sy1, "street_decoration_01_1", note="stop sign at the car park exit", face="E")
    for y in range(sy1 + 1, sy2 + 3):
        p.put(8022, y, "vegetation_ornamental_01_5", note="low hedge along the gate street (car park island)")
    for (x, y) in ((8023, 11796), (8024, 11796), (8023, 11797), (8023, 11798), (8024, 11798)):
        p.put(x, y, "vegetation_ornamental_01_16", note="car park island flower bed")
    p.put(8024, 11797, "vegetation_ornamental_01_8", note="ornamental bush, car park island")
    p.put(8025, 11800, BIN, note="bin, car park island")
    p.pillar(8025, 11797, "E", "car park island, over the stalls")
    for x in (8034, 8043):
        p.pillar(x, sy2 + 2, "N", "car park sidewalk")
    for (x, y) in ((8041, 11784), (8042, 11784), (8041, 11785)):
        p.put(x, y, C.P["drum"], note="fuel depot: drum")
    p.put(8042, 11785, C.P["pallet"], note="fuel depot: pallet")
    p.label(8042, 11787, "fuel")
    p.zone("Car park (7 stalls + 3 carport bays)", 8022, ay1, X2 - 1, sy2 + 2, COL["lot"])
    p.zone("Carport + fuel depot", 8025, 11784, X2 - 1, 11788, COL["motor"])


# ================================================================================================ east band
def east_ground(p):
    p.fill(8028, 11813, 8029, 11834, G["gravel"], note="east lane (HQ / park to the east band)")
    p.fill(8038, 11801, 8039, 11820, G["gravel"], note="east alley (from the car park sidewalk)")
    p.fill(8030, 11811, 8037, 11812, G["gravel"], note="yard between the bar and the workshop")
    p.fill(8040, 11810, 8046, 11810, G["gravel"], note="gap between the barracks and the clinic")
    p.fill(8030, 11820, 8046, 11820, G["gravel"], note="path along the garden's north fence")


def bar(p):
    """Bar "Last Stop" 8030-8037 x 11802-11810 (B's red wood, flat roof), front door W (row 11806) onto the square and
    its terrace, back door E (row 11803, kitchen) to the east alley. North wall: back bar, drinks fridge, the kitchen
    corner (NE). The bar counter on row 11804 with stools; the jukebox by the front door; south half: two booths in the
    corners, the pool table in the middle. Two hanging bar lamps. Neon OPEN on the south facade."""
    x1, y1, x2, y2 = 8030, 11802, 8037, 11810
    p.room(x1, y1, x2, y2, "wood_red", floor=B.FLOOR["bar"], doors=[("W", 11806), ("E", 11803)],
           windows=[("S", 8032), ("S", 8035), ("W", 11804), ("W", 11809), ("E", 11807)], note="bar")
    p.fill(8035, 11802, 8037, 11803, B.FLOOR["kitchen"], note="bar kitchen floor (tiles)")
    p.put(x1, 11806, DOOR["darkW"], layer="wall", note="bar front door")
    p.put(x2 + 1, 11803, DOOR["brownW"], layer="wall", note="bar back door (kitchen)")
    B.roof(p, x1, y1, x2, y2, B.ROOF["bar"], "bar")
    for i, n in enumerate((29, 30, 31)):
        p.put(8031 + i, 11802, "location_restaurant_bar_01_%d" % n, note="back bar", face="S")
    p.put(8034, 11802, "appliances_refrigeration_01_22", note="drinks fridge (glass door)")
    p.put(8035, 11802, "appliances_cooking_01_21", note="kitchen: industrial stove")
    p.put(8036, 11802, "fixtures_counters_01_37", note="kitchen: steel counter")
    p.put(8036, 11802, "fixtures_sinks_01_5", note="kitchen: sink on the counter")
    p.put(8037, 11802, "appliances_refrigeration_01_8", note="kitchen: steel fridge")
    for x in range(8030, 8036):
        p.put(x, 11804, "location_restaurant_bar_01_5", note="bar counter", face="S")
    for x in (8032, 8034):
        p.put(x, 11804, "location_restaurant_bar_01_35", note="beer tap on the bar counter")
    for x in range(8031, 8036):
        p.put(x, 11805, "location_restaurant_bar_01_26", note="bar stool")
    p.put(8030, 11807, "recreational_01_0", note="jukebox, faces E", face="E")
    for bx in (8030, 8036):
        p.cells(bx, 11808, ["location_restaurant_bar_01_14", "location_restaurant_bar_01_15"], "booth seat, faces S")
        p.cells(bx, 11809, ["furniture_tables_high_01_0", "furniture_tables_high_01_1"], "booth table")
        p.cells(bx, 11810, ["location_restaurant_bar_01_8", "location_restaurant_bar_01_9"], "booth seat, faces N")
    p.cells(8033, 11808, ["recreational_01_2", "recreational_01_3"], "pool table")
    p.put(8033, 11810, "recreational_01_47", note="pool cue stand against the south wall", face="N")
    p.ceiling(8033, 11803, "x", "bar, over the counter", kind="bar")
    p.ceiling(8034, 11807, "x", "bar, over the pool table", kind="bar")
    p.put(8034, 11811, "lighting_outdoor_01_42", note="neon OPEN sign on the bar's south facade")
    p.lamps.append(("neon", "lighting_outdoor_01_42", 8034, 11811, "S", "bar south facade"))
    p.pillar(8029, 11803, "S", "bar front, N of the door")
    p.label(8033, 11806, "BAR Last Stop")
    p.anchor(8030, 11806, "bar front door (inside)", "use")
    p.anchor(8037, 11803, "bar kitchen", "use")
    p.zone("Bar Last Stop", x1, y1, x2, y2, COL["bar"])


def barracks(p):
    """B's barracks, mirrored for a west door: 8040-8046 x 11802-11809, grey prefab panels, flat roof, door W
    (row 11805) onto the east alley. Six bunk beds (12 places) on the north and south walls with lockers between, a
    mess table with four chairs in the middle, metal shelves, a water dispenser and footlockers by the door."""
    x1, y1, x2, y2 = 8040, 11802, 8046, 11809
    p.room(x1, y1, x2, y2, "prefab", floor="floors_interior_tilesandwood_01_41", doors=[("W", 11805)],
           windows=[("N", 8044), ("W", 11803), ("W", 11808), ("E", 11803), ("E", 11808), ("S", 8041), ("S", 8044)],
           note="barracks")
    p.put(x1, 11805, DOOR["metalW"], layer="wall", note="barracks door")
    B.roof(p, x1, y1, x2, y2, B.ROOF["barracks"], "barracks")
    for x in (8046, 8044, 8042):
        p.cells(x, 11802, B.BUNK_S, "bunk beds (N row)")
        p.cells(x, 11808, B.BUNK_S, "bunk beds (S row)")
    for x in (8045, 8043):
        p.put(x, 11802, MIL % 22, note="military locker, faces S", face="S")
        p.put(x, 11809, MIL % 30, note="military locker, faces N", face="N")
    p.cells(8044, 11805, ["furniture_tables_high_01_3", "furniture_tables_high_01_2"], "mess table")
    for y in (11805, 11806):
        p.put(8043, y, "furniture_seating_indoor_02_1", note="chair, faces E (table)", face="E")
        p.put(8045, y, "furniture_seating_indoor_02_3", note="chair, faces W (table)", face="W")
    p.cells(8040, 11802, ["furniture_shelving_01_26", "furniture_shelving_01_27"], "metal shelves")
    p.put(8040, 11807, "location_business_office_generic_01_48", note="water dispenser, faces E", face="E")
    p.put(8040, 11809, MIL % 0, note="footlocker crate")
    p.put(8041, 11809, MIL % 2, note="footlocker crate")
    p.ceiling(8043, 11804, "x", "barracks, N aisle")
    p.ceiling(8043, 11807, "x", "barracks, S aisle")
    p.label(8043, 11806, "BARRACKS")
    p.anchor(x1, 11805, "barracks door (inside)", "use")
    p.zone("Barracks", x1, y1, x2, y2, COL["barracks"])


def clinic(p):
    """B's clinic, mirrored for a west door: 8040-8046 x 11811-11816, white siding, flat roof, door W (row 11813) onto
    the east alley. Ward on the north wall, the medic's desk against the east wall, treatment corner on the south
    wall. The lit MEDICAL sign hangs on the south facade over the clinic yard (the side the camera sees)."""
    x1, y1, x2, y2 = 8040, 11811, 8046, 11816
    p.room(x1, y1, x2, y2, "white", floor="floors_interior_tilesandwood_01_16", doors=[("W", 11813)],
           windows=[("N", 8043), ("E", 11812), ("E", 11815), ("W", 11815), ("S", 8041), ("S", 8045)], note="clinic")
    p.put(x1, 11813, DOOR["whiteW"], layer="wall", note="clinic door")
    B.roof(p, x1, y1, x2, y2, B.ROOF["clinic"], "clinic")
    for x in (8046, 8044, 8042):
        p.cells(x, y1, [MED % 17, MED % 16], "ward: medical bed")
    for x in (8045, 8043):
        p.put(x, y1, MED % 37, note="ward: bedside drawers", face="S")
    p.put(8041, y1, MED % 25, note="ward: IV stand")
    p.put(8040, y1, MED % 9, note="scales")
    p.put(8040, y1, MED % 29, note="eye test poster on the N wall")
    p.cells(8046, 11813, ["location_business_office_generic_01_14", "location_business_office_generic_01_13"],
            "medic's desk, faces W")
    p.put(8045, 11813, "furniture_seating_indoor_01_49", note="medic's chair, faces E to the desk", face="E")
    p.cells(8045, y2, [MED % 74, MED % 75], "exam bed")
    p.put(8044, y2, MED % 51, note="tool trolley, faces N", face="N")
    p.put(8043, y2, MED % 39, note="drawers, face N", face="N")
    p.put(8040, y2, MED % 36, note="medicine drawers, face E", face="E")
    p.put(8040, 11814, MED % 12, note="organs poster on the W wall (between the door and the window)")
    p.ceiling(8043, 11814, "x", "clinic, middle of the room")
    p.put(8043, y2 + 1, MED % 55, note="MEDICAL sign (lit) on the clinic's south facade")
    p.pillar(8040, 11810, "W", "east alley, between the barracks and clinic doors")
    p.label(8043, 11814, "CLINIC")
    p.anchor(x1, 11813, "clinic door (inside)", "use")
    p.zone("Clinic", x1, y1, x2, y2, COL["clinic"])


def clinic_yard(p):
    """South of the clinic (8040-8046 x 11817-11819): a bench against the clinic's south wall, planters, rain barrel."""
    p.bench(8041, 11817, "S", "clinic yard, against the south wall", park=True)
    p.put(8040, 11817, PLANTER2, note="clinic yard planter")
    p.put(8043, 11817, PLANTER2, note="clinic yard planter")
    p.put(8046, 11817, "carpentry_02_126", note="rain collector barrel")


def workshop(p):
    """Workshop 8030-8037 x 11813-11819: an open-front shed (red wood, back wall N, side walls, posts on the open
    south edge, flat roof) with workbench + pegboard, forge, anvil, tool cabinet, metal shelves and tyres; the work
    yard in front opens west onto the east lane and south onto the garden path: second workbench, log stacks,
    pallets, a crate, barrels, a lamp."""
    K = B.WOOD_RED
    x1, y1, x2, y2 = 8030, 11813, 8037, 11816
    p.fill(x1, y1, x2, 11819, DECK, note="workshop shed floor + yard deck")
    p.put(x1, y1, K["NW"], layer="wall", note="workshop shed NW corner", edge="NW")
    for x in range(x1 + 1, x2 + 1):
        p.wall_n(x, y1, K["N"], 0, "workshop shed back wall")
    for y in range(y1 + 1, y2 + 1):
        p.wall_w(x1, y, K.get("winW", K["W"]) if y == 11815 else K["W"], 0, "workshop shed W wall")
    for y in range(y1, y2 + 1):
        p.wall_w(x2 + 1, y, K["W"], 0, "workshop shed E wall")
    for x in (x1, 8034, x2 + 1):
        p.put(x, y2 + 1, K["SE"], layer="wall", note="workshop shed roof post (open front)", edge="SE")
    B.roof(p, x1, y1, x2, y2, B.ROOF["shed"], "workshop shed")
    p.cells(8030, y1, C.M["workbenchS"], "workshop workbench")
    p.cells(8030, y1, ["location_business_machinery_01_24", "location_business_machinery_01_25"], "pegboard over the workbench")
    p.put(8032, y1, "crafted_01_45", note="primitive forge")
    p.put(8033, y1, "location_business_machinery_01_32", note="red tool cabinet", face="S")
    p.cells(8034, y1, ["furniture_shelving_01_26", "furniture_shelving_01_27"], "workshop metal shelves")
    p.put(8036, y1, "location_business_machinery_01_52", note="tyres, 4 stacked")
    p.put(8037, y1, C.P["barrel"], note="barrel")
    p.put(8032, 11815, "crafted_01_18", note="blacksmith anvil", face="S")
    p.ceiling(8033, 11814, "x", "workshop shed")
    p.cells(8031, 11817, ["location_business_machinery_01_16", "location_business_machinery_01_17"], "yard workbench")
    p.cells(8036, 11817, ["camping_01_28", "camping_01_29"], "log stack")
    p.cells(8036, 11818, ["camping_01_30", "camping_01_31"], "log stack")
    p.put(8037, 11819, C.P["pallet"], note="pallet stock")
    p.put(8036, 11819, C.P["pallet"], note="pallet stock")
    p.put(8034, 11819, C.P["barrel"], note="barrel")
    p.put(8033, 11819, "carpentry_02_104", note="crate")
    p.put(8031, 11819, "carpentry_02_126", note="rain collector barrel")
    p.pillar(8030, 11819, "N", "workshop yard (east lane corner)")
    p.label(8033, 11816, "workshop")
    p.zone("Workshop (open shed + yard)", x1, y1, x2, 11819, COL["workshop"])


def garden(p):
    """Garden in the SE block 8030-8045 x 11821-11832 (R7 recipe): six raised beds 5 x 2 in plank frames on soil, the
    paths between them (2-wide middle path), a low wooden fence with a gate W (east lane, on the park's E-W path) and
    a gate N (east alley), a scarecrow in a bed, composters, rain barrels, a table with a bench, and a hand water pump
    with boulders (camping_01_64, infinite water: a gameplay item, see the report)."""
    gx1, gy1, gx2, gy2 = 8030, 11821, 8045, 11832
    K = C.KITS["fence"]
    p.fill(gx1, gy1, gx2, gy2, STONE_PATH, note="garden paths")
    p.put(gx1, gy1, K["NW"], layer="wall", edge="NW", note="garden fence NW corner")
    for x in range(gx1 + 1, gx2 + 1):
        if x == 8038:
            p.put(x, gy1, "fixtures_doors_fences_01_5", layer="wall", note="garden gate N (from the east alley)")
        else:
            p.wall_n(x, gy1, K["N"], 0, "garden fence N")
    for x in range(gx1, gx2 + 1):
        p.wall_n(x, gy2 + 1, K["N"], 0, "garden fence S")
    for y in range(gy1 + 1, gy2 + 1):
        if y == 11827:
            p.put(gx1, y, "fixtures_doors_fences_01_4", layer="wall", note="garden gate W (from the east lane)")
        else:
            p.wall_w(gx1, y, K["W"], 0, "garden fence W")
    for y in range(gy1, gy2 + 1):
        p.wall_w(gx2 + 1, y, K["W"], 0, "garden fence E")
    p.put(gx2 + 1, gy2 + 1, K["SE"], layer="wall", edge="SE", note="garden fence SE post")
    crops = [(71, "tomatoes"), (47, "potatoes"), (23, "cabbages"), (39, "carrots"), (79, "corn"), (95, "kale")]
    beds = [(8032, 11823), (8040, 11823), (8032, 11826), (8040, 11826), (8032, 11829), (8040, 11829)]
    for (bx, by), (b, what) in zip(beds, crops):
        bed(p, bx, by, bx + 4, by + 1, b, what, skip=(8034, 11826))
    p.put(8034, 11826, "location_farm_accesories_01_36", note="scarecrow (in the bed)")
    p.put(8031, 11832, "carpentry_02_116", note="composter")
    p.put(8032, 11832, "carpentry_02_117", note="composter")
    p.put(8030, 11832, "carpentry_02_126", note="rain collector barrel")
    p.put(8045, 11832, "carpentry_02_126", note="rain collector barrel")
    p.put(8037, 11831, "camping_01_64", note="hand water pump (infinite water: gameplay item)")
    p.put(8036, 11831, "boulders_4", note="boulder by the pump")
    p.put(8036, 11832, "boulders_10", note="stone by the pump")
    p.cells(8041, 11831, ["furniture_tables_high_01_52", "furniture_tables_high_01_53"], "garden table")
    p.bench(8041, 11832, "N", "garden, at the table", park=True)
    p.pillar(8029, 11826, "E", "garden gate W (east lane)")
    p.label(8038, 11825, "garden")
    p.zone("Garden (6 raised beds)", gx1, gy1, gx2, gy2, COL["garden"])


def bed(p, x1, y1, x2, y2, b, what, skip=()):
    """Raised bed x1..x2, y1..y2: soil, ripe crops (the last two growth stages before b), the plank frame recipe of
    docs/vanilla-refs.md (R7)."""
    soil = ["blends_natural_01_80", "blends_natural_01_85", "blends_natural_01_86", "blends_natural_01_87"]
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            p.put(x, y, soil[(x * 3 + y) % 4], layer="floor", note="raised bed soil")
            if (x, y) != tuple(skip):
                p.put(x, y, "vegetation_farming_01_%d" % (b - 1 if (x + y) % 2 else b - 2), note="garden: " + what)
    F = "location_community_park_01_%d"
    p.put(x1 - 1, y1 - 1, F % 25, note="bed frame")
    for x in range(x1, x2):
        p.put(x, y1 - 1, F % 28, note="bed frame")
        p.put(x, y2, F % 28, note="bed frame")
    p.put(x2, y1 - 1, F % 27, note="bed frame")
    for y in range(y1, y2):
        p.put(x1 - 1, y, F % 29, note="bed frame")
        p.put(x2, y, F % 29, note="bed frame")
    p.put(x1 - 1, y2, F % 26, note="bed frame")
    p.put(x2, y2, F % 24, note="bed frame")


# ================================================================================================ power
def power(p):
    """Six generator pads (vanilla yellow generators, kept running by the mod); main() prints the lamp coverage and
    the pzls lint rule light checks it again. Each pad is open air, with a fuel drum.
    1 north of the Guns shop (boardwalk north end, plaza, gate, shops 1-2)
    2 the alley behind Hardware / Food (shops 2-5, the square's west side): a 2-square slab, no fence
    3 south of the Services shop (shops 5-6, the park's west half): its back is the shop's south wall
    4 NE fuel depot (carport, service yard, car park)
    5 between the bar and the workshop (east band, square east, HQ): its back is the bar's south wall
    6 park SE corner (HQ back rooms, park, garden)"""
    B.pad(p, 1, 8003, 11784, 8005, 11785, (8004, 11784), "E", (8003, 11785), north=(8003, 8004, 8005),
          west=((8003, 11784), (8003, 11785)), note="north of the Guns shop")
    p.fill(STORE_X1, 11809, STORE_X1 + 1, 11809, B.PAD, note="generator pad 2: concrete slab (alley behind shops 3-4)")
    p.put(STORE_X1 + 1, 11809, B.FUEL, note="generator pad 2: fuel drum")
    p.generator(STORE_X1, 11809, "E", "generator 2: alley behind Hardware / Food")
    p.label(STORE_X1, 11809, "G2")
    B.pad(p, 3, 8003, 11833, 8005, 11834, (8004, 11834), "S", (8003, 11834),
          west=((8003, 11833), (8003, 11834)), note="south of the Services shop")
    B.pad(p, 4, 8043, 11784, 8045, 11785, (8044, 11784), "S", (8045, 11785), north=(8043, 8044, 8045),
          west=((8043, 11784), (8043, 11785)), note="NE fuel depot")
    B.pad(p, 5, 8034, 11811, 8036, 11812, (8035, 11811), "S", (8034, 11812), note="between the bar and the workshop")
    B.pad(p, 6, 8025, 11832, 8027, 11833, (8026, 11833), "S", (8025, 11832), north=(8025, 8026, 8027),
          west=((8025, 11832), (8025, 11833)), note="park SE corner")


def coverage(p):
    """(nearest generator distance, kind, x, y, note) for every light put up, worst first."""
    gens = p.power["generators"]
    out = []
    for kind, spr, x, y, face, note in p.lamps:
        d = min(math.hypot(x - g["x"], y - g["y"]) for g in gens)
        out.append((d, kind, x, y, note))
    return sorted(out, reverse=True)


# ================================================================================================ build
def build(store):
    p = PlanS("SafeTown shop row B - Main street with a boardwalk (56 shell)",
              "Concept B for the shop row: all 18 shops in six separate 12 x 7 buildings on the west side, fronts "
              "facing east under one continuous covered boardwalk, the square with the fire court in front of it, the "
              "HQ (B, unchanged), a public park south of the HQ, B's carport + service yard with a marked 8-stall car "
              "park off the gate street, the bar, workshop, barracks, clinic and garden on the east side. 56 x 56 "
              "palisade (OutpostX 7992, OutpostSize 56), B's gate, gate towers and corner towers rebuilt on it. "
              "No container / solid object on the mod's reserved squares (shop crates, lockers terminal, incinerator).",
              (X1 - 10, Y1 - 14, X2 + 11, Y2 + 9))
    p.store = store
    nf, ne = len(p.d["fills"]), len(p.d["entries"])
    p.terrain(clear=[(X1 - 6, Y1 - 2, X2 + 6, Y2 + 6)])
    p.context_fills, p.context_entries = p.d["fills"][nf:], p.d["entries"][ne:]
    del p.d["fills"][nf:], p.d["entries"][ne:]
    clear_rects(p)
    ground(p)
    B.perimeter(p)
    gate_and_plaza(p)
    shops_cfg = []
    shop_row(p, shops_cfg)
    boardwalk(p)
    back_lane(p)
    square(p)
    west_walk(p)
    B.hq(p, store)
    park(p)
    vehicle_area(p)
    east_ground(p)
    bar(p)
    barracks(p)
    clinic(p)
    clinic_yard(p)
    workshop(p)
    garden(p)
    power(p)
    B.glaze(p)
    order = {v: k for k, v in SHOP_IDS.items()}
    shops_cfg.sort(key=lambda s: order[s["id"]])
    p.config = {"OutpostX": OX, "OutpostY": OY, "OutpostZ": 0, "OutpostSize": S, "GateWidth": 5,
                "ZoneX1": OX - 15, "ZoneY1": OY - 18, "ZoneX2": OX + S + 15, "ZoneY2": OY + S + 15,
                "IncineratorX": INCINERATOR[0], "IncineratorY": INCINERATOR[1], "IncineratorZ": 0,
                "WorkerHomeX": 8036, "WorkerHomeY": 11787, "WorkerHomeZ": 0,
                "LockerX": LOCKER[0], "LockerY": LOCKER[1], "LockerZ": 0, "LockerFacing": "N",
                "GuardCount": 6, "Towers": True, "PatrolCount": 4,
                "notes": ["OutpostX / OutpostSize: the 56 shell (B: 7998 / 44). Zone* is a PROPOSED NonPvp rect grown "
                          "with it (B today: 7983..8057 x 11764..11841); the mod's zone, patrol, protectArea and "
                          "workers.area must follow it.",
                          "Spawn moved to the arrival plaza (mod_anchors spawn 8012,11791); the mod spawns at that "
                          "point +-2 x / +2 y, all free."],
                "live_shops": shops_cfg}
    p.d["power"] = p.power
    p.d["anchors"] = p.reach
    p.d["mannequins"] = p.mannequins
    return p


def main():
    store = SpriteStore()
    p = build(store)
    probs = p.lint(store)
    path = os.path.join(HERE, "boardwalk.json")
    p.save(path)
    pv = copy.deepcopy(p.d)
    pv["name"] = p.d["name"] + " - PREVIEW with mod objects (render only, never apply)"
    pv["fills"] = copy.deepcopy(p.context_fills) + pv["fills"]
    pv["entries"] = copy.deepcopy(p.context_entries) + pv["entries"] + copy.deepcopy(p.preview)
    ppath = os.path.join(HERE, "boardwalk_preview.json")
    L.validate(pv, ppath)
    L.save(pv, ppath)
    print("%d entries, %d fills, %d zones, %d labels, %d anchors, %d mod objects (preview), %d mannequins -> %s" % (
        len(p.d["entries"]), len(p.d["fills"]), len(p.d["zones"]), len(p.d["labels"]), len(p.reach),
        len(p.preview), len(p.mannequins), path))
    worst = coverage(p)
    print("lights: %d, worst generator distance %.1f (%s at %d,%d: %s)" % ((len(worst),) + worst[0]))
    for d, kind, x, y, note in worst:
        if d > 20:
            print("  UNPOWERED %.1f %s at %d,%d (%s)" % (d, kind, x, y, note))
    for pr in probs:
        print("  CHECK", pr)


if __name__ == "__main__":
    main()
