# PZ Layout Studio

Design Project Zomboid (Build 42.23) map object layouts and SEE them as isometric PNG renders, without running
the game. Made so Claude can place walls, floors and furniture, look at the result, and iterate before anything
goes to a server.

Workflow:

1. Claude picks sprites with the catalog (name, facing, wall edge, multi-tile cells, all rotations).
2. Claude edits a layout JSON (`docs/layout.md`).
3. Claude renders a PNG (whole area small, then zoomed crops with a coordinate grid) and looks at it (Read tool).
4. Claude runs the linter (`docs/lint.md`): incomplete multi-tile objects, wrong facings, wall objects without a
   wall, overhanging roofs, wall stubs, unreachable spots, generators under a roof, lamps without power; fixes and
   renders again.
5. Iterate until it looks right; the owner reviews the renders.
6. Only approved layouts go to the server (export bridge: next step, see "Roadmap").

The whole loop is written down as a Claude skill: `skill/pz-layout-design/` (see "Claude skill" below).

## Setup (Windows)

```powershell
cd C:\Users\Denis\Desktop\Clode_local\pz-layout-studio
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -q
```

The game is read from `C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid` (override with
`PZ_GAME_DIR`), read-only. The first lookup indexes the packs (under a second) into `cache/index/`; every sprite
used is extracted once to `cache/sprites/`. `cache/` and `renders/*.png` are git-ignored: they contain game art.

## Commands

```powershell
# render: whole area small, then crops; --grid N labels every N squares so pixels map back to x,y
.venv\Scripts\python render.py layouts\safetown_plus.json -o renders\current_overview.png --scale 0.25 --grid 10
.venv\Scripts\python render.py layouts\safetown_plus.json -o renders\hq.png --bounds 8057,11792,8083,11819 --scale 0.5 --grid 5
#   --z all (default) | N = levels 0..N (game-like cut) | =N only level N
#   --walls full (default) | cut (walls cut to a stub, to see inside rooms) | ghost
#   --at PX,PY prints the square under a pixel of the output; --margin N; --no-zones/--no-labels/--no-title
#   --power: generator coverage (yellow = powered, red = no power, each generator's 20-square range, lights ringed)
.venv\Scripts\python render.py layouts\safetown\b\safetown_b_preview.json -o renders\b_power.png --scale 0.28 --power
.venv\Scripts\python render.py layouts\safetown_plus.json -o renders\hq_inside.png --bounds 8057,11792,8083,11819 --z 0 --walls cut

# catalog: find the right sprite and rotation
.venv\Scripts\python catalog.py search locker Facing=S            # name / CustomName / GroupName / MaterialType
.venv\Scripts\python catalog.py search WallN: garage              # 'Prop:' = has property, 'Prop=v' = value
.venv\Scripts\python catalog.py info crafted_05_16 camping_01_12  # every property, pack, frame offset
.venv\Scripts\python catalog.py sheets garage                     # tilesheet names
.venv\Scripts\python catalog.py sheet walls_garage_01 -o renders\sheets\walls_garage_01.png
#   contact sheet: each tile on its diamond (yellow = north edge, cyan = west edge), index, wall type,
#   F<facing>, g<SpriteGridPos>, C = container, name
.venv\Scripts\python catalog.py variants crafted_05_17                       # every rotation + multi-tile cells
.venv\Scripts\python catalog.py variants camping_04_0 -o renders\var_tent.png # rotations assembled, arrow = facing

# lint: findings with a fix each (exit 1 on errors); --png draws numbered markers + the list under the picture
.venv\Scripts\python lint.py layouts\safetown_plus.json
.venv\Scripts\python lint.py layouts\safetown_plus.json --bounds 8057,11795,8084,11820 --png renders\hq_lint.png --z 0
.venv\Scripts\python lint.py layouts\safetown_plus.json --rules multitile,facing --json renders\r.json

# mapref: decode a rectangle of the vanilla B42 map into a layout (then render it like any layout), or search the map
.venv\Scripts\python mapref.py --rect 8160,11680,8200,11700 --levels 0-1 -o renders\refs\strip.json
.venv\Scripts\python render.py renders\refs\strip.json -o renders\refs\strip.png --scale 0.5 --grid 5
.venv\Scripts\python mapref.py --find-room clothesstore --near 8171,11686 --radius 500   # rooms, grouped by building
.venv\Scripts\python mapref.py --find-sprite street_trafficlines --near 8171,11686 --squares
#   --zones ParkingStall,Mannequin (objects.lua zones to draw), --room-zones, --map <folder>; one label per room name

# importers (demo data)
.venv\Scripts\python import_safetown_plus.py      # SafeTown 0.9.12 plus compound -> layouts\safetown_plus.json
.venv\Scripts\python -I import_outpostplus.py     # old SafeTownOutpostPlus mod -> layouts\outpostplus_original.json
```

