# Vanilla references: shop row, parking, garden, mannequins (B42.23)

Research for the SafeTown shop-row redesign. Seven real places were decoded from the B42 map with `mapref.py` and
rendered with Layout Studio. The sprites below are the ones those places use, checked with `catalog.py variants` /
`info` and on contact sheets.

Notation is the same as in `skill/pz-layout-design/references/sprites.md`:
- `N 9 / E 11 / S 13 / W 15` is the sprite suffix for the rotation that faces north / east / south / west.
- `S 72@+0,0 73@+1,0` gives the cells of a multi-tile object as offsets from its NW square.
- `attN` / `attW` means the object hangs on the north / west edge of its square.

The PNGs contain game art and are gitignored, so section 7 has the commands to regenerate them.
`renders/refs/recipe_check.*` is not a design: it is a small test layout that proves the recipes in section 5
render correctly.

## 1. mapref.py

```
python mapref.py --rect x1,y1,x2,y2 [--levels 0-1] -o renders/refs/name.json [--zones ParkingStall,Mannequin] [--room-zones]
python mapref.py --find-room clothesstore [--near 8171,11686] [--radius 500] [--rect ...]
python mapref.py --find-room "" --rect x1,y1,x2,y2          # every room of the buildings in the rect, with sizes
python mapref.py --find-sprite street_decoration_01_32,street_decoration_01_40 [--near x,y] [--squares]
```

- `--rect` writes each tile of each square as a layout entry, in lotpack order. The first floor tile goes to the
  `floor` layer and later floor tiles go to `overlay`. It adds one label per room, plus the objects.lua zones
  (ParkingStall in yellow, Mannequin in magenta). Render the result with `render.py`, like any layout.
- Tiles without a texture in any pack are dropped and listed in `description`. The main case is
  `vegetation_groundcover_01_*`, which the game draws itself. Use `--keep-missing` to keep them.
- In 42.23 lotpacks the per-square room index is -1 on most squares, so room names come from the `.lotheader`
  room rects instead.
- Room search over the whole map takes under 1 s. Sprite search decodes every lotpack in range, about 0.1-0.3 s per
  cell; narrow it with `--near` / `--rect`.

## 2. References

All rects are world squares, inclusive. "Overview" renders are at scale 0.35-0.4 with grid 10. "Inside" renders use
`--z 0 --walls cut`.

| # | place | rect | renders (`renders/refs/`) | what it teaches |
|---|---|---|---|---|
| R1 | Rosewood north strip mall (cell 31_44, building 11), about 450 squares north of SafeTown | 7962,11326..8030,11380 | `rosewood_strip.json`, `_overview`, `_front`, `_inside` | One row of 6 small units (36 x 15), facades facing S toward the camera. Shows the storefront module, a sign on a z1 parapet, a continuous awning, a 2-square sidewalk and an 18-deep two-row lot. Units: offices, tailor, clinic, dentist, music school, records |
| R2 | Ekron strip with porch (cell 1_38, building 7) | 392,9846..452,9897 | `ekron_strip.json`, `_overview`, `_front`, `_inside` | 4 shops of 10 x 11 (pharmacy, bank, Greene's grocery, Barrel O' Gun) under a 3-deep covered porch with brick columns and benches. A 5-wide aisle and ONE row of 14 stalls in front, with wheel stops and lamps in a grass strip. Also shows a gun-store display island and grocery produce stands |
| R3 | Fashionabelle clothes store, Rosewood (cell 31_44, building 16) | 8074,11478..8106,11506 | `rosewood_fashion.json`, `_overview`, `_front`, `_inside` | A 14 x 13 clothes shop with an E-facing brick facade, 2 arched display windows with 4 mannequins on stands, rows of clothes shelves and racks, a counter at the door, mirrors and 3 changing rooms |
| R4 | Army surplus + gun store, rural (about 5460,9510; sign reads "Jamieton Army Surplus") | 5444,9494..5480,9530 | `armysurplus_rural.json`, `_overview`, `_inside` | A 13 x 22 army surplus with gondola shelves, clothes racks, stacked military crates, lockers, a tent on display and a counter at the door. It has 2 mannequins standing on the floor (one at the entrance) and a gun counter at the back |
| R5 | Rosewood tool store / hunting / butcher (cell 31_44, building 38) | 8108,11404..8160,11440 | `rosewood_hardware.json`, `_overview`, `_inside` | Tool store 22 x 9: metal shelving, workbenches, tool cabinets, BBQs and propane on display. Hunting 16 x 4: trophies, skulls, drying racks. Butcher: display fridges |
| R6 | Rosewood public lot (cell 31_45) | 8140,11596..8180,11650 | `rosewood_lot.json`, `_overview`, `_detail` | Parking detail: stalls facing N, S and W, head-to-head rows, wheel stops on every stall, faded lines, curbs, a railing to the alley and dumpsters behind |
| R7 | Rosewood prison garden | 7448,11818..7490,11858 | `rosewood_prison_garden.json`, `_overview`, `_beds` | Fenced vegetable garden: raised beds with plank frames, crops, herbs, composters, a rain barrel and a water pump with boulders. Also benches, tables, a greenhouse, a farm-storage shed and a double gate |

