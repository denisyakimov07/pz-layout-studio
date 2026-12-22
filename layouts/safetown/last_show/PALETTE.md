# Palette for "The Last Show" (vanilla B42 sprites)

Additions to `skill/pz-layout-design/references/sprites.md` and `docs/vanilla-refs.md`; what is listed there is not
repeated here. Picked from rendered boards or contact sheets (PNGs in `renders/last_show/palette/`, gitignored) plus
the tiledefs. Nothing here was tested in the running game. Rows marked (sheet) were seen only as single tiles, not
assembled.

**Notation** as in sprites.md: `N 37 / E 38 / S 36 / W 39` = suffix by facing; `S 0@+0,0 1@+1,0` = cells from the NW
square; `+0,0,+1` = one level up. Wall objects: S hangs on the north wall of its square, E on the west wall, N on the
north wall of the square to the south, W on the west wall of the square to the east. Two bare numbers after a facing
mean 2 cells: N and S run west to east, E and W run north to south.

**Flags**: `solid` = solid or solidtrans, blocks. `TT` = IsTableTop, needs a table or counter on the same square.
`LIGHT` = works on a generator (`lightswitch`, no `streetlight`), radius after it. `STREET` = `streetlight` flag: never
lit by a generator, use as unlit decor only (lint `light` warns). `noprop` = texture without useful tile properties:
overlay or decor art. The game normally draws it on top of another object; whether it survives as a separate placed
object is NOT verified. Do not hang a key idea on a `noprop` sprite.

## Read first: traps

1. **Garage families.** Light wall B `walls_garage_01` 36-39 matches window 44 W / 45 N and door frame 46 W / 47 N;
   40-43 belong to the brown family A (32-35).
2. **"Medical Sign" `location_community_medical_01` 54/55/182/183 is a blank light box**, no cross. LIGHT 4.
3. **Counter facing is the staff side.** Diner and bar counters show the decorated or plain customer front on the side
   OPPOSITE the Facing. To show the chequered diner front to the camera use N 25 (front looks S) or W 31 (looks E).
4. **Seats facing N or W show their backs.** Cinema rows look N, so pick them by the back and by colour.
5. **Table-top plants and mugs float.** They are drawn at counter height (about 34 px) and often off centre: fine on
   dressers and small tables, wrong on low coffee tables.
6. **Garage door cells run backwards on a west edge**: north to south 2, 1, 0. On a north edge: west to east 3, 4, 5.
7. `walls_special_01` is invisible walls, not art.

## 1. Awnings `walls_decoration_01_*`

One tile per square, on the square OUTSIDE the wall. Not solid, no light, no wall needed (free over a bar counter).
E = on a shop front facing E (x 8002). Corners are the outer corners of a building; all four were assembled on the red stripe set and the other rows follow the same Facing pattern.

| look | S | E | N | W | SE corner | NE / NW / SW corner |
|---|---|---|---|---|---|---|
| Red-white stripe | 100 | 101 | 108 | 109 | 102 | 110 / 111 / 103 |
| Blue-white stripe | 84 | 85 | 92 | 93 | 86 | 94 / 95 / 87 |
| Orange stripe | 132 | 133 | 140 | 141 | 134 | 142 / 143 / 135 |
| Black | 116 | 117 | 124 | 125 | 118 | 126 / 127 / 119 |
| Red plain | 128 | 129 | 136 | 137 | 130 | 138 / 139 / 131 |
| Green-white, rounded | 160 | 161 | 165 | 164 | 162 | 163 / 167 / 166 |
| Scarlet, rounded | 144 | 145 | 149 | 148 | 146 | 147 / 151 / 150 |
| Dark blue, rounded | 152 | 153 | 157 | 156 | 154 | 155 / 159 / 158 |

Small shallow awnings, S / E only: teal stripe 68 / 69, beige 70 / 71, dark green 112 / 113, black-white 114 / 115,
grey-white 120 / 121, red 122 / 123.

- **One shop line**: the five sloped ones (first five rows) share one shape, so units can change colour in one line.
- **Bar counter facing N**: the N column. The camera sees the awning from behind.
- Bunting (no light): red-white-blue S 64@+0,0 65@+1,0 / E 67@+0,0 66@+0,1. Orange 72-75, red-white-green 80-83 (sheet).

## 2. Cinema

### Light walls (screen wall, z0 and z1)

| family | W / N / NW / SE | window W/N | door W/N | look |
|---|---|---|---|---|
| `walls_garage_01` | 36 / 37 / 38 / 39 | 44 / 45 | 46 / 47 | light grey, plain: best blank screen with garage doors |
| `walls_commercial_01` | 48 / 49 / 50 / 51 | 56 / 57 | 58 / 59 | cream cinder block, full height |
| `walls_garage_02` | 16 / 17 / 18 / 19 | 24 / 25 | 26 / 27 | concrete; low parapet 20 / 21 / 22 / 23 |
| `industry_01` | 0 / 1 / 2 / 3 | 8 / 9 | 10 / 11 | cream corrugated metal |
| `walls_exterior_house_01` | 32 / 33 / 34 / 35 | 40 / 41 | 42 / 43 | white siding |
| `location_community_medical_01` | 168 / 169 / 170 / - | 176 / 177 | 178 / 179 | white clinic tile, interior |

### Screen and equipment

