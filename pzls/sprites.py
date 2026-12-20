"""SpriteStore: look up a sprite by name across packs, extract it once, cache it on disk and in memory.

Disk cache: cache/sprites/<pack key>/<sprite>.png (trimmed image) - the frame offset comes from the pack index.
"""
import re
from pathlib import Path

from . import config
from .pzpack import Pack
from .tiledefs import TileDefs

_BAD = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def _safe(name):
    return _BAD.sub(lambda m: "%%%02X" % ord(m.group(0)), name)


class Sprite:
    """A trimmed RGBA image plus where it sits inside its frame."""

    __slots__ = ("name", "image", "ox", "oy", "fw", "fh", "pack")

    def __init__(self, name, image, ox, oy, fw, fh, pack):
        self.name, self.image, self.ox, self.oy, self.fw, self.fh, self.pack = name, image, ox, oy, fw, fh, pack


class SpriteStore:
    def __init__(self, media_dirs=(), game=True, cache_dir=None, tiledefs=True):
        """media_dirs: extra mod media folders (packs + .tiles), searched BEFORE the game (mods override)."""
        self.cache_dir = Path(cache_dir) if cache_dir else config.CACHE
        self.packs = []
        tiles = []
        for m in media_dirs:
            for p in config.media_packs(m):
                self.packs.append(Pack(p, self.cache_dir))
            tiles += config.media_tiledefs(m)
        if game:
            gm = config.game_media()
            for name in config.GAME_PACKS:
                p = gm / "texturepacks" / name
                if p.exists():
                    self.packs.append(Pack(p, self.cache_dir))
            game_tiles = [gm / t for t in config.GAME_TILEDEFS if (gm / t).exists()]
            tiles = game_tiles + tiles
        self.tiledefs = TileDefs(tiles) if tiledefs else TileDefs()
        self._mem = {}
        self._scaled = {}

    def find(self, name):
        for p in self.packs:
            if name in p.entries:
                return p
        return None

    def __contains__(self, name):
        return self.find(name) is not None

    def names(self):
        seen = set()
        for p in self.packs:
            seen.update(p.entries)
        return seen

    def get(self, name):
        """Sprite or None when no pack has it."""
        s = self._mem.get(name)
        if s is not None or name in self._mem:
            return s
        pack = self.find(name)
        if pack is None:
            self._mem[name] = None
            return None
        from PIL import Image

        e = pack.entries[name]
        f = self.cache_dir / "sprites" / pack.key / (_safe(name) + ".png")
        img = None
        if f.exists():
            try:
                img = Image.open(f)
                img.load()
                if img.mode != "RGBA":
                    img = img.convert("RGBA")
            except OSError:
                img = None
        if img is None:
            img, _ = pack.extract(name)
            f.parent.mkdir(parents=True, exist_ok=True)
            img.save(f)
        s = Sprite(name, img, e.ox, e.oy, e.fw, e.fh, pack.path.name)
        self._mem[name] = s
        return s

    def scaled(self, name, scale, cut=None):
        """(image, dx, dy) for drawing at `scale`, dx/dy = scaled offset of the trimmed image from the frame's
        top-left corner. None if the sprite is missing.

        cut: None, or (keep_px, ghost_alpha): wall cut-away - keep only the pixels up to keep_px (frame px) above
        the diamond's upper edges (where every wall sprite stands), the rest gets ghost_alpha (0..255) opacity.
        """
        k = (name, scale, cut)
        if k in self._scaled:
            return self._scaled[k]
        s = self.get(name)
        if s is None:
            self._scaled[k] = None
            return None
        img = s.image
        if cut is not None and s.fw == 128 and s.fh == 256:
            img = _cut_wall(img, s.ox, s.oy, *cut)
        if scale == 1:
            r = (img, s.ox, s.oy)
        else:
            from PIL import Image

            x0, y0 = round(s.ox * scale), round(s.oy * scale)
            x1, y1 = round((s.ox + img.width) * scale), round((s.oy + img.height) * scale)
            w, h = max(1, x1 - x0), max(1, y1 - y0)
            r = (img.resize((w, h), Image.LANCZOS if scale >= 0.5 else Image.BOX), x0, y0)
        self._scaled[k] = r
        return r


_CUT_MASKS = {}


def _cut_mask(keep, ghost):
    """128x256 'L' mask: 255 within `keep` px above the diamond's upper edges, `ghost` above that."""
    from PIL import Image

    k = (keep, ghost)
    m = _CUT_MASKS.get(k)
    if m is None:
        m = Image.new("L", (128, 256), 255)
        px = m.load()
        for c in range(128):
            base = 192 + abs(c - 64) / 2.0      # y of the diamond's upper edge in this column
            lim = int(base - keep)
            for r in range(0, max(0, min(256, lim))):
                px[c, r] = ghost
        _CUT_MASKS[k] = m
    return m


def _cut_wall(img, ox, oy, keep, ghost):
    from PIL import ImageChops

    mask = _cut_mask(keep, ghost).crop((ox, oy, ox + img.width, oy + img.height))
    out = img.copy()
    a = ImageChops.multiply(out.getchannel("A"), mask)
    out.putalpha(a)
    return out