Other candidates found but not rendered:
- Shop rows: Muldraugh 10606,9902..10638,9911 (liquor x2, convenience, clothes; parking S) and Muldraugh
  10604,10344..10617,10384 (corner, book, clothes).
- Rosewood shops: gun store 8031-8046 x 11436-11441, bakery/optometrist 8046-8059 x 11549-11568, cafe/pawnshop
  8048-8064 x 11589-11605.
- More mannequins: `--find-sprite location_shop_mall_01_65,location_shop_mall_01_66,...`. Clothes stores hold 39
  clusters; army surplus, leather and department stores, wedding stores, fire and SWAT displays have others.

## 3. Mannequins

**Sprites.** All are on sheet `location_shop_mall_01`, single tile, IsoType = IsoMannequin, BlocksPlacement and
IsTableTop, with no Facing property. The table below comes from the game code (`IsoMannequin.getPropertiesFromSprite`,
read from projectzomboid.jar).

| sprite | script | first facing | sprite | script | first facing |
|---|---|---|---|---|---|
| `_65` | FemaleWhite01 | SE | `_73` | FemaleBlack01 | SE |
| `_66` | FemaleWhite02 | S | `_74` | FemaleBlack02 | S |
| `_67` | FemaleWhite03 | SE | `_75` | FemaleBlack03 | SE |
| `_68` | MaleWhite01 | SE | `_76` | MaleBlack01 | SE |
| `_69` | MaleWhite02 | S | `_77` | MaleBlack02 | S |
| `_70` | MaleWhite03 | SE | `_78` | MaleBlack03 | SE |

`_64` (white) and `_72` (black) are the **Mannequin Stand**, a low table block. Stand and mannequin go on the same
square, stand first. `_71` / `_79` have no texture. The movable items are `Mov_MannequinFemale` (sprite `_66`) and
`Mov_MannequinMale` (`_69`).

**How vanilla places them.**
- R3, display windows: 3 stands per window on the squares just inside the glass (x 8095, y 11487-11489 and
  11495-11497). Mannequins stand on the 1st and 3rd stand of each window: `_67` and `_65` female, `_70` and `_68`
  male. A Raised Plantbed (`vegetation_indoor_01_8`) closes each bay.
- R4: mannequins stand on the floor without a stand. One is by the shelves (`_68`, 5460,9509) and one at the
  entrance (`_70`, 5460,9521).
- R1 tailor: an empty stand `_64`.

**Clothes.** The outfit is chosen when the mannequin is created, in this order:
1. Sprite: the script and facing above.
2. A `Mannequin` zone in objects.lua covering the square. Its keys are `Direction` (N/S/E/W), `Script`, `Outfit`,
   `Female`, `Skin` and `Pose`.
3. If there is still no outfit, `OutfitManager.GetRandomNonProfessionalOutfit(female)`. The outfit `none` means
   naked; any other name is dressed by name.

The vanilla map has 133 Mannequin zones: 117 scarecrows with `Script = MannequinScarecrow01`, 3 skeletons and 12
with `Direction` only. None sets `Outfit`, so every shop mannequin on the map wears a random civilian outfit.

**Dressing them for a shop theme** (vanilla only). Pick one of these:
- A Mannequin zone with `Outfit`, or with `Script` for the ready-made ones. The Lua call is
  `getWorld():registerMannequinZone(name, "Mannequin", x, y, z, w, h, {Direction="S", Outfit="Hunter"})`; vanilla
  uses it in `metazoneHandler.lua`. Unverified: whether a mod can register the zone before the chunk first loads.
