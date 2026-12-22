"""Interiors of shops 1-5 (T.SHOPS, T.ROOMS shop1..shop5) and the rooms over 1-3 (shop1_up..shop3_up).

Draw only inside own rooms. One trade complex, one trader: every counter has the crate squares of BUILD.md left free
(the mod draws the crate). Shelves, stoves, fridges and beds are decor (no containers in game)."""
from town import base as T
from town.shops_b import rug

K = T.K
GS, MED = K.GS, K.MED                                      # location_shop_generic_01_%d, location_community_medical_01_%d
SH, ST = "furniture_shelving_01_%d", "furniture_storage_01_%d"
BM, BM2, CL, SO = "books&misc_01_%d", "books&misc_02_%d", "clothing_01_%d", "storage_01_%d"      # vanilla goods overlays
COUNTER = "fixtures_counters_01_%d"
FOOD = "food_01_%d"                                        # vanilla goods overlays
REG, RADIO, LAMP = "location_shop_accessories_01_%d", "appliances_com_01_%d", "lighting_indoor_01_58"
SEAT1, SEAT2, SEAT3 = ("furniture_seating_indoor_0%d_%%d" % i for i in (1, 2, 3))
MACH, TYRE = K.MACH, K.MACH
DECOR = " (decor)"


class Kit:
    """Short forms for one room: every note starts with the shop's name."""

    def __init__(self, p, name, z=0):
        self.p, self.name, self.z = p, name, z

    def put(self, x, y, sprites, note, face=None):
        """One square; several sprites = object + its goods overlay / table-top thing, bottom first."""
        for i, s in enumerate([sprites] if isinstance(sprites, str) else sprites):
            self.p.put(x, y, s, z=self.z, note="%s: %s" % (self.name, note), face=face if i == 0 else None)

    def multi(self, x, y, names, note):
        self.p.multi(x, y, names, z=self.z, note="%s: %s" % (self.name, note), store=self.p.store)

    def floor(self, x1, y1, x2, y2, sprite, note="floor"):
        self.p.fill(x1, y1, x2, y2, sprite, z=self.z, note="%s: %s" % (self.name, note))

    def lamp(self, x, y, sprite, face, note):
        self.put(x, y, sprite, note)
        self.p.lamps.append(("lamp", sprite, x, y, face, "%s: %s" % (self.name, note)))


def till_tomorrow(p):
    """1: an almost empty grocery. The last can stands alone on a lit shelf; pots there are plenty of."""
    k = Kit(p, "Till Tomorrow")
    for x in (7975, 7976, 7978, 7980):                     # crates 7977, 7979; staff pass 7981
        k.put(x, 11788, COUNTER % 53, "counter", "S")
    k.put(7978, 11788, REG % 21, "cash register")
    # N wall: the last can, pots on both sides of it
    k.put(7976, 11784, [SH % 28, BM % 52], "the last can on the top shelf, its empty box below" + DECOR)
    k.lamp(7977, 11784, "lighting_indoor_02_61", "S", "wall lamp that lights the last can")
    k.put(7977, 11784, [ST % 9, SO % 11], "the seller's chest with a blue mug" + DECOR)
    for y, s in ((11785, BM % 58), (11786, BM2 % 56), (11787, BM % 56)):
        k.put(7975, y, [SH % 32, s], "wall of pots" + DECOR)
    k.multi(7975, 11790, [GS % 75, GS % 74], "tall shop shelves" + DECOR)
    k.put(7975, 11790, FOOD % 60, "a few packets left" + DECOR)
    k.put(7975, 11791, FOOD % 59, "a few packets left" + DECOR)
    for y in (11793, 11794):
        k.put(7975, y, "appliances_refrigeration_01_41", "shop fridge with a glass door, empty" + DECOR, "E")
    p.appliance(7979, 11784)
    k.put(7980, 11784, COUNTER % 37, "steel table" + DECOR, "S")
    k.put(7981, 11784, COUNTER % 37, "steel table" + DECOR, "S")
    for x, s in ((7978, BM % 57), (7980, BM % 57), (7981, BM2 % 57)):
        k.put(x, 11784, [SH % 33, s], "wall of pots" + DECOR)
    k.put(7978, 11786, "location_restaurant_bar_01_26", "the seller's stool")
    # sales floor: what the garden gave today
    for y, s in ((11790, 38), (11791, 36), (11792, 37)):
        k.put(7980, y, ["location_shop_greenes_01_26", FOOD % s], "produce stand, a few vegetables from the garden" + DECOR)
    k.put(7981, 11790, "location_shop_greenes_01_35", "crate from the garden")
    k.put(7981, 11792, "location_shop_greenes_01_35", "crate from the garden")
    # window
    k.put(7975, 11795, "location_shop_greenes_01_37", "baskets for shopping")
    k.put(7977, 11795, GS % 71, "SALE sign in the window of an empty shop")
    p.mannequin("food", 7976, 11795, "Till Tomorrow", "S", sprite=74)
    p.mannequin("kitchen", 7980, 11795, "Till Tomorrow", "S", sprite=77)
    p.ceiling(7978, 11791, "x", "Till Tomorrow, sales floor")


