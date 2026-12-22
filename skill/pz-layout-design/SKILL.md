---
name: pz-layout-design
description: Design and review Project Zomboid (Build 42) map object layouts with PZ Layout Studio - compounds, bases, camps, safe zones, outposts, shops, HQ interiors, fences, walls, floors and roofs placed as world objects (sprites on squares) - by writing a layout JSON, rendering it to isometric PNGs, looking at them, linting (incomplete multi-tile objects, wrong facings, wall objects without a wall, overhanging roofs, wall stubs, unreachable spots) and only then exporting to the game. Use whenever a task places, moves, rotates or reviews objects on the PZ map, plans the zoning of a base or safe zone, says a compound "looks wrong / ugly / empty / badly rotated", or asks which sprite or rotation to use, even if it only says "the camp", "the safe zone", "make it look better" or "add tents and lockers". Not for Lua gameplay code (use pz-modding) or Arma Reforger.
---

# PZ layout design (Layout Studio)

Placed objects in PZ go wrong in predictable ways: one quarter of a picnic table, a bed without its head, lockers
turned sideways to the wall, chairs with their backs to the table, a shelf hanging in the air, a roof one tile past
its posts, wall stubs at the corners, a 40x20 slab of asphalt with nothing on it. All of these are visible in a
render and most are caught by the linter. So the rule of this skill: **never ship a layout you have not rendered,
looked at and linted.** The owner judges renders, not JSON.

Tool repo: `C:\Users\Denis\Desktop\Clode_local\pz-layout-studio` (run everything from there with
`.venv\Scripts\python`). Docs: `README.md`, `docs/layout.md` (JSON format), `docs/lint.md` (rules).
Commands: `references/commands.md`. Verified sprites with rotations and cells: `references/sprites.md`.

## Workflow (7 steps, in order)

1. **Brief and zoning sketch.** Write down what the place is for, who uses it, and the entrances. Split the area
   into zones (gate / trade / living / command / medical / storage / vehicles) as rectangles in the layout's
   `zones`, plus `anchors` for the gates (role `gate`, the square just outside) and every square a player must reach
   (role `use`: in front of a counter, a terminal; the top of the stairs). Sketch it in ASCII first: zone
   rectangles, 2+ wide walkways, gate gaps. Agree the sketch with the owner when the brief is vague.
2. **Pick sprites.** Start from `references/sprites.md`. For anything else: `catalog.py search`, then
   `catalog.py sheet <tilesheet> -o ...` and LOOK at the sheet, then `catalog.py variants <sprite> -o ...` to see
   all rotations assembled with a facing arrow. Note the sprite of each rotation and every cell of multi-tile
   objects. Keep one material family per building (one wall sheet with its own corner, window and door-frame tiles).
3. **Write the layout JSON** (`docs/layout.md`): floors as `fills`, then walls, then furniture as `entries`, each
   with a `note` saying what it is ("HQ north wall", "locker 3 of 6"). Place every cell of a multi-tile object at
   its offset (`x + gx, y + gy, z + gz`). For a mod's data tables, generate the JSON with an importer instead of
   typing it (see `import_safetown_plus.py`).
4. **Render and LOOK.** Overview at `--scale 0.25 --grid 10`, each zone at `--scale 0.5 --grid 5`, interiors with
   `--z 0 --walls cut`. Read every PNG with the Read tool and describe what you see: what is cut off, misaligned,
   empty, cluttered, turned the wrong way. Fix and render again. Do not trust the JSON: trust the picture.
5. **Lint, fix, re-render.** `lint.py layout.json` until there are no errors and every warning is fixed or has a
   reason. Use `--bounds <zone> --png ... --z 0` to see numbered markers on the picture. Fix hints name the exact
   sprite and square (`add camping_01_13 at 8018,11817,0`, `use crafted_05_16 (faces S)`). Lint is a floor, not a
   goal: a clean lint can still look bad (step 4).
6. **Owner review.** One crop per zone (`--bounds` of the zone + 2 squares margin, `--scale 0.5`), plus the
   overview, each with a one-line summary of what changed. Wait for the owner's "ok" per zone. Bring back what the
   owner points at as a new loop from step 3.
7. **Only then export to the game.** Copy the approved layout into the mod's data (until the export bridge exists:
   by hand or by script, then re-import and diff against the approved JSON), deploy, and check in game with a
   screenshot from the same angle. In-game differences (world ground, existing buildings) go back into the layout.

## Composition rules

- **Zoning first.** Group by function; put noisy / dangerous things (vehicles, generators, fuel) away from
  sleeping and trade. Things used together sit together (counter + shelves + sign; beds + lockers; desk + chair +
  lamp). Leave a clear line of sight from the gate to the main building.
- **Circulation.** Walkways at least 2 squares wide, main paths 3+; pedestrian gates 3+ wide, vehicle gates 5+.
  Keep door-frame squares and the square in front of every door, counter and locker free.
- **Against the walls, facing in.** Tall furniture (lockers, wardrobes, shelves, fridges, counters) stands with
  its back to a wall and its front to the room, never sideways. `Facing` = the direction its front looks.
- **Seats face tables.** Chairs on each side of a table face the table; benches run along tables and fires.
- **Complete objects.** Every cell of every multi-tile object (tables 2x2, tents 2x4, beds 1x2, counters 1x3, flag
  pole base + top). A fragment is always an error.