- At runtime, with calls seen in vanilla Lua: `IsoMannequin.new(getCell(), sq, getSprite("location_shop_mall_01_68"))`,
  `obj:setMannequinScriptName("MaleWhite01")`, `mannequin:wearItem(item, character)` and `getWornItems()`. Not checked
  in this research: how a spawned mannequin is added to the square and synced in multiplayer.

Ready-made mannequin scripts (`media/scripts/generated/mannequins.txt`):
- `MannequinSWAT`: outfit Police_SWAT.
- `FemaleLeather` / `MaleLeather`: outfit MannequinLeather.
- `MannequinScarecrow01`: Scarecrow. `MannequinScarecrow03`: CostumeScarecrow. `MannequinScarecrow02`: naked.
- `MannequinSkeleton01`.
- Costume scripts, each wearing the matching costume outfit: BloodFirst, Chunk, CommandoIan, CommandoJohn,
  Frogman, GrimeyRick, Setup, TheGeneral, UppermostFirearm, Walter, Wizard.

Outfit names that exist in `clothing.xml`, by SafeTown stall. F/M is the gender the outfit exists for; a female
mannequin needs an F outfit.

| stall | outfits |
|---|---|
| Guns | Hunter (M), Police_SWAT (FM; or script MannequinSWAT), PrivateMilitia (FM) |
| Gear | Survivalist (FM), ArmyCamoGreen (FM), Backpacker (FM), Camper (FM) |
| Hardware | ConstructionWorker (M), MetalWorker (M), Foreman (M), Woodcut (M) |
| Food | Chef (FM), Farmer (FM), Fisherman (M) |
| Clothes | Classy (FM), DressNormal (F), Generic01 (FM), Tourist (FM), MannequinLeather (FM) |
| Services | Doctor (FM), Nurse (FM), Pharmacist (FM), Mechanic (M), Trucker (FM) |
| Garden | script MannequinScarecrow01 or 03 (scarecrow) |

## 4. How vanilla composes these places (numbers)

1. **Shop module = 6 squares of facade** (R1): 4 storefront squares (glass, glass, door, glass, or glass, door,
   glass, glass) plus a 2-square brick pier between units, and 1 pier at each end. Sales rooms are 6 x 8 to 6 x 13,
   with 2x2-6x7 back rooms (storage, bathroom, break room), 15 deep in total. Larger shops are 10 x 11 (R2),
   14 x 13 (R3) and 13 x 22 (R4).
2. **Facade stack** (R1): pier wall + trim + 1 wall lamp per unit on its west pier; an awning on every facade square
   at z0; at z1 a low parapet wall over the whole facade and a 4-square S-facing sign over the 4 storefront squares.
   Extras sit on pier squares (mailbox, pay phones) or by the door (Open sign).
3. **Sidewalk.** R1 has 2 rows, the outer one carrying the curb. R2 has a 3-deep covered porch: brick columns every
   10 squares at the unit walls, 1-2 park benches per unit, newspaper boxes, a pay phone, a bin and a sale sign.
4. **Parking.** Stalls are 3 wide x 5 deep (the ParkingStall zone) with one line per stall boundary, so a line every
   3 squares. Wheel stops sit on the nose row or column of every stall.
   - R1: front row nose-in against the sidewalk curb, an 8-wide aisle, then a back row: 5 + 8 + 5 = 18 deep.
   - R2: 5-wide aisle, then one row: 5 + 5 = 10 deep.
   - R6: head-to-head rows, 5 + 5, with the wheel stops on the 2 middle rows.
5. **Light.** Cobra-head street lamps on the lot edge every 18-33 squares, head over the lot; R2 puts a pair in the
   grass strip, one head toward the lot and one toward the road. The facade has 1 wall lamp per 6 squares.
6. **Interiors** (R3, R4, R2).
   - Shelving runs along the long axis in rows 2 squares apart: 1x4 Long Shelves or gondolas, 1x2 Large Shop
     Shelves, clothes racks.
   - Tall wall units stand on the back wall facing in. The counter with register is next to the door.
   - Mannequins stand in the display windows (R3) or at the entrance (R4).
   - The gun store (R2) has a 3x4 glass-counter island with gun racks on the walls behind glass counters.