def red_cross(p):
    """2: sells supplies. The cot went to the clinic; tape on the floor still keeps its place."""
    k = Kit(p, "Red Cross")
    k.floor(7982, 11784, 7986, 11795, "floors_interior_tilesandwood_01_11", "white tiles")
    for x in (7982, 7983, 7985):                           # crate 7984; staff pass 7986
        k.put(x, 11788, COUNTER % 77, "white counter", "S")
    k.put(7982, 11784, MED % 154, "medical cabinet, W half" + DECOR, "S")
    k.put(7983, 11784, MED % 155, "medical cabinet, E half" + DECOR, "S")
    k.put(7984, 11784, MED % 37, "drawers with bandages" + DECOR, "S")
    k.put(7984, 11784, MED % 88, "first aid cabinet on the wall" + DECOR)
    k.put(7985, 11784, [GS % 30, BM2 % 110], "wall shelves, last jars" + DECOR)
    k.put(7986, 11784, "fixtures_sinks_01_14", "hand basin" + DECOR)
    # dressing table, W wall
    k.put(7982, 11790, MED % 36, "dressing table: gauze is cut here" + DECOR)
    k.put(7982, 11791, MED % 50, "instrument tray" + DECOR)
    k.put(7983, 11790, MED % 10, "stool at the dressing table")
    k.put(7982, 11791, MED % 28, "eye test chart")
    # the empty place of the cot: head W, foot E
    for x, s in ((7982, 25), (7982, 31), (7983, 27), (7983, 29)):
        k.put(x, 11793, "street_trafficlines_01_%d" % s, "tape round the empty place of the cot, now in the clinic")
    k.put(7982, 11793, MED % 44, "bare curtain rail over the empty place")
    k.put(7982, 11792, MED % 24, "drip stand left behind")
    k.put(7982, 11794, "papernotices_01_5", "note: the cot is in the clinic")
    # waiting, window
    k.multi(7986, 11790, [MED % 61, MED % 60], "waiting chairs, face the dressing table")
    k.put(7985, 11795, MED % 9, "scale in the window")
    k.put(7982, 11795, "trashcontainers_01_24", "box of donated bandages")
    p.mannequin("medical", 7983, 11795, "Red Cross", "S", sprite=74)
    p.ceiling(7984, 11791, "x", "Red Cross, sales floor")
    p.ceiling(7984, 11786, "x", "Red Cross, behind the counter")


def second_shift(p):
    """3: clothes get a second shift. A suit in work boots in the window, a sewing corner by the W wall."""
    k = Kit(p, "Second Shift")
    for x in (7987, 7988, 7990, 7992):                     # crates 7989, 7991; staff pass 7993
        k.put(x, 11788, COUNTER % 45, "counter", "S")
    k.put(7990, 11788, REG % 21, "cash register")
    for x, s in ((7987, CL % 14), (7988, CL % 22), (7991, CL % 22)):
        k.put(x, 11784, [GS % 54, s], "clothes on the wall" + DECOR)
    k.put(7989, 11784, [GS % 62, CL % 54], "folded shirts and ties" + DECOR, "S")
    k.put(7990, 11784, [GS % 86, CL % 50], "last shoes" + DECOR, "S")
    k.put(7992, 11784, ST % 67, "dressing mirror with bulbs" + DECOR, "S")
    k.put(7993, 11784, GS % 86, "shoe shelf, sold out" + DECOR, "S")
    # sewing corner
    k.put(7987, 11790, "crafted_04_73", "loom" + DECOR)
    k.put(7987, 11791, ["furniture_tables_high_01_15", "lighting_indoor_01_8"], "sewing table with a lamp")
    k.put(7988, 11791, SEAT2 % 6, "chair pulled up to the sewing table", "W")
    k.put(7987, 11792, "crafted_04_36", "spinning wheel" + DECOR)
    k.put(7987, 11793, "walls_decoration_01_8", "tall mirror for fittings")
    k.put(7987, 11793, "floors_rugs_02_2", "rug to stand on for fittings")
    # racks
    k.put(7993, 11790, [GS % 52, CL % 38], "clothes stand" + DECOR)
    k.put(7993, 11792, [GS % 52, CL % 39], "clothes stand, half empty" + DECOR)
    k.put(7987, 11795, K.PLANTER, "plant bed")
    p.mannequin("clothing", 7988, 11795, "Second Shift", "S", sprite=77, note="a smart suit in work boots",
                outfit=["Hat_Fedora", "Suit_Jacket", "Shirt_FormalWhite", "Tie_Full", "Trousers_Suit", "Shoes_WorkBoots"])
    p.mannequin("accessories", 7992, 11795, "Second Shift", "S", sprite=66)
    p.ceiling(7990, 11791, "x", "Second Shift, sales floor")
    p.ceiling(7990, 11786, "x", "Second Shift, behind the counter")


