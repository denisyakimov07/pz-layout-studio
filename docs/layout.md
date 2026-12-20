# Layout file format (`pzls-layout/1`)

One JSON object. Coordinates are absolute world squares (x, y) and levels (z, 0 = ground). The saver writes one
entry / fill / zone / label per line, so diffs stay readable.

```json
{
  "format": "pzls-layout/1",
  "name": "SafeTown plus 0.9.12 (current)",
  "description": "free text",
  "media": ["../mods/MyMod/42/media"],
  "bounds": {"x1": 7984, "y1": 11764, "x2": 8100, "y2": 11838},
  "zones": [
    {"name": "HQ", "x1": 8060, "y1": 11800, "x2": 8081, "y2": 11817, "z": 0, "color": "#55ccff"}
  ],
  "labels": [
    {"x": 8002, "y": 11786, "z": 0, "text": "firearms"}
  ],
  "fills": [
    {"x1": 8007, "y1": 11780, "x2": 8083, "y2": 11822, "z": 0, "sprite": "blends_street_01_86", "layer": "floor",
     "skip": [{"x1": 8042, "y1": 11782, "x2": 8058, "y2": 11792}], "note": "yard asphalt"}
  ],
  "entries": [
    {"x": 8060, "y": 11800, "z": 0, "sprite": "walls_garage_01_37", "layer": "wall", "note": "HQ north wall"},
    {"x": 8068, "y": 11805, "z": 0, "sprite": "crafted_02_90", "note": "desk left half"}
  ]
}
```

| key | required | meaning |
|---|---|---|
| `entries[]` | yes | placed objects: `x`, `y` (integers), `z` (default 0), `sprite`; optional `layer`, `note`; any other keys (e.g. `north`, `kind`) are kept and ignored by the renderer |
| `entries[].layer` | no | `floor`, `overlay` (floor decal), `wall`, `object`. Default: from the sprite's tile properties (`solidfloor` -> floor, `Wall*`/`Window*`/`Door*` -> wall, else object) |
| `fills[]` | no | rectangles of one sprite (`x1..x2`, `y1..y2` inclusive), expanded in order BEFORE the entries; `layer` defaults to `floor`; `skip` = holes |
| `bounds` | no | default render area (inclusive squares); else the extent of fills + entries |
| `zones[]` | no | named rectangles drawn as outlines with their name |
| `labels[]` | no | text at a square's centre |
| `media[]` | no | extra mod `media/` folders whose `texturepacks/*.pack` and `*.tiles` are searched before the game's; relative to the layout file |

Rules the renderer applies:

- One floor per square and level: the LAST floor listed wins (fills first, then entries), like setting a square's
  floor in game. Overlays and everything else stack.
- Inside a square: walls are drawn before objects, objects in the order listed (put a merchandise overlay after its
  counter).
- Edges: a wall on the south side of square (x, y) is a WallN on (x, y + 1); a wall on the east side is a WallW
  on (x + 1, y). A closed room x1..x2, y1..y2 = WallN on row y1 and row y2 + 1, WallW on column x1 and column x2 + 1,
  a WallNW piece on (x1, y1) and a WallSE post on (x2 + 1, y2 + 1).
- Multi-tile objects: place every cell, cell (gx, gy) of `SpriteGridPos` at (x + gx, y + gy) (`catalog.py search`
  shows it).

Python API: `pzls.layout.load / validate / expand / save`, `pzls.render.render(layout, SpriteStore(...))`.
