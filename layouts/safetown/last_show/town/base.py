"""Base of SafeTown "The Last Show" (BUILD.md is the contract): ground, car park, houses, roofs, gates, stairs, power.

Import only what is listed here; never edit this file from another part:

    from town import base as T
    def build(p):                       # p = T.Town
        r = T.ROOMS["shop1"]            # inner rectangle r["rect"], r["doors"], r["windows"], r["mat"], r["z"]
        s = T.SHOPS[1]                  # crates, buyers, mannequins

T.K is ../core.py (palettes K.P, K.M, K.G ...). Town has PlanA's helpers (put, fill, cells, multi, pillar, ceiling,
wall_lamp ...) plus those below. Walls go through p.wall()/p.front(): they are written once, at the end, by
p.finish(), so party walls and corners come out as single pieces.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(HERE) not in sys.path:
    sys.path.insert(0, os.path.dirname(HERE))
import core as K  # noqa: E402
from .roofcheck import WALL_W  # noqa: E402

BOUNDS = (7940, 11730, 8080, 11860)
SITE = (7961, 11780, 8048, 11850)                          # what the safe zone itself covers, S of the street
PARK = (7998, 11753, 8028, 11773)                          # car park across the road

# =============================================================================================== materials
H1, H2 = "walls_exterior_house_01_%d", "walls_exterior_house_02_%d"


def fam(t, b, win=8, door=10):
    """Wall family of a vanilla sheet: W, N, NW, SE on b.., window and door frames at fixed offsets."""
    return dict(W=t % b, N=t % (b + 1), NW=t % (b + 2), SE=t % (b + 3), winW=t % (b + win), winN=t % (b + win + 1),
                doorW=t % (b + door), doorN=t % (b + door + 1))


# name: (walls, gable sheet number, gable base 0 / 48, parapet family of walls_exterior_house_low_01)
MAT = {
    "redbrick": (fam(H1, 4), 1, 48, 4), "orange": (fam(H1, 16), 2, 0, 24), "white": (fam(H1, 32), 3, 0, 72),
    "darkbrick": (fam(H1, 52), 4, 0, 28), "stone": (fam(H2, 0), 4, 48, 48), "greybrick": (fam(H2, 16), 5, 48, 48),
    "blue": (fam(H2, 20), 6, 0, 0), "yellow": (fam(H2, 32), 6, 48, 72), "green": (fam(H2, 52), 8, 0, 76),
    "rust": (fam(H2, 64), 8, 48, 96), "pink": (fam(H2, 68), 9, 0, 72), "sage": (fam(H2, 80), 9, 48, 76),
    "umber": (fam(H2, 96), 10, 48, 120), "tanblock": (fam("walls_commercial_03_%d", 16), 12, 0, 72),
    "redwood": (fam("walls_exterior_wooden_01_%d", 0), 17, 0, 96),
    "wood": (fam("walls_exterior_wooden_01_%d", 24), 17, 48, 120),
    "palewood": (fam("walls_exterior_wooden_02_%d", 0), 18, 48, 72),
    "teal": (dict(W="location_restaurant_diner_01_0", N="location_restaurant_diner_01_1",
                  NW="location_restaurant_diner_01_2", SE="location_restaurant_diner_01_3",
                  winW="location_restaurant_diner_01_22", winN="location_restaurant_diner_01_23",
                  doorW="location_restaurant_diner_01_4", doorN="location_restaurant_diner_01_5"), 9, 48, 76),
    "mint": (fam("walls_interior_house_02_%d", 0), 0, 0, 76), "tan": (fam("walls_interior_house_01_%d", 52), 0, 0, 72),
}
ROOFS = dict(slate=1, bark=2, white=3, glass=4, moss=5, stone=6, tan=7, green=8, red=9, rust=10)    # roofs_30_NN
SHOPFRONT = {   # glass W / N, door frame W / N, glass door W / N
    "dark": ("walls_commercial_01_16", "walls_commercial_01_17", "walls_commercial_01_26", "walls_commercial_01_27",
             "fixtures_doors_01_48", "fixtures_doors_01_49"),
    "red": ("walls_commercial_01_0", "walls_commercial_01_1", "walls_commercial_01_8", "walls_commercial_01_9",
            "fixtures_doors_01_36", "fixtures_doors_01_37"),
    "black": ("walls_commercial_01_32", "walls_commercial_01_33", "walls_commercial_01_42", "walls_commercial_01_43",
              "fixtures_doors_01_48", "fixtures_doors_01_49"),
    "panel": ("walls_commercial_01_40", "walls_commercial_01_41", "walls_commercial_01_42", "walls_commercial_01_43",
              "fixtures_doors_01_48", "fixtures_doors_01_49"),
}
DOORS = {k: ("fixtures_doors_%s_%d" % (s, n), "fixtures_doors_%s_%d" % (s, n + 1)) for k, s, n in (
    ("white", "01", 0), ("brown", "01", 4), ("gold", "01", 8), ("red", "01", 12), ("black", "01", 20),
    ("clinic", "01", 24), ("grey", "01", 52), ("sky", "02", 0))}
ROLLER = {"r": ["walls_garage_02_%d" % n for n in (35, 36, 37)], "R": ["walls_garage_02_%d" % n for n in (43, 44, 45)],
          "wr": ["walls_garage_02_%d" % n for n in (34, 33, 32)], "wR": ["walls_garage_02_%d" % n for n in (42, 41, 40)]}
AWN = dict(red=(100, 101), blue=(84, 85), orange=(132, 133), black=(116, 117), plain=(128, 129), green=(160, 161),
           navy=(152, 153), scarlet=(144, 145),
           green_s=(112, 113), ink_s=(114, 115), grey_s=(120, 121), red_s=(122, 123))  # walls_decoration_01: faces S, faces E; _s = shallow, glass stays in view
SHUT = dict(white=16, blue=20, wood=24, navy=28, maroon=32)                # fixtures_windows_detailing_01
RAIL = dict(N="fixtures_railings_01_25", W="fixtures_railings_01_24", SE="fixtures_railings_01_27")
RAIL_W = dict(N="fixtures_railings_01_65", W="fixtures_railings_01_64")
CHAIN = dict(N="fencing_01_57", W="fencing_01_58", NW="fencing_01_60")     # tall wire fence: closes, not a wall
IRON = dict(N="fencing_01_65", W="fencing_01_66", NW="fencing_01_68")
LOWWIRE = dict(N="fencing_01_25", W="fencing_01_26", NW="fencing_01_28")
STONE_LOW = dict(N="walls_exterior_house_low_01_49", W="walls_exterior_house_low_01_48")
WHITE = K.SCREEN_WALL
STEEL = fam("industry_trucks_01_%d", 48)
TRUCK = fam("industry_trucks_01_%d", 0)
SCAFFOLD = dict(N="constructedobjects_01_69", W="constructedobjects_01_68")
STAIR_N = ["fixtures_stairs_01_%d" % n for n in (24, 25, 26)]              # bottom, middle, top: climbs north
DARK = "floors_interior_tilesandwood_01_46"
PLANKS, TAR = "carpentry_02_57", K.FLAT_ROOF
GRASS = ["blends_natural_01_%d" % n for n in (16, 21, 22, 23)]
EARTH = ["blends_natural_01_64", "blends_natural_01_70", "blends_natural_01_71"]
GRAVEL = ["floors_exterior_natural_01_10", "floors_exterior_natural_01_11"]
BARE = ("blends_natural_01_64", "blends_natural_01_7", "floors_exterior_natural_01", "floors_exterior_tilesandstone_01")   # floors grass grows over
PAVERS = ["floors_exterior_tilesandstone_01_5", K.PAVE, K.PAVE]
TH = "location_entertainment_theatre_01_%d"
# closing leaves: roller doors like the garage's (open sprite n + 8), a 4-wide red plank double gate
GATE_LEAF_CLOSED = {"car": [35, 36, 36, 36, 36, 37], "foot": [35, 36, 37]}  # walls_garage_02_N, W to E


def h(x, y, n):
    return ((x * 7349 + y * 9151 + x * y * 31) >> 2) % n


def sn(x, y, s, k=0):
    """Smooth noise 0..1 with patches about `s` squares wide (k = another pattern): edges that wander, not a checkerboard."""
    def v(i, j):
        n = (i * 374761393 + j * 668265263 + k * 974711) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
        return ((n ^ (n >> 16)) & 0xffff) / 65535.0
    i, j, a, b = x // s, y // s, x % s / float(s), y % s / float(s)
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (v(i, j) * (1 - a) + v(i + 1, j) * a) * (1 - b) + (v(i, j + 1) * (1 - a) + v(i + 1, j + 1) * a) * b


# =============================================================================================== rooms
ROOMS = {}


def R(key, x1, y1, x2, y2, mat, z=0, levels=1, N="", S="", W="", E="", shop="dark", door="brown", shut=None, floor=DARK,
      holes=(), use="", part=""):
    """One storey of a house. N / S (west to east) and W / E (north to south): '#' wall, 'w' window, 'd' door,
    'g' shop glass, 'D' glass door, 'r' / 'R' roller door closed / open, 'G' big diner window (3 cells), 'o' door
    frame without a leaf, 'l' low wall under a counter, '.' nothing. holes: floor rectangles left out (stairs come up there)."""
    fronts = {}
    for side, row, n in (("N", N, x2 - x1 + 1), ("S", S, x2 - x1 + 1), ("W", W, y2 - y1 + 1), ("E", E, y2 - y1 + 1)):
        row = row or "#" * n
        if len(row) != n:
            raise ValueError("%s: front %s %r needs %d cells" % (key, side, row, n))
        fronts[side] = row
    doors, windows = [], []
    for side, row in fronts.items():
        for i, c in enumerate(row):
            x, y = (x1 + i, y1 if side == "N" else y2) if side in "NS" else (x1 if side == "W" else x2, y1 + i)
            if c in "dDRro.":
                doors.append((side, x, y))                  # (side, inner square)
            elif c in "wgG":
                windows.append((side, x, y))
    ROOMS[key] = dict(key=key, rect=(x1, y1, x2, y2), z=z, mat=mat, kit=MAT[mat][0], fronts=fronts, doors=doors,
                      windows=windows, shop=shop, door=door, shut=shut, floor=floor, holes=list(holes), use=use, part=part)


LOCKER_FLOOR, GUARD_FLOOR = "floors_interior_tilesandwood_01_13", "floors_interior_tilesandwood_01_43"   # brown tile, boards
TILE, WOODF, CONC = "floors_interior_tilesandwood_01_42", DARK, K.G["concrete"]
# N row: the ground floor stands two squares in front of the upper floor, its roof is the gallery
R("shop1", 7975, 11784, 7981, 11795, "redbrick", W="########d###", S="#ggDgg#", floor=TILE, use="Till Tomorrow: food, kitchen", part="shops_a")
R("shop2", 7982, 11784, 7986, 11795, "white", S="#gDg#", shop="red", floor=TILE, use="Red Cross: medical", part="shops_a")
R("shop3", 7987, 11784, 7993, 11795, "yellow", S="#ggDgg#", floor=WOODF, use="Second Shift: clothing, accessories", part="shops_a")
R("shop4", 7994, 11788, 7998, 11799, "sage", N="##d##", S="#gDg#", shop="red", floor=WOODF, use="Quiet Frequency: books, electronics", part="shops_a")
R("shop1_up", 7975, 11784, 7981, 11793, "redbrick", 1, S="#d#####", W="#w##w#####", use="guards' watch room, stairs to the corner roof", part="shops_a")
R("shop2_up", 7982, 11784, 7986, 11793, "white", 1, S="####d", use="spare room (optional)", part="shops_a")
R("shop3_up", 7987, 11784, 7993, 11793, "yellow", 1, S="#w#d#w#", shut="maroon", use="rooms to let (optional)", part="shops_a")
# W column
R("shop6", 7966, 11794, 7974, 11800, "orange", E="##gDgg#", floor=WOODF, use="Crooked Nail: tools, building", part="shops_b")
R("shop8", 7966, 11801, 7974, 11805, "pink", E="#gDg#", shop="red", floor=WOODF, use="Lost and Found: misc", part="shops_b")
R("shop5", 7966, 11806, 7974, 11810, "tanblock", E="#gDg#", shop="dark", floor=TILE, use="Last Mile: vehicle", part="shops_a")
R("shop7", 7966, 11811, 7975, 11815, "wood", E="#gdg#", shop="red", door="gold", floor=WOODF, use="Out of Town: outdoors, bags", part="shops_b")
R("shop9", 7966, 11816, 7974, 11820, "stone", E="#gdg#", shop="black", door="black", floor=CONC, use="Close Quarters: melee, armor", part="shops_b")
R("shop10", 7966, 11821, 7975, 11826, "darkbrick", E="#gDgg#", floor=WOODF, use="Gun Shop: firearms, ammo, gunparts", part="shops_b")
R("shop8_up", 7966, 11801, 7974, 11805, "pink", 1, N="#######d#", S="#######d#", E="#w#w#", door="white", shut="white", use="roof walk goes through", part="service")
R("shop7_up", 7966, 11811, 7975, 11815, "wood", 1, N="#######d##", S="#######d##", E="#w#w#", door="gold", use="roof walk goes through", part="service")
R("shop10_up", 7966, 11821, 7975, 11826, "darkbrick", 1, N="#######d##", S="##w####d##", E="#w##w#", use="guard room W, stairs to the gun shop roof", part="service")
R("diner", 7966, 11827, 7979, 11834, "teal", E="#GGG#dw#", S="##w##wdGGG#w##", door="red", floor="location_restaurant_diner_01_40", use="diner + kitchen, serving window E", part="social")
R("greenhouse", 7972, 11835, 7979, 11840, "white", W="#wwww#", S="wwwwwwww", E="ww#d#w", door="white", floor=K.PATH_STONE, use="greenhouse", part="social")
# screen house
R("lockers", 7999, 11788, 8016, 11798, "blue", N="##d###w#####w##w##", E="#w####w##d#", door="grey", floor=LOCKER_FLOOR, use="lockers W of x 8007, guard room E of it", part="service")
R("dorm", 7999, 11788, 8016, 11798, "blue", 1, W="###d#######", N="##w###w###w###w###", E="#w##w##w###", door="red", shut="white", holes=[(8015, 11790, 8015, 11792)], use="guards' dormitory, film store", part="service")
# garage, gatehouse, E side
GARAGE_SHUT = True         # closed roller doors: players open them, and only bays placed closed make the garage a room (roofcheck.py)
R("garage", 8017, 11784, 8025, 11793, "tanblock", N="##w###w##", S="#rrr#rrr#" if GARAGE_SHUT else "#RRR#RRR#", floor=CONC, use="garage, 2 bays x 8018-8020 / 8022-8024", part="service")
R("gate_office", 8035, 11783, 8038, 11791, "stone", S="#dw#", door="black", use="gate office", part="service")
R("gate_up", 8026, 11783, 8038, 11791, "white", 1, N="#w#ww####ww#w", S="#w##w#ww#w##w", E="###w##d##", shut="maroon", use="gatehouse upper floor, clock room", part="service")
R("guardhouse", 8039, 11784, 8046, 11793, "greybrick", S="d#######", N="##w##w##", door="grey", use="guard room, armoury", part="service")
R("parts", 8041, 11794, 8046, 11800, "redbrick", W="###rrr#", S="d#####", floor=CONC, use="tyre and parts store of the garage", part="service")
R("bunkhouse", 8041, 11806, 8046, 11814, "wood", W="#d#w##w##", door="brown", floor=WOODF, use="workers' bunkhouse (mod workers' home)", part="service")
R("trailer", 8039, 11815, 8046, 11817, "white", N="oo######", floor=CONC, use="dead lorry trailer, scrap store, two door openings N at x 8039-8040", part="service")
# clinic, bar, workshop, S side
R("clinic", 8017, 11803, 8025, 11811, "sage", W="#w##w##w#", E="#ggDgg#w#", shop="panel", floor="floors_interior_tilesandwood_01_12", use="clinic: 2 beds, dressing room, observation", part="service")
R("bar", 8013, 11815, 8025, 11822, "redwood", W="##w##w##", S="#w#dw##lllll#", door="gold", floor=WOODF, use="bar, outdoor counter S at x 8020-8024", part="social")
R("booth", 8006, 11815, 8009, 11817, "mint", N="#ww#", S="#d##", door="white", floor=WOODF, use="projection booth, looks N at the screen", part="social")
R("workshop", 8026, 11815, 8038, 11821, "palewood", N="##w##d##w####", S="#w####rrr#dw#", door="brown", floor=CONC, use="workshop", part="service")
R("brewhouse", 8010, 11831, 8019, 11834, "umber", N="##w#d##w##", S="##w####w##", door="brown", floor=CONC, use="brewhouse and store of the bar", part="social")
R("henhouse", 8003, 11835, 8007, 11838, "palewood", N="##d##", door="brown", floor="blends_natural_01_64", use="hen house", part="social")
R("cottage", 7999, 11839, 8007, 11847, "white", W="###d##w##", S="##w###w##", E="###w##w##", shut="navy", door="white", floor=WOODF, use="gardener's cottage", part="social")
R("lookout", 8033, 11829, 8038, 11834, "rust", N="##d###", S="#w##w#", E="##w###", door="grey", floor=CONC, use="S guard room, stairs to its roof", part="service")

# =============================================================================================== shops
def _shop(n, name, room, facing, crates, mannequins):
    dx, dy = dict(S=(0, 1), E=(1, 0))[facing]
    x1, y1, x2, y2 = ROOMS[room]["rect"]
    return dict(n=n, name=name, room=room, rows=(y1, y2), facing=facing,
                crates={i: (x, y, 0) for i, x, y in crates},
                buyers={i: (x + dx, y + dy, 0) for i, x, y in crates},
                mannequins={i: (x, y, 0) for i, x, y in mannequins})


SHOPS = {
    1: _shop(1, "Till Tomorrow", "shop1", "S", [("food", 7977, 11788), ("kitchen", 7979, 11788)], [("food", 7976, 11795), ("kitchen", 7980, 11795)]),
    2: _shop(2, "Red Cross", "shop2", "S", [("medical", 7984, 11788)], [("medical", 7983, 11795)]),
    3: _shop(3, "Second Shift", "shop3", "S", [("clothing", 7989, 11788), ("accessories", 7991, 11788)], [("clothing", 7988, 11795), ("accessories", 7992, 11795)]),
    4: _shop(4, "Quiet Frequency", "shop4", "S", [("books", 7995, 11791), ("electronics", 7997, 11791)], [("electronics", 7997, 11799)]),
    5: _shop(5, "Last Mile", "shop5", "E", [("vehicle", 7969, 11808)], [("vehicle", 7974, 11807)]),
    6: _shop(6, "Crooked Nail", "shop6", "E", [("tools", 7969, 11796), ("building", 7969, 11798)], [("tools", 7974, 11799)]),
    7: _shop(7, "Out of Town", "shop7", "E", [("outdoors", 7969, 11812), ("bags", 7969, 11814)], [("outdoors", 7975, 11812), ("bags", 7975, 11814)]),
    8: _shop(8, "Lost and Found", "shop8", "E", [("misc", 7969, 11803)], [("misc", 7974, 11802)]),
    9: _shop(9, "Close Quarters", "shop9", "E", [("melee", 7969, 11817), ("armor", 7969, 11819)], [("armor", 7974, 11817)]),
    10: _shop(10, "Gun Shop", "shop10", "E", [("firearms", 7969, 11822), ("ammo", 7969, 11823), ("gunparts", 7969, 11825)], [("firearms", 7975, 11825)]),
}
assert sorted(i for s in SHOPS.values() for i in s["crates"]) == sorted(K.SHOP_IDS)

# =============================================================================================== zones, posts, gates, power
C_ = K.COL
ZONES = {   # name: (x1, y1, x2, y2, colour, what)
    "car_park": (7998, 11755, 8027, 11770, C_["parking"], "20 stalls, two rows of 10, aisle y 11760-11765"),
    "car_park_walk": (7998, 11771, 8028, 11773, C_["walk"], "people: along the S edge to the crossing"),
    "car_court": (8029, 11792, 8040, 11814, C_["parking"], "cars: turn here"),
    "garage_apron": (8017, 11794, 8028, 11802, C_["motor"], "cars: in front of the bays"),
    "drop_off": (8026, 11803, 8030, 11809, C_["clinic"], "clinic drop-off under the canopy"),
    "service_bays": (8036, 11808, 8040, 11813, C_["parking"], "2 service places"),
    "passage": (8017, 11812, 8025, 11814, C_["walk"], "people only, keep free"),
    "inner_court": (7976, 11796, 8016, 11830, C_["plaza"], "pavers"),
    "cinema": (8000, 11800, 8013, 11810, C_["cinema"], "stage y 11800-11801, seats face N, last row not S of y 11810 (bar roof hides y 11811+), x >= 8014 hidden by the clinic"),
    "fire_court": (7985, 11812, 7995, 11822, C_["fire"], "fire at 7990,11817"),
    "maples": (7982, 11803, 7989, 11810, C_["garden"], "old maples and benches"),
    "lawn": (7988, 11824, 8006, 11834, C_["garden"], "lawn, children's corner"),
    "diner_terrace": (7980, 11827, 7987, 11834, C_["diner"], "deck"),
    "bar_quiet": (8010, 11815, 8012, 11822, C_["bar"], "the bar's quiet corner"),
    "beer_garden": (8008, 11823, 8025, 11830, C_["bar"], "stools y 11823 at the counter, under the awning"),
    "bar_roof": (8013, 11815, 8025, 11822, C_["bar"], "terrace on level 1"),
    "garden": (7980, 11836, 7998, 11846, C_["garden"], "beds, composter, upholstery corner"),
    "workshop_yard": (8026, 11822, 8032, 11830, C_["workshop"], "yard"),
    "incinerator_yard": (8033, 11823, 8038, 11828, C_["service"], "incinerator"),
}
FIRE_AT = (7990, 11817)
SCREEN = dict(x=(8001, 8014), y=11799, levels=(1, 2, 3), base=0)            # white face on the N edge of row 11799
LOCKER, LOCKER_USE = (8003, 11788), (8003, 11789)                           # terminal faces S
INCINERATOR, INC_STAND = (8037, 11825), (8036, 11825)
WORKER_HOME = (8040, 11807)
PUMP = (7990, 11841)
SPAWNS = [(8000, 11813), (7998, 11813), (8002, 11813), (8000, 11812)]
# name, square + level, what the way up is, first square of the stairs
GUARDS = [("gate roof", 8044, 11787, 1, "stairs in the car court", (8040, 11797)),
          ("corner roof", 7979, 11792, 2, "gallery -> shop 1 upstairs -> stairs", (7976, 11791)),
          ("gun shop roof", 7973, 11825, 2, "gallery -> roof walk -> gun shop upstairs -> stairs", (7967, 11826)),
          ("screen house roof", 8007, 11789, 2, "lockers -> stairs -> dormitory -> stairs", (8015, 11793)),
          ("clinic roof", 8023, 11804, 1, "bar roof stairs -> bridge", (8014, 11826)),
          ("south lookout", 8035, 11833, 1, "stairs in the lookout house", (8037, 11834))]
# the mod's six guard anchors (names as in stripmall.json): g1 / g2 watch the road W and E of the gate, t1-t4 the corners
MOD_GUARDS = {"screen house roof": "g1", "gate roof": "g2", "corner roof": "t1 NW", "clinic roof": "t2 NE",
              "gun shop roof": "t3 SW", "south lookout": "t4 SE"}
STAIRS = [  # landing x, y on level z + 1; flight comes up from the south: y + 3 .. y + 1
    (8040, 11793, 0, "gate roof"), (7993, 11795, 0, "gallery"), (7976, 11787, 1, "corner roof"), (7967, 11822, 1, "gun shop roof"),
    (8015, 11789, 0, "dormitory"), (8012, 11789, 1, "screen house roof"), (8014, 11822, 0, "bar roof"), (8037, 11830, 0, "south lookout")]
HATCHES = [s for s in STAIRS if s[3] in ("corner roof", "gun shop roof", "dormitory", "screen house roof", "south lookout")]
GATES = {   # closing line = WallN edge of row y over x1..x2
    "car": dict(x=(8029, 8034), y=11792, kind="roller door, 6 wide", leaf="walls_garage_02 43-45 open / 35-37 closed"),
    "foot": dict(x=(8026, 8028), y=11792, kind="roller door, 3 wide", leaf="walls_garage_02 43-45 open / 35-37 closed"),
    "patrol": dict(x=(8028, 8031), y=11835, kind="red plank double gate, 4 wide", leaf="fixtures_doors_fences_01"),
}
# These engine classes crash the server without a container. Mod 0.9.22+ lets them keep it, locked; 0.9.21 strips it: for
# that version switch this off, the plain stand-ins of APPLIANCES are placed then (build_town.py --check watches it).
SAFE_APPLIANCES = True
CRASH_TYPES = ("IsoCombinationWasherDryer", "IsoClothingWasher", "IsoClothingDryer", "IsoStackedWasherDryer", "IsoFireplace")
APPLIANCES = {           # x, y: (appliance, facing, note), (stand-in without an IsoType, facing, note)
    (8017, 11805): (("appliances_laundry_01_1", "E", "the last old washer of A-1 Laundry (decor)"),
                    ("appliances_laundry_01_25", "W", "canvas bin of A-1 Laundry, used sheets (decor)")),
    (7979, 11784): (("appliances_cooking_01_17", "S", "Till Tomorrow: wood stove (decor)"),
                    ("fixtures_counters_01_37", "S", "Till Tomorrow: steel table (decor)")),
    (7972, 11821): (("appliances_cooking_01_17", "S", "Gun Shop: wood stove, cold (decor, no container)"),
                    ("furniture_tables_low_01_13", "S", "Gun Shop: low table by the old hunter's chair (decor, no container)")),
    (8014, 11788): (("appliances_cooking_01_17", "S", "wood stove (decor)"),
                    ("furniture_storage_01_33", "S", "dark drawers of the guard on duty (decor)")),
    (8039, 11784): (("appliances_cooking_01_17", "S", "wood stove (decor)"),
                    ("furniture_storage_01_52", "S", "side table at the sofa (decor)")),
    (8037, 11829): (("appliances_cooking_01_17", "S", "wood stove (decor)"),
                    ("crafted_01_39", None, "fire bucket")),
    (8001, 11839): (("appliances_cooking_01_17", "S", "wood stove (decor)"),
                    ("fixtures_counters_01_13", "S", "kitchen counter")),
    (8041, 11814): (("appliances_cooking_01_16", "E", "wood stove (decor)"),
                    ("furniture_storage_01_49", "E", "bedside drawers (decor)")),
}
SHED_ROOF = True         # one switch for the roofs of all generator sheds (False = four walls and a door, open sky)
# x, y, facing, where, door side, wall kit: each generator has its own privy-sized shed, 1 free square from every building,
# diagonals too: Build 42 joins closed roofed areas that touch into one building and its exhaust makes all of it toxic
# (pzls.lint.shed_faults, checked by build_town.py). Every square of every room and every lamp is within 20 of one of them.
GENERATORS = [
    (7970, 11792, "S", "store yard NW", "S", "wood"), (7995, 11785, "E", "back yard behind shop 4", "E", "umber"),
    (8018, 11782, "E", "forecourt, W of the neon", "E", "blue"), (7964, 11827, "S", "W side, behind the gun shop", "S", "wood"),
    (8008, 11833, "N", "gap beside the brewhouse", "N", "umber"), (8034, 11813, "N", "S edge of the car court", "N", "palewood"),
    (8048, 11785, "S", "E side, behind the guard house", "S", "blue"), (8040, 11833, "S", "E side of the lookout house", "S", "wood"),
    (8015, 11754, "E", "N of the car park", "E", "blue")]


# =============================================================================================== the plan
def beside_room(x, y, z):
    """Is the W edge of this square the W or E wall of a room?"""
    return any(r["z"] == z and r["rect"][0] <= a <= r["rect"][2] and r["rect"][1] <= y <= r["rect"][3] for r in ROOMS.values() for a in (x - 1, x))


class Town(K.LastShow):
    """PlanA helpers + an edge painter for walls, houses by ROOMS key, roofs, railings, stairs, awnings, signs."""

    def __init__(self, store):
        K.A.PlanA.__init__(self, 'SafeTown "The Last Show"',
                           "Courtyard town: joined houses are the wall, car court, inner court with a drive-in screen, "
                           "car park for 20 across the road.", BOUNDS)
        self.store, self.crates, self.parts = store, {}, []
        self.edges = {}                                   # (x, y, z, 'N'|'W') -> (sprite, kit or None, plain?, note)

    # -- walls
    def wall(self, x, y, side, sprite, z=0, note="wall", kit=None, plain=True, over=False):
        """One wall piece on the N or W edge of (x, y). The first piece on an edge wins; a door, window or shopfront
        (plain=False) replaces a plain wall there; over=True always replaces."""
        key = (x, y, z, side)
        old = self.edges.get(key)
        if old is None or over or (old[2] and not plain):
            self.edges[key] = (sprite, kit, plain, note)

    def run_n(self, x1, x2, y, kit, z=0, note="wall", gaps=()):
        for x in range(x1, x2 + 1):
            if x not in gaps:
                self.wall(x, y, "N", kit["N"], z, note, kit)

    def run_w(self, x, y1, y2, kit, z=0, note="wall", gaps=()):
        for y in range(y1, y2 + 1):
            if y not in gaps:
                self.wall(x, y, "W", kit["W"], z, note, kit)

    def front(self, key, side, z=None):
        """Draw one side of ROOMS[key]."""
        r = ROOMS[key]
        k, row, z = r["kit"], r["fronts"][side], r["z"] if z is None else z
        x1, y1, x2, y2 = r["rect"]
        note, sh = key, SHOPFRONT[r["shop"]]
        d = "N" if side in "NS" else "W"
        j = 1 if d == "N" else 0
        n = 0
        while n < len(row):
            c = row[n]
            m = n
            while m < len(row) and row[m] == c:
                m += 1
            for i in range(n, m):
                x, y = (x1 + i, y1 if side == "N" else y2 + 1) if d == "N" else (x1 if side == "W" else x2 + 1, y1 + i)
                a, b = i - n, m - n
                if c == "#":
                    self.wall(x, y, d, k[d], z, note, k)
                elif c == "w":
                    self.wall(x, y, d, k["win" + d], z, note, k, False)
                    self.put(x, y, "fixtures_windows_01_%d" % j, z=z, layer="wall", note="window")
                    if r["shut"] and side in "SE":
                        b0 = SHUT[r["shut"]] + 2 * j
                        for ok, dx, dy, s in ((i > 0 and row[i - 1] == "#", -1, -1, b0 if j else b0 + 1),
                                              (i + 1 < len(row) and row[i + 1] == "#", 1, 1, b0 + 1 if j else b0)):
                            if ok:
                                self.put(x + (dx if j else 0), y + (0 if j else dy), "fixtures_windows_detailing_01_%d" % s,
                                         z=z, layer="wall", note="shutter")
                elif c in "do":
                    self.wall(x, y, d, k["door" + d], z, note, k, False)
                    if c == "d":
                        self.put(x, y, DOORS[r["door"]][j], z=z, layer="wall", note=note + " door")
                elif c == "g":
                    self.wall(x, y, d, sh[j], z, note + " shop window", None, False)
                elif c == "D":
                    self.wall(x, y, d, sh[2 + j], z, note, None, False)
                    self.put(x, y, sh[4 + j], z=z, layer="wall", note=note + " shop door")
                elif c == "l":                              # closes the room for the game (roofcheck.py), still open to talk over
                    self.wall(x, y, d, "walls_exterior_house_low_01_%d" % (MAT[r["mat"]][3] + j), z, note + " low wall", None, False)
                elif c in "rR":
                    s = ROLLER[c if j else "w" + c]
                    self.wall(x, y, d, s[0 if a == 0 else 2 if a == b - 1 else 1], z, note + " roller door", None, False)
                elif c == "G":
                    self.wall(x, y, d, "location_restaurant_diner_01_%d" % ((11, 12, 13) if j else (10, 9, 8))[a % 3], z,
                              note + " big window", None, False)
            n = m

    def house(self, key, sides="NWSE", post=True):
        """Floor and walls of one ROOMS entry."""
        r = ROOMS[key]
        x1, y1, x2, y2 = r["rect"]
        self.fill(x1, y1, x2, y2, r["floor"], z=r["z"], note=key + " floor", skip=r["holes"])
        for s in sides:
            self.front(key, s)
        if post and "SE" in r["kit"]:
            self.put(x2 + 1, y2 + 1, r["kit"]["SE"], z=r["z"], layer="wall", note=key + " corner")

    def lint(self, store):
        """The plan's checks, except: a hanging awning (CustomName Canopy, IsHigh, not solid) is no second object on its square.
        Vanilla hangs them over seats all the time: the diner trailer at 10632,10024-10030 has this very bar stool,
        location_restaurant_bar_01_26, under walls_decoration_01_133; 405 seats under canopies in five searched areas."""
        def hangs(s):
            q = store.tiledefs.get(s)
            return q.get("CustomName") == "Canopy" and "IsHigh" in q and not any(k in q for k in ("solid", "solidtrans"))
        return [m for m in super().lint(store) if not (m.startswith("two blocking objects") and
                                                       any(hangs(s) for s in m.split(": ", 1)[-1].split(" + ")))]

    def grass_edges(self):
        """Vanilla's soft edge: grass blend tiles (blends_natural_01_17..31) on bare ground next to our grass."""
        floor = {}
        for f in self.d["fills"]:
            if f["z"] == 0:
                skip = f.get("skip") or []
                for x in range(f["x1"], f["x2"] + 1):
                    for y in range(f["y1"], f["y2"] + 1):
                        if not any(k["x1"] <= x <= k["x2"] and k["y1"] <= y <= k["y2"] for k in skip):
                            floor[(x, y)] = (f["sprite"], f.get("note", ""))
        rooms = {(x, y) for r in ROOMS.values() if r["z"] == 0 for x in range(r["rect"][0], r["rect"][2] + 1)
                 for y in range(r["rect"][1], r["rect"][3] + 1)}
        green = {q for q, (s, n) in floor.items() if s in GRASS and q not in rooms}
        out = []
        for x, y in sorted({(x + a, y + b) for x, y in green for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))} - green - rooms):
            s, note = floor.get((x, y), (None, ""))
            if s is None and y < 11781 or s and not s.startswith(BARE) or "bed" in note:
                continue
            d = {k for k, a, b in (("N", 0, -1), ("S", 0, 1), ("W", -1, 0), ("E", 1, 0)) if (x + a, y + b) in green}
            tiles = [n for n, k in ((1, "NW"), (2, "SE"), (3, "SW"), (4, "NE")) if set(k) <= d]
            if not tiles:
                tiles = [n + 4 * h(x, y, 2) for n, k in ((8, "N"), (9, "W"), (10, "E"), (11, "S")) if k in d]
            out += [{"x": x, "y": y, "z": 0, "sprite": "blends_natural_01_%d" % (16 + n), "layer": "overlay", "note": "grass edge"} for n in tiles]
        return out

    def finish(self):
        """Write the soft grass edges and the collected walls (NW corners as one piece) in front of everything else.
        A corner pillar (WallSE) goes where its square also has the W wall of a room: the game would ignore that wall
        (roofcheck.py). Pillars on parapets, fences and false fronts in the open stay."""
        td = self.store.tiledefs
        west = {q[:3] for q, w in self.edges.items() if q[3] == "W" and WALL_W & set(td.get(w[0]))}
        west |= {(e["x"], e["y"], e.get("z", 0)) for e in self.d["entries"] if e.get("layer") != "overlay" and WALL_W & set(td.get(e["sprite"]))}
        west = {q for q in west if beside_room(*q)}
        self.d["entries"][:] = [e for e in self.d["entries"] if (e["x"], e["y"], e.get("z", 0)) not in west
                                or "WallSE" not in td.get(e["sprite"])]
        first, done = [], set()
        for (x, y, z, d), (s, kit, plain, note) in sorted(self.edges.items(), key=lambda t: (t[0][2], t[0][1], t[0][0], t[0][3])):
            if (x, y, z) in done:
                continue
            o = self.edges.get((x, y, z, "W" if d == "N" else "N"))
            if plain and kit and "NW" in kit and o and o[2] and o[1] is kit:
                s = kit["NW"]
                done.add((x, y, z))
            first.append({"x": x, "y": y, "z": z, "sprite": s, "layer": "wall", "note": note})
        self.d["entries"][0:0] = self.grass_edges() + first
        self.edges = {}

    # -- roofs
    def pitched(self, x1, y1, x2, y2, z, kind, tiles, mat, eaves=True, gable=True, note="roof", attic=False):
        """30 degree roof (1/6 level per square) starting on the wall tops. kind 'x' / 'y' = ridge along x / y, 'hip'.
        The eaves are the trim that hangs at the top of the wall below, so they hang on a real wall.
        attic: a plain floor under the slopes, not on the S and E rim, so that the game hides the roof (roofcheck.py)."""
        if attic:
            have = {(x, y) for f in self.d["fills"] if f.get("z", 0) == z for x in range(f["x1"], f["x2"] + 1) for y in range(f["y1"], f["y2"] + 1)}
            for y in range(y1, y2):
                row = [x for x in range(x1, x2) if (x, y) not in have]
                for x in row:
                    if x - 1 not in row:
                        self.fill(x, y, next(b for b in range(x, x2) if b + 1 not in row), y, "industry_01_7", z=z, note=note + ", floor under it")
        t = "roofs_30_%02d_%%d" % ROOFS[tiles]
        at = {"S": lambda s: s, "N": lambda s: 29 - s, "E": lambda s: 13 - s, "W": lambda s: 16 + s,
              "SE": lambda s: 64 + s, "NE": lambda s: 77 - s, "SW": lambda s: 80 + s, "NW": lambda s: 93 - s,
              "NS": lambda s: 96 + s, "WE": lambda s: 109 - s, "NSWE": lambda s: 112 + s}
        use = {"x": "NS", "y": "WE", "hip": "NSWE"}[kind]
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                d = dict(N=y - y1, S=y2 - y, W=x - x1, E=x2 - x)
                m = min(d[k] for k in use)
                key = "".join(k for k in "NSWE" if k in use and d[k] == m)
                self.put(x, y, t % at[key](m % 6), z=z + m // 6, layer="object", note=note)
        g, b = "walls_exterior_roofs_30_%02d_%%d" % MAT[mat][1], MAT[mat][2]
        cells = []
        if gable and kind == "x":
            for y in range(y1, y2 + 1):
                a, c = y2 - y, y - y1
                cells.append((x2 + 1, y, "W", min(a, c), (lambda s: 32 + s) if a == c else (lambda s: s) if a < c
                              else (lambda s: 13 - s)))
        elif gable and kind == "y":
            for x in range(x1, x2 + 1):
                a, c = x - x1, x2 - x
                cells.append((x, y2 + 1, "N", min(a, c), (lambda s: 40 + s) if a == c else (lambda s: 16 + s) if a < c
                              else (lambda s: 29 - s)))
        for x, y, side, s, f in cells:
            for q in range(s // 6):
                self.wall(x, y, side, MAT[mat][0][side], z + q, note + " gable", MAT[mat][0])
            self.wall(x, y, side, g % (b + f(s % 6)), z + s // 6, note + " gable", None, False)
            self.put(x, y, "roofs_accents_30_01_%d" % f(s % 6), z=z + s // 6, layer="wall", note=note + " verge")
        if eaves:
            if kind in ("x", "hip"):
                for x in range(x1, x2 + 1):
                    self.put(x, y2 + 1, "roofs_accents_01_45", z=z - 1, layer="wall", note=note + " eaves")
            if kind in ("y", "hip"):
                for y in range(y1, y2 + 1):
                    self.put(x2 + 1, y, "roofs_accents_01_22", z=z - 1, layer="wall", note=note + " eaves")

    def flat(self, x1, y1, x2, y2, z, mat=None, tile=TAR, high=False, gaps=(), holes=(), note="flat roof"):
        """Flat roof with a parapet of the house's own brick; gaps = {side or (side, pos)}; holes = floor left out."""
        self.fill(x1, y1, x2, y2, tile, z=z, note=note, skip=list(holes))
        if mat:
            b = MAT[mat][3] + (8 if high else 0)
            s = "walls_exterior_house_low_01_%d"
            self.rail(x1, y1, x2, y2, z, {"W": s % b, "N": s % (b + 1), "NW": s % (b + 2), "SE": s % (b + 3)}, gaps, note + " parapet")

    def rail(self, x1, y1, x2, y2, z, kit, gaps=(), note="railing"):
        gaps = set(gaps)
        for x in range(x1, x2 + 1):
            for side, y in (("N", y1), ("S", y2 + 1)):
                if side not in gaps and (side, x) not in gaps:
                    self.wall(x, y, "N", kit["N"], z, note, kit)
        for y in range(y1, y2 + 1):
            for side, x in (("W", x1), ("E", x2 + 1)):
                if side not in gaps and (side, y) not in gaps:
                    self.wall(x, y, "W", kit["W"], z, note, kit)
        if "S" not in gaps and "E" not in gaps and "SE" in kit:
            self.put(x2 + 1, y2 + 1, kit["SE"], z=z, layer="wall", note=note)

    def false_front(self, x, y1, y2, mat, z=1, note="false front"):
        """Raised wall over an E front: a sign with a wall behind it (as on the strip mall)."""
        for y in range(y1, y2 + 1):
            self.wall(x, y, "W", MAT[mat][0]["W"], z, note, MAT[mat][0], True, True)
        self.put(x, y2 + 1, MAT[mat][0]["SE"], z=z, layer="wall", note=note)

    def low_front(self, x, y1, y2, z=1, note="sign wall"):
        """The same, about half a level high (cream block, a full wall for the game): just enough behind a big neon."""
        for y in range(y1, y2 + 1):
            self.wall(x, y, "W", "walls_commercial_01_52", z, note, None, True, True)
        self.put(x, y2 + 1, "walls_commercial_01_55", z=z, layer="wall", note=note)

    # -- small things
    def sign(self, x, y, t, nums, side, z=1, note="sign"):
        """Sign cells: S side west to east, E side north to south. One object, so its cells count as a whole."""
        for i, n in enumerate(nums):
            e = self.put(x + (i if side == "S" else 0), y + (i if side == "E" else 0), t % n, z=z, layer="wall", note=note)
            self.multi_ok.add(id(e))

    def lamp(self, x, y, side, note, z=0):
        """Round outdoor wall lamp facing S or E (runs on the generators, radius 9)."""
        self.put(x, y, K.ROUND_LAMP[side], z=z, note="wall lamp, faces %s: %s" % (side, note))
        self.lamps.append(("wall lamp", K.ROUND_LAMP[side], x, y, side, note))

    def awning(self, a, b, fixed, side, look, note="awning"):
        s = AWN[look][0 if side == "S" else 1]
        for i in range(a, b + 1):
            x, y = (i, fixed) if side == "S" else (fixed, i)
            self.put(x, y, "walls_decoration_01_%d" % s, note=note)

    def mix(self, x1, y1, x2, y2, tiles, where=None, note="ground"):
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                if where is None or where(x, y):
                    self.fill(x, y, x, y, tiles[h(x, y, len(tiles))], note=note)

    def disc(self, cx, cy, r, tiles, note="ground", ragged=0.0):
        self.mix(int(cx - r - 2), int(cy - r - 2), int(cx + r + 2), int(cy + r + 2), tiles,
                 lambda x, y: ((x - cx) ** 2 + (y - cy) ** 2) ** .5 <= r + ragged * (4 * sn(x, y, 4) - 2), note)

    def stairs(self, x, y, z, note):
        """(x, y) = landing on level z + 1; the flight comes up to it from the south."""
        for k, s in enumerate(STAIR_N):
            self.put(x, y + 3 - k, s, z=z, note=note + " stairs")

    def tree(self, x, y, kind="maple", note="tree"):
        t, a, b = {"maple": ("e_redmapleJUMBO_1_%d", 1, 7), "autumn": ("e_redmapleJUMBO_1_%d", 1, 9),
                   "autumn2": ("e_redmapleJUMBO_1_%d", 0, 8), "smallmaple": ("e_redmaple_1_%d", 3, 15),
                   "dogwood": ("e_dogwood_1_%d", 3, 15), "pink": ("e_dogwood_1_%d", 3, 11)}[kind]
        self.put(x, y, t % a, note=note)
        self.put(x, y, t % b, note=note + " leaves")

    def appliance(self, x, y):
        """The washer or wood stove of APPLIANCES on this square, or its stand-in while SAFE_APPLIANCES is off."""
        sprite, face, note = APPLIANCES[(x, y)][0 if SAFE_APPLIANCES else 1]
        self.put(x, y, sprite, note=note, face=face)

    def shed(self, x, y, side, mat, note):
        """Privy round one generator: one square, walls on every side (a house wall it leans on counts), closed door on `side`."""
        k = MAT[mat][0]
        self.fill(x, y, x, y, DARK, note=note + " floor")
        for d, (a, b, c) in dict(N=(x, y, "N"), S=(x, y + 1, "N"), W=(x, y, "W"), E=(x + 1, y, "W")).items():
            old = self.edges.get((a, b, 0, c))
            if old and old[1] in (CHAIN, LOWWIRE):         # the shed closes the line where a wire fence ran
                del self.edges[(a, b, 0, c)]
            if d == side:
                self.wall(a, b, c, k["door" + c], 0, note, k, False)
                self.put(a, b, DOORS["brown"][c == "N"], layer="wall", note=note + " door")
            else:
                self.wall(a, b, c, k[c], 0, note, k)
        self.put(x + 1, y + 1, k["SE"], layer="wall", note=note + " corner")
        if SHED_ROOF:
            self.pitched(x, y, x, y, 1, "x", "bark", mat, eaves=False, note=note + " roof")

    def gen(self, x, y, face, note, z=0):
        self.power["generators"].append({"x": x, "y": y, "z": z, "facing": face, "item": "Base.Generator_Yellow", "note": note})


# =============================================================================================== ground
def in_site(x, y):
    """Squares S of the street whose field and wire fence go: the town with a ragged margin of grass."""
    x1, y1, x2, y2 = SITE
    if y < 11780:
        return False
    m = min(x - x1, x2 - x, y2 - y)
    if x > 8041 and y > 11822 or x > 8009 and y > 11841:   # outside the notch in the SE
        m = min(m, 8045 - x if y > 11822 else 99, 11843 - y)
    return m >= 3.6 * sn(x, y, 7) - 1.2


def in_park(x, y):
    return (7998 <= x <= 8028 and 11755 <= y <= 11773 and not (y == 11773 and x >= 8025) and not (x >= 8027 and 11770 <= y)
            ) or (8014 <= x <= 8016 and 11753 <= y <= 11754)


def ground(p):
    x1, y1, x2, y2 = SITE
    p.mix(x1 - 2, y1, x2 + 2, y2 + 2, GRASS, in_site, "grass round the town")
    # inner court: pavers laid at different times, worn through to earth and grass
    p.mix(7975, 11796, 8016, 11834, PAVERS, None, "inner court pavers")
    p.fill(7975, 11796, 7993, 11799, K.BRICK_FLOOR, note="brick walk N")
    p.fill(7993, 11800, 7998, 11802, K.BRICK_FLOOR, note="brick walk N")
    p.fill(7975, 11796, 7979, 11826, K.BRICK_FLOOR, note="brick walk W")
    p.mix(7988, 11823, 8007, 11835, GRASS, lambda x, y: ((x - 7998) / 10.0) ** 2 + ((y - 11830) / 6.6) ** 2 <= .85 + .4 * sn(x, y, 5), "lawn")
    for a, b in ((8004, 11822), (7982, 11823), (7998, 11807)):
        p.disc(a, b, 1.5, GRASS, "grass through the pavers", 0.5)
    p.disc(FIRE_AT[0], FIRE_AT[1], 5.0, GRAVEL, "fire court", 0.6)
    p.disc(FIRE_AT[0], FIRE_AT[1], 2.6, EARTH, "trodden earth round the fire", 0.25)
    p.disc(7986, 11806, 3.6, GRASS, "round the old maples", 0.4)
    p.mix(7999, 11800, 8016, 11811, GRAVEL, lambda x, y: 8000 < x < 8016 or sn(x, y, 3) > .5, "cinema gravel")
    p.fill(7995, 11812, 8016, 11814, K.BRICK_FLOOR, note="path to the fire")
    p.fill(8017, 11812, 8025, 11814, K.BRICK_FLOOR, note="passage")
    p.mix(8008, 11823, 8026, 11830, GRAVEL, lambda x, y: x > 8009 or sn(x, y, 3) > .5, "beer garden")
    p.mix(8026, 11822, 8038, 11830, EARTH, None, "workshop yard, trodden earth")
    p.mix(8026, 11822, 8038, 11830, GRAVEL, lambda x, y: x >= 8031 and y <= 11823 or sn(x, y, 5, 3) > .62, "workshop yard, gravel at the doors")
    p.mix(8026, 11826, 8032, 11830, GRASS, lambda x, y: x <= 8027 and sn(x, y, 4, 1) > .35, "workshop yard, grass along the wall")
    p.fill(8033, 11823, 8038, 11828, CONC, note="incinerator yard")
    p.fill(8028, 11831, 8031, 11837, K.G["gravel"], note="patrol gate")
    # cars: the lane from Rosewood goes on through the gatehouse into the court
    K.asphalt(p, 8029, 11780, 8034, 11791, "gate drive")
    K.asphalt(p, 8029, 11792, 8040, 11814, "car court")
    K.asphalt(p, 8017, 11794, 8028, 11802, "garage apron")
    p.fill(8026, 11780, 8028, 11795, K.SIDEWALK, note="foot way")
    p.fill(8026, 11801, 8028, 11814, K.SIDEWALK, note="foot way past the clinic")
    p.fill(8017, 11780, 8025, 11783, K.G["concrete"], note="forecourt under the neon")
    for y in range(11796, 11801):                          # zebra where cars turn in to the garage
        for x in (8026, 8027, 8028):
            p.put(x, y, K.ZEBRA_X, layer="overlay", note="zebra, cars cross to the garage")
    for x in range(8017, 8041):
        for y in range(11794, 11815):
            if (x >= 8029 or y <= 11802 and x <= 8025) and h(x, y, 9) == 0:
                p.put(x, y, "d_streetcracks_1_%d" % (h(y, x, 20)), layer="overlay", note="cracks")
    # yards for stores and fuel
    p.fill(7966, 11784, 7974, 11793, CONC, note="store yard NW")
    p.fill(7994, 11784, 8016, 11787, "floors_exterior_natural_01_10", note="back yard N")
    p.fill(8041, 11801, 8046, 11805, CONC, note="fuel yard E")
    p.fill(8008, 11831, 8009, 11834, "floors_exterior_natural_01_10", note="gap beside the brewhouse")
    # garden: grass and soil; one stone path, 2 wide: lawn gate -> pump, and W to the greenhouse and the kitchen door
    p.mix(7980, 11836, 8002, 11846, GRASS, None, "garden grass")
    p.mix(7980, 11836, 7998, 11846, EARTH, lambda x, y: sn(x, y, 4, 2) > .55, "garden soil")
    p.mix(7983, 11842, 7998, 11843, EARTH, None, "trodden way to the cottage")
    p.mix(8000, 11836, 8002, 11838, EARTH, None, "scratched by the hens")
    p.fill(7991, 11835, 7992, 11841, K.PATH_STONE, note="garden path")
    p.fill(7980, 11838, 7992, 11839, K.PATH_STONE, note="garden path")


def car_park(p):
    """20 stalls: nose N y 11755-11759, aisle y 11760-11765, nose S y 11766-11770; people walk y 11771-11773."""
    x1, x2 = 7998, 8027
    K.asphalt(p, x1, 11755, 8028, 11770, "car park")
    worn = [(7998, 11770, 3.4), (7999, 11755, 2.6), (8013.5, 11754, 2.7), (8027, 11756, 1.8), (8011, 11771, 2.2)]
    for n, (cx, cy, rr) in enumerate(worn):                # a few big worn places, mostly along the edges
        p.mix(x1, 11755, 8028, 11770, ["floors_exterior_natural_01_10"],
              lambda x, y: ((x - cx) ** 2 * (.45 if n % 2 else 1) + (y - cy) ** 2) ** .5 + h(x, y, 5) * .22 < rr, "worn through to gravel")
    p.mix(x1, 11771, 8024, 11773, ["blends_street_01_21", "blends_street_01_48"], None, "footpath S")
    p.mix(8025, 11771, 8026, 11772, ["blends_street_01_21"], None, "footpath S")
    p.fill(8026, 11773, 8026, 11773, "blends_street_01_21", note="footpath S")
    p.fill(8015, 11754, 8016, 11754, CONC, note="at the generator shed, car park")
    for i in range(11):
        x = x1 + 3 * i
        for y in list(range(11755, 11760)) + list(range(11766, 11771)):
            if h(x, y, 17):
                if i < 10:
                    p.put(x, y, "street_trafficlines_01_%d" % (8 if h(x, y, 7) else 0), layer="overlay", note="stall line")
                else:
                    p.put(x - 1, y, "street_trafficlines_01_%d" % (12 if h(x, y, 7) else 4), layer="overlay", note="stall line")
    for i in range(10):
        x = x1 + 3 * i
        for j in range(3):
            if h(i, 5, 7):
                p.put(x + j, 11755, K.WHEEL_STOP["N"][j], layer="overlay", note="wheel stop")
            if h(i, 9, 6):
                p.put(x + j, 11770, K.WHEEL_STOP["S"][j], layer="overlay", note="wheel stop")
    # entrance from the lane: 6 wide, dark tar, yellow middle line, stop bar for cars leaving, painted posts, two lamps
    for x in range(8024, 8029):
        p.fill(x, 11760, x, 11765, "blends_street_01_80", note="entrance from the lane")
    for x in (8018, 8019, 8021, 8022, 8024, 8025, 8026, 8027, 8028):
        p.put(x, 11763, "street_trafficlines_01_26", layer="overlay", note="middle line, entrance")
    for y in (11763, 11764, 11765):
        p.put(8028, y, "street_trafficlines_01_48", layer="overlay", note="stop bar, way out")
    for y0, y1 in ((11755, 11759), (11766, 11769)):
        p.run_w(8029, y0, y1, LOWWIRE, note="car park fence E")
    for x, y, n in ((8000, 11757, 0), (8009, 11768, 8), (8013, 11757, 1), (8021, 11762, 20), (8018, 11768, 2), (8024, 11757, 9), (8005, 11763, 21)):
        p.put(x, y, "overlay_grime_floor_01_%d" % n, layer="overlay", note="oil")
    for x in range(x1, 8028):
        for y in range(11755, 11771):
            if h(x, y, 13) == 0:
                p.put(x, y, "d_streetcracks_1_%d" % h(y, x, 16), layer="overlay", note="cracks")
    # low edge: wire fence N and W, posts and painted tyres
    p.run_n(x1, 8027, 11755, LOWWIRE, note="car park fence N")
    p.run_w(x1, 11755, 11770, LOWWIRE, note="car park fence W")
    p.put(x1, 11771, "fencing_01_29", note="fence post")
    for x in (8000, 8003, 8006, 8012, 8015):
        p.put(x, 11773, "recreational_sports_01_160", note="painted tyre, edge of the street")
    for y in (11759, 11766):
        p.put(8028, y, "recreational_sports_01_152", note="painted tyre, entrance")
    for x, y, d, n in ((8008, 11754, "S", "N row"), (8022, 11754, "S", "N row"), (8005, 11771, "N", "S row"), (8014, 11773, "N", "S row"),
                       (8028, 11767, "W", "entrance S"), (8028, 11758, "W", "entrance N")):
        p.pillar(x, y, d, "car park, " + n)
    # entrance: board, bin; bench for people waiting for a ride, all at the kerb: the path y 11771-11772 stays 2 wide; the crossing
    p.sign(8023, 11773, "signs_billboards_%d", (4, 5), "S", 0, "board: REFUGE OPEN, ALL WELCOME")
    p.cells(8020, 11773, K.PARK_BENCH["S"], "bench, waiting for a ride")
    p.put(8022, 11773, K.BIN, note="bin")
    p.put(8019, 11773, "street_decoration_01_85", note="newspaper box")
    for y in range(11774, 11780):
        for x in (8026, 8027, 8028):
            p.put(x, y, K.ZEBRA_X, layer="overlay", note="crossing")
    for x, y in ((8025, 11773), (8025, 11780), (8025, 11782), (8029, 11782)):
        p.put(x, y, "street_decoration_01_%d" % (26 if y == 11773 else 27), note="cone at the crossing")


# =============================================================================================== houses
def north_row(p):
    for k in ("shop1", "shop2", "shop3", "shop4", "shop1_up", "shop2_up", "shop3_up"):
        p.house(k)
    p.flat(7975, 11784, 7981, 11793, 2, "redbrick", high=True, holes=[(7976, 11788, 7976, 11790)], note="corner roof")
    p.pitched(7982, 11784, 7986, 11793, 2, "y", "slate", "white", note="roof shop 2")
    p.pitched(7987, 11784, 7993, 11793, 2, "x", "rust", "yellow", note="roof shop 3")
    # shop 4: low, its roof is a terrace level with the gallery
    p.flat(7994, 11788, 7998, 11799, 1, None, tile=PLANKS, note="book shop terrace")
    p.run_n(7994, 7998, 11788, RAIL, 1, "terrace railing")
    p.run_n(7994, 7998, 11800, RAIL, 1, "terrace railing")
    p.run_w(7994, 11796, 11799, RAIL, 1, "terrace railing")
    # gallery = roof of the shop fronts, so it hides nothing of them
    p.fill(7975, 11794, 7993, 11795, PLANKS, z=1, note="gallery")
    p.run_n(7975, 7993, 11796, RAIL, 1, "gallery railing", gaps=(7993,))
    for x, s in ((7988, "vegetation_indoor_01_10"), (7992, "furniture_seating_indoor_03_145"),
                 (7991, "vegetation_indoor_01_11")):
        p.put(x, 11794, s, z=1, note="on the gallery")
    for x, y, s in ((7998, 11798, "vegetation_indoor_01_9"), (7995, 11797, "furniture_seating_outdoor_01_16"), (7996, 11797, "furniture_tables_high_01_7"),
                    (7996, 11796, "furniture_seating_outdoor_01_17")):
        p.put(x, y, s, z=1, note="reading terrace")
    p.sign(7977, 11794, "location_shop_greenes_01_%d", range(48, 53), "S", 1, "sign GREENE'S (food)")
    for x in range(7983, 7987):                           # sign wall in the gallery rail, half a level high
        p.wall(x, 11796, "N", "walls_commercial_01_53", 1, "sign wall", None, True, True)
    p.sign(7983, 11796, "location_shop_mall_signs_01_%d", range(108, 112), "S", 1, "sign Pharmacy, on the gallery")
    p.sign(7989, 11796, "location_shop_mall_signs_01_%d", range(132, 136), "S", 1, "sign Fashion Belle")
    p.sign(7994, 11800, "signs_miscbrands_01_%d", range(16, 20), "S", 1, "sign Enigma Books")
    p.awning(7975, 7981, 11796, "S", "red")
    p.awning(7982, 7986, 11796, "S", "blue")
    p.awning(7990, 7992, 11796, "S", "grey_s", "awning over the door; W of it the dressed mannequin stays in view")
    p.awning(7994, 7998, 11800, "S", "ink_s")
    # market corner: a lamp beside GREENE'S and one at each shop front (the signs themselves are street lights: no generator power)
    p.lamp(7975, 11794, "S", "market corner, beside GREENE'S", 1)
    p.lamp(7981, 11796, "S", "market corner, shop 1")
    p.lamp(7975, 11800, "E", "market corner, shop 6")
    # yards behind: store yard NW (fuel, generator shed), back yard between the shops and the garage
    p.run_n(7966, 7974, 11784, CHAIN, note="store yard fence")
    p.run_w(7966, 11784, 11793, CHAIN, note="store yard fence")
    p.run_n(7994, 8016, 11784, CHAIN, note="back yard fence")
    for x, y, s in ((7967, 11785, K.P["drum"]), (7968, 11785, K.P["drum"]), (7972, 11792, K.P["pallet"]), (7973, 11792, K.P["pallet"]),
                    (7967, 11792, "carpentry_01_19"), (7967, 11791, "carpentry_01_19")):
        p.put(x, y, s, note="yard stores")


def west_col(p):
    for k in ("shop6", "shop8", "shop5", "shop7", "shop9", "shop10", "shop8_up", "shop7_up", "shop10_up"):
        p.house(k)
    p.flat(7966, 11794, 7974, 11800, 1, "orange", high=True, gaps=["S", ("E", 11794), ("E", 11795)], note="roof shop 6")
    p.false_front(7975, 11796, 11800, "orange")
    p.sign(7975, 11796, "signs_one-off_02_%d", range(36, 31, -1), "E", 1, "sign ZAC'S HARDWARE")
    p.awning(11797, 11800, 7975, "E", "green_s")
    p.pitched(7966, 11801, 7974, 11805, 2, "x", "slate", "pink", note="roof shop 8")
    p.sign(7975, 11801, "signs_one-off_09_%d", range(212, 208, -1), "E", 1, "sign BIG AL'S GENERAL STORE")
    p.awning(11801, 11805, 7975, "E", "red_s")
    p.flat(7966, 11806, 7974, 11810, 1, "tanblock", high=True, gaps=["S", "N"], note="roof shop 5")
    p.false_front(7975, 11806, 11810, "tanblock")
    p.sign(7975, 11806, "signs_one-off_08_%d", range(331, 327, -1), "E", 1, "sign USED AUTO PARTS")
    p.awning(11806, 11810, 7975, "E", "grey_s")
    p.pitched(7966, 11811, 7975, 11815, 2, "x", "moss", "wood", note="roof shop 7")
    p.sign(7976, 11812, "signs_one-off_08_%d", range(268, 264, -1), "E", 1, "sign CAMPING STORE")
    p.flat(7966, 11816, 7974, 11820, 1, "stone", high=True, gaps=["S", "N"], note="roof shop 9")
    p.false_front(7975, 11816, 11819, "stone")
    p.sign(7975, 11816, "signs_one-off_08_%d", range(335, 331, -1), "E", 1, "sign BLACKSMITH SHOP")
    p.flat(7966, 11821, 7975, 11826, 2, "darkbrick", high=True, holes=[(7967, 11823, 7967, 11825)], note="gun shop roof")
    p.sign(7976, 11821, "signs_one-off_08_%d", range(172, 167, -1), "E", 1, "sign AIMERICA GUNS")
    p.awning(11821, 11826, 7976, "E", "ink_s")
    for a, b in ((11794, 11800), (11806, 11810), (11816, 11820)):
        p.fill(7972, a, 7973, b, PLANKS, z=1, note="roof walk")


def diner(p):
    p.house("diner")
    p.flat(7966, 11827, 7979, 11834, 1, "teal", gaps=[("E", 11828), ("E", 11829), ("E", 11830), ("E", 11831), ("N", 7973)], note="diner roof")
    p.low_front(7980, 11828, 11831)
    p.sign(7980, 11828, "location_restaurant_diner_01_%d", (51, 50, 49, 48), "E", 1, "DINER neon")
    p.awning(11828, 11830, 7980, "E", "red", "serving window awning")
    p.fill(7980, 11827, 7987, 11834, PLANKS, note="terrace deck")
    p.rail(7980, 11827, 7987, 11834, 0, RAIL_W, gaps=["W", ("N", 7982), ("N", 7983), ("N", 7984), ("E", 11830), ("E", 11831)], note="terrace rail")
    p.house("greenhouse", "WSE")
    p.front("greenhouse", "N")
    p.pitched(7972, 11835, 7979, 11840, 1, "x", "glass", "white", note="glass roof")


# =============================================================================================== screen house
def screen_house(p):
    x1, y1, x2, y2 = ROOMS["lockers"]["rect"]
    ys = SCREEN["y"]
    p.wall(7999, 11798, "W", MAT["blue"][0]["W"], 0, "lockers", MAT["blue"][0])
    for k in ("lockers", "dorm"):
        p.house(k, "NWE", post=False)
    p.fill(8008, 11788, 8016, 11798, GUARD_FLOOR, note="guard room floor")
    p.flat(x1, y1, x2, y2, 2, "blue", high=True, gaps=["S", ("E", 11797), ("E", 11798), ("W", 11797), ("W", 11798)], holes=[(8012, 11790, 8012, 11792)], note="screen house roof")
    # towers: mint outside, tan inside, one square in front of the screen; they frame it and carry the stage doors
    for a, mat, top in ((7999, "mint", 4), (8000, "tan", 5), (8015, "tan", 5), (8016, "mint", 4)):
        k = MAT[mat][0]
        p.fill(a, 11799, a, 11799, LOCKER_FLOOR if a < 8008 else GUARD_FLOOR, note="stage door")
        for z in range(1, top):
            p.fill(a, 11799 if z < 3 else 11797, a, 11799, PLANKS, z=z, note="tower floor")
        for z in range(top):
            door = z == 0 and a in (8000, 8015)
            p.wall(a, 11800, "N", k["doorN"] if door else k["N"], z, "screen tower", k, not door)
            if door:
                p.put(a, 11800, DOORS["red"][1], layer="wall", note="stage door")
            lo = 11797 if z >= 2 else 11799
            for y in range(lo, 11800):                      # above the house roof the towers are closed on every side
                if a in (7999, 8015) and (z >= 2 or a == 7999):
                    p.wall(a, y, "W", k["W"], z, "screen tower", k)
                if a in (8000, 8016) or z >= 4:
                    p.wall(a + 1, y, "W", k["W"], z, "screen tower", k)
                if z >= 4:
                    p.wall(a, y, "W", k["W"], z, "screen tower", k)
            if z >= 2:
                p.wall(a, 11797, "N", k["N"], z, "screen tower", k)
            if a in (8000, 8016):
                p.put(a + 1, 11800, k["SE"], z=z, layer="wall", note="screen tower corner")
        if a == 8015:
            p.wall(8015, 11799, "W", k["W"], 0, "screen tower", k)
            p.wall(8015, 11799, "W", k["W"], 1, "screen tower", k)
        p.fill(a, 11797, a, 11799, "floors_interior_tilesandwood_01_19" if mat == "tan" else "industry_01_6", z=top, note="tower top")
    # the screen: dark sheet metal and the old curtain below, three white levels above
    for x in range(SCREEN["x"][0], SCREEN["x"][1] + 1):
        p.wall(x, ys, "N", STEEL["N"], 0, "screen base", STEEL)
        for z in SCREEN["levels"]:
            p.wall(x, ys, "N", WHITE["N"], z, "cinema screen", WHITE)
        p.put(x, ys, TH % 93, note="old red curtain under the screen")
        p.fill(x, 11797, x, 11798, "construction_01_22", z=3, note="scaffold behind the screen")
        p.wall(x, 11797, "N", SCAFFOLD["N"], 2, "scaffold behind the screen", SCAFFOLD)
        p.wall(x, 11797, "N", SCAFFOLD["N"], 3, "scaffold behind the screen", SCAFFOLD)
    p.fill(8001, 11799, 8014, 11799, K.DECK, note="stage edge under the screen")
    # partition: lockers W, guard room E
    k = MAT["blue"][0]
    for y in range(11788, 11799):
        p.wall(8008, y, "W", k["doorW"] if y == 11794 else k["W"], 0, "partition lockers / guard room", k, y != 11794)
    p.put(8008, 11794, DOORS["grey"][0], layer="wall", note="guard room door")
    # low wall between the garage apron and the cinema
    p.run_w(8017, 11800, 11802, STONE_LOW, note="low wall, no cars beyond")


# =============================================================================================== car side
def gate(p):
    p.house("garage")
    p.flat(8017, 11784, 8025, 11793, 1, "tanblock", note="garage roof")
    p.sign(8019, 11794, "signs_one-off_09_%d", range(105, 109), "S", 1, "sign HARRY DENTON MECHANIC")
    # gatehouse: foot way and lane below, one floor and the clock above
    st = MAT["stone"][0]
    p.run_w(8026, 11783, 11783, st, note="gatehouse")
    p.run_w(8029, 11783, 11791, st, note="gatehouse, wall between foot way and lane")
    p.house("gate_office")
    p.house("gate_up")
    p.pitched(8026, 11783, 8038, 11791, 2, "x", "bark", "white", note="gatehouse roof", attic=True)
    for z in (2, 3):
        k = MAT["white"][0]
        p.fill(8030, 11785, 8033, 11788, DARK, z=z, note="clock turret")
        p.run_n(8030, 8033, 11785, k, z, "clock turret")
        p.run_n(8030, 8033, 11789, k, z, "clock turret")
        p.run_w(8030, 11785, 11788, k, z, "clock turret")
        p.run_w(8034, 11785, 11788, k, z, "clock turret")
        p.put(8034, 11789, k["SE"], z=z, layer="wall", note="clock turret")
    p.pitched(8030, 11785, 8033, 11788, 4, "hip", "bark", "white", note="turret roof")
    for x, y, n in ((8031, 11789, 56), (8032, 11789, 57), (8034, 11786, 59), (8034, 11787, 58)):
        p.put(x, y, "walls_detailing_02_%d" % n, z=3, layer="wall", note="clock")
    p.sign(8026, 11792, TH, (67, 68, 69), "S", 1, "TICKETS letters over the foot gate")
    p.lamp(8025, 11794, "S", "foot gate, beside TICKETS")
    # closing leaves: roller doors, drawn open (closed = sprite - 8)
    for name in ("car", "foot"):
        a, b = GATES[name]["x"]
        for x in range(a, b + 1):
            s = ROLLER["R"][0 if x == a else 2 if x == b else 1]
            p.wall(x, GATES[name]["y"], "N", s, 0, "GATE LEAF %s: roller door, open" % name, None, False, True)
    # guards' house E of the gate, its roof is the first post
    p.house("guardhouse")
    p.flat(8039, 11784, 8046, 11793, 1, "greybrick", high=True, gaps=["W", ("S", 8040)], note="gate roof")
    p.rail(8039, 11784, 8039, 11793, 1, {"N": "walls_exterior_house_low_01_57", "W": "walls_exterior_house_low_01_56"},
           gaps=["N", "E", "S"] + [("W", y) for y in range(11784, 11792)], note="gate roof parapet")
    # E side: parts store, power yard, bunkhouse, the dead lorry
    p.house("parts")
    p.pitched(8041, 11794, 8046, 11800, 1, "y", "green", "redbrick", note="roof parts store", attic=True)
    p.run_w(8047, 11801, 11805, CHAIN, note="fuel yard E fence")
    p.run_w(8041, 11801, 11805, CHAIN, note="fuel yard E fence", gaps=(11803,))
    p.put(8041, 11803, "fixtures_doors_fences_01_128", layer="wall", note="fuel yard E gate")
    for x, y in ((8045, 11801), (8046, 11801)):
        p.put(x, y, K.P["drum"], note="fuel drum")
    p.house("bunkhouse")
    p.pitched(8041, 11806, 8046, 11814, 1, "y", "tan", "wood", note="roof bunkhouse", attic=True)
    x1, y1, x2, y2 = ROOMS["trailer"]["rect"]
    p.fill(x1, y1, x2, y2, CONC, note="trailer floor")
    p.run_n(8041, x2, y1, TRUCK, note="trailer")
    for x in (8039, 8040):
        p.wall(x, y1, "N", TRUCK["doorN"], 0, "trailer, opening", TRUCK, False)
    p.run_w(x1, y1, y2, TRUCK, note="trailer")
    p.run_w(x2 + 1, y1, y2, TRUCK, note="trailer")
    for x in range(x1, x2 + 1):
        p.wall(x, y2 + 1, "N", TRUCK["N"], 0, "trailer", TRUCK)
        p.put(x, y2 + 1, "industry_trucks_02_%d" % (x - x1), layer="wall", note="trailer CITR8")
    p.put(x2 + 1, y2 + 1, TRUCK["SE"], layer="wall", note="trailer corner")
    p.fill(x1, y1, x2, y2, "industry_01_7", z=1, note="trailer roof")
    # service places, drop-off
    for y in (11808, 11811, 11814):
        for x in range(8036, 8041):
            p.put(x, y, "street_trafficlines_01_10", layer="overlay", note="service place line")
    for y in (11808, 11811):
        for i, n in enumerate((45, 44, 43)):
            p.put(8040, y + i, "street_decoration_01_%d" % n, layer="overlay", note="wheel stop")
    for y in range(11803, 11810):
        p.put(8030, y, "street_trafficlines_01_28", layer="overlay", note="drop-off bay")
    for x in (8028, 8029, 8030):
        p.put(x, 11803, "street_trafficlines_01_26", layer="overlay", note="drop-off bay")
        p.put(x, 11809, "street_trafficlines_01_30", layer="overlay", note="drop-off bay")
    for x, y, n in ((8019, 11796, 0), (8023, 11798, 8), (8023, 11795, 1), (8032, 11799, 20), (8038, 11809, 2), (8034, 11806, 9)):
        p.put(x, y, "overlay_grime_floor_01_%d" % n, layer="overlay", note="oil")
    for x, y, n in ((8017, 11794, 52), (8021, 11794, 51), (8040, 11800, 50)):
        p.put(x, y, "location_business_machinery_01_%d" % n, note="tyres")
    p.multi(8038, 11794, ["street_decoration_01_24", "street_decoration_01_16"], note="flag pole", store=p.store)
    p.pillar(8025, 11802, "S", "garage apron")
    p.pillar(8036, 11793, "S", "car court N")
    p.pillar(8035, 11814, "N", "car court S")
    # outside: the ONYX neon over the forecourt, barriers either side of the gate
    for x in (8020, 8022):
        p.put(x, 11782, TH % 96, note="neon sign pole")
        p.put(x, 11782, TH % 97, z=1, note="neon sign pole")
    p.sign(8019, 11782, TH, range(104, 110), "S", 2, "ONYX Drive-In neon")
    p.pillar(8024, 11781, "N", "gate, outside")


# =============================================================================================== clinic, passage, bar
def middle(p):
    p.house("clinic")
    p.flat(8017, 11803, 8025, 11811, 1, "sage", gaps=[("S", 8020), ("S", 8021), ("S", 8022)] + [("E", y) for y in range(11803, 11808)], note="clinic roof")
    p.false_front(8026, 11803, 11807, "sage")
    p.sign(8026, 11803, "signs_one-off_01_%d", range(84, 79, -1), "E", 1, "sign ROSEWOOD MEDICAL")
    p.sign(8026, 11804, "location_community_medical_01_%d", (83, 82), "E", 1, "sign: white cross on blue")
    p.lamp(8026, 11803, "E", "clinic door N")
    p.lamp(8026, 11811, "E", "clinic, beside EMERGENCY")
    p.sign(8026, 11808, "location_community_medical_01_%d", range(87, 83, -1), "E", 1, "sign EMERGENCY")
    p.canopy(8026, 11804, 8029, 11808, K.ROOF["clinic"], "drop-off canopy", step=4)
    for y in (11812, 11813, 11814):                       # passage: three open arches on the car side, roof bridge over it
        p.wall(8026, y, "W", MAT["stone"][0]["doorW"], 0, "passage arch", None, False)
    p.fill(8020, 11812, 8022, 11814, PLANKS, z=1, note="roof bridge")
    p.rail(8020, 11812, 8022, 11814, 1, RAIL, gaps=["N", "S"], note="roof bridge")
    p.house("bar")
    p.flat(8013, 11815, 8025, 11822, 1, None, tile=PLANKS, note="roof terrace")
    p.rail(8013, 11815, 8025, 11822, 1, RAIL, gaps=[("N", 8020), ("N", 8021), ("N", 8022), ("S", 8014)], note="roof terrace rail")
    for x in range(8015, 8020):                           # false front of the saloon: its sign needs a wall behind it
        p.wall(x, 11823, "N", MAT["redwood"][0]["N"], 1, "false front", MAT["redwood"][0], True, True)
    p.sign(8015, 11823, "signs_one-off_08_%d", range(32, 37), "S", 1, "sign HORSESHOE")
    p.sign(8015, 11823, "signs_one-off_08_%d", range(40, 45), "S", 0, "sign TAPHOUSE")
    p.awning(8020, 8024, 11823, "S", "scarlet")
    p.lamp(8025, 11823, "S", "outdoor counter of the bar")
    p.house("booth")
    p.fill(8006, 11815, 8009, 11817, "industry_01_6", z=1, note="booth roof")
    p.put(8009, 11818, TH % 85, layer="wall", note="film poster")


def south_east(p):
    p.house("workshop")
    p.pitched(8026, 11815, 8038, 11821, 1, "x", "red", "palewood", note="roof workshop", attic=True)
    p.put(8027, 11823, K.P["drum"], note="fuel drum")
    p.put(8027, 11824, K.P["drum"], note="fuel drum")
    # E yard wall, incinerator yard
    g = MAT["greybrick"][0]
    p.run_w(8039, 11822, 11828, g, note="yard wall E")
    p.run_w(8033, 11823, 11828, STONE_LOW, note="incinerator wall", gaps=(11825, 11826))
    p.mod(*INCINERATOR, K.P["incinerator"], "incinerator")
    p.label(*INCINERATOR, "incinerator (mod)", anchor="incinerator")
    p.label(*INC_STAND, "incinerator stand", anchor="incinerator stand")
    p.reserve(*INCINERATOR, "incinerator")
    # lookout house: flat roof with a shelter = the S post
    p.house("lookout")
    p.flat(8033, 11829, 8038, 11834, 1, "rust", high=True, holes=[(8037, 11831, 8037, 11833)], note="lookout roof")
    # patrol gate
    s = MAT["stone"][0]
    for x in (8027, 8032):
        p.fill(x, 11831, x, 11834, CONC, note="patrol gate pier")
        p.run_n(x, x, 11831, s, note="patrol gate pier")
        p.run_n(x, x, 11835, s, note="patrol gate pier")
        for a in (x, x + 1):
            p.run_w(a, 11831, 11834, s, note="patrol gate pier", gaps=(11832,) if a in (8028, 8032) else ())
            if a in (8028, 8032):
                p.wall(a, 11832, "W", s["doorW"], 0, "patrol gate, sentry niche", s, False)
    for x in (8027, 8032):                                  # no roof over the lane: beside the lookout house the game would keep it
        p.fill(x, 11831, x, 11834, TAR, z=1, note="patrol gate pier top")
    for x, n in zip(range(8028, 8032), (50, 51, 58, 59)):
        p.wall(x, 11835, "N", "fixtures_doors_fences_01_%d" % n, 0, "GATE LEAF patrol: double gate, closed", None, False, True)
    p.run_n(8020, 8026, 11835, s, note="yard wall S")
    # brewhouse; the gap beside it is closed on the field side
    p.house("brewhouse")
    p.pitched(8010, 11831, 8019, 11834, 1, "x", "green", "umber", note="roof brewhouse", attic=True)
    p.run_n(8008, 8009, 11835, CHAIN, note="fence beside the brewhouse")


def garden(p):
    for k in ("henhouse", "cottage"):
        p.house(k)
    p.pitched(8003, 11835, 8007, 11838, 1, "x", "tan", "palewood", note="roof hen house", attic=True)
    p.pitched(7999, 11839, 8007, 11847, 1, "y", "slate", "white", note="roof cottage", attic=True)
    # soft edge: tall wire with a hedge in front of it; a plank fence to the lawn
    p.run_n(7980, 7998, 11847, CHAIN, note="garden fence S")
    p.run_w(7980, 11841, 11846, CHAIN, note="garden fence W")
    for x in range(7980, 7999):
        p.put(x, 11847, "vegetation_ornamental_01_0", note="hedge")
    for y in range(11841, 11847):
        p.put(7979, y, "vegetation_ornamental_01_1", note="hedge")
    p.run_n(7980, 8002, 11836, {"N": K.FENCE["N"]}, note="garden fence N", gaps=(7991, 7992))
    p.put(*PUMP, "camping_01_64", note="water pump")


def court(p):
    p.campfire(FIRE_AT[0], FIRE_AT[1], "fire court")
    for x, y in ((7985, 11805), (7987, 11806), (7985, 11808)):
        p.tree(x, y, "autumn", "the old maples")
    p.tree(8001, 11826, "pink", "dogwood")
    p.tree(7990, 11826, "pink", "dogwood")
    for x, y, d in ((7980, 11801, "E"), (7980, 11815, "E"), (7980, 11823, "E"), (7994, 11803, "S"), (7996, 11821, "W"),
                    (8010, 11823, "S"), (8011, 11814, "N"), (7990, 11835, "S")):
        p.pillar(x, y, d, "court lamp")
    for x, y in ((7980, 11807), (7980, 11808), (7980, 11818), (7980, 11819), (7990, 11801), (7991, 11801)):
        p.put(x, y, K.PLANTER, note="planter")


def sheds(p):
    for i, (x, y, _, where, side, mat) in enumerate(GENERATORS):
        p.shed(x, y, side, mat, "generator shed %d" % (i + 1))


def stairs(p):
    """Every flight of STAIRS; where it comes up through a floor, the hatch has a curb and a railing on three sides."""
    for x, y, z, note in STAIRS:
        p.stairs(x, y, z, note)
        if (x, y, z, note) in HATCHES:
            p.run_w(x, y + 1, y + 3, RAIL_W, z + 1, note + " stairwell railing")
            p.run_w(x + 1, y + 1, y + 3, RAIL_W, z + 1, note + " stairwell railing")
            p.run_n(x, x, y + 4, RAIL_W, z + 1, note + " stairwell railing")


def roofs(p):
    """What stands on the flat roofs: plant, and the guards' sandbags."""
    AC, VENT, BOX = "rooftop_furniture_1", "rooftop_furniture_22", "rooftop_furniture_24"
    for x, y, z, s in ((7978, 11786, 2, AC), (7980, 11789, 2, VENT), (7968, 11796, 1, VENT), (7968, 11808, 1, BOX),
                       (7968, 11818, 1, VENT), (7969, 11830, 1, AC), (7972, 11829, 1, VENT), (7976, 11832, 1, BOX),
                       (8019, 11787, 1, AC), (8023, 11789, 1, VENT), (8019, 11805, 1, AC), (8024, 11809, 1, VENT),
                       (7970, 11823, 2, VENT), (8003, 11791, 2, AC), (8009, 11794, 2, VENT)):
        p.put(x, y, s, z=z, note="roof plant")
    for i, (name, x, y, z, way, foot) in enumerate(GUARDS):
        p.label(x, y, "guard %d: %s" % (i + 1, name), z=z, anchor="guard " + MOD_GUARDS[name])
        p.reserve(x, y, "guard %d" % (i + 1)) if z == 0 else None
        if name == "screen house roof":                    # looks N over the street and the car park
            continue
        for xx in (x, x + 1):
            p.wall(xx, y + 1, "N", K.SAND["N"], z, "sandbags")
        p.wall(x + 2, y, "W", K.SAND["W"], z, "sandbags")
    # sun shelter on the S lookout
    for x, y in ((8033, 11829), (8036, 11829), (8033, 11832), (8036, 11832)):
        p.put(x, y, K.B.WOOD["SE"], z=1, layer="wall", note="lookout shelter post")
    p.fill(8033, 11829, 8035, 11831, "roofs_04_22", z=2, note="lookout shelter")
    p.put(8043, 11786, K.FLOOD["N"], z=1, note="flood light, gate roof")
    p.put(7969, 11825, K.FLOOD["S"], z=2, note="flood light, gun shop roof")
    p.put(8004, 11789, K.FLOOD["N"], z=2, note="flood light, screen house roof")
    # blind backs: ivy
    for x, y in ((8047, 11786), (8047, 11787), (8047, 11788), (8047, 11797), (8047, 11798), (8047, 11808), (8047, 11812), (8039, 11819),
                 (8039, 11824), (8039, 11825)):
        p.put(x, y, "f_wallvines_1_%d" % (24, 25, 30, 31, 36, 37)[h(x, y, 6)], layer="wall", note="ivy")
    for x in (8021, 8022, 8024, 8025, 8012, 8013):
        p.put(x, 11835, "f_wallvines_1_%d" % (26, 27, 32, 33, 38, 39)[h(x, 3, 6)], layer="wall", note="ivy")


# =============================================================================================== mod points, anchors, zones
S_COUNTER = dict(food="location_shop_greenes_01_24", kitchen="fixtures_counters_01_37", medical="location_community_medical_01_37",
                 clothing="location_shop_generic_01_52", accessories="location_shop_generic_01_97",
                 books="location_shop_generic_01_24", electronics="location_shop_generic_01_121")


def mod_points(p):
    for n, s in SHOPS.items():
        for sid, (x, y, z) in s["crates"].items():
            no = K.SHOP_NO[sid]
            bx, by, _ = s["buyers"][sid]
            p.label(x, y, "%d %s" % (no, K.C.SHOPS[no]), anchor="shop %d" % no, facing=s["facing"])
            p.anchor(bx, by, "use shop %d %s" % (no, sid), "use")
            p.mod(x, y, S_COUNTER[sid] if s["facing"] == "S" else K.B.MOD_COUNTER[sid]["E"], "shop %d %s counter" % (no, sid))
            p.reserve(x, y, "shop %d crate" % no)
            p.crates[sid] = {"id": sid, "crate": {"x": x, "y": y, "z": 0, "facing": s["facing"]}, "stall": s["name"]}
    p.label(*LOCKER, "LOCKERS terminal (mod)", anchor="locker", facing="S")
    p.mod(*LOCKER, K.P["terminalS"], "lockers terminal faces S")
    p.anchor(*LOCKER_USE, "use lockers terminal", "use")
    p.reserve(*LOCKER, "lockers terminal")
    p.reserve(*LOCKER_USE, "lockers terminal walk-up")
    for x, y in SPAWNS:
        p.reserve(x, y, "spawn")
    p.label(*SPAWNS[0], "spawn", anchor="spawn")
    p.label(*WORKER_HOME, "worker home", anchor="worker home")
    p.label(8031, 11792, "gate", anchor="gate")
    p.anchor(8031, 11772, "Rosewood lane", "gate")
    p.anchor(8029, 11837, "patrol gate outside", "gate")
    for x, y, n in ((8024, 11806, "clinic"), (8019, 11790, "garage bay 1"), (8023, 11790, "garage bay 2"), (8033, 11819, "workshop"),
                    (8036, 11787, "gate office"), (8042, 11788, "guard house"), (8043, 11797, "parts store"), (8044, 11810, "bunkhouse"),
                    (8044, 11816, "trailer"), (8003, 11794, "lockers"), (8011, 11795, "guard room"), (8016, 11818, "bar"), (8007, 11816, "booth"),
                    (7977, 11832, "diner"), (7976, 11838, "greenhouse"), (8005, 11837, "hen house"), (8003, 11843, "cottage"),
                    (8014, 11832, "brewhouse"), (8035, 11831, "lookout house"), (INC_STAND[0], INC_STAND[1], "incinerator"),
                    (7992, 11838, "garden"), (7999, 11813, "spawn"), (8007, 11803, "cinema"), (7986, 11817, "fire"), (8022, 11825, "bar counter"),
                    (7984, 11831, "diner terrace"), (8044, 11805, "fuel yard E"), (7970, 11790, "store yard NW"), (8005, 11786, "back yard N"),
                    (8012, 11763, "car park"), (WORKER_HOME[0], WORKER_HOME[1], "worker home")):
        p.anchor(x, y, n, "use")
    for x, y, z, n in ((7980, 11795, 1, "gallery"), (7996, 11792, 1, "book shop terrace"), (7978, 11790, 1, "shop 1 upstairs"),
                       (7985, 11790, 1, "shop 2 upstairs"), (7990, 11790, 1, "shop 3 upstairs"), (8003, 11794, 1, "dormitory"),
                       (8030, 11790, 1, "gatehouse upstairs"), (8018, 11818, 1, "bar roof"), (7971, 11831, 1, "diner roof")):
        p.anchor(x, y, n, "use", z=z)
    for i, (n, x, y, z, *_ ) in enumerate(GUARDS):
        p.anchor(x, y, "guard %d %s" % (i + 1, n), "use", z=z)
    for i, (x, y, f, note, side, _) in enumerate(GENERATORS):
        p.gen(x, y, f, note)
        dx, dy = dict(N=(0, -1), S=(0, 1), W=(-1, 0), E=(1, 0))[side]
        p.anchor(x + dx, y + dy, "generator shed %d" % (i + 1), "use")


CLEAR = [   # what the game bridge has to remove from the real map (rects; "natural" = plants too, floors stay)
    dict(x1=7955, y1=11782, x2=8056, y2=11782, z=0, note="farm wire fence fencing_01_17 / _21 along the field, N of the town"),
    dict(x1=7959, y1=11780, x2=8050, y2=11852, z=0, natural=True, note="corn rows vegetation_farm_01_32..39, wheat _0.._5 (x >= 8054 stays), grass, bushes"),
    # the car park in strips: the street lamp pole 8010,11773 and the name sign 8027,11771 stay
    *(dict(x1=a, y1=b, x2=c, y2=d, z=0, natural=True, note="car park: grass tufts and bushes vegetation_foliage_01_*")
      for a, b, c, d in ((7998, 11755, 8028, 11770), (7998, 11771, 8026, 11771), (8028, 11771, 8028, 11771),
                         (7998, 11772, 8028, 11772), (7998, 11773, 8009, 11773), (8011, 11773, 8028, 11773))),
    dict(x1=8014, y1=11753, x2=8016, y2=11754, z=0, natural=True, note="generator shed of the car park: one bush at 8016,11753"),
    dict(x1=8001, y1=11755, x2=8008, y2=11773, z=0, note="car park: 2 bins trashcontainers_01_16 at 8001,11758-11759, tyre at 8007,11758, "
         "litter trash_01_* at 8003-8004,11756-11757, 8003,11769 and 8006,11773, hub cap at 8003,11757"),
]
KEEP = [(8010, 11773), (8027, 11771)]                        # street lamp pole, street name sign: stay


def zones(p):
    for name, (x1, y1, x2, y2, col, _) in ZONES.items():
        p.zone(name.replace("_", " "), x1, y1, x2, y2, col)
    p.d["clear"] = [dict(c) for c in CLEAR]


def build(p):
    for part in (ground, car_park, north_row, west_col, diner, screen_house, gate, middle, south_east, garden, court, sheds, stairs, roofs, mod_points,
                 zones):
        part(p)
