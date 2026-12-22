# Layout linter (`lint.py`)

Finds what makes a layout look wrong in game, before anything is rendered or exported. The rules read only the
merged `.tiles` properties (`Facing`, `SpriteGridPos`, `WallN/W/NW/SE`, `attached*`, `MoveType`, `solid`, ...), the
same data the game uses, so they work for any tilesheet, vanilla or mod (add the mod with `media` / `--media`).

```powershell
.venv\Scripts\python lint.py layouts\safetown_plus.json                       # all findings + summary
.venv\Scripts\python lint.py layouts\safetown_plus.json --bounds 8057,11795,8084,11820 --png renders\hq_lint.png --z 0
.venv\Scripts\python lint.py layout.json --json renders\report.json --rules multitile,facing --min-severity warn
```

- `--bounds x1,y1,x2,y2` keeps only findings in that area (and renders only it with `--png`).
- `--png out.png` renders the area with a numbered marker per finding (red = error, orange = warn, blue = info) and
  the numbered list under the picture. `--z 0` drops the roofs to see inside; markers are drawn only for findings on
  the drawn levels. `--scale` defaults to 0.5 (0.25 for big areas).
- `--json` writes `{layout, name, counts: {rule: {severity: n}}, totals, findings: [...]}`; each finding has
  `id, rule, severity, x, y, z, sprite, msg, fix, src` (`entries[i]` / `fills[i]` / `anchors`), `note`.
- Exit code 1 when there is at least one error.

Every finding is one line: `id severity rule x,y,z sprite: message`, then `fix:` with a concrete change built from
the catalog (`add camping_01_13 at 8018,11817,0`, `use crafted_05_16 (faces S)`, `shrink the floor (x2 -> 8080)`).

Severities: **error** = visibly broken in game (half an object, a shelf hanging in the air, a floating floor);
**warn** = looks wrong or careless (sideways locker, chair with its back to the table, wall stub, roof overhang);
**info** = worth a look, often harmless (duplicate wall posts, an upper floor with no stairs, a corner made of two
pieces).

## Rules

| rule | checks | from |
|---|---|---|
| `multitile` | every cell of a multi-tile object is placed at its `SpriteGridPos` offset; a cell of the same object at the wrong position (`use camping_04_4 here`); a raised cell (grid z = 1, e.g. a flag pole top) put on a floor without its base (`move ... to z+1; add the base`) | `SpriteGridPos`, `GroupName`, `CustomName`, `Facing` |
| `facing` | 1. front straight into a wall; 2. a seat next to a table must face it; 3. tall furniture with a front (lockers, wardrobes, shelves, counters, fridges) standing against or one square off a wall must have its back to it, not its side; 4. nothing solid right in front of it | `Facing`, `chair*`/`SeatMaterial`/CustomName, `IsTable`, `container`, `IsLow` |
| `wallmount` | wall-mounted sprites need a wall on the side they hang on (`attachedN/W/E/S`, or `MoveType = WallObject/WallOverlay` hanging opposite its `Facing`, like vanilla `getWallForFacing`): error when it would hang in the air, warn over a window or door frame (a glass window, `MoveType = Window`, and curtains or blinds, `MoveType = WindowObject`, belong in a window frame and pass), info for solid shop shelves that only normally stand at a wall; storefront signs (`CustomName = Sign` with the art in the bottom 45% of the frame) hang one level up: on z+1 over a wall, window or door below they pass, on the wall's own level they lie on the floor (warn, fix = z+1) | `attached*`, `MoveType`, `Facing`, `WallObjectAllowDoorframe`, sign texture offset |
| `overlap` | two solid objects on one square (error); the same sprite listed twice on a square (warn; info for wall pieces and posts) | `solid`, `solidtrans` |
| `support` | an upper-level floor needs walls or posts on the level below: a floor region with none under it (error), many squares far from any support (warn), and per straight edge: overhangs the walls below by one tile, or stops one tile short of the wall (warn, with `x2 -> N` style fixes) | floors with z > 0, `Wall*` edges, `WallSE` posts |
| `walls` | stray pieces connected to nothing, stubs (one edge past a corner, or a one-tile spur off a straight wall), 1-tile gaps in a wall run without a door frame (2-tile gaps = info), two different pieces on one edge, a corner built from N + W pieces where a corner piece exists, outer corners without a `WallSE` post | `WallN/W/NW/SE`, `Window*`, `DoorWall*`, `CornerNorthWall/CornerWestWall` |
| `reach` | walks from the gate anchors through free squares, open edges and stairs: every anchor must be reachable and not stand on a solid object (error), doors and closed garage doors count as passable; walled-in pockets at ground level (warn from 4 squares); upper areas without stairs (info) | layout `anchors` (docs/layout.md), `solid*`, blocking edges, `stairsTN/TW` |
| `power` | generators and campfires belong in the layout's `power` section, not in `entries` / `fills` (error, the fix prints the section entry); per `power` item: unknown generator item or facing, no floor under it above level 0, its square shared with a solid or placement-blocking object (error); a generator not in the open air: a floor, roof or rain-blocking tile above it on any higher level, a rain-blocking tile or an awning / canopy on its own square (error); a generator inside a closed walled area (walls, windows, door frames, doors; up to 400 squares; fences, low or tall, do not close it) (error). Exception to both: a shed of its own, one ground-level square closed by walls with a door and at most a roof on level 1; it needs 1 free square on all 8 sides (no roof, upper floor or awning there, no other wall meeting its corners), else error | `power` section, `CustomItem` / `CustomName`, `solidfloor`, `BlockRain`, `Wall*`/`Window*`/`Door*` edges |
| `light` | a lamp with the `streetlight` flag (vanilla never powers it from a generator; the fix names Lamp on Pillar `carpentry_02_59..62` or flood light `lighting_outdoor_01_48..51`) (warn); any other light (`lightswitch`) with no generator within 20 squares and 3 levels, naming the nearest generator and its distance (warn) | `lightswitch`, `streetlight`, `power.generators` |
| `bounds` | entries outside `bounds` (warn), fills reaching outside (info) | layout |
| `sprite` | sprites with no texture in any pack (error, renders magenta); sprites not in the loaded `.tiles` (info: the linter cannot check them) | packs, `.tiles` |