def quiet_frequency(p):
    """4: books, and the radio somebody listens to every night."""
    k = Kit(p, "Quiet Frequency")
    for x in (7994, 7996):                                 # crates 7995, 7997; staff pass 7998, back door 7996,11788
        k.put(x, 11791, COUNTER % 61, "counter", "S")
    k.put(7996, 11791, "appliances_radio_01_0", "portable radio")
    k.put(7994, 11788, [SH % 9, BM % 16], "books" + DECOR, "S")
    k.put(7995, 11788, [SH % 9, BM2 % 18], "books, picked over" + DECOR, "S")
    k.put(7997, 11788, [SH % 28, BM % 48], "spare parts" + DECOR)
    k.put(7998, 11788, [SH % 28, BM % 52], "spare parts" + DECOR)
    # night duty: armchair faces the table with the radio, reference books on both sides
    k.put(7994, 11793, [SH % 10, BM % 17], "reference books" + DECOR, "E")
    k.put(7994, 11794, "floors_rugs_02_5", "rug")
    k.put(7994, 11794, SEAT3 % 41, "armchair of the night duty, faces the radio", "S")
    k.put(7994, 11795, [ST % 53, RADIO % 1], "ham radio of the night duty")
    k.put(7994, 11795, "walls_decoration_01_104", "clock over the radio")
    k.put(7994, 11796, [SH % 10, BM2 % 17], "reference books" + DECOR, "E")
    k.lamp(7994, 11797, LAMP, "S", "floor lamp of the night duty")
    k.put(7994, 11798, [SH % 10, BM % 19], "books, picked over" + DECOR, "E")
    # sets waiting for repair
    k.put(7998, 11793, "recreational_01_76", "speaker" + DECOR, "S")
    k.put(7998, 11794, "appliances_television_01_9", "old television, waits for a part" + DECOR, "S")
    k.put(7995, 11799, [GS % 24, BM % 12], "magazine rack in the window" + DECOR, "S")
    p.mannequin("electronics", 7997, 11799, "Quiet Frequency", "S", sprite=69)
    p.ceiling(7997, 11795, "y", "Quiet Frequency, sales floor")


def last_mile(p):
    """5: sells parts, repairs nothing (the garage does)."""
    k = Kit(p, "Last Mile")
    k.floor(7966, 11806, 7974, 11810, K.G["concrete"], "concrete floor")
    for y in (11807, 11809, 11810):                        # crate 11808; staff pass 11806
        k.put(7969, y, COUNTER % 11, "counter", "E")
    k.multi(7966, 11806, [SH % 25, SH % 24], "parts shelf" + DECOR)
    k.put(7966, 11806, BM % 25, "parts" + DECOR)
    k.put(7966, 11807, BM % 24, "parts" + DECOR)
    k.multi(7966, 11809, [SH % 25, SH % 24], "parts shelf, half empty" + DECOR)
    k.put(7966, 11809, BM % 29, "parts" + DECOR)
    k.put(7966, 11810, BM % 28, "parts" + DECOR)
    k.put(7966, 11808, MACH % 33, "red tool cabinet" + DECOR, "E")
    k.put(7969, 11809, "appliances_radio_01_1", "car radio, still for sale")
    k.put(7971, 11806, "location_services_beauty_01_2", "old driver's seat, for whoever waits; faces the counter aisle")
    k.put(7973, 11806, "industry_03_22", "fire extinguisher")
    k.put(7970, 11806, "papernotices_01_9", "advert: wanted, any car that starts")
    for x, y, n, what in ((7974, 11809, 52, "four tyres in the window"), (7974, 11810, 50, "two tyres"), (7973, 11810, 51, "tyre stack"),
                          (7972, 11810, 48, "last tyre of its size")):
        k.put(x, y, MACH % n, what)
    p.mannequin("vehicle", 7974, 11807, "Last Mile", "E", sprite=73)
    p.ceiling(7971, 11808, "y", "Last Mile, sales floor")