| object | sprites | notes |
|---|---|---|
| **Wide Office Whiteboard** `location_business_office_generic_01_*` | S 68@+0,0 69@+1,0 70@+2,0 71@+3,0; E 67@+0,0 66@+0,1 65@+0,2 64@+0,3 | the best screen: 4 cells, white, thin frame. Two side by side = 8 squares |
| Office Whiteboard, same sheet | S 53@+0,0 54@+1,0 55@+2,0; E 52@+0,0 51@+0,1 50@+0,2 | 3 cells |
| Empty billboard `advertising_01_*` | S 0-5 | solid, on legs, GREY face, lamp boxes above: a drive-in look, not white |
| **Cinema Projector** `appliances_com_01_*` | N 87 / E 85 / S 84 / W 86 | TT. On round table `furniture_tables_high_01_7` or metal table `industry_03_91` |
| Popcorn machine `location_entertainment_theatre_01_17` | - | TT, STREET |
| Wood speaker `recreational_01_*` | N 77 / E 78 / S 76 / W 79 | solid, floor. Black: N 81 / E 83 / S 80 / W 82 |
| Guitar amp `recreational_01_*` | N 75 / E 73 / S 72 / W 74 | TT |
| Standing microphone `appliances_com_01_*` | N 68 / E 71 / S 69 / W 70 | floor |
| TV `appliances_television_01_*` | Premium N 3 / E 0 / S 1 / W 2; ValuTech N 6 / E 5 / S 4 / W 7; Antique N 11 / E 8 / S 9 / W 10 | Antique stands on the floor, the others on a table |
| Film posters `location_entertainment_theatre_01_*` | PAWS E 80 / S 83; Forgotten Element E 81 / S 84; Dr. Oids E 82 / S 85 | wall |
| Theatre marquee `signs_one-off_09_0-6` | - | solid, STREET, awkward corner pieces: skip |

### Seats

All solid, 1 tile unless cells are given.

| object | sprites |
|---|---|
| **Theatre seats** (pair on one square) `location_entertainment_theatre_01_*` | Blue N 3 / E 0 / S 1 / W 2; Red N 91 / E 88 / S 89 / W 90 |
| Armchairs `furniture_seating_indoor_01_*` | Green N 11 / E 8 / S 9 / W 10; Red N 15 / E 13 / S 12 / W 14; Purple rattan N 35 / E 32 / S 33 / W 34; Fancy white N 39 / E 36 / S 37 / W 38; Modern red N 43 / E 40 / S 41 / W 42 |
| Chairs, same sheet | Grey N 55 / E 53 / S 54 / W 52; Green dinner N 59 / E 56 / S 57 / W 58; **Folding** N 62 / E 61 / S 60 / W 63 |
| Armchairs `furniture_seating_indoor_02_*` | White N 23 / E 21 / S 20 / W 22; **Brown worn** N 47 / E 45 / S 44 / W 46; Blue rattan N 43 / E 40 / S 41 / W 42 |
| Chairs, same sheet | Dark wood N 2 / E 1 / S 0 / W 3; Wood N 7 / E 4 / S 5 / W 6; Red wood N 11 / E 8 / S 9 / W 10; Blue plastic N 15 / E 12 / S 13 / W 14; White wood N 58 / E 57 / S 56 / W 59 |
| Armchairs `furniture_seating_indoor_03_*` | Light blue N 7 / E 5 / S 4 / W 6; Yellow N 31 / E 29 / S 28 / W 30; Blue N 27 / E 24 / S 25 / W 26; **Black wing chair** N 43 / E 40 / S 41 / W 42 |
| Rocking chair, same sheet | N 146 / E 144 / S 145 / W 147; second style N 150 / E 148 / S 149 / W 151 |
| Sofas `furniture_seating_indoor_01_*`, 2 cells | Red N 6 7 / E 3 2 / S 0 1 / W 5 4; Green N 20 21 / E 19 18 / S 17 16 / W 23 22 |
| Sofas `furniture_seating_indoor_02_*`, 2 cells | White N 30 31 / E 27 26 / S 24 25 / W 29 28; **Brown** N 54 55 / E 51 50 / S 48 49 / W 53 52 |
| Sofas `furniture_seating_indoor_03_*`, 2 cells | Light blue N 14 15 / E 11 10 / S 8 9 / W 13 12; Blue N 36 37 / E 35 34 / S 33 32 / W 39 38; Yellow N 22 23 / E 19 18 / S 16 17 / W 21 20 |
| Church pew `location_community_church_small_01_*`, 3 cells | N 56@+0,0 57@+1,0 58@+2,0; E 50@+0,0 49@+0,1 48@+0,2; S 51@+0,0 52@+1,0 53@+2,0; W 61@+0,0 60@+0,1 59@+0,2 |

- **3-cell sofa**: none seen. Use a 2-cell sofa plus an armchair, or the pew.
- **Car or bus seat**: none exists. Ranked substitutes:
  1. Trailer bench `location_trailer_02_*` N 6 7 / E 1 0 / S 2 3 / W 5 4: grey ribbed upholstery, looks like a van bench.
  2. Bar leather bench `location_restaurant_bar_01_*` N 8 9 / E 13 12 / S 14 15 / W 11 10: black bus-seat look.
  3. Single "driver's seat": salon chair `location_services_beauty_01_*` N 3 / E 1 / S 2 / W 0 (black, on a pedestal).

### Small tables, mugs

| object | sprites | notes |
|---|---|---|
| **Small Table** `furniture_storage_01_*` | N 55 / E 53 / S 52 / W 54 | side table; flowers and a lamp sit well on it |
| Low tables `furniture_tables_low_01_*` | Brown E 12 / S 13; Light E 16 / S 17; Black E 18 / S 19; White E 21 / S 20 | table-top items float above them |
| Pale drawers `location_community_medical_01_*` | N 39 / E 36 / S 37 / W 38 | |
| **Blue mug** `storage_01_11` on white drawers `furniture_storage_01_9` | S | rendered, sits correctly. `noprop`; it is the vanilla overlay of exactly this dresser |

There is no free-standing mug or cup tile. Mug = the dresser pair above, not the small table.

## 3. Garage

### Roller doors, 3 cells

Rows y on a W edge are listed NORTH to SOUTH, columns x on a N edge WEST to EAST. Order rendered on the white, green and dark metal sets.
Repeat the middle piece for a 4-wide bay: W closed 2, 1, 1, 0. `wall` + `doorW/N`.

