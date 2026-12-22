"""Clinic, garage, workshop, lockers, guard rooms and stores (T.ROOMS with part == 'service'), car court, car park corner.
Draw only inside own rooms and zones. The rooms over the shops belong to shops_a.py and shops_b.py.

Story, part 1 of 3 (garage): the mechanic builds a row of cinema seats out of wrecks. Seats: grey van bench VAN, black
leather bench BLACK, single driver's seat DRIVER. They come in through the trailer and the parts store, are put together on
the N wall of the garage, the finished pair stands outside at the low wall towards the cinema.
Everything here is decor: cabinets, shelves, stoves and washers hold nothing in game (LayoutProtect)."""
from town import base as T

K = T.K
OFF, SCH, MED, MIL = ("location_business_office_generic_01_%d", "location_community_school_01_%d", K.MED, K.MIL)
MACH, S1, S2, S3 = K.MACH, "furniture_seating_indoor_01_%d", "furniture_seating_indoor_02_%d", "furniture_seating_indoor_03_%d"
STO, STO2, SHELF, GOODS = "furniture_storage_01_%d", "furniture_storage_02_%d", "furniture_shelving_01_%d", "books&misc_01_%d"
BED, COM, SINK, IND3 = "furniture_bedding_01_%d", "appliances_com_01_%d", "fixtures_sinks_01_%d", "industry_03_%d"


def _s(t, n, e, s, w):
    return dict(N=t % n, E=t % e, S=t % s, W=t % w)


ARM = _s(S2, 47, 45, 44, 46)                               # worn brown armchair
FOLD, OFFICE, DINNER = _s(S1, 62, 61, 60, 63), _s(S1, 51, 49, 50, 48), _s(S1, 59, 56, 57, 58)
WOOD, DARKWOOD, PLASTIC, REDWOOD = _s(S2, 7, 4, 5, 6), _s(S2, 2, 1, 0, 3), _s(S2, 15, 12, 13, 14), _s(S2, 11, 8, 9, 10)
WHITE_ARM, ROCKER, GREEN_ARM = _s(S2, 23, 21, 20, 22), _s(S3, 146, 144, 145, 147), _s(S1, 11, 8, 9, 10)
VAN = {k: ["location_trailer_02_%d" % n for n in v] for k, v in      # the "car seat" of the story
       {"N": (6, 7), "E": (1, 0), "S": (2, 3), "W": (5, 4)}.items()}
BLACK = {k: ["location_restaurant_bar_01_%d" % n for n in v] for k, v in
         {"N": (8, 9), "E": (13, 12), "S": (14, 15), "W": (11, 10)}.items()}
DRIVER = _s("location_services_beauty_01_%d", 3, 1, 2, 0)
GREYBENCH_E = ["furniture_seating_outdoor_01_35", "furniture_seating_outdoor_01_34"]
BUNK, SIMPLE, BLUEBED = [BED % 85, BED % 84], [BED % 35, BED % 34], [BED % 9, BED % 8]
MEDBED_S, MEDBED_N = [MED % 17, MED % 16], [MED % 19, MED % 18]
TABLE_E, TABLE_S = ["furniture_tables_high_01_55", "furniture_tables_high_01_54"], ["furniture_tables_high_01_52", "furniture_tables_high_01_53"]
ROUND, BLUETABLE, SMALL = "furniture_tables_high_01_7", IND3 % 91, STO % 52
DESK_S = [OFF % 42, OFF % 43]
SHELF_S, SHELF_E = [SHELF % 26, SHELF % 27], [SHELF % 25, SHELF % 24]
CORK_S, CORK_E = [OFF % 38, OFF % 39], [OFF % 37, OFF % 36]
USA_S = [SCH % 22, SCH % 23]
RUG_N = ["floors_rugs_01_%d" % n for n in (24, 32, 40, 25, 33, 41)]          # 3 x 2, orange
TRUNK = _s(STO2, 30, 29, 28, 31)
CURTAIN = dict(S=MED % 41, E=MED % 45)
MWALL = T.fam("walls_interior_house_03_%d", 20)           # smooth white inner wall (medical_01_168.. is a padded cell)
HUBCAPS, EXT = "damaged_objects_01_14", IND3 % 22
TYRE1, TYRE2, TYRE3, TYRE4 = MACH % 48, MACH % 50, MACH % 51, MACH % 52
BOX, BOX_UP = STO2 % 16, STO2 % 25


def many(p, x, y, names, note, z=0):
    p.multi(x, y, names, z=z, note=note, store=p.store)


def seat(p, x, y, kit, face, note, z=0):
    p.put(x, y, kit[face], z=z, note=note, face=face)


def light(p, x, y, run, note, z=0, kind="tube"):
    """Ceiling light centred on (x, y), any level."""
    face = "S" if run == "x" else "E"
    many(p, x - 1 if run == "x" else x, y if run == "x" else y - 1, K.B.CEIL[kind][face], "ceiling light: " + note, z)


