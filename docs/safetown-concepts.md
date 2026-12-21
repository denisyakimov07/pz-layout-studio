# SafeTown safe-zone redesign: zoning concepts

Stage: **schematic zoning only, not furnishing**. There are three concepts. The owner picks one, then the picked one
gets a detailed layout (every wall, door, window, counter and lamp, plus the export to the mod).

| file | what |
|---|---|
| `layouts/safetown/concepts/build_concepts.py` | generator: writes the three JSON files and lints them |
| `layouts/safetown/concepts/concept_a_castrum.json` | A: Castrum 40, the current walls with a cross plan inside |
| `layouts/safetown/concepts/concept_b_square.json` | B: Town square 44, a palisade with a market square and a motor pool |
| `layouts/safetown/concepts/concept_c_mainstreet.json` | C: Main street 64x22, a linear strip along the road |

Each JSON also carries two extra keys that the renderer ignores:

- `mod_anchors`: every mod anchor with x, y, z, plus the facing for shop counters (a name -> position map; not the
  layout `anchors[]` list that `lint.py` checks for reach, see docs/layout.md).
- `mod_config`: the proposed `SafeTown_Config.lua` values.

These two keys are the input for the later export to the mod.

```bat
.venv\Scripts\python layouts\safetown\concepts\build_concepts.py --anchors
.venv\Scripts\python render.py layouts\safetown\concepts\concept_a_castrum.json -o renders\concept_a_overview.png --bounds 7986,11772,8058,11830 --scale 0.35 --grid 10 --walls cut
.venv\Scripts\python render.py layouts\safetown\concepts\concept_b_square.json -o renders\concept_b_overview.png --bounds 7986,11772,8052,11834 --scale 0.35 --grid 10 --walls cut
.venv\Scripts\python render.py layouts\safetown\concepts\concept_c_mainstreet.json -o renders\concept_c_overview.png --bounds 7980,11772,8058,11810 --scale 0.35 --grid 10 --walls cut
```

Add `--no-zones --no-labels` (without `--walls cut`) to get the "in-game" look. The renders are gitignored because
they contain game art.

## 1. The site (read from the game's map files)

The outpost sits south of Rosewood, at interior 8000-8039 x 11782-11821 in 0.9.11. I decoded the B42 map files for
the two cells under it: `world_31_45` and `world_31_46` in the `Muldraugh, KY` map folder.

- `.lotheader`: `LOTH`, version 1, the tile-name table, then the cell size and the levels.
- `.lotpack`: `LOTP`, version 1, 1024 chunk offsets (index = chunkX * 32 + chunkY). Each chunk holds, per level
  0..6 and per square, a count, a room id and then the tile indices. A count of -1 means skip.

All 1023 chunks decoded consistently. The decoder is a scratch script and is not in this repo. Every concept draws
this ground as fills, so each render shows the real surroundings:

| feature | squares |
|---|---|
| E-W asphalt street (`blends_street_01_87`) | y 11774-11779, x 7932-8110 |
| grass verge | y 11780-11781 |
| wire farm fence (`fencing_01_21` / `_17` with post) | row 11782, x 7942-8097, also column 7942. **Same line as the north wall** |
| grass margin, then a plowed corn field | 11782-11786, then the field: crop rows on odd x 7951-8049, dense crops x 8055-8097 |
| grass strip / farm track | x 8051-8054 / y 11828-11833 |
| Rosewood police station (across the road) | 8042-8090 x 11722-11762 |
| trailer park (across the road) | 7987-8012 x 11741-11759 |
| N-S asphalt lane into Rosewood | x 8029-8034, north of the street |
| small tree patch | about 7993-7997 x 11780-11787 (one tree at about 7994,11781) |

The field has no buildings. A "reuse real Rosewood buildings" concept would mean moving the safe zone north across
the road, onto the police station and the trailers. That puts police loot inside a no-PvP zone, puts the gate on
another road and means re-placing every anchor, so I rejected it. Concept C is a linear "main street" plan instead.

Assumptions not checked in game:

- Vegetation is drawn as decoded. I did not check whether the 0.9.11 builder removed the corn and the farm fence under
  its walls.
- Wherever the farm fence on row 11782 meets a north wall, the export must delete that fence segment. Otherwise one
  edge gets a wire fence and a wall at the same time.

## 2. What was wrong with 0.9.12 (`layouts/safetown_plus.json`)

Rendered as `before_0912_overview.png`:

- An 85x43 walled slab of asphalt that is mostly empty.
- The content is pushed against the west wall, and the HQ sits in a corner far from the gate.
- Flags float, tables are half-placed (multi-tile objects missing their second tile), and counters, desks and lockers
  face the wrong way.
