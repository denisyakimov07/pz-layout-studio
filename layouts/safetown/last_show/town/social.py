"""Diner, bar, cinema, fire court, garden, lawn (T.ROOMS with part == 'social', T.ZONES). Draw only inside own rooms and zones.

One story in three places: the garage takes seats out of wrecks, behind the diner's kitchen they get new covers
(upholstery()), in front of the screen stands the finished sofa with a small table and a mug (cinema()).
Everything here is decor except the fire (`power`): fridges, stoves, BBQ and shelves lose their containers in game.
"""
from town import base as T

K = T.K
IN1, IN2, IN3 = ("furniture_seating_indoor_0%d_%%d" % n for n in (1, 2, 3))
OUT, BAR, DIN = "furniture_seating_outdoor_01_%d", "location_restaurant_bar_01_%d", "location_restaurant_diner_01_%d"
STO, SMALL = "storage_01_%d", "furniture_storage_01_52"            # vanilla dresser overlays, small table
REC, COOK, CNT = "recreational_01_%d", "appliances_cooking_01_%d", "fixtures_counters_01_%d"
ORN, POT, PARK = "vegetation_ornamental_01_%d", "vegetation_indoor_01_%d", "location_community_park_01_%d"
HIGH, HIGH2, SHELF, GOODS = "furniture_tables_high_01_%d", "furniture_tables_high_02_%d", "furniture_shelving_01_%d", "books&misc_01_%d"
WARM = {"S": "lighting_indoor_02_61", "E": "lighting_indoor_02_60", "N": "lighting_indoor_02_63", "W": "lighting_indoor_02_62"}
VAN_N, VAN_S = ["location_trailer_02_6", "location_trailer_02_7"], ["location_trailer_02_2", "location_trailer_02_3"]
LEATHER_N = [BAR % 8, BAR % 9]
DRIVER = dict(N="location_services_beauty_01_3", E="location_services_beauty_01_1", S="location_services_beauty_01_2",
              W="location_services_beauty_01_0")
WORN = dict(N="carpentry_02_33", E="carpentry_02_35", S="carpentry_02_37", W="carpentry_02_39")
STOOL, RSTOOL = BAR % 26, DIN % 42
BARREL, BARREL_X, BARREL_Y = ("location_business_distillery_01_%d" % n for n in (8, 9, 10))
RED_N, BLUE_N = K.SEAT_RED["N"], K.SEAT_BLUE["N"]