| `walls_garage_01_*` | W closed | W open | N closed | N open |
|---|---|---|---|---|
| White panel (matches the light wall) | 2 1 0 | 10 9 8 | 3 4 5 | 11 12 13 |
| Green shutter | 18 17 16 | 26 25 24 | 19 20 21 | 27 28 29 |
| Light grey shutter | 50 49 48 | 58 57 56 | 51 52 53 | 59 60 61 |

| `walls_garage_02_*` | W closed | W open | N closed | N open |
|---|---|---|---|---|
| Dark metal | 2 1 0 | 10 9 8 | 3 4 5 | 11 12 13 |
| Red wood with windows | 34 33 32 | 42 41 40 | 35 36 37 | 43 44 45 |
| Dark metal with glass | 50 49 48 | 58 57 56 | 51 52 53 | 59 60 61 |

A W-facing opening is seen from INSIDE only: keep it open (10 9 8) so the bay reads. How the game treats a 4-wide door
is unverified; two 3-wide doors with a 1-square pier are the safe version.

### Equipment

| object | sprites | notes |
|---|---|---|
| **Overhead crane with hook** `industry_02_*` | E-W rail 56 with trolley 57 on one square; N-S rail 59 with trolley 58 | hangs, not solid: the engine hoist. Rail 3-4 squares, one trolley |
| Tool wall (empty pegboard) `location_business_machinery_01_*` | N 28 29 / E 27 26 / S 24 25 / W 31 30 | wall, 2 cells, no tools drawn |
| Metal table with vise `industry_03_*` | 80-87 (blue), 120-127 (wood) | single tiles, vise in a different corner on each. Plain: 88-91 blue, 92-95 wood |
| Bench vise `industry_03_*` | N 79 / E 76 / S 78 / W 77 | TT |
| Bench grinder `industry_04_*` | N 22 / E 21 / S 20 / W 23 | TT |
| Key duplicator `industry_04_*` | N 18 / E 17 / S 16 / W 19 | TT |
| Drill press `industry_02_*` | 268, 269, 270, 271 | solid, one per direction (no Facing) |
| Table saw `industry_02_*` | 154, 155 | |
| Milling machine `industry_03_*` | green 48-51, blue 52-55 | (sheet) one per direction |
| Gas cylinder on a hand truck `industry_03_*` | N 66 / E 64 / S 65 / W 67 | welding corner. Empty truck N 74 / E 72 / S 73 / W 75 |
| Two cylinders with hose `industry_03_*` | 24, 25, 26, 27 | best compressor substitute |
| Tyres `location_business_machinery_01_*` | single E 49 / S 48; 2 high 50; 3 high 51; 4 high 52 (solid) | black. More stacks: 40, 41 / 42, 43 / 44, 45 |
| Painted tyres `recreational_sports_01_*` | red: 1 = 152, 3 = 139-141, 4 = 136-138; white: 1 = 160, 3 = 147-149, 4 = 144-146 | kerb markers, kids' corner |
| Oil drums | orange `industry_01` 22, 23; olive `location_military_generic_01` 6, 7; dark green 14, 15; rusty open `crafted_05` 56-71 | solid |
| Industrial sink `fixtures_sinks_01_*` | N 35 / E 32 / S 33 / W 34 | solid, floor standing |
| Steel wall hand sink `fixtures_sinks_01_*` | S 24 / E 25 | wall |
| Coffee machine `appliances_cooking_01_*` | N 59 / E 57 / S 56 / W 58; espresso N 62 / E 60 / S 61 / W 63 | TT |
| Water dispenser `location_business_office_generic_01_*` | N 57 / E 48 / S 49 / W 56 | |
| Fire extinguisher `industry_03_*` | 22, 23 | floor |

- **Car lift**: none. Use the blue car-wash gantry `location_business_machinery_01` (over a N-S span: 2@+0,0 1@+0,1 0@+0,2,
  rendered) or, better, the overhead crane.
- **Compressor**: none, see the cylinders. **Car parts, engine, bumper**: none; parts shelf = metal shelves with
  `books&misc_01_24-27` (section 6), plus tyres. A junk hubcap pile on the ground: `damaged_objects_01_14` (floor overlay).

### Floors and stains

| sprites | look |
|---|---|
| `overlay_grime_floor_01` 0, 1, 2, 8, 9, 10, 20-23 | strong dark stain = oil; floor overlay |
| `overlay_grime_floor_01` 16-19, 27, 32, 33, 40-42, 44 | brown or rusty stain |
| `d_streetcracks_1` 0-20 | cracks in concrete; low = few, 16-19 = many |
| `industry_01` 12, 13 | floor grate (pit cover) |
| `floors_interior_tilesandwood_01` 52 | worn planks |
| `floors_interior_tilesandwood_01` 56-63 | floor with missing planks |

## 4. Clinic in the old laundry