7. **Garden** (R7).
   - Raised beds are 2-3 deep x 5-9 long, separated by 1-2-wide stone paths, with a 4-wide paved strip for 2
     tables and a bench.
   - Composters and a rain barrel stand by the shed; the pump with boulders is in the middle of the bed area.
   - A metal fence runs 1 square outside the outer beds, with a double gate at the main path.

## 5. Sprite cheat-sheet

### Storefront (one family, as R1)

| element | sprites | notes |
|---|---|---|
| Brick pier wall `walls_exterior_house_02_*` | W 48 / N 49 / NW corner 50 / SE post 51 | tan brick. Also use it for the side and back walls |
| Pier trim `walls_detailing_01_*` | attW 88 / attN 89; 90 at the SE end | overlay on the pier wall |
| Storefront glass `walls_commercial_01_*` | WindowW 16 / WindowN 17; NW corner 18 (glass on both sides); SE post 19 | full-height glass in a dark frame |
| Door frame `walls_commercial_01_*` | DoorWallW 26 / DoorWallN 27 | same family as the glass |
| Glass door `fixtures_doors_01_*` | doorW 48 / doorN 49 | on the door-frame square |
| Alternative glass, frameless (R2 pharmacy) `walls_commercial_01_*` | WindowW 96 / N 97 / NW 98 / SE 99; door frames W 106 / N 107 | other styles on `renders/refs/sheets/walls_commercial_01.png`: 0/1, 32/33, 40/41, 64/65, 112/113 |
| Double glass door (R2) | N frames `fixtures_doors_frames_01_30` (left) + `31` (right) with doors `fixtures_doors_02_41` + `45`. Other N frame pairs: 26/27, 34/35, 38/39. W doors: `fixtures_doors_02_40` / `44` | |
| Awning `roofs_03_*` | attN 38 / attW 39 | one per facade square at z0 |
| Parapet at z1 `walls_exterior_house_low_01_*` | W 80 / N 81 / NW 82 / SE 83 | over the facade row; the sign hangs on it |
| Wall lamp `lighting_outdoor_01_*` | Fancy: N 39 / E 35 / S 34 / W 38. Modern: N 36 / E 33 / S 32 / W 37. Round: N 28 / E 25 / S 24 / W 29. Antique: N 30 / E 27 / S 26 / W 31 | 1 per unit, on a pier |
| Neon Open sign `lighting_outdoor_01_*` | N 46 / E 43 / S 42 / W 47 | on a glass square next to the door (attN) |
| Unit divider | interior wall, or the pier family's W 48 | |

### Shop signs

Every brand on `location_shop_mall_signs_01` has a 4x1 S-facing version (attN) and a 1x4 E-facing version (attW).
The E version uses the suffixes just below the S set, with the highest at +0,0. For example, Fashion Belle is
S 132@+0,0 133@+1,0 134@+2,0 135@+3,0 and E 131@+0,0 130@+0,1 129@+0,2 128@+0,3. Place the sign at z1 on the facade
row, over the storefront squares.

| theme | S-facing 4x1 suffixes |
|---|---|
| clothes | Fashion Belle 132-135; BargnClothes 140-143 |
| shoes | Shoed for the Stars 76-79 |
| sewing / fabric | Awl Sew 84-87 |
| pharmacy | Pharmacy 108-111 |
| books | Book Naked 124-127 |
| gifts / toys | Callys Gifts 60-63; Hugo Plush 36-39; Toyz 118-119 (2x1) |
| food | Spiffos 44-47; McFudgingtons 68-71; Taco 20-23; Limon 28-31; Wok n Rolls 12-15; Sheba 100-103; Jolly Good 53-55 (3x1); Saucy 92-94 (3x1) |

Other vanilla signs seen in the references, all at z1 on the facade row:
- Greene's grocery `location_shop_greenes_01_` S 48-52 (5x1) or E 44@+0,0 43 42 41@+0,3.
- Pharmahug `signs_miscbrands_01_112-117` (6 cells).
- Barrel O' Gun `signs_one-off_06_112-117` + `120` (7 cells).
- E-Z-Go Banking `signs_one-off_06_118, 119, 109, 110, 111`.
- Jamieton Army Surplus `signs_one-off_04_352-357` (6 cells, attN).
- R1 business signs `signs_one-off_09_48-83` (4 cells each).

