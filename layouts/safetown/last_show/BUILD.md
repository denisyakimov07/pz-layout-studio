# "The Last Show": build contract (owner's choice, 2026-12-21)

The houses are the wall, round two courts; a big drive-in screen with art deco towers, seat rows with car-seat sofas and
blankets; a car park for 20 cars across the road. "The concept" below is the first draft this plan was built from.

Mod facts that bind the design (SafeTown 0.9.21): a crate square takes floors, walls and overlays only, the buyer square
in front of it stays free; placed objects lose their containers, so stoves, fridges and shelves are decor; real cooking
and light come only from `power` (campfires under open sky, generators under open sky or in a 1x1 shed); workers burn
loose ground items. The washer and the wood stoves need mod 0.9.22+, which lets them keep their container, locked (0.9.21
crashes on them): `SAFE_APPLIANCES` in `town/base.py`, on since 0.9.22.

## Changes against the concept

1. **Car park, 20 stalls**, on the free field north of the street and west of the Rosewood lane, about x 7998-8027,
   y 11755-11772: two rows of 10 stalls (3 x 5 each), aisle 6 wide between them, drive-in from the lane (x 8028) on the
   east side. Do not touch the mobile homes and their dirt track (x <= 7996, or y <= 11752) nor the street lamp pole.
   Surface: worn gravel/asphalt with painted lines, wheel stops, low edge (guard rail, posts, tyres), 4+ lamps, a sign or
   board at the entrance, bin, one bench where people wait for a ride. From its SE corner a marked crossing over the
   street straight to the gatehouse, with cones/bollards. Fits the real map: render with the real ground.
2. **Car court gets smaller**: only garage, clinic drop-off, turning space (a car can drive in, turn, leave with one bay
   occupied) and 2-3 service places. No visitor parking. Move clinic, bar and workshop side east by about 8 squares.
3. **Inner court gets the space**: screen house widened, big screen (about 14-16 wide, 3 levels, towers) facing S, rows in
   front, last row car-seat sofas, projection booth. The screen must be the first thing seen on entering through the
   passage or at the latest from the fire. Shop 4 must not be hidden by it. Fire court off the sight line.
4. **Guards**: every post reachable by stairs or roof walk; gatehouse upper floor reachable. Both gates get a real closing
   leaf (vanilla gate or door sprites) or a clearly defined closing line for the mod.
5. **Generators** away from cinema, clinic beds and the bar's quiet corner, in open sky, all lamps and interiors powered.
6. Closed dummy sheds: give them a use or a door, or drop them. Garden wall: softer (fence, hedge, greenhouse back).
7. Shop signs that contradict our shops are removed or replaced by a fitting vanilla sign; no sign is fine.
8. Gallery must not darken or hide shop fronts 1-3 from the camera.

## Files

- `town/base.py`: ground, roads, car park, outline, buildings (shells, roofs, doors, windows, awnings, signs), stairs,
  roof walks, gates, power. Exposes `ROOMS` (inner rectangle, door squares, windows, wall kit per building), `ZONES`, and
  `SHOPS` = {n: rows, crate squares and facings, buyer squares, mannequin square}. Class `Town` with the drawing helpers.
- `town/roofcheck.py`: the game's rule for hiding roofs, used by `--check`.
- `town/shops_a.py` shops 1-5, `town/shops_b.py` shops 6-10, `town/service.py` clinic, garage, workshop, lockers,
  guard rooms, `town/social.py` diner, bar, cinema, fire court, garden, lawn. Each: `def build(p)`; draw only inside own
  rooms/zones; never edit base.