def shelves(p, x, y, face, note, full=True, z=0):
    """Large metal shelves with boxes and tools on them."""
    cells, dx, dy, over = ((SHELF_S, 1, 0, (26, 27) if full else (30, 31)) if face == "S" else
                           (SHELF_E, 0, 1, (25, 24) if full else (29, 28)))
    many(p, x, y, cells, note, z)
    for i, n in enumerate(over):
        p.put(x + dx * i, y + dy * i, GOODS % n, z=z, note=note + ": goods")


def boxes(p, x, y, note, z=0):
    p.put(x, y, BOX, z=z, note=note)
    p.put(x, y, BOX_UP, z=z, layer="overlay", note=note + ", second box")


# =============================================================================================== clinic
def clinic(p):
    """8017-8025 x 11803-11811, door E 8025,11806. Lane y 11806-11807 (2 wide) from the drop-off straight to the beds."""
    n = "clinic"
    for x in range(8017, 8023):
        if x in (8018, 8022):
            p.wall(x, 11808, "N", MWALL["doorN"], 0, n + " inner door", MWALL, False)
            p.put(x, 11808, T.DOORS["white"][1], layer="wall", note=n + " inner door")
        elif x == 8019:
            p.wall(x, 11808, "N", MWALL["winN"], 0, n + " observation window", MWALL, False)
            p.put(x, 11808, "fixtures_windows_01_1", layer="wall", note=n + " observation window")
        else:
            p.wall(x, 11808, "N", MWALL["N"], 0, n + " inner wall", MWALL)
    for x in (8020, 8023):
        p.run_w(x, 11808, 11811, MWALL, note=n + " inner wall")
    # ward: two beds, blue curtains on a rail, half drawn
    for x, nn in ((8019, 1), (8021, 2)):
        many(p, x, 11803, MEDBED_S, "clinic bed %d" % nn)
        p.anchor(x, 11805, "clinic bed %d" % nn, "use")
    p.put(8020, 11803, MED % 37, note="bedside drawers", face="S")
    p.put(8018, 11803, MED % 25, note="drip stand", face="S")
    for x, c in ((8019, 42), (8020, 40), (8021, 43)):
        p.put(x, 11805, MED % c, note="blue curtain on a rail, drawn aside")
    p.put(8023, 11803, CURTAIN["E"], note="blue curtain between ward and reception")
    p.put(8023, 11804, MED % 46, note="blue curtain, the nurse's way to the beds")
    p.put(8022, 11803, MED % 88, note="first aid cabinet", face="S")
    # what is left of the laundry: one old washer that still runs, the clean linen round it
    p.put(8017, 11803, K.GS % 63, note="linen shelf", face="E")
    p.put(8017, 11803, "clothing_01_53", note="clean linen")
    p.put(8017, 11804, K.GS % 63, note="linen shelf", face="E")
    p.put(8017, 11804, "clothing_01_55", note="the last clean sheets")
    p.appliance(8017, 11805)
    p.put(8017, 11807, "appliances_laundry_01_24", note="laundry cart", face="N")
    # reception and the nurse's duty corner behind it
    many(p, 8023, 11805, [MED % 99, MED % 100, MED % 101], "reception desk, plain front to the visitor")
    p.put(8024, 11805, COM % 74, note="computer, faces the nurse", face="N")
    seat(p, 8024, 11804, OFFICE, "S", "nurse's chair, faces the desk and the door")
    p.put(8023, 11803, OFF % 32, note="filing cabinet: patient cards", face="S")
    seat(p, 8025, 11803, WHITE_ARM, "W", "duty nurse's armchair, looks at the beds")
    p.put(8024, 11803, MED % 29, note="eye test poster", face="S")
    p.anchor(8024, 11806, "clinic reception", "use")
    # waiting
    many(p, 8023, 11809, [MED % 57, MED % 56], "waiting chairs, look out of the shop window")
    p.put(8023, 11808, MED % 12, note="organs poster", face="E")
    p.put(8023, 11811, MED % 8, note="weighing scale", face="E")
    p.put(8025, 11811, "vegetation_indoor_01_9", note="somebody waters it")
    p.put(8024, 11811, SMALL, note="little table, old magazines", face="S")
    # observation room
    many(p, 8017, 11810, MEDBED_N, "observation bed, head to the S wall")
    p.put(8017, 11809, MED % 27, note="drip stand", face="N")
    p.put(8018, 11811, MED % 39, note="bedside drawers", face="N")
    seat(p, 8019, 11810, WOOD, "W", "a relative's chair, faces the bed")
    p.anchor(8018, 11810, "clinic observation bed", "use")
    # dressing room
    for x, c in ((8020, 154), (8021, 155)):                 # no SpriteGridPos: two cells by hand
        p.put(x, 11808, MED % c, note="wide medicine cabinet, half empty", face="S")
    p.put(8020, 11810, SINK % 13, note="sink", face="E")
    p.put(8020, 11810, "fixtures_bathroom_01_29", note="mirror cabinet", face="E")
    many(p, 8022, 11810, [MED % 5, MED % 4], "couch of the dressing room, head to the S wall")
    p.put(8020, 11811, MED % 51, note="instrument trolley", face="N")
    p.put(8021, 11811, MED % 10, note="doctor's stool")
    p.anchor(8021, 11810, "clinic dressing room", "use")
    for x, y, r in ((8020, 11804, "x"), (8024, 11807, "x"), (8018, 11810, "x"), (8021, 11810, "x")):
        light(p, x, y, r, n)
    # outside, S of the canopy: a bed on wheels stands ready
    many(p, 8029, 11810, [BED % 65, BED % 64], "bed on wheels, ready for the next car; on the kerb line, the foot way stays 3 wide")
    p.put(8026, 11809, MED % 89, note="first aid cabinet beside EMERGENCY", face="E")


