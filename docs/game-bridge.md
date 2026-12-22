# Game bridge: putting a layout into the world

A layout drawn here (`pzls-layout/1`, see [layout.md](layout.md)) is built in Project Zomboid by the SafeTown mod
(repo `pz-safetown`, module `SafeTown/42/media/lua/server/SafeTown/SafeTown_LayoutBridge.lua`). No Workshop
publish is needed to iterate: copy the JSON to the server and apply it from the admin menu.

## Where the file goes

`Zomboid/mod_storage/safetown/SafeTown/layouts/<name>.json` on the server (VM120:
`/opt/zomboid-modpack/data/mod_storage/safetown/SafeTown/layouts/`, `/data/safetown/layouts/` inside the portal
container). Name: letters, digits, `_ - .`, at most 64 characters. Create the `layouts/` folder with the first file.

## What the mod reads

- `entries[]`: `x, y, z` (default 0), `sprite`, `layer` (`floor | wall | object | overlay`; missing = from the tile
  properties, same rule as `pzls/tiledefs.py layer_of`).
- `fills[]`: rect + `sprite`, `z`, `layer` (default `floor`), `skip[]` holes; expanded before the entries, the last
  floor of a square wins.
- `clear[]` (bridge-only extension, ignored by the studio): `{x1, y1, x2, y2, z, natural, classic, floors}` rects
  whose untagged objects are removed before placing. Natural ground / vegetation only with `"natural": true` (or
  top-level `"clearNatural": true`), SafeTown's classic walls / towers / yard pieces only with `"classic": true`.
  A clear keeps every floor, except `"floors": true` (SafeTown 0.9.14+, older versions ignore the key): on levels
  above 0 it also removes untagged floors, only where nothing but this layout's own objects stays on the square
  (never level 0, never a floor of a layout or of SafeTown). Every rect covering a square runs, in list order, and
  each counts its own skips in the status reasons, so put the classic rects before broad natural ones.
- `power` (SafeTown 0.9.15+; older versions ignore the key): `generators[]` and `campfires[]`, see "Power" below
  and [layout.md](layout.md).
- Ignored: `bounds`, `zones`, `labels`, `anchors`, `media`, `note`, `north` and any other key. A validation error
  rejects the whole file (the admin gets the first error, the server log has the rest).

## How it is placed

- Floors replace the square's floor sprite (the old sprite and blend tiles are remembered and restored on removal);
  grass under a built floor is dropped like a vanilla floor. Upper levels get a new floor square.
- Walls first, then objects, in file order, through the vanilla Brush Tool placement: the tile properties decide the
  object class (wall, door, window, container, stove, light switch ...). Multi-tile furniture = one entry per cell,
  placed exactly as listed, so the studio must list every cell with its own sprite.
- `overlay` entries attach to the object listed just before them on the square, else to the floor (floor decals
  always go on the floor). `WallOverlay` sprites (posters, signs): facing S / E hang on the wall of their own square
  (so that wall must be listed on the same square), facing N / W become their own object.
- Every placed object carries `modData.SafeTownLayout = <name>`.

## Power (SafeTown 0.9.15+)

The `power` section is the only way a layout gets generators and campfires; their tiles in `entries` / `fills` are
a lint error (`power` rule), because a placed tile is not a working generator and a placed campfire tile is replaced
by the game's campfire system on chunk load.

- `generators[]`: the mod builds a real vanilla generator from `item` (default `Base.Generator_Yellow`) on the
  square with the given `facing`, connected, fuel full and running, and keeps it so: fuel topped up and condition
  restored, it cannot be picked up, turned off or broken by players. Everything else is the vanilla generator:
  20-square / 3-level power range, noise radius 20, carbon monoxide only when the square is not exterior. So a
  pad must be open air, or a 1x1 shed with a door and 8 free squares around it (lint rule `power`; quiet generators
  need SafeTown 0.9.21+).
- `campfires[]`: the mod creates a vanilla campfire on the square and keeps it lit and fuelled; light, warmth and
  cooking work as in vanilla.
- Lights are ordinary vanilla lamps in `entries` that take power from these generators: Lamp on Pillar
  `carpentry_02_59..62`, flood lights `lighting_outdoor_01_48..51`, wall lamps `lighting_outdoor_01_24..41`.
  Street posts with the `streetlight` flag (`lighting_outdoor_01_3`) never light from a generator (lint rule
  `light`). Mod-side fake light sources (`mod_config.live_lights_points`) are not used any more: layout B dropped
  them.
- Versions before 0.9.15 ignore the section: the layout then applies without generators, campfires or powered
  lights.

## Commands

Admin menu (right click, admin) "SafeTown (admin)" -> "Layouts (Layout Studio)":

| Item | Does |
|---|---|
| Apply layout `<name>` / Apply layout... | build the file; again = idempotent diff (missing pieces added, dropped ones removed) |
| Remove layout `<name>` / Remove layout... | delete only this layout's tagged objects, restore its floors and overlays |
| Export layout (safe zone) | write every object of the safe zone to `layouts/export-YYYYMMDD-HHMMSS.json` |
| Layouts status | status and totals of every layout |

Without the game client: write `layouts/request.json`
`{"id": <increasing number>, "action": "apply|remove|export|status", "name": "<name>", "bounds": {...}}`; the server
polls it every 15 s and runs each `id` once. Results: `layouts/status.json` and `[SafeTown] [Layout]` lines in the
server log (`'<name>' APPLIED ...: placed N, floors N, overlays N, removed N, ... | skipped / kept: <reason> xN`).

## Export format

Same schema: `x, y, z, sprite, layer, i` (index on the square) plus `tag` (`storeObjID | SafeTownLayout |
SafeTown | none`), `natural: true` for ground and vegetation, `kind` (object class), `container`, `north`; overlays
follow their host as `layer: "overlay"` entries with `on` = host sprite. Unloaded squares are skipped (counted in
`counts.unloadedColumns`). Use it to diff the built camp against the drawn one, or as the start of a new layout.

## Safety rules (enforced by the mod)

Never deleted by apply, remove or clear: containers holding items, objects linked to a Shops and Traders store
(`storeObjID`), the locker terminal, the incinerator, players / NPCs / zombies / vehicles / corpses / world items /
fire, untagged world objects outside `clear[]`, other layouts' objects. On shop crate squares, the locker terminal
and the incinerator square the layout's containers and solid objects are skipped (floors, walls and overlays are
placed). The classic SafeTown outpost (sandbox `ClassicOutpost`, portal `layouts.classic`) is either off or skips
every column a layout owns.

## Iteration loop

1. Edit and render the layout here (`render.py layouts\<name>.json -o renders\<name>.png --grid 10`), read the PNG.
2. Copy `layouts/<name>.json` to the server folder above.
3. In game: Apply layout `<name>` (or a `request.json` with `"action": "apply"`), look at it in game.
4. Export layout -> compare the export with the file, fix, repeat from 1. Re-applying is safe.