- `build_town.py [--only a,b]` -> `last_show.json` (no real-map ground, no preview things; the mannequins with their stands
  belong in it) and `last_show_preview.json` (plus the real ground, the mod's counters, terminal and incinerator, cars). Partial builds go to `renders/last_show/wip/`.
- Temporary files: prefix them with your part name.

## Quality

Main walks 3+, second 2+, cars 5+. Every sprite complete, every seat with a sense of direction. Lint 0 errors in the end
result, warnings explained; eaves and signs flagged "wall object without a wall" must be solved by a lint-recognised way
already used in the repo (see how A/B/C mark them), never by weakening lint. Look at each PNG with Read, fix, repeat.
No commits, no network, nothing outside `last_show/` and `renders/last_show/`.

## Base as built (town/base.py is the source; `from town import base as T`)

Coordinates are squares, rectangles inclusive. `T.ROOMS[key]` has rect, doors, windows, mat, z, floor; `T.SHOPS[n]` crates, buyers, mannequins; `T.ZONES[name]`. Test your part: `build_town.py --only shops_a --check --render "mine=7964,11782,8000,11802@0.5@0"` (PNG in renders/last_show/wip/). Shop crates are drawn in the preview by the base; mannequins are yours: `p.mannequin(...)` on the squares below writes stand and dummy into `last_show.json` and the outfit into `mannequins`. Walls you add go through `p.wall(...)`, everything else through `p.put / p.cells / p.multi`. A signature or a square is wrong: tell main, do not edit the base.

### Rooms

| key | inner rect x, y (level) | doors: side x,y inside | use |
|---|---|---|---|
| shop1 | 7975-7981, 11784-11795 (0) | S 7978,11795; W 7975,11792 | Till Tomorrow: food, kitchen |
| shop2 | 7982-7986, 11784-11795 (0) | S 7984,11795 | Red Cross: medical |
| shop3 | 7987-7993, 11784-11795 (0) | S 7990,11795 | Second Shift: clothing, accessories |
| shop4 | 7994-7998, 11788-11799 (0) | N 7996,11788; S 7996,11799 | Quiet Frequency: books, electronics |
| shop1_up | 7975-7981, 11784-11793 (1) | S 7976,11793 | guards' watch room, stairs to the corner roof (part: shops_a) |
| shop2_up | 7982-7986, 11784-11793 (1) | S 7986,11793 | spare room (optional) (part: shops_a) |
| shop3_up | 7987-7993, 11784-11793 (1) | S 7990,11793 | rooms to let (optional) (part: shops_a) |
| shop6 | 7966-7974, 11794-11800 (0) | E 7974,11797 | Crooked Nail: tools, building |
| shop8 | 7966-7974, 11801-11805 (0) | E 7974,11803 | Lost and Found: misc |
| shop5 | 7966-7974, 11806-11810 (0) | E 7974,11808 | Last Mile: vehicle |
| shop7 | 7966-7975, 11811-11815 (0) | W 7966,11814; E 7975,11813 | Out of Town: outdoors, bags |
| shop9 | 7966-7974, 11816-11820 (0) | E 7974,11818 | Close Quarters: melee, armor |
| shop10 | 7966-7975, 11821-11826 (0) | E 7975,11823 | Gun Shop: firearms, ammo, gunparts |
| shop8_up | 7966-7974, 11801-11805 (1) | N 7973,11801; S 7973,11805 | roof walk goes through |
| shop7_up | 7966-7975, 11811-11815 (1) | N 7973,11811; S 7973,11815 | roof walk goes through |
| shop10_up | 7966-7975, 11821-11826 (1) | N 7973,11821; S 7973,11826 | guard room W, stairs to the gun shop roof |
| diner | 7966-7979, 11827-11834 (0) | E 7979,11832; S 7972,11834 (into the greenhouse) | diner + kitchen, serving window E |
| greenhouse | 7972-7979, 11835-11840 (0) | E 7979,11838 | greenhouse |
| lockers | 7999-8016, 11788-11798 (0) | N 8001,11788; E 8016,11797 | lockers W of x 8007, guard room E of it |
| dorm | 7999-8016, 11788-11798 (1) | W 7999,11791 | guards' dormitory, film store |
| garage | 8017-8025, 11784-11793 (0) | S 8018-8020,11793; S 8022-8024,11793 | garage, 2 bays x 8018-8020 / 8022-8024 |
| gate_office | 8035-8038, 11783-11791 (0) | S 8036,11791 | gate office |
| gate_up | 8026-8038, 11783-11791 (1) | E 8038,11789 | gatehouse upper floor, clock room |
| guardhouse | 8039-8046, 11784-11793 (0) | S 8039,11793 | guard room, armoury |
| parts | 8041-8046, 11794-11800 (0) | W 8041,11797-11799 (roller door); S 8041,11800 | tyre and parts store of the garage |
| bunkhouse | 8041-8046, 11806-11814 (0) | W 8041,11807 | workers' bunkhouse (mod workers' home) |
| trailer | 8039-8046, 11815-11817 (0) | N 8039-8040,11815 | dead lorry trailer, scrap store, two door openings N at x 8039-8040 |
| clinic | 8017-8025, 11803-11811 (0) | E 8025,11806 | clinic: 2 beds, dressing room, observation |
| bar | 8013-8025, 11815-11822 (0) | S 8016,11822; S 8020-8024,11822 | bar, outdoor counter S at x 8020-8024 |
| booth | 8006-8009, 11815-11817 (0) | S 8007,11817 | projection booth, looks N at the screen |
| workshop | 8026-8038, 11815-11821 (0) | N 8031,11815; S 8032-8034,11821; S 8036,11821 | workshop |
| brewhouse | 8010-8019, 11831-11834 (0) | N 8014,11831 | brewhouse and store of the bar |
| henhouse | 8003-8007, 11835-11838 (0) | N 8005,11835 | hen house |
| cottage | 7999-8007, 11839-11847 (0) | W 7999,11842 | gardener's cottage |
| lookout | 8033-8038, 11829-11834 (0) | N 8035,11829 | S guard room, stairs to its roof |