| object | sprites | notes |
|---|---|---|
| **Combo washer** (round door, blue top) `appliances_laundry_01_*` | N 2 / E 1 / S 0 / W 3 | solid; reads best as a laundry |
| White washer / dryer, same sheet | N 6 / E 5 / S 4 / W 7; N 14 / E 13 / S 12 / W 15 | solid |
| Laundry cart, same sheet | N 24 / W 25 | solid |
| **Laundromat sign**, same sheet | S 16@+0,0 17@+1,0 18@+2,0 19@+3,0; E 23@+0,0 22@+0,1 21@+0,2 20@+0,3 | no light flag: the old name of the building |
| **Blue hospital curtain** `location_community_medical_01_*` | S: full 41, half 42 / 43, bare rail 40; E: full 45, half 46 / 47, rail 44 | folding-screen substitute. Grey: S 144-146, E 147-149 |
| Exam couch, same sheet | N 5@+0,0 4@+0,1; E 2@+0,0 3@+1,0; S 1@+0,0 0@+0,1; W 6@+0,0 7@+1,0 | solid; black version S 33@+0,0 32@+0,1, E 34@+0,0 35@+1,0 |
| Stretcher (green camp cot) `furniture_bedding_01_*` | E 58@+0,0 59@+1,0; S 57@+0,0 56@+0,1 | extra bed |
| Metal-frame bed `furniture_bedding_01_*` | E 66@+0,0 67@+1,0; S 65@+0,0 64@+0,1 | |
| Simple bed `furniture_bedding_01_*` | N 63@+0,0 62@+0,1; E 32@+0,0 33@+1,0; S 35@+0,0 34@+0,1; W 60@+0,0 61@+1,0 | bunk (guards, sheet): E 86@+0,0 87@+1,0, S 85@+0,0 84@+0,1 |
| Wide medical cabinet `location_community_medical_01_*` | **S 154@+0,0 155@+1,0; E 153@+0,0 152@+0,1** | solid, tall, 2 cells; order rendered |
| **First aid cabinet**, same sheet | N 90 / E 89 / S 88 / W 91 | wall; orange with a green-white cross |
| Mirror cabinet `fixtures_bathroom_01_*` | N 37 / E 29 / S 28 / W 38 | wall |
| Tool trolley / IV stand / stool `location_community_medical_01_*` | N 51 / E 50 / S 49 / W 48; N 27 / E 24 / S 25 / W 26; 10 | |
| Weighing scale, same sheet | E 8 / S 9 | |
| Medical desk, same sheet | S 107@+0,0 108@+1,0 109@+2,0; E 106@+0,0 105@+0,1 104@+0,2; N 99 100 101; W 98 97 96 | 3 cells, solid; also a white shop counter |
| Small desk `location_community_school_01_*` | N 14 / E 12 / S 13 / W 15; dark N 6 / E 4 / S 5 / W 7 | 1 tile, solid |
| Waiting chairs (pair) `location_community_medical_01_*` | N 62 63 / E 57 56 / S 58 59 / W 61 60 | 2 cells |
| Sinks `fixtures_sinks_01_*` | standing N 28 / E 13 / S 12 / W 29; hanging N 30 / E 15 / S 14 / W 31 | wall |
| Eye test / organs poster `location_community_medical_01_*` | E 28 / S 29; E 12 / S 11 | wall |
| Linen shelves | `location_shop_generic_01` S 62 + `clothing_01_52`, E 63 + `clothing_01_53`; sparse 54 / 55 | folded stacks on top, hanging clothes below; `noprop` overlay |
| White floors `floors_interior_tilesandwood_01_*` | 12 diagonal, 5 white check, 25-27 with a coloured dot, 54 / 55 worn | |

### Medical signs

| sign | sprites | flag |
|---|---|---|
| **BRANDENBURG WALK-IN MEDICAL CLINIC +** `signs_one-off_07_*` | S 56-63 at +0..+7,0 | STREET, reads well unlit; 8 cells |
| MEDICAL CENTER + `signs_one-off_03_*` | S 147-151 at +0..+4,0 | STREET; 5 cells |
| EMERGENCY (red) `location_community_medical_01_*` | S 92@+0,0 93@+1,0 94@+2,0 95@+3,0; E 87@+0,0 86@+0,1 85@+0,2 84@+0,3 | no light |
| Blue Cross, same sheet | S 80@+0,0 81@+1,0; E 83@+0,0 82@+0,1 | STREET |

**Red cross**: does not exist. A powered cross without the streetlight flag does not exist either. Use the walk-in sign
or EMERGENCY, a first aid cabinet by the door and a real wall lamp above.

## 5. Diner

| object | sprites | notes |
|---|---|---|
| Walls (teal) `location_restaurant_diner_01_*` | W 0 / N 1 / NW 2 / SE 3; door 4 W / 5 N; small window 22 W / 23 N | |
| Big window, 3 cells, same sheet | N 11 12 13 west to east; **W 10 9 8 north to south** | rendered. Broken glass N 19 20 21, W 18 17 16 |
| **Pass window** (sill, no glass), same sheet | N 59@+0,0 60@+1,0 61@+2,0; W 58@+0,0 57@+0,1 56@+0,2 | looks exactly right, but has NO wall property: people walk through. Put a counter behind it |
| Pass window that blocks | any window-frame wall without a window, e.g. `walls_commercial_01_57` (N) | smaller hole, real `WindowN` |
| Booth seat, same sheet, 2 cells | N 36 37 / E 35 34 / S 32 33 / W 39 38 | red, solid |
| Booth table, same sheet | E 15@+0,0 14@+0,1; S 6@+0,0 7@+1,0 | teal, solid |
| **Counter**, same sheet | N 25 / E 27 / S 29 / W 31; corner N 24 / E 26 / S 28 / W 30 | trap 3: N and W show the chequers |
| Red bar stool, same sheet | 42 | |
| Long tables `furniture_tables_high_02_*`, 3 cells | Brown wood S 8 9 10 / E 13 12 11; Folding brown S 24 25 26; Metal S 16 17 18 / E 21 20 19; White S 32 33 34 / E 37 36 35; Dark oak S 0 1 2 / E 5 4 3 | solid |
| Industrial stove `appliances_cooking_01_*` | N 23 / E 20 / S 21 / W 22 | solid |
| Double oven, same sheet | N 50 51 / E 41 40 / S 42 43 / W 49 48 | 2 cells |
| Wood stove, same sheet | N 18 / E 16 / S 17 / W 19 | believable without power |
| Home stoves, same sheet | Green N 3 / E 0 / S 1 / W 2; Grey N 7 / E 4 / S 5 / W 6; Red N 11 / E 8 / S 9 / W 10 | |
| Hood, same sheet | N 70 / E 68 / S 69 / W 71 | wall |
| Fridges `appliances_refrigeration_01_*` | White N 2 / E 1 / S 0 / W 3; Green N 14 / E 13 / S 12 / W 15; Red N 34 / E 33 / S 32 / W 35; Glass door N 36 / E 23 / S 22 / W 37 | solid |
| Double glass fridge, same sheet | N 46 47 / E 17 16 / S 18 19 / W 45 44 | 2 cells |
| Steel prep counter `fixtures_counters_01_*` | N 33 / E 35 / S 37 / W 39; corner N 32 / E 34 / S 36 / W 38 | solid |
| Counter sinks `fixtures_sinks_01_*` | Industrial N 7 / E 4 / S 5 / W 6; Chrome N 11 / E 8 / S 9 / W 10 | TT, on the counter with the same facing |
| Pantry goods | metal wall shelf `furniture_shelving_01` S 28 + `books&misc_01_48`, E 29 + `books&misc_01_49` | cans, boxes; `noprop` overlay |
| Floors | `location_restaurant_diner_01` 40 (chequered), 41 (teal); `floors_interior_tilesandwood_01` 0, 1, 7 | |

