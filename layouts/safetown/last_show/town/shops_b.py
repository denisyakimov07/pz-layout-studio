"""Interiors of shops 6-10 (T.SHOPS, T.ROOMS shop6..shop10) and of the three rooms above them (shop8_up, shop7_up,
shop10_up). Draw only inside own rooms and zones.

All five shops open E: staff side x 7966-7968, counter line x 7969 (the mod's crates), buyers x 7970, sales floor to the
window. What stands in the first column behind the glass is what the court sees, so the story piece of a shop stands there.
"""
from town import base as T

K = T.K
GS, MACH, MIL, MED = K.GS, K.MACH, K.MIL, K.MED
SKULL, CO, SHELF = "constructedobjects_signs_01_%d", "constructedobjects_01_%d", "furniture_shelving_01_%d"
GOODS, CLOTH, GUNS = "books&misc_01_%d", "clothing_01_%d", "weapons_01_%d"
WOOD_E, REGISTER_E = "fixtures_counters_01_11", "location_shop_accessories_01_0"
GLASS_E, GLASS_S = GS % 103, GS % 97
DECOR = " (decor, no container)"


def tops(p, x, y, sprites, note, z=0):
    """Several sprites on one square, bottom first (shelf + its goods overlay, counter + register)."""
    for s in sprites:
        p.put(x, y, s, z=z, note=note)


def big(p, x, y, cells, note, z=0):
    p.multi(x, y, cells, z=z, note=note, store=p.store)


def rug(p, x1, y1, x2, y2, first, middle, note, z=0):
    """Bordered rug of any size from 3x3: vanilla set `first`..first+7 = SW, SE, W, E, S, N, NW, NE, and its plain middle."""
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            k = ("N" if y == y1 else "S" if y == y2 else "") + ("W" if x == x1 else "E" if x == x2 else "")
            n = first + ["SW", "SE", "W", "E", "S", "N", "NW", "NE"].index(k) if k else middle
            p.put(x, y, "floors_rugs_01_%d" % n, z=z, note=note)


def tube(p, x, y, run, note, z=0):
    """p.ceiling() for any level: 3 fluorescent cells centred on (x, y)."""
    if z == 0:
        p.ceiling(x, y, run, note)
    else:
        s = ["lighting_indoor_03_%d" % n for n in ((16, 18, 17) if run == "x" else (20, 21, 19))]
        big(p, x - (run == "x"), y - (run == "y"), s, "ceiling light (tube): " + note, z)


# =============================================================================================== 6 Crooked Nail
def crooked_nail(p):
    n = "Crooked Nail: "
    # the tidy bench, everything squared up, and beside it the one crooked section, for sale
    p.cells(7971, 11794, [MACH % 16, MACH % 17], n + "very tidy workbench")
    p.cells(7971, 11794, [MACH % 24, MACH % 25], n + "pegboard, every hook in line")
    p.put(7970, 11794, MACH % 32, note=n + "red tool cabinet" + DECOR)
    p.put(7971, 11795, "crafted_02_92", note=n + "stool at the bench")
    p.put(7974, 11796, "fencing_damaged_01_56", layer="object", note=n + "the one crooked section of fence")
    p.put(7973, 11795, GS % 71, note=n + "SALE sign for the crooked fence")
    p.put(7974, 11794, "industry_03_112", note=n + "propane bottle, empty")
    p.mannequin("tools", 7974, 11799, "Crooked Nail")
    # counter
    p.put(7969, 11795, WOOD_E, note=n + "counter")
    tops(p, 7969, 11797, [WOOD_E, REGISTER_E], n + "counter, cash register")
    p.put(7969, 11799, WOOD_E, note=n + "counter")
    # staff side: half-empty shelves, a mug on the drawers
    p.cells(7966, 11794, [SHELF % 26, SHELF % 27], n + "metal shelves" + DECOR)
    p.cells(7966, 11794, [GOODS % 30, GOODS % 31], n + "what is left of the stock")
    p.put(7968, 11794, "location_business_office_generic_01_16", note=n + "filing cabinet: unpaid bills" + DECOR)
    p.put(7969, 11794, "carpentry_02_85", note=n + "ladder on the wall")
    p.cells(7966, 11797, [SHELF % 25, SHELF % 24], n + "metal shelves" + DECOR)
    p.cells(7966, 11797, [GOODS % 25, GOODS % 28], n + "tins and boxes")
    p.put(7967, 11800, K.P["pallet"], note=n + "pallet, last delivery")
    # building goods along the S wall: low, so they hide nothing
    for x in (7971, 7972):
        p.put(x, 11800, GS % 118, note=n + "low shelf" + DECOR)
    p.put(7973, 11800, "fixtures_bathroom_01_3", note=n + "toilet on display, dry")
    tube(p, 7971, 11797, "x", n + "sales floor")
    tube(p, 7967, 11797, "y", n + "staff side")