`lockers` and `dorm`: the inner row at the screen is y 11798; lockers W of the partition x 8008 (door 8008,11794), guard room E. Stage doors S 8000 and 8015, y 11799. Floors: brown tile W, boards E. Bar: S 8020-8024 is the open counter (a low wall under it); saloon front with HORSESHOE TAPHOUSE over x 8015-8019. Diner: serving window E 7979,11828-11830.

### Shops

| shop | faces | crate -> buyer | mannequin squares |
|---|---|---|---|
| 1 Till Tomorrow | S | food 7977,11788 -> 7977,11789; kitchen 7979,11788 -> 7979,11789 | food 7976,11795; kitchen 7980,11795 |
| 2 Red Cross | S | medical 7984,11788 -> 7984,11789 | medical 7983,11795 |
| 3 Second Shift | S | clothing 7989,11788 -> 7989,11789; accessories 7991,11788 -> 7991,11789 | clothing 7988,11795; accessories 7992,11795 |
| 4 Quiet Frequency | S | books 7995,11791 -> 7995,11792; electronics 7997,11791 -> 7997,11792 | electronics 7997,11799 |
| 5 Last Mile | E | vehicle 7969,11808 -> 7970,11808 | vehicle 7974,11807 |
| 6 Crooked Nail | E | tools 7969,11796 -> 7970,11796; building 7969,11798 -> 7970,11798 | tools 7974,11799 |
| 7 Out of Town | E | outdoors 7969,11812 -> 7970,11812; bags 7969,11814 -> 7970,11814 | outdoors 7975,11812; bags 7975,11814 |
| 8 Lost and Found | E | misc 7969,11803 -> 7970,11803 | misc 7974,11802 |
| 9 Close Quarters | E | melee 7969,11817 -> 7970,11817; armor 7969,11819 -> 7970,11819 | armor 7974,11817 |
| 10 Gun Shop | E | firearms 7969,11822 -> 7970,11822; ammo 7969,11823 -> 7970,11823; gunparts 7969,11825 -> 7970,11825 | firearms 7975,11825 |

### Zones

