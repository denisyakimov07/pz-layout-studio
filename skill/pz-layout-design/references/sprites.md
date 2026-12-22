# Verified sprites (vanilla B42.23, Tiles2x packs)

Every name below was checked with `catalog.py variants` / `info` against the game's `.tiles` and packs, and the
facings on the rendered variants sheets. Notation: `N 37 / E 38 / S 36 / W 39` = sprite suffix of the rotation that
faces north / east / south / west. Multi-tile: `E: 15@+0,0 14@+1,0 12@+0,1 13@+1,1` = sprite suffix at offset
(dx, dy) from the object's NW square; `+0,0,+1` = one level up. Place every cell.

Facing = where the front looks (a chair's sitter, a locker's doors, a bed's foot end). Wall objects hang on the
wall opposite their facing: faces S -> north wall of its square, faces E -> west wall.

When you need something not listed: `catalog.py search <words>` -> `catalog.py variants <sprite> -o x.png` -> look.

## Shelter and sleeping

| object | sprites | notes |
|---|---|---|
| Yellow Tent `camping_04_*` | N 4x2: 24 25 26 27 @+0..3,0 / 28 29 30 31 @+0..3,1. E 2x4: 3@+0,0 7@+1,0 2@+0,1 6@+1,1 1@+0,2 5@+1,2 0@+0,3 4@+1,3. S 4x2: 16-19 @row 0, 20-23 @row 1. W 2x4: 11@+0,0 15@+1,0 10@+0,1 14@+1,1 9@+0,2 13@+1,2 8@+0,3 12@+1,3 | 8 cells. Blue = +32, Brown = +64, Green = +96 (same pattern). The tiledef Facing is not the door: the "E" tent opens at its south end |
| Red Plaid Sleeping Bag `camping_02_*` | N 0@+0,0 1@+1,0; E 3@+0,0 2@+0,1; S 4@+0,0 5@+1,0; W 7@+0,0 6@+0,1 | Blue = +8 |
| Large Medical Bed `location_community_medical_01_*` | N 19@+0,0 18@+0,1; E 22@+0,0 23@+1,0; S 17@+0,0 16@+0,1; W 20@+0,0 21@+1,0 | solid. Head against a wall, foot (Facing) into the room |
| Crafted Bed `carpentry_02_*` | E 72@+0,0 73@+1,0; S 75@+0,0 74@+0,1 | 2 rotations only |

## Tables and seats

| object | sprites | notes |
|---|---|---|
| Picnic Table `camping_01_*` | E 2x2: 15@+0,0 14@+1,0 12@+0,1 13@+1,1; S 2x2: 9@+0,0 11@+1,0 8@+0,1 10@+1,1 | 2 rotations; built-in benches, no chairs needed |
| Shoddy Large Table `carpentry_01_*` | S 24@+0,0 25@+1,0; E 27@+0,0 26@+0,1 | Mediocre 28-31, Exceptional 32-35 same pattern (S 32@+0,0 33@+1,0; E 35@+0,0 34@+0,1) |
| Makeshift Chair `carpentry_01_*` | N 37 / E 38 / S 36 / W 39 | single tile |
| Black Office Chair `furniture_seating_indoor_01_*` | N 51 / E 49 / S 50 / W 48 | for desks |
| Fancy Outdoors Bench `furniture_seating_outdoor_01_*` | N 12@+0,0 13@+1,0; E 9@+0,0 8@+0,1; S 11@+0,0 10@+1,0; W 15@+0,0 14@+0,1 | 2 cells |
| Log Bench `crafted_02_*` | E 57@+0,0 56@+0,1; S 58@+0,0 59@+1,0 | 2 cells, camp style |

## Storage, counters, shelves

| object | sprites | notes |
|---|---|---|
| Crude Tall Locker `crafted_05_*` | N 18 / E 17 / S 16 / W 19 | vanilla tiledef says 18 = S, 19 = E: wrong, corrected in the tool |
| Military Locker `location_military_generic_01_*` | N 30 / E 23 / S 22 / W 31 | back to a wall |
| Crude Metal Counter `crafted_05_*` | N 25 / E 27 / S 29 / W 31; corner piece N 24 / E 26 / S 28 / W 30 | low, table top |
| Metal Crate `constructedobjects_01_*` | N 44 / E 47 / S 46 / W 45 | low, table top |
| Military Crate `location_military_generic_01_0` .. `_5` | no facing | single tile each |
| Metal Drum `crafted_01_24` | no facing | barrel |
| Rain Collector Barrel `carpentry_02_52` | no facing | |
| Large Metal Shelves `furniture_shelving_01_*` | E 25@+0,0 24@+0,1; S 26@+0,0 27@+1,0 | 2 cells, solid |
| White Display Counter `location_shop_generic_01_*` | E 85@+0,0 84@+0,1 83@+0,2; S 80@+0,0 81@+1,0 82@+2,0 | 3 cells |
| Hardwood Wall Shelves `furniture_shelving_01_*` | N 4 / E 2 / S 1 / W 3 | wall object (attached): S on the north wall, E on the west wall |
| Beige Wall Shop Shelves `location_shop_generic_01_*` | N 29 / E 31 / S 30 / W 28 | wall object |
| Workbench `crafted_02_*` | S 0@+0,0 1@+1,0; E 3@+0,0 2@+0,1 | 2 cells |

## Walls, fences, defenses

| object | sprites | notes |
|---|---|---|
| Garage wall A `walls_garage_01_*` | 33 WallN, 32 WallW, 34 NW corner, 35 SE post; window 41 N / 40 W; door frame 43 N / 42 W | brown; corner 34 = 33 + 32 |
| Garage wall B `walls_garage_01_*` | 37 WallN, 36 WallW, 38 NW corner, 39 SE post; window 45 N / 44 W; door frame 47 N / 46 W | light grey; do not mix with the windows and door frames of A |
| Commercial window wall `walls_commercial_02_*` | 1 WindowN, 0 WindowW | |
| Tall fence `fencing_01_*` | 8, 9 WallN; 10, 11 WallW (TallHoppable) | blocks walking (climbable) |
| Low wooden fence `walls_exterior_wooden_01_*` | 57 N, 56 W, 58 NW corner; 61 N, 60 W, 62 NW | vaultable (Hoppable) |
| Low wire fence `fencing_01_*` | 24 N, 27 W, 28 NW corner | see-through, vaultable; generator pads |
| Sandbags `carpentry_02_*` | 13 north edge, 12 west edge, 14 / 15 NW corner (both edges) | low, vaultable |
| Military Barrier `fencing_01_*` | 96, 97, 100-103 (barricade), 98, 99 (empty) | free-standing, no facing |

## Light, power, comms

| object | sprites | notes |
|---|---|---|
| Lamp on Pillar `carpentry_02_*` | N 60 / E 62 / S 59 / W 61 | free-standing post lamp for paths and gates; generator-powered |
| Flood lights `lighting_outdoor_01_*` | E 48 / S 49 / W 50 / N 51 | lamps on a tripod, radius 24: gates, yards; generator-powered |
| Antique outdoor wall lamp `lighting_outdoor_01_*` | S 26 / E 27 / N 30 / W 31 (whole range 24-41) | wall object by Facing: S on the square's north wall, E on its west wall, N on the north wall of the square south of it, W on the west wall of the square east of it (`_28`/`_30` say attachedW but hang by Facing); radius 8 |
| Pink Wall Lamp `lighting_indoor_01_*` | N 19 / E 16 / S 17 / W 18 | wall object (attached) |
| Fluorescent ceiling tube (Alluminum Lamp) `lighting_indoor_03_*` | S (west-east): 16 +0,0 / 18 +1,0 / 17 +2,0; E (north-south): 20 +0,0 / 21 +0,1 / 19 +0,2 | 3 cells, each its own lamp (radius 8, cool white, neon hum); hangs at ceiling height, not solid: the indoor light for rooms, stalls, sheds, carports; generator-powered |
| Black hanging bar lamp `lighting_indoor_03_*` | S (west-east): 11 +0,0 / 13 +1,0 / 12 +2,0; E (north-south): 9 +0,0 / 10 +0,1 / 8 +0,2 | 3 cells, radius 12, warm; over a bar counter or a pool table |
| Grey Lamp `lighting_indoor_03_4` | - | NOT a ceiling pendant: a bare pole hanging from the ceiling, no shade or bulb in the art (reads as a stick); do not use |
| Street light `lighting_outdoor_01_3` | - | `streetlight` flag: NEVER lit by a generator (lint `light` warns). Same flag on the Blue Cross sign `location_community_medical_01_80/81` |
| Generator `appliances_misc_01_*` | Red: E 0 / S 1 / W 2 / N 3; Old: E 4 / S 5 / W 6 / N 7; Yellow: E 8 / S 9 / W 10 / N 11; Blue: S 12 / E 13 / N 14 / W 15 | NOT an entry: put it in `power.generators` (`item` + `facing`); the renderer picks the sprite |
| Satellite Dish `appliances_com_01_*` | S 20 / E 21 | wall object: S on a north wall, E on a west wall |

## Flags and signs

| object | sprites | notes |
|---|---|---|
| American Flag Pole `street_decoration_01_*` | 24@+0,0 (base) + 16@+0,0,+1 (flag, one level up, same x,y) | both cells, always |
| USA Flag banner `location_military_knox_01_*` | S 8@+0,0 9@+1,0 10@+2,0; E 13@+0,0 12@+0,1 11@+0,2 | wall object, 3 cells along a wall |
| Stars n Stripes Flag `walls_decoration_01_*` | S 16 / E 17 | wall object, single |
| Medical Sign `location_community_medical_01_*` | N 183 / E 54 / S 55 / W 182 | blank light box, no cross or text. For a clinic entrance use the Blue Cross Sign: S 80@+0,0 81@+1,0; E 83@+0,0 82@+0,1 (street light flag: no generator power) |
| Neon Open Sign `lighting_outdoor_01_*` | N 46 / E 43 / S 42 / W 47 | shops |
| Police Sign `location_community_police_01_*` | S 16@+0,0 17@+1,0 18@+2,0; E 21@+0,0 20@+0,1 19@+0,2 | HQ / guard post |

## Camp

| object | sprites | notes |
|---|---|---|
| Campfire `camping_01_*` | no facing | NOT an entry: put it in `power.campfires`. Vanilla sprites: 4 burning, 5 lit (the base under the fire; the renderer draws this one), 6 out |
| Log Stack `camping_01_*` | 6 logs: E 24@+0,0 25@+1,0 (or 26/27); S 37@+0,0 36@+0,1 (or 39/38). 5 logs: E 28/29, 30/31, 40/41; S 33/32, 35/34, 43/42 | 2 cells each |

## Floors

| sprite | look |
|---|---|
| `blends_street_01_86` | grey paving, used for the SafeTown yard |
| `blends_natural_01_23` | grass base (SafeTown importer) |
| `floors_exterior_street_01_0` .. | street / sidewalk tiles (check the sheet) |
| `floors_exterior_street_01_1` | concrete slab: generator pads |