# =============================================================================================== 8 Lost and Found
def lost_and_found(p):
    n = "Lost and Found: "
    # the pedestal: a glowing globe on a counter from the cinema lobby, a lamp of its own, a candle, a gnome on guard
    tops(p, 7974, 11804, ["location_entertainment_theatre_01_16", "lighting_indoor_02_42"], n + "pedestal: the whole world, handed in by a finder")
    p.put(7974, 11805, "lighting_indoor_01_56", note=n + "lamp for the pedestal only")
    p.put(7973, 11805, "vegetation_ornamental_01_48", note=n + "David the gnome, on guard")
    p.put(7972, 11805, CO % 1, note=n + "candle for the globe")
    p.mannequin("misc", 7974, 11802, "Lost and Found")
    # rack of forgotten things
    p.cells(7971, 11801, [GS % 50, GS % 51], n + "rack of forgotten coats" + DECOR)
    p.cells(7971, 11801, [CLOTH % 41, CLOTH % 40], n + "forgotten coats")
    tops(p, 7973, 11801, [GS % 86, CLOTH % 50], n + "single shoes and boots" + DECOR)
    p.put(7974, 11801, "vegetation_ornamental_01_24", note=n + "flamingo, forgotten")
    p.put(7970, 11801, "appliances_television_01_9", note=n + "antique television")
    # counter
    p.put(7969, 11802, WOOD_E, note=n + "counter")
    tops(p, 7969, 11804, [WOOD_E, "location_business_office_generic_02_8"], n + "counter, red telephone: did anybody call?")
    # staff side
    p.cells(7966, 11802, [SHELF % 25, SHELF % 24], n + "metal shelves" + DECOR)
    p.cells(7966, 11802, [GOODS % 25, GOODS % 24], n + "boxes with names on them")
    p.put(7967, 11801, "crafted_05_72", note=n + "butter churn")
    p.put(7966, 11804, "trashcontainers_01_25", note=n + "box, unsorted")
    p.put(7966, 11805, "trashcontainers_01_27", note=n + "box, unsorted")
    p.put(7968, 11805, "recreational_01_80", note=n + "speaker of a band that left")
    p.put(7970, 11805, "trashcontainers_01_26", note=n + "box, take one")
    tube(p, 7972, 11803, "x", n + "sales floor")
    tube(p, 7967, 11803, "y", n + "staff side")