- The shops face walls instead of a walkway.

One root cause is in the mod, not in the layout. `Shops.dressCounter` places a fixed `COUNTERS` sprite per shop id,
so a counter's facing cannot follow the stall it stands in.

## 3. Rules every concept follows

- **Anchors use the mod's own formulas.**
  - Gate gap: `gateStart = floor((S - GateWidth) / 2)` on the north wall.
  - Gate posts: g1 = (ox+gateStart-1, oy+1), g2 = (ox+gateEnd+1, oy+1).
  - Towers: 3x3 decks at z1 on the corners. Tower posts are the deck centres.
  - Patrol loop: 4 tiles outside the walls.
  - Spawn: the yard centre (ox+floor(S/2), oy+floor(S/2)), plus ±2 on x and +2 on y.
  - Incinerator stand: the neighbouring square toward the centre.
- **18 shops in 6 themed stalls of 3 counters.** Each stall is a 3-deep wooden booth with its counters on the lane
  side, facing the lane, and stock at the back:

  | stall | shops |
  |---|---|
  | Guns | 1 Firearms, 6 Ammo, 7 Gun parts |
  | Gear | 8 Melee, 14 Armor, 5 Bags |
  | Hardware | 4 Tools, 10 Building, 11 Electronics |
  | Food | 3 Food, 9 Drinks + kitchen, 15 Farm / fish / camp |
  | Clothes | 12 Clothing, 13 Shoes + hats, 18 Household |
  | Services | 2 Medical, 16 Books, 17 Vehicle parts |

  The counter tile is the shop's `crate` position.
- Walkways are at least 2 tiles wide (main lanes 5). Every shop faces a walkable lane or square.
- The gate is on the road side (north). The worker path from the gate to the incinerator never crosses the market.
- No empty slab: every zone has a job and 2-3 hero props for scale.
- Walls are real wall pieces on the correct edge. Buildings are wall outlines with doors and windows, plus a floor fill.
- Multi-tile objects (benches, beds, bunks, tents, picnic tables, flagpoles) are placed whole, with every
  `SpriteGridPos` cell.
- The lint at the end of `build_concepts.py` checks sprites, wall edges, facings, multi-tile objects and two blocking
  objects on one square. All three concepts lint clean, with 0 missing sprites.

## 4. Concept A: Castrum 40 (current walls, cross plan)

![A](../renders/concept_a_overview.png) (local render)

**Footprint:** interior 40x40 at 8000-8039 x 11782-11821. This is exactly the 0.9.11 geometry: the metal walls, the
four towers, the 3-wide gate at 8018-8020, the patrol loop and the spawn at 8020,11802 all stay as they are. A car park
sits outside the east wall.

**Plan:** the gate opens into a 3-deep gate court. A 5-wide market lane (6 stalls) runs south to a concrete plaza with
the spawn, benches and flags. The HQ closes the plaza to the south. A cross street (y 11801-11803) and two side alleys
lead to the four quarters.

| zone | squares | size |
|---|---|---|
| Gate court | 8001-8038 x 11783-11785 | 38x3 |
| Market lane, 6 stalls x 3 shops (lane 8017-8021) | 8014-8024 x 11786-11798 | 11x13 |
| Plaza + spawn | 8014-8026 x 11800-11808 | 13x9 |
| Clinic (3 beds) | 8003-8010 x 11786-11791 | 8x6 |
| Bar "Last Stop" + porch | 8002-8010 x 11792-11800 | 9x9 |
| Service yard (chain fence, incinerator) | 8028-8037 x 11786-11791 | 10x6 |
| Caravan rest (2 tents, campfire) | 8028-8037 x 11793-11800 | 10x8 |
| Barracks (bunks, lockers) | 8003-8010 x 11805-11814 | 8x10 |
| HQ + lockers terminal | 8014-8026 x 11809-11815 | 13x7 |
| Workshop + garden | 8029-8036 x 11805-11815 | 8x11 |
| Car park (outside the east wall) | 8045-8056 x 11780-11791 | 12x12 |

**Mod function to place:**