| zone | x, y | rule |
|---|---|---|
| car_park | 7998-8027, 11755-11770 | 20 stalls, two rows of 10, aisle y 11760-11765 |
| car_park_walk | 7998-8028, 11771-11773 | people: along the S edge to the crossing |
| car_court | 8029-8040, 11792-11814 | cars: turn here |
| garage_apron | 8017-8028, 11794-11802 | cars: in front of the bays |
| drop_off | 8026-8030, 11803-11809 | clinic drop-off under the canopy |
| service_bays | 8036-8040, 11808-11813 | 2 service places |
| passage | 8017-8025, 11812-11814 | people only, keep free |
| inner_court | 7976-8016, 11796-11830 | pavers |
| cinema | 8000-8013, 11800-11810 | stage y 11800-11801, seats face N, last row not S of y 11810 (bar roof hides y 11811+), x >= 8014 hidden by the clinic |
| fire_court | 7985-7995, 11812-11822 | fire at 7990,11817 |
| maples | 7982-7989, 11803-11810 | old maples and benches |
| lawn | 7988-8006, 11824-11834 | lawn, children's corner |
| diner_terrace | 7980-7987, 11827-11834 | deck |
| bar_quiet | 8010-8012, 11815-11822 | the bar's quiet corner |
| beer_garden | 8008-8025, 11823-11830 | stools y 11823 at the counter, under the awning |
| bar_roof | 8013-8025, 11815-11822 | terrace on level 1 |
| garden | 7980-7998, 11836-11846 | beds |
| workshop_yard | 8026-8032, 11822-11830 | yard |
| incinerator_yard | 8033-8038, 11823-11828 | incinerator |

Fire 7990,11817; screen face x 8001-8014 on the N edge of y 11799; spawn squares 8000,11813 7998,11813 8002,11813 8000,11812 (keep free); locker terminal 8003,11788 used from 8003,11789; incinerator 8037,11825; worker home 8040,11807; pump 7990,11841.

### Gates, guard posts, generators

| gate | closing line | leaf |
|---|---|---|
| car | N edge of y 11792, x 8029-8034 | roller door, 6 wide; walls_garage_02 43-45 open / 35-37 closed |
| foot | N edge of y 11792, x 8026-8028 | roller door, 3 wide; walls_garage_02 43-45 open / 35-37 closed |
| patrol | N edge of y 11835, x 8028-8031 | red plank double gate, 4 wide; fixtures_doors_fences_01 |

| post | x, y, level | way up | first square before the stairs |
|---|---|---|---|
| 1 gate roof | 8044, 11787, 1 | stairs in the car court | 8040,11797 |
| 2 corner roof | 7979, 11792, 2 | gallery -> shop 1 upstairs -> stairs | 7976,11791 |
| 3 gun shop roof | 7973, 11825, 2 | gallery -> roof walk -> gun shop upstairs -> stairs | 7967,11826 |
| 4 screen house roof | 8007, 11789, 2 | lockers -> stairs -> dormitory -> stairs | 8015,11793 |
| 5 clinic roof | 8023, 11804, 1 | bar roof stairs -> bridge | 8014,11826 |
| 6 south lookout | 8035, 11833, 1 | stairs in the lookout house | 8037,11834 |

Stair flights (keep the 3 squares S of each landing and the one before them free; landing x,y on the level above): gate roof 8040,11793,1; gallery 7993,11795,1 (in the corner of shops 3 and 4, off the shop windows); corner roof 7976,11787,2; gun shop roof 7967,11822,2; dormitory 8015,11789,1; screen house roof 8012,11789,2; bar roof 8014,11822,1; south lookout 8037,11830,1.

Generators: each stands in its own shed of one square (`Town.shed`, table `T.GENERATORS`), closed door, roof on (`T.SHED_ROOF` switches all roofs). Keep the square before the door free (anchor `generator shed N`) and all 8 squares round a shed free of roofs, upper floors, awnings and walls: Build 42 joins closed roofed areas that touch into one building and the exhaust poisons all of it. `--check` and lint rule `power` test this. All rooms and lamps are powered.

| shed | x, y | where | door | closed gates |
|---|---|---|---|---|
| 1 | 7970, 11792 | store yard NW | S | inside |
| 2 | 7995, 11785 | back yard behind shop 4 | E | inside |
| 3 | 8018, 11782 | forecourt W of the neon | E | outside |
| 4 | 7964, 11827 | W side behind the gun shop | S | outside |
| 5 | 8008, 11833 | gap beside the brewhouse | N | inside |
| 6 | 8034, 11813 | S edge of the car court | N | inside |
| 7 | 8048, 11785 | E side behind the guard house | S | outside |
| 8 | 8040, 11833 | E side of the lookout house | S | outside |
| 9 | 8015, 11754 | N of the car park | E | outside |