def rug(p, x, y, n, w, h, note):
    """Vanilla 2 x 3 (w 2) or 3 x 2 rug laid as a blanket; cells run west to east, 8 numbers per row."""
    for i in range(w * h):
        e = p.put(x + i % w, y + i // w, "floors_rugs_01_%d" % (n + i % w + 8 * (i // w)), layer="overlay", note=note)
        p.multi_ok.add(id(e))


def mug_table(p, x, y, note):
    p.put(x, y, "furniture_storage_01_9", note=note)
    p.put(x, y, STO % 11, note=note + ": blue mug")


# =============================================================================================== cinema
def cinema(p):
    """Three rows on y 11805 / 11807 / 11809, all seats face N; W aisle x 7999-8001 (passage -> lockers), E aisle x 8013-8016."""
    p.fill(8002, 11800, 8013, 11800, K.DECK, note="stage")
    p.put(8002, 11800, REC % 76, note="wood speaker, faces the audience")
    p.put(8013, 11800, REC % 76, note="wood speaker, faces the audience")
    p.put(8007, 11800, "appliances_com_01_69", note="microphone: the Friday announcement")
    # blankets on the ground
    rug(p, 8003, 11801, 24, 2, 3, "blanket in front")
    rug(p, 8006, 11801, 116, 2, 3, "blanket in front")
    rug(p, 8009, 11801, 28, 2, 3, "blanket in front")
    # row 1, y 11805: no two alike. The white chair is the memorial chair: nobody sits there
    for x, s, n in ((8003, IN1 % 11, "green armchair"), (8004, IN1 % 62, "folding chair"), (8007, IN2 % 7, "wooden chair"),
                    (8010, OUT % 18, "plastic chair"), (8011, IN2 % 11, "red wood chair"), (8012, IN1 % 35, "rattan armchair")):
        p.put(x, 11805, s, note="cinema row 1: " + n, face="N")
    p.cells(8008, 11805, [IN1 % 6, IN1 % 7], "cinema row 1: orange sofa")
    p.put(8005, 11805, IN2 % 58, note="MEMORIAL CHAIR, first row: kept free for the one who did not come back", face="N")
    p.put(8006, 11805, SMALL, note="small table at the memorial chair")
    p.put(8006, 11805, POT % 4, note="fresh flowers at the memorial chair")
    p.put(8005, 11804, "constructedobjects_01_1", note="candle at the memorial chair")
    # row 2, y 11807: what is left of the old hall seats, other chairs between them
    for x, s, n in ((8003, RED_N, "hall seats"), (8004, IN3 % 31, "yellow armchair"), (8005, IN2 % 15, "blue plastic chair"),
                    (8006, IN2 % 47, "worn brown armchair"), (8007, IN1 % 55, "grey chair"), (8008, BLUE_N, "hall seats"),
                    (8009, IN3 % 43, "black wing chair")):
        p.put(x, 11807, s, note="cinema row 2: " + n, face="N")
    # row 3: the finished sofa from the garage
    note = "CAR-SEAT SOFA, last row: seats from the wrecks in the garage, new covers from behind the kitchen"
    p.cells(8003, 11809, VAN_N, note)
    p.cells(8005, 11809, LEATHER_N, note)
    p.cells(8007, 11809, VAN_N, note)
    p.put(8002, 11809, T.K.MACH % 50, note="two tyres as an armrest")
    mug_table(p, 8009, 11809, "small table by the sofa")
    p.put(8010, 11809, DRIVER["N"], note="driver's seat at the end of the sofa", face="N")
    for x, y in ((8013, 11805), (8013, 11809)):
        p.put(x, y, "street_decoration_01_6", note="old speaker post")
    p.put(8015, 11803, K.BIN, note="bin")
    for x, y, n in ((8001, 11805, "cinema aisle"), (8005, 11806, "memorial chair"), (8005, 11808, "car-seat sofa"), (8008, 11806, "row 2"),
                    (8010, 11806, "row 1 E"), (8014, 11805, "cinema aisle E")):
        p.anchor(x, y, n, "use")


def booth(p):
    p.put(8008, 11815, "industry_03_91", note="projector stand")
    p.put(8008, 11815, K.PROJECTOR["N"], note="cinema projector, points out of the window at the screen", face="N")
    p.put(8008, 11816, IN1 % 55, note="projectionist's chair", face="N")
    p.cells(8006, 11815, [SHELF % 25, SHELF % 24], "shelf with film boxes (decor)")
    p.put(8006, 11815, GOODS % 25, note="film boxes")
    p.put(8006, 11816, GOODS % 24, note="film boxes")
    p.put(8009, 11816, "location_business_office_generic_01_25", note="filing cabinet: one card per film", face="W")
    p.put(8009, 11815, "lighting_indoor_01_56", note="floor lamp, low light in the booth")
    p.put(8006, 11818, "papernotices_01_7", note="Friday programme")


# =============================================================================================== fire
def fire(p):
    fx, fy = T.FIRE_AT
    p.cells(fx - 1, fy - 3, [IN2 % 48, IN2 % 49], "fire: brown sofa, faces the fire")
    for x, y, s, f, n in ((fx - 3, fy - 1, IN3 % 29, "E", "yellow armchair"), (fx - 3, fy, IN1 % 61, "E", "folding chair"),
                          (fx + 3, fy, IN3 % 147, "W", "rocking chair"), (fx + 2, fy + 1, OUT % 19, "W", "plastic chair")):
        p.put(x, y, s, note="fire: %s, faces the fire" % n, face=f)
    p.cells(fx - 1, fy + 3, ["crafted_02_58", "crafted_02_59"], "fire: log bench, no back")
    p.put(fx + 2, fy + 3, "crafted_02_86", note="fire: stump")
    p.put(fx - 2, fy + 2, "crafted_02_95", note="fire: hide stool")
    # cooking corner W of the seats: smoke goes away from the screen
    p.put(7986, 11822, COOK % 44, note="propane BBQ (decor)", face="S")
    p.cells(7987, 11822, ["carpentry_01_24", "carpentry_01_25"], "prep table at the BBQ")
    p.put(7989, 11822, "carpentry_02_53", note="water barrel")
    p.put(7990, 11822, K.BIN, note="bin")
    # rain canopy with two picnic tables; dry firewood under its W end, 4 squares from the BBQ, 8 from the fire
    p.canopy(7981, 11820, 7985, 11823, "roofs_03_54", "picnic canopy", step=5)
    p.fill(7981, 11820, 7985, 11823, "blends_natural_01_64", note="trodden earth under the canopy")
    for x in (7981, 7984):
        p.cells(x, 11821, K.M["picnicS"], "picnic table under the canopy")
    p.cells(7981, 11820, K.M["logsE"], "dry firewood")
    p.cells(7981, 11823, K.M["logsE"], "dry firewood")
    for x, y, n in ((7992, 11814, "fire: gap to the passage"), (7986, 11818, "fire: gap to the shops"), (7983, 11823, "picnic canopy"),
                    (7986, 11823, "BBQ")):
        p.anchor(x, y, n, "use")


# =============================================================================================== diner
def diner(p):
    p.fill(7966, 11827, 7979, 11829, "floors_interior_tilesandwood_01_12", note="kitchen floor")
    # back wall, W to E: pots, fridge, sink, prep, stoves (all decor)
    p.put(7966, 11827, SHELF % 33, note="pots and pans")
    p.put(7966, 11827, GOODS % 59, note="pots and pans, few left")
    p.put(7967, 11827, "appliances_refrigeration_01_0", note="fridge (decor)")
    p.put(7968, 11827, "appliances_refrigeration_01_32", note="second fridge, red, from someone's home (decor)")
    for x in (7969, 7970, 7971, 7974):
        p.put(x, 11827, CNT % 37, note="steel prep counter")
    p.put(7970, 11827, "fixtures_sinks_01_5", note="sink")
    p.put(7972, 11827, COOK % 21, note="big stove (decor)")
    p.put(7973, 11827, COOK % 1, note="green home stove beside it (decor)")
    p.put(7976, 11827, "papernotices_01_6", note="orders for tonight")
    for y, n in ((11828, 49), (11829, 49)):
        p.put(7966, y, SHELF % 29, note="pantry shelf, half empty")
        if y == 11828:
            p.put(7966, y, GOODS % n, note="the last tins")
    p.put(7966, 11830, "carpentry_01_19", note="potatoes from the garden")
    # counter: chequered front to the guests and to the serving window
    for x in range(7972, 7979):
        p.put(x, 11830, DIN % 25, note="diner counter")
    p.put(7979, 11830, DIN % 24, note="diner counter corner")
    for y in (11828, 11829):
        p.put(7979, y, DIN % 31, note="counter at the serving window")
    p.put(7979, 11828, "appliances_cooking_01_57", note="coffee machine at the serving window")
    # goods fill the counter except for one place: a stool and a mug for whoever comes alone
    p.put(7972, 11830, "location_shop_accessories_01_8", note="soda fountain")
    p.put(7973, 11830, "food_01_33", note="vegetables from the garden")
    p.put(7974, 11830, STO % 11, note="PLACE FOR ONE: a mug, always set")
    p.put(7976, 11830, "location_shop_accessories_01_10", note="napkins")
    p.put(7977, 11830, "location_shop_accessories_01_2", note="till")
    p.put(7978, 11830, "food_01_35", note="potatoes and onions for sale")
    p.put(7974, 11831, RSTOOL, note="PLACE FOR ONE: the single stool at the counter")
    # two booths at the window
    for x in (7973, 7976):
        p.cells(x, 11833, [DIN % 35, DIN % 34], "booth seat, faces E")
        p.cells(x + 1, 11833, [DIN % 15, DIN % 14], "booth table")
        p.cells(x + 2, 11833, [DIN % 39, DIN % 38], "booth seat, faces W")
    # long table: three places laid at the wall end, the rest are guests
    p.cells(7967, 11832, [HIGH2 % 8, HIGH2 % 9, HIGH2 % 10], "long table")
    for x, y, s, f in ((7967, 11831, IN2 % 5, "S"), (7968, 11831, IN1 % 57, "S"), (7969, 11831, IN2 % 56, "S"),
                       (7967, 11833, IN2 % 7, "N"), (7969, 11833, IN1 % 59, "N")):
        p.put(x, y, s, note="odd chair at the long table", face=f)
    p.put(7979, 11834, POT % 11, note="plant by the door")
    p.ceiling(7974, 11829, "x", "diner kitchen", kind="bar")
    p.ceiling(7975, 11832, "x", "diner booths", kind="bar")
    p.ceiling(7968, 11832, "x", "diner long table", kind="bar")
    for x, y, n in ((7972, 11828, "diner kitchen"), (7979, 11831, "diner counter end"), (7974, 11832, "diner booths"), (7966, 11832, "diner long table"),
                    (7980, 11829, "diner serving window"), (7972, 11834, "kitchen door to the garden")):
        p.anchor(x, y, n, "use")
    p.wall_lamp(7980, 11831, "E", "diner door")
    p.wall_lamp(7980, 11827, "E", "serving window")


def terrace(p):
    """Tables on the N and E side, seats W and S of them: guests look over the table at the fire and the screen."""
    for x, y, t, a, b in ((7986, 11828, 7, OUT % 16, OUT % 18), (7986, 11833, 14, IN1 % 61, IN2 % 7), (7983, 11832, 6, IN2 % 4, OUT % 18)):
        p.put(x, y, HIGH % t, note="terrace table")
        p.put(x - 1, y, a, note="terrace chair, faces the table and the fire", face="E")
        p.put(x, y + 1, b, note="terrace chair, faces the table and the fire", face="N")
    p.put(7980, 11834, K.PLANTER, note="herbs for the kitchen")
    p.put(7987, 11827, POT % 12, note="plant")
    p.put(7981, 11827, "signs_one-off_09_7", note="board at the serving window")
    p.anchor(7985, 11830, "terrace tables", "use")


def upholstery(p):
    """Behind the kitchen: the second part of the car-seat story."""
    p.fill(7981, 11836, 7986, 11837, K.DECK, note="boards of the upholstery corner")
    p.put(7981, 11836, "crafted_04_37", note="spinning wheel: thread for the covers")
    p.cells(7982, 11836, ["crafted_05_108", "crafted_05_109"], "hide on a frame: leather for the seats")
    p.put(7982, 11836, "crafted_05_104", note="leather on the frame")
    p.put(7983, 11836, "crafted_05_107", note="leather on the frame")
    p.cells(7984, 11836, VAN_S, "car seat from the garage, waiting for its new cover")
    p.put(7986, 11837, "location_trailer_02_8", note="bench frame waiting for its turn")
    p.put(7985, 11837, "crafted_02_92", note="stool pulled up to the seat")
    p.put(7983, 11837, "trash_01_24", layer="overlay", note="scraps")
    p.anchor(7983, 11838, "upholstery behind the kitchen", "use")


def greenhouse(p):
    K.raised_bed(p, 7975, 11836, 7978, 11836, [(70, 69, "tomatoes")], "greenhouse bed N")
    K.raised_bed(p, 7974, 11840, 7977, 11840, [(94, 93, "kale")], "greenhouse bed S")
    p.put(7979, 11840, "carpentry_02_53", note="water barrel")
    p.cells(7972, 11839, ["crafted_02_89", "crafted_02_88"], "potting table")
    p.put(7973, 11840, POT % 35, note="empty pots")
    p.put(7979, 11836, POT % 7, note="seedling")
    p.ceiling(7976, 11838, "x", "greenhouse")
    p.anchor(7974, 11838, "greenhouse beds", "use")


# =============================================================================================== bar
def bar(p):
    k = T.MAT["redwood"][0]
    p.run_n(8020, 8025, 11819, k, note="wall behind the barman")
    for x in range(8020, 8025):
        n = 29 if x == 8020 else 31 if x == 8024 else 30
        p.put(x, 11819, BAR % n, note="back bar (decor)")
        p.put(x, 11819, "food_01_%d" % (86 if x in (8021, 8024) else 78), note="bottles, fewer every week")
        p.put(x, 11822, WORN["N"], note="worn outdoor counter")
    for y in (11821, 11822):
        p.put(8019, y, WORN["E"], note="worn counter inside")
    p.put(8021, 11822, BAR % 33, note="beer taps")
    p.put(8024, 11822, "location_shop_accessories_01_2", note="till")
    p.put(8025, 11820, "appliances_refrigeration_01_3", note="fridge (decor)")
    p.put(8025, 11821, BARREL, note="keg")
    for x in (8020, 8021, 8023, 8024):
        p.put(x, 11823, STOOL, note="stool at the outdoor counter, under the awning")
    p.put(8018, 11820, STOOL, note="bar stool")
    p.put(8018, 11821, STOOL, note="bar stool")
    # the darts champion: red carpet, two busts, a throne, a lamp of his own
    p.cells(8014, 11815, ["location_restaurant_bar_smutz_%d" % n for n in (9, 10, 11)], "dartboard")
    p.put(8013, 11815, "location_entertainment_gallery_02_51", note="CHAMPION'S CORNER: marble bust of the darts champion")
    p.put(8017, 11815, "location_entertainment_gallery_02_50", note="CHAMPION'S CORNER: marble bust of his mother")
    for y, a in ((11816, 22), (11817, 18), (11818, 17)):
        p.put(8015, y, "floors_rugs_01_%d" % a, layer="overlay", note="red carpet to the throwing line")
    p.put(8017, 11816, IN3 % 42, note="CHAMPION'S CORNER: throne, faces the board side", face="W")
    p.put(8018, 11815, "lighting_indoor_01_58", note="CHAMPION'S CORNER: a lamp of his own")
    # pool, jukebox, tables
    p.cells(8020, 11817, [REC % 2, REC % 3], "pool table")
    p.ceiling(8021, 11817, "x", "pool table", kind="bar")
    p.put(8021, 11815, REC % 5, note="cue rack")
    p.put(8013, 11818, REC % 0, note="jukebox")
    p.put(8013, 11821, HIGH % 23, note="table at the window")
    p.put(8013, 11820, IN2 % 9, note="chair", face="S")
    p.put(8013, 11822, IN2 % 2, note="chair", face="N")
    p.put(8024, 11816, HIGH % 15, note="table for a quiet deal")
    p.put(8024, 11816, "lighting_indoor_01_10", note="red table lamp")
    p.put(8023, 11816, IN2 % 45, note="quiet deal: chair", face="E")
    p.put(8025, 11816, IN2 % 46, note="quiet deal: chair, back to the wall", face="W")
    p.ceiling(8022, 11821, "x", "bar counter", kind="bar")
    p.ceiling(8015, 11820, "x", "bar room", kind="bar")
    for x, y, n in ((8020, 11820, "barman"), (8015, 11818, "darts"), (8022, 11817, "pool"), (8024, 11817, "quiet deal"), (8014, 11818, "jukebox"),
                    (8022, 11823, "outdoor counter")):
        p.anchor(x, y, n, "use")


def bar_outside(p):
    p.wall_lamp(8015, 11823, "S", "bar door")
    # beer garden: barrels as tables, one picnic table
    for x, y in ((8018, 11826), (8022, 11827)):
        p.put(x, y, BARREL, note="barrel as a table")
        p.put(x - 1, y, STOOL, note="stool")
        p.put(x, y + 1, STOOL, note="stool")
    p.cells(8024, 11828, K.M["picnicS"], "picnic table")
    for x, s in ((8016, BARREL_Y), (8017, BARREL_Y), (8018, BARREL)):
        p.put(x, 11830, s, note="empty kegs at the brewhouse")
    p.put(8018, 11824, "signs_one-off_09_88", note="board: open mic")
    # quiet corner W of the bar
    p.put(8012, 11819, HIGH % 16, note="quiet corner table")
    p.put(8012, 11818, "carpentry_01_44", note="chair", face="S")
    p.put(8012, 11820, "carpentry_01_46", note="chair", face="N")
    p.put(8010, 11821, POT % 9, note="plant")
    p.anchor(8011, 11819, "bar quiet corner", "use")
    p.anchor(8020, 11826, "beer garden", "use")


def bar_roof(p):
    """N edge = balcony seats for the screen; the walk stairs -> x 8015-8016 -> y 11818-11819 -> bridge stays free."""
    # string of lights over the N rail, on three posts of its own
    for x in (8014, 8016, 8018):
        p.put(x, 11815, K.B.WOOD["SE"], z=1, layer="wall", note="post for the string lights", edge="SE")
    for x in (8014, 8015, 8016, 8017):
        p.multi_ok.add(id(p.put(x, 11815, "walls_decoration_01_%d" % (96 + x % 2), z=1, note="string lights over the roof rail")))
    for x, y, s, n in ((8013, 11816, OUT % 18, "plastic chair"), (8015, 11816, IN1 % 62, "folding chair"), (8016, 11816, OUT % 18, "plastic chair")):
        p.put(x, y, s, z=1, note="balcony: %s, faces the screen" % n, face="N")
    for x, y, t, a, b in ((8018, 11821, 7, OUT % 16, IN2 % 6), (8023, 11821, 14, IN2 % 4, OUT % 19)):
        p.put(x, y, HIGH % t, z=1, note="roof table")
        p.put(x - 1, y, a, z=1, note="roof chair", face="E")
        p.put(x + 1, y, b, z=1, note="roof chair", face="W")
    p.multi(8024, 11816, [OUT % 29, OUT % 28], z=1, note="lounger on the roof", store=p.store)
    p.put(8021, 11822, POT % 9, z=1, note="plant on the roof")
    p.put(8013, 11819, POT % 11, z=1, note="plant on the roof")
    for x, y, n in ((8015, 11817, "bar roof balcony"), (8021, 11815, "bridge to the clinic"), (8020, 11820, "bar roof tables")):
        p.anchor(x, y, n, "use", z=1)


def brewhouse(p):
    p.cells(8011, 11831, ["location_business_distillery_01_%d" % n for n in (13, 12, 11)], "copper still (decor)")
    for y, n in ((11831, 1), (11832, 4), (11833, 3), (11834, 5)):
        p.put(8019, y, "location_business_distillery_01_%d" % n, note="barrel rack")
    p.put(8010, 11831, BARREL, note="mash barrel")
    p.put(8010, 11834, "carpentry_02_53", note="water barrel")
    p.put(8016, 11833, IN2 % 46, note="the brewer's armchair, faces the still", face="W")
    p.put(8016, 11831, BAR % 30, note="the brewer's own shelf (decor)")
    p.put(8016, 11831, "food_01_86", note="four bottles that are not for sale")
    p.put(8013, 11834, "industry_03_92", note="bench with notes")
    p.put(8015, 11831, "papernotices_01_9", note="recipes, crossed out")
    p.ceiling(8015, 11833, "x", "brewhouse")
    p.anchor(8012, 11833, "still", "use")


# =============================================================================================== garden, lawn
def garden(p):
    """Five beds round the pump. Walks: 2 wide x 7991-7992 from the lawn gap to y 11843, y 11838-11839 from there to the
    greenhouse door, y 11842-11843 to the cottage door and the generator pen; the rest is soil and grass."""
    K.raised_bed(p, 7994, 11837, 7997, 11840, [(78, 77, "corn"), (78, 77, "corn"), (70, 69, "tomatoes"), (94, 93, "kale")], "bed NE")
    K.raised_bed(p, 7988, 11837, 7989, 11837, [(126, 125, "onions")], "bed N")
    K.raised_bed(p, 7984, 11840, 7988, 11841, [(37, 38, "carrots"), (53, 52, "radish")], "bed W")
    K.raised_bed(p, 7985, 11844, 7989, 11846, [(46, 44, "potatoes"), (22, 21, "cabbage"), (62, 61, "strawberries")], "bed SW")
    K.raised_bed(p, 7993, 11844, 7998, 11846, [(110, 109, "peas"), (22, 21, "cabbage"), (126, 125, "onions")], "bed SE")
    p.put(7991, 11845, "location_farm_accesories_01_36", note="scarecrow")
    p.put(7980, 11842, "carpentry_02_122", note="rain barrel")
    p.put(7980, 11843, "carpentry_02_126", note="rain barrel, covered")
    p.put(7980, 11841, "carpentry_02_117", note="composter")
    p.put(7990, 11840, "crafted_05_54", note="bucket at the pump")
    p.put(7998, 11840, ORN % 49, note="gnome on guard")
    for x, y, n in ((7990, 11842, "pump"), (7993, 11842, "beds E"), (7981, 11841, "composter"), (7998, 11842, "cottage door")):
        p.anchor(x, y, n, "use")


def henhouse(p):
    p.fill(8003, 11835, 8007, 11838, "vegetation_farm_01_12", note="straw")
    for x, s, n in ((8003, "crafted_05_51", "nest boxes"),):
        for y in (11836, 11837):
            p.put(x, y, s, note=n)
    p.put(8007, 11838, "vegetation_farm_01_8", note="straw bale")
    p.put(8007, 11837, "vegetation_farm_01_8", note="straw bale")
    p.put(8005, 11838, "location_farm_accesories_01_15", note="trough")
    p.put(8007, 11835, "crafted_05_54", note="feed bucket")
    p.ceiling(8005, 11837, "x", "hen house")


def cottage(p):
    p.cells(8006, 11839, ["furniture_bedding_01_35", "furniture_bedding_01_34"], "gardener's bed")
    p.put(8007, 11839, SMALL, note="bedside table")
    p.put(8007, 11839, "lighting_indoor_01_8", note="bedside lamp")
    p.appliance(8001, 11839)
    p.put(8002, 11839, CNT % 13, note="kitchen counter")
    p.put(8003, 11839, CNT % 13, note="kitchen counter")
    p.put(8003, 11839, "fixtures_sinks_01_9", note="sink")
    p.put(8003, 11842, IN3 % 146, note="rocking chair, faces the stove", face="N")
    p.put(8002, 11846, HIGH % 7, note="table")
    p.put(8001, 11846, IN2 % 4, note="chair", face="E")
    p.put(8003, 11846, IN2 % 6, note="second chair, never moved", face="W")
    p.put(7999, 11845, SHELF % 10, note="shelf of seed books")
    p.put(7999, 11845, GOODS % 19, note="seed books")
    p.put(8007, 11847, POT % 9, note="plant")
    rug(p, 8003, 11843, 24, 2, 2, "rug")
    p.ceiling(8003, 11844, "x", "cottage")
    p.anchor(8005, 11841, "gardener's bed", "use")
    p.put(7998, 11841, K.WALL_LAMP["W"], note="lamp at the cottage door")


def maples(p):
    p.cells(7983, 11806, K.PARK_BENCH["E"], "bench under the maples")
    p.cells(7986, 11810, K.PARK_BENCH["S"], "bench under the maples, faces the fire")
    p.put(7988, 11808, ORN % 50, note="bird bath")
    p.put(7986, 11805, ORN % 21, note="flowers between the maples")
    p.anchor(7986, 11811, "maples bench", "use")


def lawn(p):
    # a quiet place for one: a chair at the old park fountain
    p.multi_ok.add(id(p.put(7996, 11829, PARK % 44, layer="overlay", note="old park fountain: the basin water")))
    for dx, dy, n in ((0, -1, 47), (1, -1, 46), (-1, 0, 43), (1, 0, 45), (-1, 1, 40), (0, 1, 41), (1, 1, 42), (0, 0, 48)):
        p.put(7996 + dx, 11829 + dy, PARK % n, note="old park fountain")          # as in the park at 10760,10148
    p.put(7996, 11832, IN3 % 146, note="QUIET PLACE: one rocking chair, looks over the fountain at the fire", face="N")
    p.put(7994, 11832, ORN % 19, note="flowers by the chair")
    # children's corner
    p.cells(8003, 11828, [PARK % n for n in (23, 22, 20, 21)], "merry-go-round")
    p.cells(8005, 11825, [PARK % 17, PARK % 16], "slide")
    p.put(8003, 11831, "recreational_sports_01_152", note="painted tyre")
    p.put(8005, 11830, "recreational_sports_01_160", note="painted tyre")
    p.cells(8001, 11829, K.PARK_BENCH["E"], "parents' bench, faces the children")
    p.put(7988, 11829, ORN % 26, note="flamingo, nobody admits buying it")
    p.anchor(7999, 11832, "lawn", "use")
    p.anchor(8005, 11834, "hen house door", "use")


def build(p):
    """p = T.Town with the finished base on it."""
    for part in (cinema, booth, fire, diner, terrace, upholstery, greenhouse, bar, bar_outside, bar_roof, brewhouse, garden, henhouse, cottage,
                 maples, lawn):
        part(p)