| function | place |
|---|---|
| gate / g1 / g2 | 8018-8020 / 8017,11783 / 8021,11783 |
| towers t1-t4 (z1) | 7999,11781 / 8040,11781 / 7999,11822 / 8040,11822 |
| patrol loop | 7996,11778 - 8043,11825 (4 waypoints, as now) |
| spawn | 8020,11802 (+ 8018,11802 / 8022,11802 / 8020,11804) |
| shops: counters at x 8016 facing E | 1, 6, 7 at y 11787-89; 8, 14, 5 at y 11791-93; 4, 10, 11 at y 11795-97 |
| shops: counters at x 8022 facing W | 3, 9, 15 at y 11787-89; 12, 13, 18 at y 11791-93; 2, 16, 17 at y 11795-97 |
| lockers terminal | 8020,11811, facing N toward the HQ door at 8020,11809 |
| incinerator / stand | 8035,11788 / 8034,11788 (inside the service yard) |
| worker home w1 / w2 | 8030,11789 / 8031,11789 |
| worker path | gate, then east along the gate court, then the service yard gap at 8029-8030 (about 11 tiles) |
| lights (lamp posts) | 8016,11784; 8022,11784; 8014,11800; 8026,11800; 8045,11785 |

**Pros:**

- The least migration: no wall, tower, gate, patrol or spawn change.
- Compact. Gate to spawn is 20 tiles and gate to lockers is 29. Every shop is 8-18 tiles from the gate.
- A clear cross plan that reads at a glance.
- The incinerator moves inside, next to the worker home, so workers stay off the market.

**Cons:**

- Every tile of 40x40 is used, so there is no room to grow.
- The bar and the clinic are small.
- Cars stay outside the walls. The car park is inside the safe-zone rectangle but outside the patrol loop.
- The 3-wide gate stays a foot gate.

**Config changes** (`mod_config` in the JSON):

- Unchanged: `OutpostX/Y/Size/GateWidth`.
- `ZoneX2` 8055 -> 8058, so the zone covers the car park.
- `IncineratorX/Y` 8047,11808 -> 8035,11788.
- `WorkerHomeX/Y` 8024,11810 -> 8030,11789.
- `LockerX/Y` 8014,11812 -> 8020,11811.
- `GuardCount` 4 -> 6 to man g1 and g2.
- Live config: `shops[].crate` = the 18 counter squares above; `lights.points` = the lamps;
  `workers.home` / `workers.incinerator` as above.
  (The detailed layout B, `layouts/safetown/b/`, drops `lights.points`: its lamps are vanilla lamps powered by the
  four generators of its `power` section, see [game-bridge.md](game-bridge.md).)

**Migration** (one-time removal of objects the 0.9.11 builder placed):

- The interior sandbag covers at x 8004 and x 8036, y 11788-11790, collide with the clinic and the service yard.
- The old crate rows at 8018-8030,11808 and 8026-8030,11812 collide with the plaza and the HQ.
- The v0.9.9 yard builder (bar, caravan, stalls) must be switched off, because this layout replaces it.

## 5. Concept B: Town square 44 (palisade, market square, motor pool)

![B](../renders/concept_b_overview.png) (local render)

**Footprint:** interior 44x44 at 7998-8041 x 11782-11825, inside a log palisade. A 5-wide gate at 8017-8021 lets cars
in. Spawn is at 8020,11804.

**Plan:** an entry street runs from the gate to a 15x15 concrete market square. Three stalls stand on each side of the
square (W stalls face E, E stalls face W). A campfire with 4 benches sits in the middle, and the HQ closes the square to
the south.

- First left from the gate: the bar with a terrace.
- First right: the motor pool (3 car bays) with the service corner and the incinerator.
- West side: the clinic and the barracks.
- East side: the caravan rest.
- Corners: the garden (SW) and the workshop (SE).

| zone | squares | size |
|---|---|---|
| Entry street | 8015-8023 x 11783-11796 | 9x14 |
| Bar "Last Stop" + terrace | 8000-8014 x 11785-11794 | 15x10 |
| Motor pool (3 car bays, plank fence on y 11794) | 8024-8039 x 11784-11793 | 16x10 |
| Service corner (inside the motor pool) | 8035-8039 x 11784-11788 | 5x5 |
| Market square + 6 stalls (concrete 8013-8027 x 11797-11811) | 8010-8030 x 11797-11811 | 21x15 |
| Clinic (3 beds) | 8000-8006 x 11795-11800 | 7x6 |
| Barracks (4 bunks) | 8000-8006 x 11803-11810 | 7x8 |
| HQ + lockers terminal | 8013-8027 x 11813-11819 | 15x7 |
| Caravan rest (3 tents) | 8033-8040 x 11797-11810 | 8x14 |
| Garden | 8000-8006 x 11813-11821 | 7x9 |
| Workshop | 8033-8040 x 11813-11821 | 8x9 |

**Mod function to place:**

