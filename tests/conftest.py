import io
import os
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pzls import config  # noqa: E402


def _s(text):
    b = text.encode("latin-1")
    return struct.pack("<i", len(b)) + b


def make_pack(path, sprites, legacy=False, page_size=(256, 256)):
    """Write a one-page pack. sprites: list of (name, (r,g,b,a), x, y, w, h, ox, oy, fw, fh)."""
    from PIL import Image

    page = Image.new("RGBA", page_size, (0, 0, 0, 0))
    for name, color, x, y, w, h, *_ in sprites:
        page.paste(Image.new("RGBA", (w, h), color), (x, y))
    buf = io.BytesIO()
    page.save(buf, "PNG")
    png = buf.getvalue()
    out = b"" if legacy else b"PZPK" + struct.pack("<i", 1)
    out += struct.pack("<i", 1) + _s("Page0") + struct.pack("<ii", len(sprites), 1)
    for name, _c, x, y, w, h, ox, oy, fw, fh in sprites:
        out += _s(name) + struct.pack("<8i", x, y, w, h, ox, oy, fw, fh)
    if legacy:
        out += png + b"\xef\xbe\xad\xde"
    else:
        out += struct.pack("<i", len(png)) + png
    Path(path).write_bytes(out)
    return path


def make_tiles(path, tilesets):
    """tilesets: list of (name, cols, rows, [props dict per tile])."""
    out = b"tdef" + struct.pack("<ii", 1, len(tilesets))
    for i, (name, cols, rows, tiles) in enumerate(tilesets):
        out += (name + "\n").encode() + (name + ".png\n").encode()
        out += struct.pack("<iiii", cols, rows, 100 + i, len(tiles))
        for props in tiles:
            out += struct.pack("<i", len(props))
            for k, v in props.items():
                out += (k + "\n" + v + "\n").encode()
    Path(path).write_bytes(out)
    return path


@pytest.fixture
def media(tmp_path):
    """A fake mod media folder: one pack with a floor, a WallN, a WallW and a crate; one .tiles file."""
    m = tmp_path / "media"
    (m / "texturepacks").mkdir(parents=True)
    make_pack(m / "texturepacks" / "Test.pack", [
        ("t_floor_0", (200, 0, 0, 255), 0, 0, 128, 64, 0, 192, 128, 256),
        ("t_wall_0", (0, 0, 200, 255), 128, 0, 66, 226, 60, 0, 128, 256),   # WallN: right half of the frame
        ("t_wall_1", (0, 200, 0, 255), 194, 0, 62, 226, 0, 0, 128, 256),    # WallW: left half
        ("t_crate_0", (250, 250, 0, 255), 0, 64, 40, 40, 44, 180, 128, 256),
    ])
    make_tiles(m / "Test.tiles", [
        ("t_floor", 1, 1, [{"solidfloor": "", "FloorMaterial": "Concrete"}]),
        ("t_wall", 2, 1, [{"WallN": "", "wall": ""}, {"WallW": "", "wall": ""}]),
        ("t_crate", 1, 1, [{"CustomName": "Crate", "Facing": "E", "container": "crate"}]),
    ])
    return m


@pytest.fixture
def store(media, tmp_path):
    from pzls.sprites import SpriteStore

    return SpriteStore(media_dirs=[media], game=False, cache_dir=tmp_path / "cache")


GAME_MEDIA = config.game_media()
needs_game = pytest.mark.skipif(not (GAME_MEDIA / "texturepacks" / "Tiles2x.floor.pack").exists() or
                                os.environ.get("PZLS_NO_GAME") == "1", reason="game install not found")
