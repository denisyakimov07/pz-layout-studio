# Layout file format (`pzls-layout/1`)

One JSON object. Coordinates are absolute world squares (x, y) and levels (z, 0 = ground). The saver writes one
entry / fill / zone / label / anchor per line, so diffs stay readable.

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
  "anchors": [
    {"x": 8020, "y": 11779, "z": 0, "name": "gate ped", "role": "gate"},
    {"x": 8003, "y": 11786, "z": 0, "name": "shops north", "role": "use"}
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
| `anchors[]` | no | squares a player must be able to walk to: `x`, `y`, `z` (default 0), `name`, optional `role`. Checked by `lint.py` (rule `reach`), drawn as green triangles. See below |
| `media[]` | no | extra mod `media/` folders whose `texturepacks/*.pack` and `*.tiles` are searched before the game's; relative to the layout file |
| `power` | no | generators and lit campfires the mod creates and keeps running: see "Power section" below. Not objects: a generator or campfire sprite in `entries` / `fills` is a lint error |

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

Anchors (`anchors[]`, optional; layouts without them save exactly as before):

| role | meaning |
|---|---|
| `gate`, `spawn` | where walking starts: outside a gate, a spawn point. The reach check starts from all of them |
| `use` | the square a player stands on to use something: in front of a shop counter, a locker terminal, a workbench |
| `door` | a doorway that must stay open |
| (none) | any other square that must be reachable, e.g. the landing at the top of a staircase (`z` 1) |

`lint.py` walks from the `gate`/`spawn` anchors (or, when there are none, from the first anchor; with no anchors at
all, from the border of `bounds`) through squares without solid objects, across edges without blocking walls, and up
or down stairs. Every anchor must be reached and must not stand on a solid object. Put a gate anchor on the free
square just OUTSIDE the gate, a `use` anchor on the square where the player stands, not on the counter itself.

Power section (`power`, optional; layouts without it save exactly as before):

```json
"power": {
  "generators": [
    {"x": 8036, "y": 11792, "z": 0, "facing": "E", "item": "Base.Generator_Yellow", "note": "generator 1"}
  ],
  "campfires": [
    {"x": 8020, "y": 11808, "z": 0, "note": "fire court"}
  ]
}
```

| key | meaning |
|---|---|
| `generators[]` | `x`, `y` (integers), `z` (default 0), `facing` `N/S/E/W` (default `S`), `item` (default `Base.Generator_Yellow`; also `Base.Generator`, `Base.Generator_Old`, `Base.Generator_Blue`), optional `note` |
| `campfires[]` | `x`, `y`, `z` (default 0), optional `note` |

A generator and a campfire never share a square. The renderer draws generators with the item's sprite for the
facing (`appliances_misc_01_*`, Yellow: E 8 / S 9 / W 10 / N 11) and campfires as the lit `camping_01_5`. The game
side (SafeTown 0.9.15+, [game-bridge.md](game-bridge.md)) builds them as real vanilla objects. Lint rules `power`
and `light` check them ([lint.md](lint.md)). `render.py --power` draws the coverage: every square powered (yellow)
or not (red), each generator's 20-square range, every light ringed.

Vanilla generator rules used here: power reaches squares whose centre is within 20 squares of the generator's
(straight line) and up to 3 levels up or down. The exhaust (carbon monoxide) only hurts when the generator square
is not exterior, so a pad must be open air: no roof, floor, deck or awning above, not in a closed building (fences are
fine). Exception: a 1x1 shed of its own with a door and 1 free square to every other building, diagonals too; the
game then treats it as a separate building and only the shed is toxic. Noise radius 20. Lamps with the `streetlight` flag (`lighting_outdoor_01_3` street posts, the Blue Cross
sign `location_community_medical_01_80/81`) never take generator power.

Python API: `pzls.layout.load / validate / expand / save`, `pzls.render.render(layout, SpriteStore(...))`,
`pzls.power` (coverage helpers).

Extra keys for the SafeTown bridge (optional; the renderer and `lint.py` ignore them, the mod reads them, see
[game-bridge.md](game-bridge.md)). They are kept when a layout is loaded and saved:

`mannequins` (top level list): which vanilla outfit the mod puts on each placed mannequin. The sprite alone cannot
dress it (see [vanilla-refs.md](vanilla-refs.md)), so the entry list places the mannequin and this list dresses it.

```json
"mannequins": [
  {"store": "Food", "shop": "food", "x": 8003, "y": 11787, "z": 0, "sprite": "location_shop_mall_01_73",
   "script": "FemaleBlack01", "outfit": ["Base.Hat_ChefHat", "Base.Jacket_Chef", "Base.Apron_White"]}
]
```

| key | meaning |
|---|---|
| `store`, `shop` | the store (unit) the mannequin stands in and the shop id of the counter it advertises |
| `x`, `y`, `z` | the square; the mannequin sprite is also an ordinary entry on that square (on top of a Mannequin Stand) |
| `sprite` | the mannequin sprite placed there (pose / rotation) |
| `script` | the mannequin script (`FemaleBlack01`, `MaleBlack03`, ...) the game derives from the sprite |
| `outfit[]` | full item types (`Base.Jacket_Chef`, ...) of the clothes to wear; vanilla items only |

`mod_config` (top level object, as in [safetown-concepts.md](safetown-concepts.md)): the proposed
`SafeTown_Config.lua` values. Keys used by the 56 shell (`layouts/safetown/shoprow/`): `OutpostX`, `OutpostY`,
`OutpostZ` (the NW corner of the interior, 7992,11782,0), `OutpostSize` (56, so the interior is 7992-8047 x
11782-11837), `GateWidth` (5; the gate stays at x 8017-8021), `ZoneX1/Y1/X2/Y2` (proposed NonPvp zone
7977..8063 x 11764..11853) with `ZoneNote`, `IncineratorX/Y/Z`, `WorkerHomeX/Y/Z`, `LockerX/Y/Z`, `LockerFacing`,
`GuardCount`, `Towers`, `PatrolCount` and `live_shops` (one `{id, crate {x, y, z, facing}, stall}` per shop: the
counter square and the stall name). `mod_anchors` (name -> position) carries the matching key points: shops, gate,
guards, incinerator, locker, spawn, worker home.