Small signs: Sale sign `location_shop_generic_01_` E 70 / S 71 (floor standing), 99 Cent Sale
`location_shop_greenes_01_45` (E), exit sign `lighting_indoor_01_` E 24 / S 25.

### Shop interiors

| object | sprites | notes |
|---|---|---|
| Wooden Counter `fixtures_counters_01_*` | N 9 / E 11 / S 13 / W 15; corner N 8 / E 10 / S 12 / W 14 | |
| Birchwood Counter | N 41 / E 43 / S 45 / W 47; corner N 40 / E 42 / S 44 / W 46 | R3 |
| Oak Counter | N 49 / E 51 / S 53 / W 55 | R2 grocery |
| Cash Register `location_shop_accessories_01_*` | N 2 / E 0 / S 1 / W 3; black N 22 / E 20 / S 21 / W 23 | on a counter square (IsTableTop) |
| Glass Display Counter `location_shop_generic_01_*` | N 101 / E 103 / S 97 / W 99; corner N 100 / E 102 / S 96 / W 98 | R2 gun island, R4 gun counter |
| Gun shelves `location_shop_generic_01_*` | E 111 / S 110 | R2 puts them on the display-counter square against the wall |
| Rounded Glass Display (bakery case) | N 114@+0,0 115@+1,0; E 33@+0,0 32@+0,1; S 34@+0,0 35@+1,0; W 113@+0,0 112@+0,1 | |
| Large Shop Shelves | N 76@+0,0 77@+1,0; E 75@+0,0 74@+0,1; S 72@+0,0 73@+1,0; W 79@+0,0 78@+0,1 | general shop |
| Beige Wall Shop Shelves | N 29 / E 31 / S 30 / W 28 | tall, against a wall |
| Wooden Shop Shelves (low) | N 118 / E 63 / S 62 / W 119 | |
| Beige Rack Shop Shelves (gondola) | E 15@+0,0 14@+0,1 13@+0,2 12@+0,3; S 8@+0,0 9@+1,0 10@+2,0 11@+3,0 | R4 rows, 2 apart |
| Generic Cooled Shelves (fridge) | S 64 / 65 / 66; E 67 / 68 / 69 | grocery |
| Grocery produce stand `location_shop_greenes_01_*` | N 27 / E 25 / S 24 / W 26; trapezoid counter N 31 / E 29 / S 28 / W 30 | R2 |
| Long Shelves (clothing) `location_shop_generic_01_*` | E 47@+0,0 46@+0,1 45@+0,2 44@+0,3; S 40@+0,0 41@+1,0 42@+2,0 43@+3,0 | R3, 3 parallel rows |
| Large Clothes Rack | E 37@+0,0 36@+0,1; S 38@+0,0 39@+1,0 | R3, R4 |
| Small Clothes Rack | E 49@+0,0 48@+0,1; S 50@+0,0 51@+1,0 | |
| Clothes Stand | 52, single tile | |
| Clothing Shop Shelves (tall, wall) | E 53 / S 54 | |
| Open Wardrobe | E 58@+0,0 57@+0,1 56@+0,2; S 59@+0,0 60@+1,0 61@+2,0 | |
| Tall Mirror `walls_decoration_01_*` | N 27 / E 8 / S 9 / W 26 | wall object, R3 |
| Mannequin + stand | see section 3 | |
| Large Metal Shelves `furniture_shelving_01_*` | E 25@+0,0 24@+0,1; S 26@+0,0 27@+1,0 | R5 tools, R4 |
| Metal Wall Shelves | N 31 / E 29 / S 28 / W 30 | |
| Wood Top Workbench `location_business_machinery_01_*` | N 20@+0,0 21@+1,0; E 19@+0,0 18@+0,1; S 16@+0,0 17@+1,0; W 23@+0,0 22@+0,1 | R5 |
| Red Mobile Tool Cabinet | N 34 / E 33 / S 32 / W 35 | R5 |
| Propane BBQ `appliances_cooking_01_*` | N 46 / E 45 / S 44 / W 47; charcoal BBQ 35 | R5 display |
| Military Locker `location_military_generic_01_*` | N 30 / E 23 / S 22 / W 31 | R4 |
| Green Wall Locker `furniture_storage_02_*` | N 10 / E 9 / S 8 / W 11 | R4 |
| Military Crate `location_military_generic_01_*` | 0, 1, 2, 8, 10, no facing; R4 stacks two on one square (0 + 2, 8 + 10) | |
| Blue Tent (display) `camping_04_*` | S 48-51@row 0, 52-55@row 1 (4x2); other facings in sprites.md (Blue = Yellow + 32) | R4 near the door |
| Mounted Deer Trophy `camping_01_*` | N 21 / E 17 / S 18 / W 22 | R5, R2 gun store |
| Large Drying Rack `crafted_05_*` | E 86@+0,0 87@+1,0 84@+0,1 85@+1,1; S 81@+0,0 83@+1,0 80@+0,1 82@+1,1 | R5 hunting |
| Brick Mall Bench `location_shop_mall_01_*` | N 38@+0,0 39@+1,0; E 33@+0,0 32@+0,1; S 34@+0,0 35@+1,0; W 37@+0,0 36@+0,1 | |
| Raised Plantbed `vegetation_indoor_01_8` | single tile | display window ends (R3) |