- **Double sink**: no single tile. Put two counters with a sink each side by side, or the floor-standing industrial sink.
- **Signs**: WOODROSE DINER `signs_one-off_09` S 128-131 (4 cells, STREET). GENNY'S DINER `signs_one-off_04` S 403-406
  (STREET). CAFE `location_restaurant_generic_01_56` S. DINER neon `location_restaurant_diner_01` S 52-55,
  E 51@+0,0 50 49 48@+0,3 (STREET, drawn at floor level: put it on the parapet level).

**Warm wall lamps** `lighting_indoor_02_*` (LIGHT 6, colour 240/240/200, wall): brass with a white shade
N 63 / E 60 / S 61 / W 62; half sphere N 78 / E 76 / S 77 / W 79; green rim N 74 / E 72 / S 73 / W 75.
The tubes N 82 / E 80 / S 81 / W 83 and N 46 / E 44 / S 45 / W 47 are LIGHT 6 but cold and dim (115/130/130).

## 6. Bar and shops

### Bar `location_restaurant_bar_01_*` unless another sheet is named

| object | sprites | notes |
|---|---|---|
| Worn counter `carpentry_02_*` | N 33 / E 35 / S 37 / W 39; corner N 32 / E 34 / S 36 / W 38 | "Poorly Crafted": best for the outdoor counter |
| Bar counters | Brown N 1 / E 7 / S 5 / W 3, corner N 0 / E 6 / S 4 / W 2; Dark N 17 / E 23 / S 21 / W 19, corner N 16 / E 22 / S 20 / W 18; Oak N 57 / E 63 / S 61 / W 59, corner N 56 / E 62 / S 60 / W 58 | cupboard doors = Facing = staff side |
| **Back bar with bottles** | S 29 (left) 30 (middle) 31 (right) + `food_01_78`; E 37 38 39 + `food_01_79`; sparse `food_01_86` / `_87`; other bottles `food_02_` same numbers | solid; bottles are a `noprop` overlay, same square |
| Beer taps | N 33 / E 34 / S 35 / W 32 | TT |
| Bar stools | 25 (chrome), 26 (wood) | |
| Low partition | W 76 / N 77 / NW 78 / SE post 79 | no wall property: decor |
| Pool table `recreational_01_*` | S 2@+0,0 3@+1,0; E 7@+0,0 6@+0,1 | solid |
| Cue rack `recreational_01_*` | N 47 / E 4 / S 5 / W 46 | wall |
| Green pool lamp `recreational_01_*` | S 84@+0,0 85@+1,0; E 87@+0,0 86@+0,1 | ceiling, LIGHT 3, dim |
| **Dartboard** `location_restaurant_bar_smutz_*` | S 9@+0,0 10@+1,0 11@+2,0; E 38@+0,0 37@+0,1 36@+0,2 | wall, 3 cells with side boards |
| Jukebox `recreational_01_*` | E 0 / S 1 | solid, no light |
| Arcade / pinball `recreational_01_*` | Dr. Oids N 19 / E 17 / S 16 / W 18; Kaboom N 23 / E 21 / S 20 / W 22; pinball E 26@+0,0 27@+1,0, S 25@+0,0 24@+0,1 | |
| Piano `recreational_01_*` | N 28 29 / E 13 12 / S 8 9 / W 31 30 | 2 cells |
| Card table `location_restaurant_bar_smutz_*` | S 28@+0,0 29@+1,0; E 31@+0,0 30@+0,1 | green felt |
| **Table for two** `furniture_tables_high_01_*` | round 6, 7, 14, 23; square 15, 16 | 1 tile, solid |

- **Sports trophy or cup**: no tile found. For the darts champion: a bust on a plinth
  `location_entertainment_gallery_02` (male E 48 / S 51, female E 49 / S 50) beside the board, a spotlight lamp and the
  wing chair from section 2.
- **Neon**: only the Open sign (sprites.md) works on a generator. "Rusty Rifle" 68 69 is STREET. OL' SCRATCH BAR & POOL
  HALL `signs_one-off_05_260-262` (E, STREET). JAZZ BLUES & BOOZE `signs_one-off_09_151` (small, STREET).

### Shop goods

Overlay = the vanilla goods layer for that exact shelf, same square, all `noprop`. "Sparse" suits the shortage theme.

| need | shelf + full / sparse overlay |
|---|---|
| **Pots, pans, tins** | `furniture_shelving_01_33` (S wall) + `books&misc_01_57` / 59; E: `_32` + `books&misc_01_56` / 58 |
| Books | tall `furniture_shelving_01` S 9 + `books&misc_01_16` / 18; E 10 + `_17` / 19; wall shelf S 1 + `_2`, E 2 + `_3` |
| Parts, tools, boxes | Large Metal Shelves (sprites.md) S 26 27 + `books&misc_01_26` `_27` / 30 31; E 25 24 + `_25` `_24` / 29 28 |
| Grocery | Large Shop Shelves S 72 73 + `food_01_64` `_65` / 68 69; E 75 74 + `food_01_67` `_66` / 71 70; wall S 30 + `food_01_98` |
| Trinkets in a glass case | `location_shop_generic_01_97` (S) + `books&misc_01_89` / 97; E 103 + `books&misc_01_95` |
| Guns in a glass case | `location_shop_generic_01_97` (S) + `weapons_01_1` / 9 or 17 / 25 |
| Shoes and boots | `location_shop_generic_01_86` (S) + `clothing_01_48` / 50; E 87 + `clothing_01_49` / 51 |
| Clothes on a stand | `location_shop_generic_01_52` + `clothing_01_38` / 39 |

