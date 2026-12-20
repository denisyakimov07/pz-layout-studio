"""Reader for Project Zomboid binary tile definitions (.tiles), magic "tdef" (B42) or legacy headerless.

Layout (little-endian, see docs/formats.md):

    "tdef"  int32 version (1)  int32 tilesetCount
    tileset: line name, line imageName, int32 columns, int32 rows, int32 id, int32 tileCount
             tile (tileCount times, index = row * columns + col): int32 propCount, propCount x (line key, line value)
    line = UTF-8 bytes terminated by "\\n"

The sprite name of tile i in tileset "walls_garage_01" is "walls_garage_01_<i>". Flag properties have an empty value.
"""
import struct
from dataclasses import dataclass, field
from pathlib import Path


class TileDefFormatError(Exception):
    pass


@dataclass
class Tileset:
    name: str
    image: str
    cols: int
    rows: int
    id: int
    count: int
    source: str
    tiles: list = field(default_factory=list)   # list of dict (props), index = tile index


def read_tiles(path):
    """Parse one .tiles file. Returns list[Tileset]."""
    path = Path(path)
    data = path.read_bytes()
    pos = 0

    def i32():
        nonlocal pos
        if pos + 4 > len(data):
            raise TileDefFormatError(f"{path.name}: unexpected end at {pos}")
        v = struct.unpack_from("<i", data, pos)[0]
        pos += 4
        return v

    def line():
        nonlocal pos
        e = data.find(b"\n", pos)
        if e < 0:
            raise TileDefFormatError(f"{path.name}: unterminated string at {pos}")
        v = data[pos:e].decode("utf-8", "replace")
        pos = e + 1
        return v

    if data[:4] == b"tdef":
        pos = 4
        version = i32()
        if version != 1:
            raise TileDefFormatError(f"{path.name}: unsupported tdef version {version}")
    n = i32()
    if n < 0 or n > 100000:
        raise TileDefFormatError(f"{path.name}: bad tileset count {n}")
    out = []
    for _ in range(n):
        name = line()
        image = line()
        cols, rows, tid, count = i32(), i32(), i32(), i32()
        ts = Tileset(name, image, cols, rows, tid, count, path.name)
        for _ in range(count):
            pc = i32()
            props = {}
            for _ in range(pc):
                k = line()
                v = line()
                props[k] = v
            ts.tiles.append(props)
        out.append(ts)
    if pos != len(data):
        raise TileDefFormatError(f"{path.name}: {len(data) - pos} trailing bytes")
    return out


# Properties worth showing next to a sprite (catalog output, contact sheets).
KEY_PROPS = [
    "CustomName", "GroupName", "Facing", "IsoType", "SpriteGridPos",
    "WallN", "WallW", "WallNW", "WallSE", "WindowN", "WindowW", "DoorWallN", "DoorWallW", "doorN", "doorW",
    "WallNTrans", "WallWTrans", "attachedN", "attachedW", "attachedE", "attachedS",
    "collideN", "collideW", "HoppableN", "HoppableW", "TallHoppableN", "TallHoppableW",
    "solid", "solidtrans", "solidfloor", "BlocksPlacement", "container", "ContainerCapacity",
    "IsLow", "IsHigh", "IsTable", "IsTableTop", "IsMoveAble", "floor", "FloorOverlay", "WallOverlay",
    "TileOverlay", "stairsBN", "stairsMN", "stairsTN", "stairsBW", "stairsMW", "stairsTW", "tree", "vegitation",
]


def wall_kind(props):
    """Short wall/edge type of a tile: N, W, NW, SE, door/window variants, or ''."""
    for k, label in (("WallNW", "NW"), ("WallN", "N"), ("WallW", "W"), ("WallSE", "SE"),
                     ("WindowN", "winN"), ("WindowW", "winW"), ("DoorWallN", "doorframeN"), ("DoorWallW", "doorframeW"),
                     ("doorN", "doorN"), ("doorW", "doorW"), ("WallNTrans", "N~"), ("WallWTrans", "W~"),
                     ("HoppableN", "hopN"), ("HoppableW", "hopW"), ("TallHoppableN", "tallN"), ("TallHoppableW", "tallW"),
                     ("collideN", "colN"), ("collideW", "colW"), ("attachedN", "attN"), ("attachedW", "attW"),
                     ("attachedE", "attE"), ("attachedS", "attS")):
        if k in props:
            return label
    return ""


def layer_of(props):
    """Default render layer for a sprite from its properties: floor, wall or object."""
    if "solidfloor" in props or "FloorOverlay" in props or "floor" in props or "diamondFloor" in props:
        if "solidfloor" in props or "diamondFloor" in props:
            return "floor"
        return "overlay"
    if any(k in props for k in ("WallN", "WallW", "WallNW", "WallSE", "WindowN", "WindowW", "DoorWallN",
                                "DoorWallW", "WallNTrans", "WallWTrans", "WallNWTrans", "doorN", "doorW")):
        return "wall"
    return "object"


class TileDefs:
    """Merged properties of every sprite name over several .tiles files (later files update earlier ones)."""

    def __init__(self, paths=()):
        self.props = {}       # sprite name -> dict
        self.tilesets = {}    # tileset name -> Tileset
        self.source = {}      # sprite name -> file name
        for p in paths:
            self.add_file(p)

    def add_file(self, path):
        for ts in read_tiles(path):
            prev = self.tilesets.get(ts.name)
            if prev is None or ts.count > prev.count:
                self.tilesets[ts.name] = ts
            for i, props in enumerate(ts.tiles):
                name = f"{ts.name}_{i}"
                if name in self.props:
                    self.props[name].update(props)
                else:
                    self.props[name] = dict(props)
                    self.source[name] = ts.source

    def get(self, name):
        return self.props.get(name, {})

    def __contains__(self, name):
        return name in self.props

    def tileset_of(self, name):
        """(tileset name, index) of a sprite name, or (name, None)."""
        base, _, idx = name.rpartition("_")
        if base and idx.isdigit():
            return base, int(idx)
        return name, None