# =============================================================================================== 7 Out of Town
def out_of_town(p):
    n = "Out of Town: "
    p.cells(7971, 11811, ["camping_01_2", "camping_01_3"], n + "tent, somebody sleeps here")
    p.put(7973, 11811, "furniture_storage_02_28", note=n + "small trunk, packed")
    p.cells(7974, 11811, ["camping_02_4", "camping_02_5"], n + "bedroll, aired")
    p.cells(7973, 11811, ["location_business_office_generic_01_38", "location_business_office_generic_01_39"], n + "board: routes out of town")
    p.put(7973, 11811, "papernotices_01_9", note=n + "board: notes from people who left")
    p.cells(7971, 11815, ["camping_01_28", "camping_01_29"], n + "logs for a fire that is not allowed indoors")
    p.put(7973, 11815, "crafted_02_86", note=n + "stump to sit on")
    p.put(7974, 11815, "camping_01_66", note=n + "hand pump for sale")
    p.mannequin("outdoors", 7975, 11812, "Out of Town")
    p.mannequin("bags", 7975, 11814, "Out of Town", note="the packed rucksack, ready to leave")
    tops(p, 7969, 11811, [WOOD_E, REGISTER_E], n + "counter, cash register")
    p.put(7966, 11811, "furniture_storage_02_8", note=n + "green locker" + DECOR)
    p.put(7967, 11811, "furniture_storage_02_8", note=n + "green locker" + DECOR)
    p.put(7966, 11812, SHELF % 2, note=n + "wall shelf, sold out" + DECOR)
    p.put(7967, 11815, MIL % 8, note=n + "army crate" + DECOR)
    tube(p, 7972, 11813, "x", n + "sales floor")
    tube(p, 7967, 11813, "x", n + "staff side")


# =============================================================================================== 9 Close Quarters
def close_quarters(p):
    n = "Close Quarters: "
    p.put(7974, 11817, CO % 62, layer="object", note=n + "low grille round the armour")
    p.mannequin("armor", 7974, 11817, "Close Quarters")
    p.put(7974, 11818, CO % 61, layer="object", note=n + "low grille round the armour")
    tops(p, 7974, 11819, [GLASS_E, GUNS % 8], n + "knives in the window" + DECOR)
    # smithy: forge, anvil, grindstone
    p.put(7970, 11816, "crafted_02_52", note=n + "forge, cold")
    p.put(7973, 11820, "crafted_01_120", note=n + "grindstone")
    p.put(7971, 11819, "crafted_01_35", note=n + "anvil")
    p.put(7971, 11820, "crafted_01_39", note=n + "bucket to quench in")
    # repair shelf
    p.put(7971, 11816, "industry_03_84", note=n + "repair table with a vise")
    tops(p, 7972, 11816, ["industry_03_88", "industry_04_20"], n + "repair table with a grinder")
    p.put(7971, 11816, SHELF % 28, note=n + "repair shelf" + DECOR)
    p.put(7971, 11816, GOODS % 52, note=n + "repair shelf, few parts")
    p.put(7972, 11816, SHELF % 28, note=n + "repair shelf" + DECOR)
    p.put(7973, 11816, MIL % 66, note=n + "test plate: what the armour is tried on")
    p.put(7971, 11817, "crafted_02_92", note=n + "stool at the repair table")
    tops(p, 7969, 11818, ["crafted_05_27", REGISTER_E], n + "steel counter, cash register")
    p.put(7966, 11816, "crafted_05_16", note=n + "locker" + DECOR)
    p.put(7967, 11816, "crafted_05_16", note=n + "locker" + DECOR)
    for y in (11817, 11819):
        p.put(7966, y, GS % 111, note=n + "empty weapon rack, sold out")
    p.put(7966, 11818, MIL % 70, note=n + "target")
    p.cells(7972, 11818, ["recreational_sports_01_34", "recreational_sports_01_35"], n + "mat: try before you buy")
    p.put(7966, 11820, "crafted_01_24", note=n + "drum")
    tube(p, 7971, 11818, "x", n + "sales floor")
    tube(p, 7967, 11818, "y", n + "staff side")