### Shop objects

| object | sprites | notes |
|---|---|---|
| Spinning wheel `crafted_04_*` | N 38 / E 36 / S 37 / W 39 | sewing corner |
| Loom `crafted_04_*` | N 74 / E 73 / S 72 / W 75 | sewing corner |
| Mirrors `walls_decoration_01_*` | Large N 31 / E 4 / S 5 / W 30; Wood frame N 29 / E 6 / S 7 / W 28; Victorian N 38 / E 37 / S 36 / W 39; wide S 0@+0,0 1@+1,0, E 3@+0,0 2@+0,1 | wall |
| **Ham radios** `appliances_com_01_*` | Premium N 2 / E 1 / S 0 / W 3; Army N 10 / E 9 / S 8 / W 11; Makeshift N 58 / E 57 / S 56 / W 59 | TT |
| Radios `appliances_radio_01_*` | N 2 / E 1 / S 0 / W 3; Premium N 10 / E 9 / S 8 / W 11; Makeshift N 18 / E 17 / S 16 / W 19 | TT |
| Desktop computer `appliances_com_01_*` | N 74 / E 73 / S 72 / W 75 | TT |
| **Floor lamps** `lighting_indoor_01_*` | 58 brass with a shade; 56 black, 57 white | LIGHT 8, warm |
| Table lamp `lighting_indoor_01_*` | 8 (family 8-13) | TT, LIGHT 6, warm |
| **Small tent** (orange) `camping_01_*` | E 1@+0,0 0@+0,1; S 2@+0,0 3@+1,0 | 2 cells: the pitched camp. Improvised: `camping_03` E 26@+0,0 27@+1,0, S 25@+0,0 24@+0,1 |
| Sleeping bags `camping_02_*` | base pattern in sprites.md + 64 (Spiffo), + 72 (brown) | |
| Skulls, antlers `constructedobjects_signs_01_*` | Bull E 48 / S 49; Cow E 56 / S 57; **Stag E 64 / S 65**; Doe E 72 / S 73; Antlers E 96 / S 97 | wall |
| Hide on a drying frame | rack (vanilla-refs.md) or small rack `crafted_05` E 75 / S 74 | |
| Fur rugs `rugs_animals_*` | 76, 77 (pink hide), 78, 79 (black) | whole hide on 1 square |
| **Low grille** `constructedobjects_01_*` | N 61 / W 62 / NW 63 / post 60 | hoppable |
| Cage wall, tall, same sheet | N 77 / W 78 / NW 79 / post 76 | see-through, climbable |
| **Safe-deposit vault** `location_business_bank_01_*` | N 44 / E 43 / S 42 / W 45; wall version E 40 / S 41 | solid. No round vault door exists |
| **Pedestal** | bust on a plinth (above); empty: Mannequin Stand (vanilla-refs.md) | absurd version: `location_entertainment_gallery_02_56`, a toilet on a plinth |
| Broken picket fence `fencing_damaged_01_*` | N 8, 10 | white, gap in it |
| **Crooked plank fence** `fencing_damaged_01_*` | N 48, 50, 56, 58; W 51, 53, 59, 61; stumps 49, 52 | low brown wood; matches `fencing_01` 32-37 |
| Shabby plank fence `carpentry_02_*` | W 40 / N 41 / NW 42 / post 43 | good version W 48 / N 49 / NW 50 / post 51 |
| Fence debris `fencing_damaged_01_*` | 128-131, 136-139 | flat boards on the ground |

- **Sewing machine, fabric rolls**: none. Use spinning wheel or loom, a mirror, a clothes shelf, and the sign
  "SEAMS" possible!
- **Rucksack**: no tile. Tent, sleeping bag and a mannequin with a pack instead (mannequin outfits Backpacker, Camper).
- **Gun rack**: the wall slats `location_shop_generic_01` S 110 / E 111 are empty boards. Show guns in the glass case, or leave them empty on
  purpose ("sold out").

### Readable shop signs

S cells run west to east. E cells: the highest number is at +0,0 and numbers fall going south.

| text | sprites | flag |
|---|---|---|
| "SEAMS" possible! quick repair & alterations | `signs_one-off_09` S 52-55 | none |
| HARRY DENTON MECHANIC for small machines | `signs_one-off_09` S 105-108 | none |
| MOORES MECHANICS (red, engine) | `signs_one-off_08` S 240-243 | none |
| BERT'S GARAGE (small) | `signs_one-off_08` S 93 94 | none |
| USED AUTO PARTS | `signs_one-off_08` E 328-331 | none |
| BIG AL'S GENERAL STORE | `signs_one-off_09` E 209-212 | none |
| THE BASS FAMILY CAMPING STORE | `signs_one-off_08` E 265-268 | none |
| WORMS & HOOKS | `signs_one-off_08` E 234-236 | none |
| SEATS AND TABLES | `signs_one-off_08` E 132-135 | none |
| LITTLE EDEN FARM PRODUCE | `signs_one-off_08` E 120-123 | none |
| SNACKS N STUFF | `signs_one-off_08` E 248-255 | none |
| Scrap yard tyre | `signs_one-off_09` E 192 193 | none |
| FOR LEASE | `location_shop_accessories_01` E 24 / S 25 | none; hangs on glass |
| JIM'S AUTOSHOP | `signs_one-off_02` E 138-143 | STREET |
| LENNY'S CAR REPAIR | `signs_one-off_02` E 224-228 | STREET |
| ZAC'S HARDWARE | `signs_one-off_02` E 32-36 | STREET |
| PHIL'S PAWN SHOP | `signs_one-off_03` E 136-140 | STREET |
| READY PREP ARMY ISSUE SURPLUS | `signs_one-off_02` E 128-137 | STREET |
| AIMERICA GUNS & AMMO | `signs_one-off_08` E 168-172 | STREET |
| A.A. RON HUNTING SUPPLY | `signs_one-off_05` E 224-229 | STREET |
| ELECTRON HOUSE | `signs_one-off_02` E 468-471 | STREET |
| **REFUGE OPEN / ALL WELCOME** | `signs_billboards` 4@+0,0 5@+1,0 | `noprop`, floor standing, faces S: a fine gate sign if it survives in game, test it |