- **Wall objects on walls.** Wall shelves, signs, wall lamps, flags, satellite dishes need a wall on the side they
  hang on: facing S hangs on the square's north wall, facing E on its west wall. Not over windows or doors.
  Storefront signs drawn at the foot of their frame (mall shop signs, the police Workshop sign; `catalog.py info`
  offset y past ~140 of 256) go on z+1 over the wall, where they show on top of it; on z 0 they lie on the floor.
- **Light the way.** Lamps at both sides of each gate, at building entrances and every 6-8 squares along main
  paths; a lamp at each campfire / work area. Use generator-powered vanilla lamps (Lamp on Pillar, flood lights,
  outdoor wall lamps; `references/sprites.md`), never `streetlight` posts (`lighting_outdoor_01_3`): a generator
  never lights them. Every lamp within 20 squares (centre to centre) and 3 levels of a generator; check with
  `render.py --power` and lint rule `light`.
- **Light inside too.** Walls stop lamp light (vanilla needs a clear line from the lamp), so outdoor lamps leave
  every roofed building dark at night, and a layout-built building has no room, so a wall light switch does nothing.
  Give every roofed room (and each roofed stall, carport, shed) its own ceiling light: the 3-cell fluorescent tube
  or the black hanging bar lamp (`references/sprites.md`), 1 per small room, 2 per room over ~40 squares, along
  the middle of the room. They hang at ceiling height and are not solid, so they may hang over tables and aisles.
- **Generators and campfires go in `power`, not in `entries`.** The mod builds them as working vanilla objects from
  the layout's `power` section (`docs/layout.md`). Give each generator a tidy pad: a concrete slab, a low wire fence
  or a building wall on two or three sides, a fuel drum, the generator facing the open side. The pad must be open
  air (no roof, deck, awning or upper floor above, not inside a closed building: the exhaust poisons people), or a 1x1
  shed with a door and 8 free squares around it (quiet generators need SafeTown 0.9.21+). Keep it off walkways and
  gate lanes, away from sleeping areas (noise radius 20).
- **Signage.** A sign at every shop / clinic / HQ entrance, on the outer wall next to the door. Signs facing S or E
  show their face to the default camera; place them on south / east outer walls (sign on the square outside the
  wall) or on north / west inner walls.
- **Clutter in clusters.** Crates, barrels, pallets, log stacks in groups of 2-5 near where they are used (workshop,
  motor pool, campfire), aligned to the grid, with walking space around. No lone crate in the middle of a yard.
- **No empty slabs.** Break big paved areas: parking rows, barriers, planters, a different floor per zone, a
  border of a darker floor along walls. Equally, do not fill every square: rooms need 2-wide aisles.
- **Rows and rhythm.** Tents, beds and lockers in rows with equal spacing and the same orientation, entrances to
  the walkway. Symmetry around gates and main doors.
- **Roofs and upper floors exactly over the walls.** A building whose walls enclose x1..x2, y1..y2 gets its upper
  floor / roof on exactly x1..x2, y1..y2 (the east / south walls are WallW on x2+1 / WallN on y2+1). An open roof
  ends at its posts: posts (`WallSE`) at the roof's outer corners and edges, not one tile inside.

## Vanilla building conventions

- Walls stand on edges: `WallN` = north edge of its square, `WallW` = west edge. The south wall of a room is the
  WallN of the row below it, the east wall the WallW of the column right of it.
- Corners: one `WallNW` corner piece on the NW square (its `CornerNorthWall` / `CornerWestWall` name the matching
  straight pieces); a `WallSE` post on the square diagonally outside the SE corner closes the outer corner (not if that square has a `WallW`, see Gotchas). Do not
  put corner pieces at the other three corners: a WallNW there makes a one-tile stub.
- Doorways use a door frame tile (`DoorWallN/W`, e.g. `walls_garage_01_43` / `_42`), windows a window wall
  (`WindowN/W`, `_41` / `_40`) of the same family, not gaps in the wall.
- Stairs take three squares: `carpentry_02_96` (bottom) / `_97` / `_98` (top) on (x, y), (x, y-1), (x, y-2)
  climb northwards and land on (x, y-3, z+1); `_88` / `_89` / `_90` climb westwards the same way. The upper floor
  must cover the landing square; vanilla buildings leave no floor over the steps themselves.
- Beds: `Facing` is the foot end; put the head against a wall. Tents: the tiledef `Facing` is not the door side;
  check the door on the variants sheet.
- Known data bug: `crafted_05_18` / `_19` (Crude Tall Locker) say Facing S / E but face N / W; the catalog and
  linter already correct this.

## Gotchas

- Look at the PNG, every time. Most visual faults (odd gaps, mismatched materials, emptiness) have no lint rule.
- The renderer and linter see only the layout, not the map under it. World buildings and terrain are not there:
  check the in-game screenshot after export.
- The game hides a roof over the player only if the room is closed on all sides and at least half of it has a
  `solidfloor` tile one level up: put a plain floor under roof slopes, no `WallSE` post on a square with a `WallW`
  (that wall stops counting), and place garage doors closed (open sprites are no wall).
- Missing sprites render magenta: a typo or a mod tile whose `media` folder is not in the layout.
- Mod tiles: add the mod's `media` folder to the layout `media` list (or `--media`), or the catalog and linter do
  not know their properties.
- Keep the layout the single source: edit the JSON (or the importer), re-render, re-lint. Never hand-fix the game
  and forget the layout.

## Install

This skill lives in the Layout Studio repo at `skill/pz-layout-design/`. To use it in Claude Code, copy the whole
folder to `%USERPROFILE%\.claude\skills\pz-layout-design\` (SKILL.md + references/). Edit it in the repo and copy
again; do not edit the installed copy.