Missing sprites render as magenta placeholders and are listed on stdout. ~11,000 placed objects render in about
1 s at scale 0.25 once the sprites are cached.

The importers run the mods' own Lua data code in `pzls/luamini.py`, a small sandboxed Lua 5.1 interpreter (no file,
OS or network access; unknown game APIs are inert stubs). So `buildMilQueue()` loops and the SafeTown builder's
`wallPieces()` / `propPieces()` expand exactly as in game. Run the importer of untrusted mod folders with
`python -I`.

## SafeTown shop row and vanilla references

- `mapref.py` reads the game's own map (`media/maps/Muldraugh, KY`, read-only) and writes any rectangle as a layout
  JSON, so real shops, car parks and gardens can be rendered and copied. `renders/**/*.json` it writes are git-ignored:
  regenerate them. `docs/vanilla-refs.md` is the sprite cheat-sheet built from seven such places (strip mall fronts,
  parking, garden, dressed mannequins).
- `layouts/safetown/shoprow/` holds the shop-row redesign on the 56 x 56 shell, brief and open points in
  `docs/safetown-shoprow.md`: **A, strip mall (chosen)** `build_stripmall.py` -> `stripmall.json`; B, boardwalk (kept
  for history) `build_boardwalk.py` -> `boardwalk.json`. Each generator also writes `*_preview.json` (render only).
  The layouts carry a top-level `mannequins` list the SafeTown bridge uses to dress them (`docs/layout.md`).

```powershell
.venv\Scripts\python layouts\safetown\shoprow\build_stripmall.py          # writes stripmall.json + stripmall_preview.json
.venv\Scripts\python lint.py layouts\safetown\shoprow\stripmall.json       # 0 errors expected
.venv\Scripts\python render.py layouts\safetown\shoprow\stripmall_preview.json -o renders\shoprow\stripmall_overview_game.png --bounds 7984,11772,8056,11846 --scale 0.35 --no-zones --no-labels
```

## SafeTown "The Last Show" (live since 2026-12-21)

`layouts/safetown/last_show/` is the current safe zone: a courtyard town whose houses are the wall, ten shops with 18
trade points, clinic, garage, diner, bar, fire yard, an open-air cinema and a car park for 20 across the road.
`BUILD.md` lists every room, shop, gate, guard post and generator shed; `PALETTE.md` the sprites and their traps.
`town/` holds the parts (`base.py` ground, houses, signs, power; `shops_a.py`, `shops_b.py`, `service.py`, `social.py`
interiors; `cars.py` drawn cars for the preview only). Deployment steps are in the mod repo (`docs/last-show.md`).
It needs mod 0.9.22 or later: older versions crash on its washer and wood stoves (`SAFE_APPLIANCES` in `town/base.py`).

```powershell
.venv\Scripts\python layouts\safetown\last_show\build_town.py --check   # writes last_show.json + the git-ignored preview, runs all checks
.venv\Scripts\python lint.py layouts\safetown\last_show\last_show.json  # 0 errors expected
```

`--check` walks every route and tests gates, car paths, guard posts, lamp power, the free gap round each generator shed
and objects that crash the mod. The preview needs the installed game.
It also fails when a room would keep its roof drawn over a player inside (`town/roofcheck.py`): a room must be closed on all
sides and have a floor over at least half of it. Rules in `BUILD.md`, "Roofs that hide".

## Claude workflow and conventions

Short version below; the full workflow (brief and zoning, sprite choice, render, lint, owner review, export),
composition rules and ~40 verified sprites with all rotations are in the skill `skill/pz-layout-design/`.

- Start with `catalog.py sheet <tilesheet>` for any sheet you place from: it shows where each tile stands on its
  square and which way it faces. Re-check `Facing` and `SpriteGridPos` with `catalog.py info` before placing.