A-boards on the pavement (S, low): "Open mic, stand-up comedy" `signs_one-off_09_88`, "All week fresh"
`signs_one-off_09_7`, "Trout, crappie, catfish" `signs_one-off_08_308`.

## 7. Repairs, notices, memory

| object | sprites | notes |
|---|---|---|
| **Boarded window** `carpentry_01_*` | seen from the front, W edge: 8 (1 plank), 10 (2), 12 (3), 14 (4); N edge: 9, 11, 13, 15 | `noprop`-like decor. 0-7 = the same boards drawn on the opposite edges |
| Metal sheet `constructedobjects_01_*` | W 24 / N 25; damaged W 26 / N 27 | seen from the front |
| Window bars `constructedobjects_01_*` | N edge 53, W edge 55 | 52 / 54 = drawn on the E / S edge |
| Broken shop glass `walls_commercial_01_*` | W 20 / N 21 / NW 22 | same family as glass 16 / 17 / 18 |
| Replaced glass | one pane of another family, e.g. `walls_commercial_01` W 40 / N 41 (half panel) | reads as a repair |
| Broken glass on the floor `brokenglass_1_*` | N 3 / E 1 / S 0 / W 2 | hurts bare feet: keep off walks |
| Wall cracks `d_wallcracks_1_*` | N edge: 3, 5, 12, 13, 14, 21, 30, 32; W edge: 0, 1, 2, 9, 10, 20, 33, 35 | overlay (sheet) |
| Wall grime `overlay_grime_wall_01_*` | W 0 / N 1 / NW 2; drips W 4 / N 5 / NW 6 | overlay (sheet) |
| **Notice cluster** `papernotices_01_*` | colourful E 4 / S 7; papers E 5 / S 6; wanted E 0 / S 3; mixed E 8 / S 9 | wall |
| Torn posters `trash_walls_01_*` | E 0 / S 1; E 2 / S 3; E 4 / S 5; E 6 / S 7; E 8 / S 9 | wall |
| **Cork board** `location_business_office_generic_01_*` | S 7 / E 15; wide S 38@+0,0 39@+1,0, E 37@+0,0 36@+0,1 | wall; notice cluster on the same square = "Looking for a partner" |
| Children's drawings `location_community_school_01_*` | S 61, 62, 63 | wall |
| Rugs `floors_rugs_02_*` | 0-7 shag, 1 tile (0 white, 2 beige, 4 pink, 5 blue, 7 rainbow) | |
| Big rugs `floors_rugs_01_*` | 24-31 and 112-119: orange, blue, gold, grey patterns, 3 x 2 or 2 x 3 | get the cells with `catalog.py variants floors_rugs_01_24` |
| **Candle** `constructedobjects_01_*` | 1 lit, 0 out | floor, no real light |
| Wooden cross `location_community_cemetary_01_*` | N 36 / E 38 / S 39 / W 37; cairn 30; post with a yellow ribbon 31 | post 31 is the quietest memorial |
| **Memorial flowers** `vegetation_indoor_01_*` | 4, 5 (pink bouquet), 2 (pink, in a pot), 0, 6 | TT: right on small table `furniture_storage_01_52` |
| Pot on a small table | `storage_01_44` on `furniture_storage_01_52` | `noprop` |

**Memorial chair**: seat flowers are drawn at table height and will float over a chair. Put the chair and a small table
with bouquet 4 next to it, candle 1 on the floor.

## 8. Yard

### Seats around the fire, by facing (looking AT the fire)

| seat | sprites |
|---|---|
| Plastic chair `furniture_seating_outdoor_01_*` | N 18 / E 16 / S 17 / W 19 |
| Beach lounger, same sheet, 2 cells | N 29@+0,0 28@+0,1; E 26@+0,0 27@+1,0; S 25@+0,0 24@+0,1; W 30@+0,0 31@+1,0 |
| Rough chair `carpentry_01_*` | N 42 / E 41 / S 40 / W 43; better N 46 / E 45 / S 44 / W 47 |
| Folding chair, rocking chair, worn armchair | section 2, all four facings |
| Backless bench `furniture_seating_outdoor_01_*` | Oak S 20@+0,0 21@+1,0, E 23@+0,0 22@+0,1; Grey S 32@+0,0 33@+1,0, E 35@+0,0 34@+0,1 |
| Backless (any side) `crafted_02_*` | stump 86, chopping block 85, stool 92, hide stool 95, bench stool E 93 / S 94 |
| Branch stool / table `crafted_04_*` | E 112 / S 113; table S 108@+0,0 109@+1,0, E 111@+0,0 110@+0,1 |

Backless seats are the easy answer for the camera-side (N- and W-facing) places: they hide nothing.

### Things