# =============================================================================================== garage
def garage(p):
    """8017-8025 x 11784-11793. Bays x 8018-8020 and 8022-8024, y 11787-11793 stay free for cars; people work y 11784-11786."""
    # STORY 1/3: the seat row in progress on the N wall, driver's seat and tools in front of it
    many(p, 8022, 11784, VAN["S"], "STORY 1/3: grey van bench, bolted to the row")
    many(p, 8024, 11784, BLACK["S"], "STORY 1/3: black bench out of a minibus, next in the row")
    seat(p, 8021, 11786, DRIVER, "E", "STORY 1/3: driver's seat without a car, the mechanic sits on it to work")
    p.put(8025, 11786, MED % 48, note="STORY 1/3: tool tray from the clinic", face="W")
    p.anchor(8023, 11785, "garage seat row", "use")
    many(p, 8019, 11784, [MACH % 16, MACH % 17], "workbench")
    p.put(8020, 11784, IND3 % 78, note="vise", face="S")
    p.put(8021, 11784, MACH % 32, note="red tool cabinet", face="S")
    many(p, 8020, 11784, [MACH % 24, MACH % 25], "pegboard, the tools are all in use")
    # mechanics' coffee corner, NW
    p.put(8018, 11784, BLUETABLE, note="coffee corner: second table")
    p.put(8018, 11784, "appliances_radio_01_0", note="coffee corner: the garage radio", face="S")
    p.put(8017, 11784, BLUETABLE, note="coffee corner: table")
    p.put(8017, 11784, "appliances_cooking_01_56", note="coffee machine (decor)", face="S")
    seat(p, 8017, 11786, ARM, "E", "mechanic's armchair, looks over at the seat row")
    p.put(8017, 11785, "papernotices_01_5", note="unpaid bills")
    p.put(8017, 11787, SINK % 25, note="hand sink", face="E")
    p.put(8017, 11788, MED % 89, note="first aid cabinet", face="E")
    shelves(p, 8017, 11789, "E", "parts taken out of wrecks")
    p.put(8017, 11791, MACH % 33, note="second tool cabinet", face="E")
    p.put(8017, 11792, IND3 % 23, note="fire extinguisher")
    # between and beside the bays
    p.put(8021, 11789, IND3 % 25, note="compressor (two cylinders with a hose)")
    p.put(8021, 11791, TYRE1, note="wheel off the car in the bay")
    p.put(8021, 11792, HUBCAPS, note="hub caps")
    p.put(8025, 11788, "location_military_generic_01_6", note="oil drum")
    p.put(8025, 11789, "industry_01_22", note="oil drum")
    p.put(8025, 11791, TYRE4, note="tyres")
    p.put(8025, 11792, TYRE2, note="tyres")
    for y in (11789, 11790, 11791):
        p.put(8019, y, "industry_01_12", layer="overlay", note="pit cover")
    for x, y, g in ((8023, 11790, 0), (8022, 11785, 9), (8020, 11788, 21)):
        p.put(x, y, "overlay_grime_floor_01_%d" % g, layer="overlay", note="oil")
    for x in (8022, 8023, 8024):                            # hoist over bay 2
        p.put(x, 11788, "industry_02_56", layer="overlay", note="hoist rail")
    p.put(8023, 11788, "industry_02_57", note="hoist with its hook")
    for x in (8019, 8023):
        light(p, x, 11786, "x", "garage")
        light(p, x, 11792, "x", "garage bay")
    # outside at the low wall: the finished pair airs out, the cinema is just behind it
    many(p, 8017, 11795, VAN["E"], "STORY 1/3: finished van bench, waits to be carried over to the cinema")