| function | place |
|---|---|
| gate / g1 / g2 | 8017-8021 / 8015,11781,1 / 8023,11781,1 (gate-tower decks since 2026-12-21; on the ground at 8016,11783 / 8022,11783 before) |
| towers t1-t4 (z1) | 7997,11781 / 8042,11781 / 7997,11826 / 8042,11826 |
| patrol loop | 7994,11778 - 8045,11829 |
| spawn | 8020,11804 (+ 8018,11804 / 8022,11804 / 8020,11806) |
| shops: counters at x 8012 facing E | 1, 6, 7 at y 11798-800; 8, 14, 5 at y 11802-04; 4, 10, 11 at y 11806-08 |
| shops: counters at x 8028 facing W | 3, 9, 15 at y 11798-800; 12, 13, 18 at y 11802-04; 2, 16, 17 at y 11806-08 |
| lockers terminal | 8020,11815, facing N toward the HQ door at 8020,11813 |
| incinerator / stand | 8038,11785 / 8038,11786 |
| worker home w1 / w2 | 8036,11787 / 8037,11787 |
| worker path | gate, then east along y 11785 into the service corner (gaps at x 8035, y 11785-86), about 15 tiles |
| car route | gate, then the entry street, then east into the motor pool at y 11789 |
| lights | 8014,11784; 8024,11784; 8014,11793; the 4 square corners 8013/8027 x 11797/11811 |

**Pros:**

- The most "town" of the three: one social centre (square plus campfire), and the gate looks straight down the street
  onto it.
- Cars can come inside and park.
- The roomiest bar, clinic and barracks. Every quarter has a clear edge.

**Cons:**

- Full rebuild: `OutpostX` 8000 -> 7998, `Size` 40 -> 44, `GateWidth` 3 -> 5 and a new wall material. Every old wall,
  tower and sandbag must be removed and rebuilt, and saved worlds need a migration.
- The 5-wide gate is the weakest perimeter.
- The longest walks: gate to spawn is 22 tiles, gate to lockers is 33.
- The NW tower lands next to the tree patch at 7993-7997 x 11780-11787. Check it in game.

**Config changes:**

- `OutpostX/Y` 7998/11782, `OutpostSize` 44, `GateWidth` 5.
- `Zone*`: the derived default 7983,11764 - 8057,11841.
- `Incinerator` 8038,11785. `WorkerHome` 8036,11787. `Locker` 8020,11815. `GuardCount` 6.
- Wall sprites are mod constants (`constructedobjects_01_64/65`, `MetalWallLvl1`). A palisade needs a builder change,
  or keep the metal walls and accept the look.
- Live config: `shops[].crate`, `lights.points`, `workers.home` / `incinerator`, `workers.area.points` (the polygon must
  cover the new 44x44 yard), and `guards.posts` if they are set explicitly.

## 6. Concept C: Main street 64x22 (linear, along the road)

![C](../renders/concept_c_overview.png) (local render)

**Footprint:** interior 64x22 at 7988-8051 x 11782-11803: a long walled strip along the road, behind a plank wall. The
3-wide gate at 8018-8020 is centred on the long north side. Spawn is at 8020,11793.

**Plan:** a short gate street meets one E-W main street (y 11790-11795). Where they meet, a small square sits in front
of the HQ, which is the street's terminus opposite the gate.

- North side, every door on the main street: barracks, bar + terrace, clinic, service yard, caravan rest.
- South side: 3 + 3 stalls facing N on both sides of the HQ, traders' tents behind them, the workshop at the W end and
  the garden at the E end.

| zone | squares | size |
|---|---|---|
| Gate street | 8017-8021 x 11783-11789 | 5x7 |
| Main street + square (square 8013-8027 x 11790-11796) | 7989-8050 x 11790-11795 | 62x6 |
| Barracks (5 bunks) | 7990-7999 x 11784-11789 | 10x6 |
| Bar "Last Stop" + terrace | 8002-8016 x 11784-11789 | 15x6 |
| Clinic (3 beds) | 8023-8030 x 11784-11789 | 8x6 |
| Service yard (incinerator) | 8032-8040 x 11784-11789 | 9x6 |
| Caravan rest (2 tents, campfire) | 8042-8050 x 11784-11789 | 9x6 |
| Stalls W, 9 shops / stalls E, 9 shops | 8001-8011 / 8029-8039 x 11796-11798 | 11x3 each |
| Traders' tents behind the stalls | 8001-8011 / 8029-8039 x 11799-11802 | 11x4 each |
| HQ + lockers terminal | 8013-8027 x 11797-11802 | 15x6 |
| Workshop / garden | 7990-7999 / 8041-8050 x 11796-11802 | 10x6 / 10x6 |

**Mod function to place:**