| object | sprites | notes |
|---|---|---|
| Picnic tables `location_restaurant_generic_01_*` | Brown S 1@+0,0 3@+1,0 0@+0,1 2@+1,1; E 7@+0,0 6@+1,0 4@+0,1 5@+1,1. Blue S 9@+0,0 11@+1,0 8@+0,1 10@+1,1; E 15@+0,0 14@+1,0 12@+0,1 13@+1,1 | 2 x 2 |
| BBQ | already in vanilla-refs.md (propane, charcoal 35). Brazier `crafted_02` 42-44; barrel fire look `crafted_05` 58, 62, 66, 70 | |
| **Rain canopy roof** `roofs_03_*` | flat green 54, 55; brown 22, 23 | solid floor tiles for level 1, but WITHOUT the `BlockRain` flag; 122-125 (green) / 90-93 (brown) have it (raised look). Real shelter from rain not tested. Posts: section 9 |
| Improvised shelter `camping_03_*` | Tarp N 8@+0,0 9@+1,0; E 13@+0,0 12@+0,1; S 14@+0,0 15@+1,0; W 11@+0,0 10@+0,1. Lean-to N 0 1 / E 5 4 / S 2 3 / W 7 6 | solid |
| **Large log stack** `camping_01_*` | E 51@+0,0 52@+1,0 53@+2,0 48@+0,1 49@+1,1 50@+2,1; S 58@+0,0 61@+1,0 57@+0,1 60@+1,1 56@+0,2 59@+1,2 | solid, tall: hides things behind it |
| Rain barrels `carpentry_02_*` | 52 / 53 wooden, 54 / 55 crate, 120-127 more | |
| Bins `trashcontainers_01_*` | wheelie N 2 / E 1 / S 0 / W 3; blue dumpster N 30 31 / E 9 8 / S 10 11 / W 29 28; boxes E 25 / S 24, E 27 / S 26 | |
| Bin bags, paper `trash_01_*` | bags 40, 41, 48; papers 24-31 | (sheet) |

### String lights and low lamps

| object | sprites | flag |
|---|---|---|
| **String lights, white bulbs** `walls_decoration_01_*` | S 96@+0,0 97@+1,0; E 99@+0,0 98@+0,1 | LIGHT 3, 80/70/60: warm but very dim, a mood light only |
| String lights, small, same sheet | S 88@+0,0 89@+1,0; E 91@+0,0 90@+0,1 | LIGHT 3 |
| String lights, rainbow, same sheet | S 76@+0,0 77@+1,0; E 79@+0,0 78@+0,1 | LIGHT 3 |
| Post lamps `lighting_outdoor_01` 0-15, 18-23, 53, 54, 63 | - | all STREET: avoid |
| Post without a lamp `lighting_outdoor_01` 16 (grey), 17 (black) | - | carries the string lights |

Real light in the yard comes from Lamp on Pillar and Flood lights (sprites.md) or a floor lamp under a roof.

### Trees, bushes, flowers

A leafy tree = trunk + leaf overlay on the SAME square. The trunk alone is a bare winter tree; numbers 4-7 are snow.

| plant | sprites |
|---|---|
| Red maple `e_redmaple_1_*` | small to large: trunk 0, 1, 2, 3 + green leaves 12, 13, 14, 15 (yellow-green 8-11, autumn 16-19) |
| Dogwood `e_dogwood_1_*` | trunk 0-3 + green 12-15 or **pink blossom 8-11** |
| Large maple `e_redmapleJUMBO_1_*` | trunk 0 / 1 + green 6 / 7: 2-3 levels tall, for the lawn edge |
| Virginia pine (one tile, no overlay) | `e_virginiapine_1` 0-3; large `e_virginiapineJUMBO_1` 0, 1 |
| Holly (one tile, dense) | `e_americanhollyJUMBO_1` 0, 1 |
| Hedges `vegetation_ornamental_01_*` | tall 0-3, 10, 11; low 4-7, 12, 13; cone 8, ball 9 |
| Flower beds, same sheet | pink 16, blue 17, red 18, with stones 19-23 |
| Garden jokes, same sheet | flamingos 24-27, 40-43; gnomes 48, 49, 56, 57; bird bath 50, 51 |
| Potted plants `vegetation_indoor_01_*` | 7, 9-12 healthy; 17-21 wilting; 25-29 dead; empty pots 33-37 |
| Ivy on walls `f_wallvines_1_*` | W edge 24, 25, 30, 31, 36, 37; N edge 26, 27, 32, 33, 38, 39; bare 0-23 (sheet) |

### Playground `location_community_park_01_*`

| object | sprites |
|---|---|
| **Swing set, 6 long (S)** | 1@+0,0 0@+0,1 4@+1,0 2@+2,0 4@+3,0 3@+4,0 4@+5,0 1@+5,0 0@+5,1 (vanilla pattern) |
| Swing set, 4 long (E) | 13@+0,0 14@+1,0 11@+0,1 10@+0,2 12@+0,3 13@+0,3 14@+1,3 |
| Slide | N 31@+0,0 30@+0,1; E 18@+0,0 19@+1,0; S 17@+0,0 16@+0,1; W 38@+0,0 39@+1,0 |
| Merry-go-round | 23@+0,0 22@+1,0 20@+0,1 21@+1,1 |
| Play castle | 51@+0,0 52@+1,0 49@+0,1 50@+1,1 |

**Clothes line**: no tile found. Substitute: medium drying rack `crafted_05` S 108@+0,0 109@+1,0,
E 111@+0,0 110@+0,1 (bare frame), or a rail with a half curtain (section 4) behind the clinic.

## 9. Canopy posts

| sprites | look |
|---|---|
| `crafted_02` 100-103 | rough wooden post in four corners of the square |
| `carpentry_02` 94, 95 | wooden posts (sheet) |
| `construction_01` 48, 52 | steel posts (sheet) |

## 10. Does not exist: quick list

| wanted | use |
|---|---|
| Red cross, powered cross | walk-in clinic sign, EMERGENCY, first aid cabinet |
| Car or bus seat | trailer bench, bar leather bench, salon chair |
| Mug as an object | dresser + `storage_01_11` |
| Car lift, compressor, car parts | overhead crane; two cylinders with hose; metal shelves with boxes and tyres |
| Filled tool wall | empty pegboard, red tool cabinet beside it |
| Folding screen | blue hospital curtain |
| Double sink | two counter sinks |
| Sewing machine, fabric | spinning wheel, loom, "SEAMS" sign |
| Rucksack | dressed mannequin |
| Sports trophy | bust on a plinth |
| Clothes line | drying rack |
| Sofa of 3 cells | 2-cell sofa + armchair, or the pew |
| Working neon besides Open | unlit sign + wall lamp |