Shop floors seen:
- Clothes: Brown Carpet `floors_interior_carpet_01_3`.
- Army surplus: Brown Tiles `floors_interior_tilesandwood_01_31`.
- Pharmacy / bank: White Tiles `_11`, Grey Diagonal Tiles `_14`.
- Mall tile: `location_shop_mall_01_22` (grey) / `_23` (white).

### Parking lot

| element | sprites | notes |
|---|---|---|
| Asphalt | `blends_street_01_96`, `101`, `102`, `103` mixed at random | R1, R2. Worn lot: `blends_street_01_21`, `32`, `37`, `38`, `39` (R6) |
| Stall line, faded white `street_trafficlines_01_*` | on the W edge 0 / N edge 2 / E edge 4 / S edge 6; corners 1 (W+N), 3 (N+E), 5 (E+S), 7 (S+W) | bright white = +8 (8-15), faded yellow 16-23, bright yellow 24-31, crosswalk 32-34, triangles 35-38, arrows 40-49. Contact sheet: `renders/refs/sheets/street_trafficlines_01.png` |
| Stall lines, how | stalls facing N/S: line `_0` on every square of the stall's west column, 4-5 rows. Stalls facing E/W: `_2` on the stall's first row (or `_6` on its last row), 5 columns | the last stall is closed by the curb or by one more line |
| Handicap hatch | `street_trafficlines_curb_white_faded_11`, `12`, `13` + `street_trafficlines_01_4` | R1 |
| **Wheel stop** `street_decoration_01_*` | 3 tiles across the stall on its nose row or column. Nose N (first row): 32@+0 33@+1 34@+2 along x. Nose S (last row): 40 41 42. Nose W (first column): 37@+0,0 36@+0,1 35@+0,2. Nose E (last column): 45@+0,0 44@+0,1 43@+0,2 | no tiledef name; 34 clusters of 32-34 within 3000 squares of Rosewood. Rendered in `recipe_check.png` |
| Street lamp | z0 pole `lighting_outdoor_01_16` + z1 head: arm N 8 / E 9 / S 10 / W 11 | point the head over the lot. Two-level object: place both |
| Parking-lot light | z0 black pole `lighting_outdoor_01_17` + z1 double box head 18 / 19 | about 280 within 4000 squares of Rosewood |
| Other post lamps (single tile, z0) | `lighting_outdoor_01_` 0, 1 (globe), 2, 3 (antique), 5, 6 / 7 (double antique) | `_2` stands alone at the R2 lot corner; look at `renders/refs/sheets/lighting_outdoor_01.png` |
| Curb | `street_curbs_01_8` along a row (R1 sidewalk-to-lot edge), `_11` along a column, `_10` at the lot end (R2); ends and corners `_0`, `_2`, `_4`, `_6`, `_9`, `_48`, `_49`, `_51`, `_61` | copy from the reference; sheet `renders/refs/sheets/street_curbs_01.png` |
| Sidewalk | `floors_exterior_tilesandstone_01_4` (R1), `_3` (R2 porch) | |
| Visitor Parking sign `location_community_police_01_*` | E only: 51@+0,0 50@+0,1 | |
| Stop sign `street_decoration_01_*` | N 2 / E 1 / S 0 / W 3 | |
| Parking meter | N 6 / E 5 / S 4 / W 7 | R3 sidewalk |
| Concrete road block | hopN 28 / hopW 29 | R2 lot edge |
| Barrier Post (boom gate) `street_decoration_01_*` | N 59@+0,0 58@+0,1 57@+0,2 56@+0,3; E 64@+0,0 65@+1,0 66@+2,0 67@+3,0; S 71@+0,0 70@+0,1 69@+0,2 68@+0,3; W 60@+0,0 61@+1,0 62@+2,0 63@+3,0 | not in the refs; a lot entrance gate |
| Storm drain / manhole | `street_decoration_01_14` grate (R2), `13`, `30`, `31`; manhole `15` | |
| Railing on the lot edge | `construction_01_35` / `36` (WallW, low, hoppable) | R6 alley side |
| Shopping cart | none: no cart tile exists in vanilla tiles | |