def watch_room(p):
    """Over shop 1: the guards' watch room. Stairs to the corner roof on x 7976, y 11788-11790: free."""
    k = Kit(p, "watch room", 1)
    for x in (7975, 7976):
        k.put(x, 11784, K.MIL % 22, "locker" + DECOR, "S")
    k.put(7976, 11785, SEAT1 % 63, "folding chair at the window over the store yard", "W")
    k.multi(7978, 11784, ["furniture_tables_high_01_52", "furniture_tables_high_01_53"], "radio table")
    k.put(7978, 11784, RADIO % 8, "army radio")
    k.put(7979, 11784, "lighting_indoor_01_8", "table lamp")
    k.multi(7978, 11784, ["location_business_office_generic_01_38", "location_business_office_generic_01_39"], "duty board")
    k.put(7978, 11784, "papernotices_01_6", "duty rota")
    k.put(7978, 11785, SEAT1 % 51, "chair at the radio", "N")
    k.put(7977, 11784, [COUNTER % 37, "appliances_cooking_01_56"], "steel counter, coffee for the night" + DECOR, "S")
    k.multi(7981, 11784, K.M["bunkS"], "bunk for the next shift")
    k.put(7979, 11789, "furniture_tables_high_01_15", "card table")
    k.put(7979, 11788, SEAT1 % 60, "folding chair at the card table", "S")
    k.put(7978, 11789, SEAT1 % 61, "folding chair at the card table", "E")
    k.lamp(7981, 11788, LAMP, "S", "floor lamp")


def room_two(p):
    """Over shop 2: a room to let. Personal detail: family photographs on the dresser."""
    k = Kit(p, "room over the Red Cross", 1)
    k.multi(7983, 11784, ["furniture_bedding_01_9", "furniture_bedding_01_8"], "bed")
    k.put(7984, 11784, ST % 48, "night table", "S")
    k.put(7985, 11784, [ST % 33, SO % 41], "dresser with family photographs" + DECOR, "S")
    k.lamp(7986, 11784, LAMP, "S", "floor lamp")
    k.put(7984, 11786, "floors_rugs_02_4", "bedside rug")
    k.multi(7982, 11787, [ST % 37, ST % 36], "wardrobe" + DECOR)
    k.put(7982, 11791, "furniture_tables_high_01_7", "small round table")
    k.put(7982, 11790, SEAT2 % 5, "chair at the table", "S")


def room_three(p):
    """Over shop 3: two beds to let. Personal detail: a microphone, somebody rehearses for the open mic."""
    k = Kit(p, "rooms over Second Shift", 1)
    rug(p, 7988, 11787, 7990, 11789, 16, 62, "rooms over Second Shift: red rug, the stage", 1)
    k.multi(7988, 11784, ["furniture_bedding_01_35", "furniture_bedding_01_34"], "bed")
    k.multi(7992, 11784, ["furniture_bedding_01_35", "furniture_bedding_01_34"], "bed")
    k.put(7989, 11784, ST % 48, "night table", "S")
    k.put(7991, 11784, [ST % 47, SO % 53], "dresser" + DECOR, "S")
    k.lamp(7990, 11784, LAMP, "S", "floor lamp between the beds")
    k.put(7987, 11787, "location_entertainment_theatre_01_81", "film poster")
    k.put(7987, 11788, RADIO % 71, "microphone: a lodger rehearses for the open mic")
    k.put(7987, 11789, "recreational_01_78", "speaker", "E")
    k.put(7990, 11788, SEAT2 % 46, "worn armchair, the whole audience: faces the microphone", "W")
    k.put(7992, 11790, "furniture_tables_high_01_23", "round table of the lodgers")
    k.put(7992, 11789, SEAT2 % 5, "chair at the round table", "S")
    k.put(7992, 11791, SEAT2 % 7, "chair at the round table", "N")


def build(p):
    """p = T.Town with the finished base on it."""
    for part in (till_tomorrow, red_cross, second_shift, quiet_frequency, last_mile, watch_room, room_two, room_three):
        part(p)
    for x, y, z, name in ((7984, 11790, 0, "dressing table"), (7988, 11792, 0, "sewing corner"), (7995, 11795, 0, "night duty radio"),
                          (7971, 11807, 0, "driver's seat"), (7978, 11786, 1, "guards' radio"), (7984, 11787, 1, "room over shop 2"),
                          (7990, 11786, 1, "room over shop 3")):
        p.anchor(x, y, name, "use", z=z)