def parts(p):
    """8041-8046 x 11794-11800, roller door W 11797-11799."""
    shelves(p, 8042, 11794, "S", "parts store")
    shelves(p, 8044, 11794, "S", "parts store, thinning out", full=False)
    p.put(8041, 11794, "industry_01_23", note="old oil")
    p.put(8041, 11795, "industry_01_22", note="old oil")
    for y, t in ((11794, TYRE4), (11795, TYRE4), (11796, TYRE3), (11797, TYRE2)):
        p.put(8046, y, t, note="tyres by size")
    many(p, 8044, 11800, BLACK["N"], "black bench, still to be cleaned for the row")
    seat(p, 8046, 11799, DRIVER, "W", "driver's seats, one good one")
    p.put(8043, 11800, HUBCAPS, note="hub caps")
    p.put(8042, 11800, SCH % 14, note="storeman's desk", face="N")
    seat(p, 8042, 11799, FOLD, "S", "storeman's chair, faces the desk")
    light(p, 8043, 11796, "x", "parts store")


def trailer(p):
    """8039-8046 x 11815-11817, open N at x 8039-8040."""
    shelves(p, 8041, 11815, "S", "scrap, sorted by hope", full=False)
    many(p, 8043, 11815, VAN["S"], "van bench on the waiting list for the row")
    seat(p, 8045, 11815, DRIVER, "S", "driver's seat, foam gone")
    p.put(8046, 11815, "crafted_05_56", note="rusty drum")
    p.put(8046, 11816, TYRE3, note="bald tyres")
    p.put(8046, 11817, TYRE4, note="bald tyres")
    boxes(p, 8045, 11817, "bolts, unsorted")
    p.put(8042, 11817, HUBCAPS, note="hub caps")
    p.put(8043, 11817, EXT, note="fire extinguisher")
    p.put(8041, 11817, K.P["pallet"], note="pallet")
    light(p, 8043, 11816, "x", "trailer")


# =============================================================================================== workshop and yards
def workshop(p):
    """8026-8038 x 11815-11821, doors N 8031, S 8032-8034 (roller) and 8036. Chair hospital: every odd chair of the town."""
    many(p, 8026, 11815, K.C.M["workbenchS"], "carpenter's bench")
    p.put(8028, 11815, MACH % 32, note="red tool cabinet", face="S")
    many(p, 8029, 11815, [MACH % 16, MACH % 17], "bench of the chair hospital")
    p.put(8029, 11815, IND3 % 78, note="vise", face="S")
    many(p, 8029, 11815, [MACH % 24, MACH % 25], "pegboard")
    seat(p, 8029, 11816, WOOD, "N", "chair pulled up to the bench")
    for x, k, t in ((8032, DINNER, "leg missing"), (8033, REDWOOD, "wobbles"), (8034, PLASTIC, "cracked"), (8035, WOOD, "nobody knows")):
        seat(p, x, 11815, k, "S", "chair hospital, waiting: " + t)
    p.put(8032, 11815, "papernotices_01_6", note="repair tickets")
    shelves(p, 8037, 11815, "S", "nails, glue, screws")
    p.put(8027, 11818, "industry_02_154", note="table saw")
    p.put(8026, 11820, "industry_02_269", note="drill press")
    p.put(8026, 11817, "carpentry_02_104", note="offcuts")
    p.put(8029, 11819, BLUETABLE, note="gluing table")
    p.put(8030, 11819, IND3 % 80, note="gluing table with a vise")
    seat(p, 8029, 11820, ROCKER, "N", "rocking chair under repair, runners just glued")
    p.put(8038, 11817, IND3 % 67, note="welding cylinder on a hand truck", face="W")
    p.put(8038, 11818, "crafted_01_19", note="anvil")
    p.put(8038, 11820, K.P["drum"], note="scrap drum")
    for x, y, g in ((8028, 11819, 16), (8037, 11818, 17)):
        p.put(x, y, "overlay_grime_floor_01_%d" % g, layer="overlay", note="glue and sawdust")
    for x in (8028, 8035):
        light(p, x, 11818, "x", "workshop")
    p.anchor(8029, 11817, "chair hospital", "use")


def yards(p):
    # workshop yard: patrol way x 8028-8031 stays free
    many(p, 8026, 11826, ["camping_01_37", "camping_01_36"], "firewood")
    many(p, 8026, 11828, ["camping_01_35", "camping_01_34"], "firewood, half used")
    p.put(8027, 11830, "crafted_02_85", note="chopping block")
    p.put(8026, 11825, "carpentry_02_53", note="rain barrel")
    p.put(8032, 11830, K.P["pallet"], note="pallets for the workshop")
    # incinerator yard: 2 free squares all round 8037,11825
    p.put(8033, 11823, "trashcontainers_01_0", note="wheelie bin", face="S")
    p.put(8034, 11823, EXT, note="fire extinguisher")
    p.put(8033, 11828, K.P["drum"], note="ash drum")
    many(p, 8037, 11828, ["trashcontainers_01_30", "trashcontainers_01_31"], "blue dumpster, back to the wall")
    p.put(8033, 11824, "crafted_02_92", note="the stoker's stool")