# =============================================================================================== 10 Gun Shop
def gun_shop(p):
    n = "Gun Shop: "
    wood = T.MAT["wood"][0]
    for y in range(11821, 11827):
        if y == 11824:
            p.wall(7968, y, "W", wood["doorW"], 0, n + "store room", wood, False)
            p.put(7968, y, T.DOORS["brown"][0], layer="wall", note=n + "store room door, closed")
        else:
            p.wall(7968, y, "W", wood["W"], 0, n + "store room", wood)
    # trophies on the store room wall behind the counter and on the N wall
    p.put(7968, 11822, "camping_01_17", note=n + "deer trophy")
    p.put(7968, 11823, SKULL % 64, note=n + "stag skull")
    p.put(7968, 11825, GS % 111, note=n + "gun rack, one hook used")
    tops(p, 7971, 11821, [GLASS_S, GUNS % 9], n + "glass counter, two pistols left" + DECOR)
    p.put(7971, 11821, GS % 110, note=n + "gun rack, empty")
    p.appliance(7972, 11821)
    p.put(7973, 11821, "furniture_seating_indoor_02_44", note=n + "the old hunter's chair")
    tops(p, 7974, 11821, ["furniture_storage_01_13", "storage_01_13"], n + "oak drawers, photographs of old hunts")
    p.put(7974, 11821, "camping_01_18", note=n + "deer trophy")
    p.put(7975, 11821, SKULL % 49, note=n + "bull skull")
    p.cells(7972, 11822, ["rugs_animals_%d" % i for i in range(4)], n + "deer hide on the floor")
    # windows
    tops(p, 7975, 11821, ["crafted_05_75", "crafted_05_133"], n + "hide on a drying frame")
    tops(p, 7975, 11824, [GLASS_E, GUNS % 7], n + "glass case, the rifle that is not for sale" + DECOR)
    p.mannequin("firearms", 7975, 11825, "Gun Shop", sprite=78,
                outfit=["Hat_BaseballCapArmy", "Jacket_HuntingCamo", "Trousers_HuntingCamo", "Vest_Hunting_Orange", "Shoes_HikingBoots"])
    # counter: the crates on 11822, 11823, 11825
    tops(p, 7969, 11821, [GLASS_E, REGISTER_E], n + "glass counter, cash register")
    # S wall
    p.put(7971, 11826, MIL % 0, note=n + "ammunition crate" + DECOR)
    p.cells(7972, 11826, ["crafted_05_108", "crafted_05_109"], n + "drying frame")
    p.put(7972, 11826, "crafted_05_120", note=n + "calf hide on the frame")
    p.put(7973, 11826, "crafted_05_122", note=n + "calf hide on the frame")
    # store room
    for y in (11821, 11822):
        p.put(7966, y, MIL % 23, note=n + "gun locker" + DECOR)
    p.put(7966, 11825, MIL % 0, note=n + "store room crate" + DECOR)
    p.put(7966, 11826, MIL % 8, note=n + "store room crate" + DECOR)
    tube(p, 7972, 11823, "x", n + "sales floor")
    tube(p, 7967, 11823, "y", n + "store room")