Wall objects (`MoveType = WallObject`) with a `Facing` hang opposite their facing even when their `attached*` flag
says otherwise, as vanilla places them (`ISMoveableSpriteProps:getWallForFacing`). The outdoor wall lamps
`lighting_outdoor_01_28` / `_30` face N but carry `attachedW` (and `_29` / `_31` the other way round): they hang on
the north wall of the square south of them, like their art.

Power and light follow the vanilla generator: power reaches a square whose centre is within 20 squares of the
generator square's centre and within 3 levels; the generator's exhaust is harmless only when its square is
exterior, or a building of its own: Build 42 joins closed roofed areas that share a wall into one building and marks
all of it toxic, hence the free square round a generator shed. `render.py --power` shows the same coverage on the picture (see [layout.md](layout.md), "Power
section").

Facing means the direction the object's front looks: a chair's sitter, a locker's doors. It was checked against the
contact sheets (`catalog.py sheet carpentry_01`, `crafted_05`). Vanilla data has at least one error: the Crude Tall
Locker `crafted_05_18` / `_19` say Facing S / E but show their backs, so they face N / W (`pzls/objects.py`,
`FACING_FIX`). `catalog.py variants <sprite>` lists the rotations with the corrected facing.

## Results on the demo layouts (this version)

| layout | multitile | facing | wallmount | overlap | support | walls | reach | power | light | bounds | total (error / warn / info) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `safetown_plus.json` (0.9.12) | 33 E | 30 W | 3 E, 1 W, 2 I | 24 I | 8 W | 34 W, 5 I | 1 W, 6 I | 9 E | 9 W | - | 45 / 83 / 37 |
| `outpostplus_original.json` | 33 E | 30 W | 3 E, 1 W, 2 I | 24 I | 8 W | 49 W, 5 I | 1 W, 6 I | 9 E | 9 W | 1 I | 45 / 98 / 38 |
| `safetown/b/safetown_b.json` | - | - | - | - | - | 7 I | 6 I | - | - | - | 0 / 0 / 13 |

Caught there: picnic tables placed as one quarter, the clinic bed without its head cell, flag poles placed as the
top cell only, single cells of shop wardrobes / racks / display counters / shelves, tents with cell +0,3 where +1,3
belongs, half log stacks and benches, HQ lockers sideways along the north and west walls and into the east wall,
makeshift and office chairs with their backs to the tables, the wall shelf and two satellite dishes hanging in the
air, the flag over a window, the HQ and clinic upper floors overhanging the walls by one tile on the east and south,
the arcade roof one tile past its posts on the east and one tile short of the perimeter wall on the west, wall stubs
at the HQ / clinic / perimeter corners and one-tile spurs on the perimeter, the clinic's 1-tile gap without a door
frame. The original mod's `st_market_0` arcade posts are flagged as stray wall corners: that tile is defined as
`WallNW`, so in game each post also blocks its north and west edges. The `power` and `light` rules find the four
decor generators and the campfire tiles placed as objects, and eight post lamps and the medical sign with no generator in
range. The three concept layouts (`layouts/safetown/concepts/`) predate the `power` section and show the same
`power` errors for their decor generators and campfires; layout B moved them into `power`.

## Known limits

- The linter sees only the layout, not the map under it: world walls, buildings and the terrain are unknown.
  Reach and pocket checks are only as good as the layout's walls and its `bounds`.
- `facing` rule 3 looks only at walls touching the object or one square away; furniture in the middle of a room is
  not judged. A run of the same furniture sticking out of a wall (shop aisle) and objects longer than wide along the
  wall are left alone. Tents and other objects without a front (crates, bins, fires) are not checked. Tents: the
  tiledef `Facing` is not the side of the door; look at `catalog.py variants camping_04_0 -o ...`.
- Only the two `crafted_05` lockers have a facing fix; another vanilla sprite with a wrong `Facing` would give a
  wrong hint. When a hint looks odd, check the contact sheet.
- `support` is a heuristic (a support vertex within 2 squares, or walls in 3 of 4 directions within 24 squares).
  Big roofs on far-apart posts can be reported as loose. The game itself does not need support for placed floors:
  the rule is about how it looks.
- `walls` reports one-edge stubs; longer stray runs are fine by it. Doors (`doorN/W`) and low fences count as
  passable for `reach`, windows as blocking; diagonal moves are not used.
- Multi-tile grouping splits a sheet's objects by sprite order; 29 vanilla groups are irregular (L-shaped desks, some
  posters) and may give odd cell lists.