# =============================================================================================== lockers, dormitory
def lockers(p):
    """7999-8007 x 11788-11798 changing room; 8008-8016 guard room. Terminal 8003,11788, used from 8003,11789."""
    for y, s in ((11790, 4), (11791, 4), (11792, 12), (11793, 4), (11794, 12), (11795, 4)):
        p.put(7999, y, STO2 % s, note="old school locker", face="E")
    p.put(7999, 11788, OFF % 48, note="water, first thing after the road", face="E")
    p.put(8002, 11788, "papernotices_01_7", note="house rules, a map drawn by hand")
    p.put(8004, 11788, SMALL, note="little table", face="S")
    p.put(8004, 11788, "vegetation_indoor_01_4", note="flowers for the new ones")
    # changing cubicle in the NE corner behind a curtain
    p.put(8006, 11790, MED % 42, note="curtain of the changing cubicle, open", face="S")
    p.put(8007, 11790, CURTAIN["S"], note="curtain of the changing cubicle", face="S")
    for y in (11788, 11789):
        p.put(8006, y, CURTAIN["E"], note="curtain of the changing cubicle", face="E")
    seat(p, 8007, 11788, FOLD, "S", "chair in the cubicle")
    p.put(8006, 11788, "walls_decoration_01_5", note="mirror", face="S")
    # sorting table with a bench, 2-wide ways round it
    many(p, 8003, 11792, ["furniture_tables_high_02_%d" % i for i in (24, 25, 26)], "sorting table: empty your bag, breathe out")
    many(p, 8002, 11792, GREYBENCH_E, "bench to change boots")
    p.anchor(8004, 11791, "sorting table", "use")
    # take what you need: against the partition, before the guard room door
    p.put(8007, 11791, K.GS % 52, note="stand of spare jackets: take one")
    p.put(8007, 11791, "clothing_01_39", note="spare jackets")
    boxes(p, 8007, 11792, "TAKE WHAT YOU NEED: socks, batteries")
    p.put(8003, 11797, "appliances_laundry_01_24", note="cart for bloody clothes", face="N")
    seat(p, 8007, 11796, ARM, "W", "worn armchair for whoever just needs to sit")
    p.put(8007, 11797, "lighting_indoor_01_58", note="floor lamp")
    p.anchor(8006, 11796, "lockers rest corner", "use")
    light(p, 8003, 11790, "x", "lockers")
    light(p, 8003, 11796, "x", "lockers")
    # guard room: way 8016,11797 -> 8008,11794 and to the stairs 8015,11793 stays free
    for x in (8008, 8009):
        p.put(x, 11788, MIL % 22, note="guards' locker", face="S")
    many(p, 8010, 11788, DESK_S, "duty desk under the window")
    p.put(8010, 11788, COM % 8, note="army radio", face="S")
    seat(p, 8010, 11789, OFFICE, "N", "duty chair, pulled up")
    p.put(8012, 11788, OFF % 32, note="filing cabinet: who left, who came back", face="S")
    many(p, 8012, 11788, CORK_S, "duty roster")
    p.put(8012, 11788, "papernotices_01_6", note="duty roster")
    many(p, 8010, 11791, TABLE_S, "table")
    for x, y, f, k in ((8009, 11791, "E", WOOD), (8012, 11791, "W", PLASTIC), (8010, 11792, "N", DINNER), (8011, 11790, "S", DARKWOOD)):
        seat(p, x, y, k, f, "guards' chair, faces the table")
    p.put(8008, 11798, TRUNK["N"], note="kit chest", face="N")
    p.put(8009, 11798, TRUNK["N"], note="kit chest", face="N")
    p.appliance(8014, 11788)
    p.put(8008, 11791, SCH % 37, note="coat hooks", face="E")
    light(p, 8010, 11790, "x", "guard room")
    light(p, 8012, 11796, "x", "guard room")


