# PZ Layout Studio

Design Project Zomboid (Build 42.23) map object layouts and SEE them as isometric PNG renders, without running
the game. Made so Claude can place walls, floors and furniture, look at the result, and iterate before anything
goes to a server.

Workflow:

1. Claude picks sprites with the catalog (name, facing, wall edge, multi-tile cells).
2. Claude edits a layout JSON (`docs/layout.md`).
3. Claude renders a PNG (whole area small, then zoomed crops with a coordinate grid) and looks at it (Read tool).
4. Iterate until it looks right; the owner reviews the renders.
5. Only approved layouts go to the server (export bridge: next step, see "Roadmap").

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
.venv\Scripts\python render.py layouts\safetown_plus.json -o renders\hq_inside.png --bounds 8057,11792,8083,11819 --z 0 --walls cut

# catalog: find the right sprite and rotation
.venv\Scripts\python catalog.py search locker Facing=S            # name / CustomName / GroupName / MaterialType
.venv\Scripts\python catalog.py search WallN: garage              # 'Prop:' = has property, 'Prop=v' = value
.venv\Scripts\python catalog.py info crafted_05_16 camping_01_12  # every property, pack, frame offset
.venv\Scripts\python catalog.py sheets garage                     # tilesheet names
.venv\Scripts\python catalog.py sheet walls_garage_01 -o renders\sheets\walls_garage_01.png
#   contact sheet: each tile on its diamond (yellow = north edge, cyan = west edge), index, wall type,
#   F<facing>, g<SpriteGridPos>, C = container, name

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

## Claude workflow and conventions

- Start with `catalog.py sheet <tilesheet>` for any sheet you place from: it shows where each tile stands on its
  square and which way it faces. Re-check `Facing` and `SpriteGridPos` with `catalog.py info` before placing.
- Walls stand on square edges: WallN on the north edge, WallW on the west edge. South / east walls of a room are
  the WallN of the next row / WallW of the next column. Corners: a WallNW piece on the NW square, a WallSE post at
  the SE corner square.
- Multi-tile furniture (`SpriteGridPos`): place every cell; one cell alone is a fragment (half a bed, a quarter
  table). `x,y,z` grid positions span levels (flagpoles).
- Wall-mounted objects (`attachedN/W`, `MoveType = WallObject`, `IsHigh`) need a wall on that side of their
  square.
- Render a whole-area overview at `--scale 0.25 --grid 10`, then each area at `--scale 0.5 --grid 5`, then rooms
  with `--z 0 --walls cut`. Read every PNG; fix; render again.

## Layout

```
render.py, catalog.py                     CLIs
import_safetown_plus.py, import_outpostplus.py
pzls/pzpack.py      .pack reader (PZPK v1 + legacy), index cache
pzls/tiledefs.py    .tiles reader (tdef v1 + legacy), merged properties, wall/layer helpers
pzls/sprites.py     SpriteStore: lookup across packs, disk + memory cache, scaling, wall cut-away
pzls/iso.py         projection math and draw order
pzls/render.py      renderer
pzls/layout.py      layout JSON load / validate / expand / save
pzls/luamini.py     sandboxed Lua 5.1 interpreter for importers
docs/formats.md     game file formats found;  docs/layout.md  layout JSON schema
docs/game-bridge.md how the SafeTown mod applies / removes / exports a layout in game
layouts/            demo layouts (imported);  renders/  output PNGs (git-ignored)
tests/              pytest (synthetic packs/tiles + optional checks on the installed game)
```

## Roadmap (not in this MVP)

- **Linter** (`lint.py`, will plug in after `layout.load` and reuse `SpriteStore.tiledefs`): incomplete
  multi-tile objects (`SpriteGridPos`), facing that does not match the nearest wall, wall objects without a wall,
  objects inside walls, duplicate pieces, upper floors without walls under their edge, unknown sprites.
- **In-game bridge**: done on the mod side (SafeTown `SafeTown_LayoutBridge.lua`): the layout JSON is copied to the
  server and applied / removed / exported from the admin menu, see [docs/game-bridge.md](docs/game-bridge.md).
- **Claude skill**: the workflow above as a skill that drives catalog -> edit -> render -> review.