### Street furniture and bins

| object | sprites | notes |
|---|---|---|
| Park Bench `furniture_seating_outdoor_01_*` | N 4@+0,0 5@+1,0; E 3@+0,0 2@+0,1; S 0@+0,0 1@+1,0; W 7@+0,0 6@+0,1 | R2 porch, R7 |
| Public Garbage Bin `trashcontainers_01_21` | single | R2 |
| Green Garbage Bin 17, Recycle Bin 16, Round Bin 20, Grey Bin S 18 / E 19 | | |
| Orange Dumpster `trashcontainers_01_*` | E 13@+0,0 12@+0,1; S 14@+0,0 15@+1,0 | behind the shops (R1, R6) |
| Public Mail Box `street_decoration_01_*` | N 10 / E 9 / S 8 / W 11 | R1 pier square |
| Pay Phones | N 47 / E 38 / S 39 / W 46 | R1, R2 |
| Newspaper boxes | `street_decoration_01_80` to `95` (containers) | R2 porch |
| Large Simple Table `furniture_tables_high_01_*` | E 55@+0,0 54@+0,1; S 52@+0,0 53@+1,0 | R7 |

### Garden (R7)

| element | sprites | notes |
|---|---|---|
| Bed soil | `blends_natural_01_80`, `85`, `86`, `87` (solid dirt floor), mixed | transitions 81-84, 88-91 |
| Bed frame planks `location_community_park_01_*` | 28 = plank on the square's S edge, 29 = on its E edge, 24 = SE corner (S + E), 25 = corner post, 26 = E-edge end, 27 = S-edge end | floor-attached, no properties |
| Frame recipe for a bed x1..x2, y1..y2 | row y1-1: 25 at x1-1, 28 on x1..x2-1, 27 at x2. Column x1-1: 29 on y1..y2-1, 26 at y2. Row y2: 28 on x1..x2-1, 24 at x2. Column x2: 29 on y1..y2-1 | derived from R7 and rendered in `recipe_check.png` |
| Crops `vegetation_farming_01_*` (8 growth stages each) | Cabbage 16-23, Broccoli 24-31, Carrots 32-39, Potatoes 40-47, Radish 48-55, Strawberry 56-63, Tomato 64-71, Corn 72-79, Soybeans 80-87, Kale 88-95, Sweet Potato 96-103, Peas 104-111, Wheat 112-119, Onion 120-127, Garlic 128-135 | R7 uses Potatoes 44-46, Tomato 69-71, Soybeans 84-86, Kale 94 |
| Crops `vegetation_farming_01b_*` | Barley 0-7, Flax 8-15, Hemp 16-23, Hops 24-31, Rye 32-39, Sugar Beet 40-47, Sunflower 48-55, Tobacco 56-63, Bell Pepper 64-71, Cauliflower 72-79, Cucumber 80-87, Pumpkin 88-95, Turnip 96-103, Zucchini 104-111, Lettuce 112-119, Spinach 120-127, Watermelon 128-135 | |
| Herbs `vegetation_farming_02_*` | Jalapeno 75 / 76, Comfrey 107 / 108, Black Sage 116, Common Mallow 122-125 | R7 border beds |
| Plowed plot | `vegetation_farming_01_1` | the tile farmingPlot.lua uses |
| Composter | `carpentry_02_116` / `117` | IsoCompost |
| Rain Collector Barrel | `carpentry_02_126` | |
| Water pump | `camping_01_64`, with `boulders_4` + `boulders_10` around it | waterAmount 999999: an unlimited water source |
| Green metal fence `fencing_01_*` | N 48 / 49, W 50 / 51 (alternate), NW corner 52, post 53 | high, can't climb |
| Double gate (metal) `fixtures_doors_fences_01_*` | N 66 (left) + 67 (right); W 65 + 64 | DoorWallN / DoorWallW with DoubleDoor 1-4 |
| Fence gate (single door) | doorN 129 / doorW 128 | |
| Path | `floors_exterior_tilesandstone_01_0` | |