- Walls stand on square edges: WallN on the north edge, WallW on the west edge. South / east walls of a room are
  the WallN of the next row / WallW of the next column. Corners: a WallNW piece on the NW square, a WallSE post at
  the SE corner square.
- Multi-tile furniture (`SpriteGridPos`): place every cell; one cell alone is a fragment (half a bed, a quarter
  table). `x,y,z` grid positions span levels (flagpoles).
- Wall-mounted objects (`attachedN/W`, `MoveType = WallObject`) need a wall on the side they hang on: facing S
  hangs on the square's north wall, facing E on its west wall. Storefront signs whose art sits at the foot of the
  frame (mall shop signs, the police Workshop / Visitor Entrance signs) go one level up, z+1 over the wall: on the
  wall's own level they lie on the floor.
- `Facing` is where the front looks (a chair's sitter, a locker's doors). Tall furniture stands with its back to
  the wall; seats face their table. Vanilla `crafted_05_18/19` have a wrong Facing in the tiledefs (fixed in
  `pzls/objects.py`).
- Render a whole-area overview at `--scale 0.25 --grid 10`, then each area at `--scale 0.5 --grid 5`, then rooms
  with `--z 0 --walls cut`. Read every PNG; fix; render again.
- Generators and campfires are not objects: they go in the layout's `power` section (`docs/layout.md`), which the
  SafeTown mod (0.9.15+) builds as running vanilla generators and lit campfires. Generator pads stand in the open
  air (no roof, deck or awning above, not in a closed shed); lights are vanilla lamps within 20 squares of a
  generator (Lamp on Pillar, flood lights, outdoor wall lamps), never `streetlight` posts. Lint rules `power` and
  `light`; check the coverage with `render.py --power`. Walls stop lamp light and a layout building has no room
  (a wall light switch does nothing), so every roofed building needs its own ceiling lights (the 3-cell fluorescent
  tube `lighting_indoor_03_16-21`, or the black bar lamp `_8-13`).
- Lint before showing anything: `lint.py layout.json` to zero errors, then look at the warnings on
  `--png` crops. Add `anchors` (gates, counters, stair landings) so the reach check knows what must be walkable.

## Claude skill

`skill/pz-layout-design/` (`SKILL.md` + `references/sprites.md`, `references/commands.md`) teaches Claude the
workflow and the composition rules. Install: copy the folder to `%USERPROFILE%\.claude\skills\pz-layout-design\`;
edit it here and copy again.

## Layout

```
render.py, catalog.py, lint.py, mapref.py CLIs
import_safetown_plus.py, import_outpostplus.py
pzls/pzpack.py      .pack reader (PZPK v1 + legacy), index cache
pzls/tiledefs.py    .tiles reader (tdef v1 + legacy), merged properties, wall/layer helpers
pzls/sprites.py     SpriteStore: lookup across packs, disk + memory cache, scaling, wall cut-away
pzls/iso.py         projection math and draw order
pzls/render.py      renderer
pzls/layout.py      layout JSON load / validate / expand / save (zones, labels, anchors, fills, entries, power)
pzls/objects.py     facings (+ vanilla data fixes), rotations, multi-tile objects, wall edges, corner pieces
pzls/lint.py        lint rules (World model of a layout + one function per rule)
pzls/power.py       power section: generator sprites by item / facing, 20-square / 3-level coverage, light kinds
pzls/luamini.py     sandboxed Lua 5.1 interpreter for importers
docs/formats.md     game file formats found;  docs/layout.md  layout JSON schema;  docs/lint.md  lint rules
docs/game-bridge.md how the SafeTown mod applies / removes / exports a layout in game
docs/safetown-shoprow.md    SafeTown shop row (strip mall A chosen, boardwalk B history), 56 shell, open points
docs/vanilla-refs.md        sprite cheat-sheet from real map references (mapref.py)
docs/safetown-concepts.md  SafeTown redesign: zoning concepts A/B/C compared, mod anchors + config, migration plan
skill/              Claude skill pz-layout-design (copy to ~/.claude/skills to install)
layouts/            demo layouts (imported);  renders/  output PNGs (git-ignored)
layouts/safetown/concepts/  build_concepts.py -> concept_a_castrum / concept_b_square / concept_c_mainstreet.json
layouts/safetown/shoprow/   build_stripmall.py -> stripmall.json (chosen), build_boardwalk.py -> boardwalk.json (history)
layouts/safetown/last_show/ build_town.py -> last_show.json (live): the courtyard town "The Last Show"
layouts/safetown/b/         build_b.py -> safetown_b.json (for the game bridge, with the clear[] migration rects) +
                            safetown_b_preview.json (adds the real ground round the site and the mod's own counters /
                            terminal / incinerator, render only): concept B in detail