def dorm(p):
    """Level 1: six guards' beds N, film store SW. Lane y 11791-11793 from the W door to both stairs."""
    z = 1
    for x, b in ((7999, BUNK), (8002, BLUEBED), (8004, BUNK), (8006, SIMPLE), (8008, BUNK), (8010, BLUEBED)):
        many(p, x, 11788, b, "guards' bed, head N", z)
    many(p, 8010, 11788, ["location_military_knox_01_%d" % n for n in (8, 9, 10)], "flag", z)
    p.put(8002, 11788, SCH % 61, z=z, note="drawing by his daughter", face="S")
    p.put(8006, 11788, "trash_walls_01_3", z=z, note="torn film poster")
    p.put(8011, 11788, TRUNK["S"], z=z, note="kit chest")
    for x, t in ((8001, "photo face down"), (8005, "book"), (8009, "alarm clock")):
        p.put(x, 11788, MED % 37, z=z, note="drawers: " + t, face="S")
    for x in (8003, 8007):
        p.put(x, 11788, MIL % 22, z=z, note="guards' locker", face="S")
    p.put(8003, 11790, "floors_rugs_02_4", z=z, note="somebody's pink rug, nobody asks")
    p.put(8014, 11788, SCH % 36, z=z, note="coat hooks", face="S")
    # film store of the cinema: reels in boxes, spare projector
    p.wall(7999, 11798, "W", T.MAT["blue"][0]["W"], z, "dorm", T.MAT["blue"][0])
    shelves(p, 7999, 11794, "E", "film store: reels", z=z)
    shelves(p, 7999, 11796, "E", "film store: reels", full=False, z=z)
    p.put(8001, 11797, BLUETABLE, z=z, note="rewinding table")
    p.put(8001, 11797, K.PROJECTOR["N"], z=z, note="spare projector, for parts", face="N")
    seat(p, 8001, 11796, FOLD, "S", "rewinding chair, faces the table", z)
    boxes(p, 8003, 11797, "FRIDAY / NOT FRIDAY", z)
    p.put(8004, 11797, STO2 % 17, z=z, note="film cans")
    # the middle group: card table on a rug, 2-wide ways N, E and W of it
    many(p, 8010, 11795, RUG_N, "rug", z)
    many(p, 8010, 11796, TABLE_S, "card table", z)
    for x, y, f, k in ((8009, 11796, "E", WOOD), (8012, 11796, "W", FOLD), (8011, 11797, "N", PLASTIC)):
        seat(p, x, y, k, f, "chair, faces the card table", z)
    p.put(8007, 11798, TRUNK["N"], z=z, note="chest: cards, dominoes, one boxing glove")
    p.put(8008, 11798, STO2 % 17, z=z, note="box of old magazines")
    # reading corner E
    seat(p, 8015, 11796, GREEN_ARM, "W", "reading chair", z)
    p.put(8015, 11797, "lighting_indoor_01_56", z=z, note="floor lamp")
    p.put(8015, 11798, "furniture_storage_01_55", z=z, note="little table: one book, three readers", face="N")
    p.put(8013, 11788, TRUNK["S"], z=z, note="kit chest under the window")
    for x, y in ((8001, 11792), (8006, 11792), (8011, 11795), (8003, 11796)):
        light(p, x, y, "x", "dormitory", z)
    p.anchor(8002, 11795, "film store", "use", z=z)


# =============================================================================================== gate side
def gate_office(p):
    """8035-8038 x 11783-11791, door S 8036. The counter lies across the room, way past it x 8035."""
    many(p, 8036, 11788, [MED % 99, MED % 100, MED % 101], "gatekeeper's counter, plain front to the door")
    p.put(8037, 11788, COM % 10, note="army radio, faces the gatekeeper", face="N")
    seat(p, 8037, 11787, OFFICE, "S", "gatekeeper's chair, sees the door")
    many(p, 8035, 11788, CORK_E, "keys and names: out since")
    p.put(8035, 11788, "papernotices_01_5", note="names, some crossed out")
    p.put(8035, 11789, "papernotices_01_0", note="wanted, found, thanks")
    many(p, 8035, 11783, [BED % 57, BED % 56], "night watch cot")
    p.put(8037, 11783, OFF % 32, note="gate book, 1993", face="S")
    p.put(8038, 11783, "location_business_bank_01_42", note="safe for guests' valuables", face="S")
    p.put(8036, 11783, SCH % 32, note="clock, five minutes slow", face="S")
    many(p, 8037, 11791, K.BENCH["N"], "bench, faces the counter")
    p.put(8038, 11785, OFF % 56, note="water", face="W")
    light(p, 8037, 11785, "x", "gate office")
    light(p, 8036, 11789, "x", "gate office")
    p.anchor(8037, 11789, "gatekeeper's counter", "use")


def gate_up(p):
    """8026-8038 x 11783-11791, level 1: radio watch W, table under the clock, E end tea and the door to post 1."""
    z = 1
    many(p, 8029, 11783, DESK_S, "watch desk at the windows over the road", z)
    p.put(8029, 11783, COM % 0, z=z, note="ham radio", face="S")
    seat(p, 8030, 11784, OFFICE, "N", "watch chair, looks out N", z)
    many(p, 8031, 11783, USA_S, "map, most of it crossed out", z)
    p.put(8032, 11783, OFF % 32, z=z, note="log books", face="S")
    many(p, 8026, 11784, BUNK, "bunk of the watch", z)
    p.put(8026, 11788, TRUNK["E"], z=z, note="kit chest")
    # the clockmaker's corner under the turret
    p.put(8033, 11785, BLUETABLE, z=z, note="clockmaker's table")
    p.put(8033, 11785, "industry_04_20", z=z, note="grinder for a cog", face="S")
    seat(p, 8033, 11786, WOOD, "N", "clockmaker's chair, faces the table", z)
    p.put(8034, 11785, IND3 % 80, z=z, note="vise with the minute hand")
    # table for the shift
    many(p, 8030, 11787, RUG_N, "rug", z)
    many(p, 8031, 11788, TABLE_S, "shift table", z)
    for x, y, f, k in ((8030, 11788, "E", REDWOOD), (8033, 11788, "W", FOLD), (8032, 11789, "N", WOOD)):
        seat(p, x, y, k, f, "chair, faces the shift table", z)
    # tea
    p.put(8036, 11783, BLUETABLE, z=z, note="tea table")
    p.put(8036, 11783, "appliances_cooking_01_56", z=z, note="coffee machine (decor)", face="S")
    p.put(8037, 11783, "appliances_refrigeration_01_25", z=z, note="tea corner: mini fridge (decor)", face="S")
    for x in (8033, 8034):
        p.put(x, 11783, MIL % 22, z=z, note="guards' locker", face="S")
    many(p, 8035, 11791, [S2 % 54, S2 % 55], "brown sofa, faces the tea corner", z)
    for x, y in ((8028, 11787), (8032, 11787), (8036, 11787)):
        light(p, x, y, "x", "gatehouse upstairs", z)