# =============================================================================================== upstairs
def upstairs(p):
    """x 7972-7973 stay free from door to door: the roof walk. Rooms W of it, one column at the windows E of it."""
    n, z = "above Lost and Found: ", 1
    big(p, 7966, 11802, ["furniture_bedding_01_32", "furniture_bedding_01_33"], n + "spare bed", z)
    tops(p, 7966, 11801, ["furniture_storage_01_46", "vegetation_indoor_01_5"], n + "drawers, flowers", z)
    p.put(7968, 11802, "floors_rugs_02_4", z=z, note=n + "rug by the bed")
    big(p, 7968, 11801, [SHELF % 26, SHELF % 27], n + "store shelves" + DECOR, z)
    big(p, 7968, 11801, [GOODS % 26, GOODS % 27], n + "store shelves, boxes", z)
    p.put(7966, 11805, "furniture_storage_02_16", z=z, note=n + "box")
    p.put(7967, 11805, "furniture_storage_02_17", z=z, note=n + "box")
    p.put(7970, 11805, "trashcontainers_01_24", z=z, note=n + "box")
    p.put(7974, 11802, "vegetation_indoor_01_9", z=z, note=n + "plant at the window")
    p.put(7974, 11804, "furniture_seating_indoor_02_5", z=z, note=n + "chair at the window")
    rug(p, 7969, 11802, 7971, 11804, 16, 62, n + "red rug", z)
    tops(p, 7970, 11802, ["furniture_tables_high_01_7", "lighting_indoor_01_8"], n + "sorting table, lamp", z)
    p.put(7969, 11802, "furniture_seating_indoor_02_4", z=z, note=n + "chair at the sorting table", face="E")
    p.put(7971, 11802, "furniture_seating_indoor_02_6", z=z, note=n + "chair at the sorting table", face="W")
    tube(p, 7969, 11803, "x", n + "room", z)

    n = "above Out of Town: "
    big(p, 7966, 11812, ["furniture_bedding_01_58", "furniture_bedding_01_59"], n + "camp bed", z)
    big(p, 7966, 11814, ["furniture_bedding_01_58", "furniture_bedding_01_59"], n + "camp bed", z)
    tops(p, 7966, 11813, ["furniture_storage_01_12", "appliances_radio_01_1"], n + "drawers, radio", z)
    p.put(7966, 11815, "furniture_storage_02_9", z=z, note=n + "locker" + DECOR)
    rug(p, 7969, 11812, 7971, 11814, 0, 60, n + "green rug", z)
    for x, a, b in ((7968, 28, 29), (7970, 41, 40)):       # laundry line across the middle
        big(p, x, 11812, [GS % 50, GS % 51], n + "laundry line" + DECOR, z)
        big(p, x, 11812, [CLOTH % a, CLOTH % b], n + "washing", z)
    p.put(7970, 11811, MIL % 0, z=z, note=n + "crate" + DECOR)
    p.put(7970, 11815, MIL % 8, z=z, note=n + "crate" + DECOR)
    p.put(7975, 11814, "furniture_seating_indoor_03_146", z=z, note=n + "rocking chair")
    p.put(7975, 11812, "vegetation_indoor_01_10", z=z, note=n + "plant at the window")
    tube(p, 7969, 11813, "x", n + "room", z)

    n = "guard room: "                                    # stairs on 7967,11823-11825, foot 7967,11826
    p.put(7969, 11821, MIL % 22, z=z, note=n + "locker" + DECOR)
    p.put(7970, 11821, MIL % 22, z=z, note=n + "locker" + DECOR)
    tops(p, 7971, 11821, ["fixtures_counters_01_13", "appliances_cooking_01_33"], n + "counter, toaster", z)
    rug(p, 7969, 11823, 7971, 11825, 8, 61, n + "purple rug", z)
    p.put(7971, 11824, "furniture_seating_indoor_01_63", z=z, note=n + "folding chair", face="W")
    p.put(7970, 11824, "furniture_tables_high_01_7", z=z, note=n + "card table")
    p.put(7969, 11824, "furniture_seating_indoor_01_61", z=z, note=n + "folding chair")
    p.put(7970, 11823, "furniture_seating_indoor_01_60", z=z, note=n + "folding chair")
    big(p, 7974, 11821, ["furniture_seating_indoor_02_48", "furniture_seating_indoor_02_49"], n + "worn sofa", z)
    tops(p, 7975, 11824, ["carpentry_02_9", "appliances_com_01_8"], n + "radio at the window", z)
    p.put(7975, 11825, "furniture_seating_indoor_01_62", z=z, note=n + "chair at the window, on watch")
    tube(p, 7970, 11823, "x", n + "room", z)


USE = [   # squares where a person stands to use or look at something: shop crates have theirs in the base
    (7972, 11795, 0, "Crooked Nail bench"), (7973, 11804, 0, "Lost and Found pedestal"), (7972, 11812, 0, "Out of Town camp"),
    (7972, 11817, 0, "Close Quarters repair table"), (7967, 11824, 0, "gun shop store room"), (7968, 11803, 1, "bed above shop 8"),
    (7968, 11813, 1, "beds above shop 7"), (7971, 11825, 1, "guards' card table"), (7974, 11824, 1, "guards' radio")]


def build(p):
    """p = T.Town with the finished base on it."""
    for part in (crooked_nail, lost_and_found, out_of_town, close_quarters, gun_shop, upstairs):
        part(p)
    for x, y, z, name in USE:
        p.anchor(x, y, name, "use", z=z)