tests/              pytest (synthetic packs/tiles + optional checks on the installed game)
```

## Roadmap

- **SafeTown B** (`layouts/safetown/b/build_b.py`), detailed so far: the gate street, the market square with the
  campfire, the 6 market stalls (a flat red tin roof on posts over each stall, the niches between them open),
  the HQ facade; the log palisade with the 4 corner towers on posts (the SE one
  reached by a catwalk) and the defended gate (two gate towers with wing walls, the guard posts g1 / g2 on their decks, a low funnel
  of concrete blocks and sandbag bays on the road edge, razor wire, barrier baskets); the bar "Last Stop" (kitchen
  corner, back bar, counter with stools, booths, pool table, piano, flat roof) with its terrace; the motor pool (a
  3-bay block carport with workbenches and tyres, gravel apron, fuel corner) and the fenced service yard round the
  mod's incinerator; the HQ interior (the lockers-terminal hall with a briefing corner, a radio desk and lockers
  round the mod's terminal, the commander's room, the armory, windows on all four sides, flat roof); the clinic (white siding, a ward of three
  beds, a treatment corner, the medic's desk, a lit MEDICAL sign); the barracks (grey prefab, six bunk beds with
  lockers, a mess table, shelves, footlockers); the caravan rest (three big tents along the east palisade, a
  campfire ring with log seats, small tents, a picnic table and barbecue); the workshop (an open-front shed with a
  forge, anvil, workbench and shelves under a flat roof, a deck with log stacks and pallets); the fenced garden
  (four crop rows, a scarecrow, rain barrels, a composter). Every window frame gets a glass window, so no building
  has open holes. Power and light: four open-air generator pads (concrete slab, low wire fence or a building wall on
  two or three sides, a fuel drum) in the `power` section, placed so every square inside the palisade and every tower
  deck is within 20 squares of a generator; the two campfires are `power` campfires; ten Lamps on Pillars along the
  lanes and square, two flood lights at the gate, Antique wall lamps at the bar, clinic, barracks and HQ doors; no
  street posts, no decor generators, no mod-side fake lights (`live_lights_points` dropped). Inside, 18 ceiling
  lights so no roofed building is dark at night: a fluorescent tube in the HQ hall (2), commander's room, armory,
  clinic, barracks (2), each market stall (along its walk-in column), the carport (2) and the workshop shed, and two
  black bar lamps in the bar (over the counter and the pool table).
  Buildings get a flat roof on level 1 exactly over their walls. `clear[]` lists what the old builders left in the
  new footprint (one rect per purpose, each with a note): the classic rects reach the outer faces of the old corner
  towers (x 8042, y 11824), and a level-1 rect with `"floors": true` (SafeTown 0.9.14+) removes the old untagged
  plank floor (`ceilings_01_0`) over the 0.9.11 outpost. The real ground round the site (street, field, corn, farm
  fence) is drawn only in the preview file: applying it would re-floor the street and double the farm fence. Design
  rules for the stalls (sign placement, what may stand in front of a sign) are in the builder's comments. The brick
  walk between the stall rows and the HQ front stays clear: no bins next to the square's south corner lamps. The fire
  court is level with the stall rows' south end (1 free row to the flower beds, 2 to the HQ walk). New players spawn
  on four squares at the plaza's north edge beside the flower beds, off the axis lane and the counter lanes (`SPAWNS`;
  the mod still spawns around one point, the first, until it reads the whole list).
- **In-game bridge**: done on the mod side (SafeTown `SafeTown_LayoutBridge.lua`): the layout JSON is copied to the
  server and applied / removed / exported from the admin menu, see [docs/game-bridge.md](docs/game-bridge.md).
- Linter: more vanilla `Facing` errors as they are found (`FACING_FIX`), the map under the layout (world walls)
  for the reach check.