def guardhouse(p):
    """8039-8046 x 11784-11793, door S 8039. Armoury cage x 8044-8046, y 11784-11788."""
    cage = dict(N="constructedobjects_01_77", W="constructedobjects_01_78", NW="constructedobjects_01_79")
    p.run_w(8044, 11784, 11788, cage, note="armoury cage", gaps=(11787,))
    p.wall(8044, 11787, "W", "fixtures_doors_fences_01_128", 0, "armoury cage door", None, False)
    p.run_n(8044, 8046, 11789, cage, note="armoury cage")
    for x in (8045, 8046):
        p.put(x, 11784, MIL % 22, note="weapon locker", face="S")
    p.put(8044, 11784, MIL % 8, note="ammunition crate, empty")
    p.put(8046, 11786, MIL % 0, note="crate")
    p.put(8046, 11788, MIL % 10, note="crate")
    p.anchor(8045, 11787, "armoury", "use")
    p.appliance(8039, 11784)
    many(p, 8040, 11784, [S1 % 17, S1 % 16], "green sofa of the off shift")
    p.put(8042, 11784, MED % 37, note="drawers: cards, matches", face="S")
    p.put(8043, 11784, "papernotices_01_3", note="wanted posters")
    many(p, 8040, 11787, TABLE_E, "cleaning table: a rifle in pieces, tea beside it")
    for x, y, f, k in ((8039, 11787, "E", DARKWOOD), (8041, 11788, "W", WOOD), (8040, 11789, "N", FOLD)):
        seat(p, x, y, k, f, "guards' chair, faces the table")
    many(p, 8045, 11791, [BED % 60, BED % 61], "cot for whoever has a bad night, head to the E wall")
    p.put(8046, 11790, MED % 38, note="drawers", face="W")
    p.put(8046, 11793, TRUNK["W"], note="kit chest")
    p.put(8043, 11793, TRUNK["N"], note="kit chest")
    p.put(8039, 11791, SCH % 37, note="coat hooks", face="E")
    many(p, 8041, 11790, RUG_N, "rug from somebody's living room")
    light(p, 8041, 11786, "x", "guard house")
    light(p, 8042, 11791, "x", "guard house")
    light(p, 8045, 11787, "x", "armoury")


def bunkhouse(p):
    """8041-8046 x 11806-11814, door W 8041,11807. Two workers: one tidy, one not."""
    many(p, 8043, 11806, SIMPLE, "worker 1's bed, made")
    p.put(8044, 11806, MED % 37, note="shared drawers", face="S")
    many(p, 8045, 11806, BLUEBED, "worker 2's bed")
    p.put(8044, 11806, SCH % 62, note="drawings by a child from the town", face="S")
    p.put(8046, 11806, STO2 % 8, note="wall locker", face="S")
    p.put(8046, 11809, STO2 % 18, note="worker 2: box he will unpack tomorrow")
    p.put(8045, 11809, "floors_rugs_02_5", note="blue rug")
    p.put(8041, 11806, SCH % 37, note="work jackets", face="E")
    many(p, 8042, 11811, TABLE_E, "table")
    for x, y, f, k in ((8043, 11811, "W", GREEN_ARM), (8042, 11813, "N", WOOD)):
        seat(p, x, y, k, f, "seat, faces the table")
    p.appliance(8041, 11814)
    p.put(8046, 11811, OFF % 56, note="water", face="W")
    many(p, 8045, 11813, ["crafted_05_108", "crafted_05_109"], "drying rack for wet gloves")
    p.put(8046, 11814, TRUNK["W"], note="tool chest")
    light(p, 8044, 11808, "x", "bunkhouse")
    light(p, 8043, 11812, "x", "bunkhouse")


def lookout(p):
    """8033-8038 x 11829-11834, door N 8035, stairs foot 8037,11834: x 8035-8036 stays free."""
    p.put(8033, 11829, MIL % 22, note="guard's locker", face="S")
    p.put(8034, 11829, SCH % 36, note="coat hooks", face="S")
    p.put(8033, 11831, ROUND, note="little table")
    p.put(8033, 11831, "appliances_radio_01_17", note="makeshift radio", face="E")
    seat(p, 8034, 11831, ARM, "W", "worn armchair, faces the radio")
    many(p, 8033, 11833, [BED % 32, BED % 33], "guard's bed, head W")
    p.put(8033, 11834, TRUNK["N"], note="kit chest")
    p.appliance(8037, 11829)
    p.put(8038, 11829, MED % 37, note="drawers: field glasses", face="S")
    light(p, 8035, 11831, "x", "lookout house")