| function | place |
|---|---|
| gate / g1 / g2 | 8018-8020 / 8017,11783 / 8021,11783 |
| towers t1-t4 (z1) | 7987,11781 / 8052,11781 / 7987,11804 / 8052,11804 |
| patrol loop | 7984,11778 - 8055,11807 |
| spawn | 8020,11793 (+ 8018,11793 / 8022,11793 / 8020,11795) |
| shops: counters on y 11796 facing N | 1, 6, 7 at x 8001-03; 8, 14, 5 at x 8005-07; 4, 10, 11 at x 8009-11; 3, 9, 15 at x 8029-31; 12, 13, 18 at x 8033-35; 2, 16, 17 at x 8037-39 |
| lockers terminal | 8020,11798, facing N toward the HQ door at 8020,11797 |
| incinerator / stand | 8038,11786 / 8037,11786 |
| worker home w1 / w2 | 8034,11787 / 8035,11787 |
| worker path | gate, then east along the north ring lane (y 11783), then the service yard N gap at 8033 (about 14 tiles) |
| lights | 8016,11784; 8022,11784; 8013,11790; 8027,11790 |

**Pros:**

- The shortest centre: gate to spawn is 11 tiles and gate to lockers is 16.
- Every building fronts one street, so you can never get lost.
- A strong frontier-town look from the road.
- The shallow strip leaves the corn field mostly intact.

**Cons:**

- The mod has only square outposts. C needs `OutpostW` / `OutpostH` and a reworked builder: walls, gate, towers,
  centre, patrol and cleanup radius.
- The towers are 64 tiles apart, so the middle of the long walls is far from both towers.
- Only one 6-deep row of buildings fits on each side, so the rooms are shallow.
- The stalls are 22-34 tiles from the gate.
- Full migration of the old walls.

**Config changes:**

- `OutpostX/Y` 7988/11782, new `OutpostW` 64 / `OutpostH` 22, `GateWidth` 3.
- `Zone*` 7973,11764 - 8067,11819 (stays south of the police station, whose south edge is at 11762).
- `Incinerator` 8038,11786. `WorkerHome` 8034,11787. `Locker` 8020,11798. `GuardCount` 6.
- Live config as in B.
- The plank wall, like B's palisade, needs a wall-material option in the builder.

## 7. Comparison

| | A Castrum 40 | B Town square 44 | C Main street 64x22 |
|---|---|---|---|
| interior | 40x40 (as now) | 44x44 | 64x22 |
| perimeter | 160 tiles | 176 tiles | 172 tiles |
| gate | 3 (foot) | 5 (cars) | 3 (foot) |
| gate to spawn / lockers | 20 / 29 | 22 / 33 | 11 / 16 |
| cars | car park outside the E wall | motor pool inside | none (verge outside) |
| walls / towers | unchanged | rebuild + migration | rebuild + new builder shape |
| mod code changes | facing for counters + terminal, yard builder off | + wall material | + rectangular outpost |

## 8. Mod changes needed whichever concept wins

1. **Facing for shop counters and the lockers terminal.**
   - Option 1: add `facing` to `shops[].crate` and to `lockers.terminal`, and let `Shops.dressCounter` pick
     `location_shop_generic_01_17/19/21/23` (N/E/S/W) and `security_01_0..3` by facing.
   - Option 2: let the layout place the counter and have `dressCounter` skip a square that already has one.

   Option 2 is better, because the layout then owns all visuals. It is UNVERIFIED that an S&T shop binds to an
   existing counter container.
2. **Ship buildings as data, not builder code.** Walls, floors and props of the chosen concept go out as `decor.json`
   (mod 0.9.8 decor system), or later through an export from the Layout Studio JSON. The `mod_anchors` and
   `mod_config` keys in each concept file are meant for that export.
3. **One-time migration** that removes the 0.9.11 builder objects in the way: sandbags, crate rows, the v0.9.9 yard
   and, for B/C, the walls and towers. Also remove the farm wire fence on row 11782 under the new north wall.
4. Update `workers.area.points` to the new yard outline. Workers ignore items outside that polygon.

## 9. Recommendation

**A (Castrum 40).** It fixes everything the owner disliked: shops face a lane, multi-tile objects are whole, facings
are right, nothing floats and there is no empty slab. It does this without touching walls, towers, gate, patrol or
spawn, so the migration is only the interior. It is also the shortest path to a server that looks right.

Pick **B** if cars inside the walls and a central social square matter more than migration cost; it is the best-looking
of the three. **C** is the most original, but it needs the biggest mod change (rectangular outposts) and stretches the
defence.
