# Game file formats (Project Zomboid Build 42.23)

Verified on the Steam install of 42.23 (`media/texturepacks/*.pack`, `media/tile_definitions/*.tiles`) and on the
packs of the old SafeTownOutpostPlus mod. Every file parses to its last byte. Fields marked UNCERTAIN were not
confirmed against the game code.

## Texture packs (`.pack`), "PZPK" v1

All integers are little-endian int32. `str` = int32 byte length + that many bytes (ASCII).

```
"PZPK"                       4 bytes magic
int32 version                = 1
int32 pageCount
page (pageCount times):
    str   pageName           e.g. "Tiles2x0"
    int32 entryCount
    int32 hasMask            = 1 in every pack seen (UNCERTAIN: click/alpha mask flag)
    entry (entryCount times):
        str   name           sprite name, e.g. "walls_garage_01_33"
        int32 x, y           sub-image rectangle in the page PNG
        int32 w, h
        int32 offX, offY     where the trimmed sub-image is drawn inside the frame
        int32 frameW, frameH untrimmed frame size: 128 x 256 for a 2x tile, 384 x 512 for jumbo trees
    int32 pngLength
    pngLength bytes          the page PNG (1024 x 1024 or larger, RGBA)
```

Legacy (B41) packs have no magic/version: the file starts with `pageCount`, and each page's PNG is not
length-prefixed but followed by `0xDEADBEEF` (`EF BE AD DE`). `pzls/pzpack.py` reads both; B42.23 ships only PZPK.

Sprites are trimmed: a floor tile is a 126 x 64 sub-image at (0, 192) in its 128 x 256 frame, a WallN is 66 x 226
at (60, 0), a WallW 66 x 226 at (0, 0). The first pack that has a name wins; the game packs are searched in this
order: `Tiles2x.floor`, `Tiles2x`, `JumboTrees2x`, `B42ChunkCaching2x.floor`, `B42ChunkCaching2x`, `Overlays2x`.
Only 62 names (`fixtures_overlay_counters_01_*`) collide between `Tiles2x` and `Overlays2x`. B42 has no 1x packs.

Counts in 42.23: Tiles2x 35,591 sprites / 367 pages, Tiles2x.floor 2,372, JumboTrees2x 110, Overlays2x 1,347.

## Tile definitions (`.tiles`), "tdef" v1

```
"tdef"                       4 bytes magic
int32 version                = 1
int32 tilesetCount
tileset (tilesetCount times):
    line  name               e.g. "walls_garage_01"        (line = UTF-8 bytes up to "\n")
    line  imageName          e.g. "walls_garage_01.png"
    int32 columns            8 for vanilla sheets
    int32 rows
    int32 id                 per-file tileset id (UNCERTAIN: used in the numeric sprite id, with the mod.info
                             tiledef fileNumber; not needed for rendering)
    int32 tileCount          = columns * rows
    tile (tileCount times, tile index i = row * columns + col, sprite name "<name>_<i>"):
        int32 propertyCount
        propertyCount x (line key, line value)      flags have an empty value
```

A file without the magic is read as the legacy layout (starts at `tilesetCount`). The readable twin
`*.tiles.txt` in the game folder has the same content. `pzls/tiledefs.py` merges several files: a later file
(e.g. `tiledefinitions_noiseworks.patch.tiles`) updates the properties of tiles already defined.

Properties that matter for layout (counts are tiles in `newtiledefinitions.tiles`):

| property | meaning |
|---|---|
| `WallN` / `WallW` (1593 / 1591) | wall on the square's north / west edge |
| `WallNW` (240) | both edges in one sprite (a corner) |
| `WallSE` (571) | thin corner post at the square's top vertex: closes the joint where walls meet |
| `WindowN/W`, `DoorWallN/W`, `doorN/W`, `WallNTrans/WTrans` | window walls, door frames, doors, see-through walls |
| `Facing` (N/S/E/W) | the side the object's front looks at |
| `SpriteGridPos` ("x,y" or "x,y,z") | this tile's cell in a multi-tile object; all cells must be placed |
| `CustomName`, `GroupName` | the in-game name, e.g. "Crude Tall" + "Locker" |
| `container` | container type (has inventory) |
| `solid`, `solidtrans`, `BlocksPlacement` | blocks movement / blocks building |
| `solidfloor`, `diamondFloor`, `FloorOverlay` | floor tiles and floor decals |
| `attachedN/W/E/S`, `MoveType = WallObject`, `IsHigh` | wall-mounted objects (need a wall on that side) |
| `IsoType` | Java class of the object (IsoCompost, ...) |
| `invisible` | tile not drawn (e.g. the hidden cells of a big tent) |

## Projection (2x tiles)

From `IsoUtils.XToScreen/YToScreen` with `TileScale = 2`:

```
screenX = (x - y) * 64
screenY = (x + y) * 32 - z * 192
```

`(x, y, z)` is the diamond's TOP vertex of square (x, y). A diamond is 128 x 64 px, a storey 192 px. A sprite's
128 x 256 frame is drawn at `(screenX - 64, screenY - 192)` (`IsoObject.offsetX = 32 * TileScale`,
`offsetY = 96 * TileScale`), so the diamond is the bottom 64 px of the frame. Walls stand on the diamond's upper
edges: WallN on the top-to-right edge (north edge), WallW on the top-to-left edge (west edge).

Frames bigger than 128 x 256 (jumbo trees, 384 x 512) are drawn bottom-centre on the diamond's bottom vertex in
this tool. UNCERTAIN: not checked against the game's tree renderer, but the trunks land on the right squares.

Draw order used by the renderer: per level (z ascending) all floors first, then walls and objects back to front by
`x + y`, then `x`, walls before objects inside a square, then the order listed.