## 6. Gaps and notes

- A mannequin's clothes cannot be chosen by sprite. Dressing one for a theme needs a Mannequin zone (`Outfit` or
  `Script`) or a Lua spawn with `wearItem` (section 3).
- No shopping-cart tile, and no wheel-stop tiledef name: the wheel stops are `street_decoration_01_32-37` /
  `40-45`, which have no properties.
- Many shop signs (`signs_one-off_*`, `signs_miscbrands_*`) have no Facing or SpriteGridPos, so `catalog.py variants`
  treats them as single tiles. Their cells here come from the map, in left-to-right order.
- The renderer and these references show the map only: vehicles, zombies, loot and the game's own groundcover
  plants are not drawn.

## 7. Regenerate the renders

```
python mapref.py --rect 7962,11326,8030,11380 -o renders/refs/rosewood_strip.json
python render.py renders/refs/rosewood_strip.json -o renders/refs/rosewood_strip_overview.png --scale 0.35 --grid 10
python render.py renders/refs/rosewood_strip.json -o renders/refs/rosewood_strip_front.png --bounds 7974,11343,8014,11362 --scale 0.6 --grid 5 --no-zones --no-labels
python render.py renders/refs/rosewood_strip.json -o renders/refs/rosewood_strip_inside.png --bounds 7974,11334,8014,11354 --scale 0.55 --z 0 --walls cut --no-zones
python mapref.py --rect 392,9846,452,9897 -o renders/refs/ekron_strip.json
python render.py renders/refs/ekron_strip.json -o renders/refs/ekron_strip_front.png --bounds 398,9866,424,9890 --scale 0.6 --grid 5 --no-labels --no-zones
python render.py renders/refs/ekron_strip.json -o renders/refs/ekron_strip_inside.png --bounds 398,9856,442,9874 --scale 0.45 --grid 5 --z 0 --walls cut --no-zones
python mapref.py --rect 8074,11478,8106,11506 -o renders/refs/rosewood_fashion.json
python render.py renders/refs/rosewood_fashion.json -o renders/refs/rosewood_fashion_inside.png --bounds 8080,11484,8100,11502 --scale 0.7 --grid 5 --z 0 --walls cut --no-zones
python mapref.py --rect 5444,9494,5480,9530 -o renders/refs/armysurplus_rural.json
python render.py renders/refs/armysurplus_rural.json -o renders/refs/armysurplus_rural_inside.png --bounds 5454,9498,5474,9526 --scale 0.6 --grid 5 --z 0 --walls cut --no-zones
python mapref.py --rect 8108,11404,8160,11440 -o renders/refs/rosewood_hardware.json
python render.py renders/refs/rosewood_hardware.json -o renders/refs/rosewood_hardware_inside.png --bounds 8114,11406,8140,11432 --scale 0.55 --grid 5 --z 0 --walls cut --no-zones
python mapref.py --rect 8140,11596,8180,11650 -o renders/refs/rosewood_lot.json
python render.py renders/refs/rosewood_lot.json -o renders/refs/rosewood_lot_detail.png --bounds 8147,11605,8173,11631 --scale 0.6 --grid 5 --no-labels --no-zones
python mapref.py --rect 7448,11818,7490,11858 -o renders/refs/rosewood_prison_garden.json
python render.py renders/refs/rosewood_prison_garden.json -o renders/refs/rosewood_prison_garden_beds.png --bounds 7452,11822,7476,11846 --scale 0.6 --grid 5 --no-labels --no-zones
python catalog.py sheet street_decoration_01 -o renders/refs/sheets/street_decoration_01.png --scale 0.5 --cols 16
```

Each `_overview.png` is `render.py <json> -o <png> --scale 0.35 --grid 10` (R6 and R7 at 0.4).