# =============================================================================================== outside
def court(p):
    """How a car drives (body 3 x 3, named by its NW square):
      in      lane 8030,11772 -> S through the gate -> 8030,11796
      bays    W over the zebra along y 11796 -> 8018,11796 (bay 1) or 8022,11796 (bay 2) -> N to y 11787
      turn    a free 7 x 7 field slides along y 11795-11801 from x 8018 to x 8039: in front of both bays and in the court,
              also with the other bay and the service places x 8036-8040, y 11808-11813 full
      out     reverse S to y 11796, E to x 8030, N through the gate
      clinic  court -> 8027,11805 under the canopy
    So keep x 8018-8039, y 11795-11801 empty. People walk x 8026-8028 from the foot gate to the passage, kerb on the E side."""
    for y in list(range(11792, 11795)) + [11802] + list(range(11810, 11815)):
        p.put(8028, y, K.CURB["E"], layer="overlay", note="kerb, cars stay out")
    for y in (11793, 11794, 11802):
        p.put(8029, y, "street_decoration_01_29", layer="wall", note="concrete block between lane and foot way")
    for y in (11812, 11814):
        p.put(8029, y, K.PLANTER if y == 11814 else K.PLANTER2, note="planter, keeps cars off the way to the passage")
    for y in range(11796, 11801):
        p.put(8029, y, "street_trafficlines_01_48", layer="overlay", note="stop bar: people first")
    # patches: 30 years of repairs
    p.fill(8031, 11802, 8033, 11805, "blends_street_01_80", note="new tar patch")
    p.fill(8036, 11797, 8038, 11798, "blends_street_01_80", note="new tar patch")
    p.fill(8021, 11799, 8022, 11801, "blends_street_01_80", note="new tar patch")
    p.put(8033, 11799, "street_decoration_01_15", layer="overlay", note="manhole")
    p.put(8034, 11811, "street_decoration_01_14", layer="overlay", note="storm drain")
    # N edge: drivers wait here
    many(p, 8037, 11792, K.PARK_BENCH["S"], "drivers' bench, looks over the court")
    p.put(8035, 11792, IND3 % 23, note="fire extinguisher, against the gate office wall")
    # E edge: what the garage needs at hand; 8040,11806-11807 stays free for the workers
    p.put(8040, 11801, MACH % 35, note="tool cabinet on wheels", face="W")
    p.put(8040, 11804, "industry_01_22", note="oil drum")
    p.put(8040, 11805, "recreational_sports_01_152", note="painted tyre")
    # S edge
    p.put(8033, 11814, K.P["pallet"], note="pallets")
    p.put(8034, 11814, "construction_01_8", note="road block, kept just in case", face="S")
    p.put(8037, 11814, TYRE2, note="tyres")
    p.put(8036, 11814, HUBCAPS, note="hub caps")
    # CO-OP FIND: the board on the garage wall beside the foot gate, bench across the foot way
    many(p, 8026, 11792, CORK_E, "LOOKING FOR A PARTNER: the board at the foot gate")
    p.put(8026, 11792, "papernotices_01_4", note="LOOKING FOR A PARTNER: who goes where, when")
    p.put(8026, 11793, "papernotices_01_8", note="LOOKING FOR A PARTNER: answers")
    many(p, 8028, 11793, ["furniture_seating_outdoor_01_7", "furniture_seating_outdoor_01_6"], "meeting place: bench across the foot way, faces the board")
    p.anchor(8027, 11792, "looking for a partner board", "use")
    p.anchor(8027, 11794, "meeting place", "use")
    p.wall_lamp(8026, 11791, "E", "partner board and foot gate")
    many(p, 8023, 11783, K.PARK_BENCH["N"], "outside the gate: last wait for the slow one, faces the road")


def car_park(p):
    """Everything of ours stands in one line at the kerb, y 11773, W of the bench: the path y 11771-11772 stays free."""
    seat(p, 8007, 11773, FOLD, "S", "LOOKING FOR A RIDE: chair at the kerb, faces the road")
    p.put(8008, 11773, TRUNK["S"], note="LOOKING FOR A RIDE: a packed trunk")
    p.put(8009, 11773, "carpentry_02_53", note="water barrel, fire point at the street lamp")
    p.put(8011, 11773, EXT, note="fire extinguisher, at the post of the street lamp 8010,11773")
    p.anchor(8007, 11772, "looking for a ride", "use")


def build(p):
    """p = T.Town with the finished base on it."""
    for part in (clinic, garage, parts, trailer, workshop, yards, lockers, dorm, gate_office, gate_up, guardhouse, bunkhouse,
                 lookout, court, car_park):
        part(p)