### Roofs that hide

The game hides the roof over a player only in a room that is closed on all sides and has a floor (`solidfloor`) over at least half of its squares. Roof slopes are no floor. `--check` tests every room in the table (`town/roofcheck.py`). Rules for changes:

- A pitched roof over a room needs `pitched(..., attic=True)`: a plain floor under the slopes, all squares but the S and E rim.
- No corner post (WallSE) on a square with the W wall of a room: the game ignores that wall. `finish()` drops such posts; posts on parapets, fences and false fronts stay.
- Every opening needs a wall piece: door frame, window, low wall, or a roller door placed closed (`r` in a front, `T.GARAGE_SHUT` for the two bays). Players open and close roller doors; a bay placed open never counts as a wall.
- Exceptions: greenhouse (glass roof), and, not in the table, the gate passage and the clinic canopy (open air).
- The patrol gate has no roof over its lane: an open passage is no room, and beside the lookout house a floor under the slopes does not help.

### Washer and wood stoves

Washers, dryers and wood stoves (IsoFireplace) crash the server without a container. Mod 0.9.22+ lets them keep it, locked for players; 0.9.21 strips it. `T.SAFE_APPLIANCES = True` (now) places the real ones, so this layout needs mod 0.9.22 or later. All 8 are in `T.APPLIANCES` with a plain stand-in each; for mod 0.9.21 set the switch to False, which places the stand-ins. Place such objects only with `p.appliance(x, y)`; `--check` fails on any other while the switch is off.

### Mod anchors, signs, lamps, ground

`mod_anchors` has the keys of stripmall.json: `gate` 8031,11792; `spawn` 8000,11813; `incinerator` 8037,11825; `incinerator stand` 8036,11825; `worker home` 8040,11807; `locker`; `shop 1`-`shop 18`; and the six guards on our posts: g1 = screen house roof, g2 = gate roof (both watch the road), t1 NW = corner roof, t2 NE = clinic roof, t3 SW = gun shop roof, t4 SE = south lookout (`T.MOD_GUARDS`). `mod_config` has Towers and PatrolCount 4.

- Neon and shop signs carry the `streetlight` flag: no generator lights them. Real lamps hang or stand beside GREENE'S / shops 1 and 6 (market corner), DINER, HORSESHOE, the clinic, TICKETS and the ONYX sign. `build_town.py --render light` draws all lamps, generators and their reach from above (`town_light.png`).
- Awnings hang (IsHigh, not solid), so a stool may stand under one; evidence in `Town.lint`.
- Edges of grass: `T.sn` (smooth noise) for the shape, `Town.grass_edges` adds vanilla's grass blend tiles on the bare ground beside it.
- Garden: grass and soil; stone path 2 wide x 7991-7992 from the lawn to the pump and y 11838-11839 to the greenhouse and the kitchen; trodden earth y 11842-11843 to the cottage.
- Car park: bench, bin, news box, lamps and tyres stand at the kerb y 11773; the path y 11771-11772 stays free from x 8006 to the crossing.

### To clear on the real map (`clear` in last_show.json)

- x 7955-8056, y 11782-11782: farm wire fence fencing_01_17 / _21 along the field, N of the town
- x 7959-8050, y 11780-11852, plants only: corn rows vegetation_farm_01_32..39, wheat _0.._5 (x >= 8054 stays), grass, bushes
- x 7998-8028, y 11755-11773, plants only: car park: grass tufts and bushes vegetation_foliage_01_*
- x 8014-8016, y 11753-11754, plants only: generator shed of the car park: one bush at 8016,11753
- x 8001-8008, y 11755-11773: car park: 2 bins trashcontainers_01_16 at 8001,11758-11759, tyre at 8007,11758, litter trash_01_* at 8003-8004,11756-11757, 8003,11769 and 8006,11773, hub cap at 8003,11757
- Stays: street lamp pole 8010,11773 and street name sign 8027,11771.
