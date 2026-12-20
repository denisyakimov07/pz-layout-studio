"""Reader for Project Zomboid texture packs (.pack), format "PZPK" v1 (B42) and the legacy headerless format.

Layout of a PZPK v1 file (little-endian, see docs/formats.md):

    "PZPK"  int32 version (1)  int32 pageCount
    page:   str pageName  int32 entryCount  int32 hasMask
            entry: str name, int32 x, y, w, h, offX, offY, frameW, frameH
            int32 pngLength, pngLength bytes of PNG (the atlas page)
    str = int32 byteLength + bytes (ASCII)

Legacy packs (B41) start directly with pageCount and end each page's PNG with 0xDEADBEEF instead of a length.

An entry is a trimmed sub-image: (x, y, w, h) in the atlas page, drawn at (offX, offY) inside a frameW x frameH
frame (128x256 for a 2x tile, 384x512 for a jumbo tree).
"""
import io
import json
import struct
from dataclasses import dataclass
from pathlib import Path

DEADBEEF = b"\xef\xbe\xad\xde"
INDEX_VERSION = 1


@dataclass(frozen=True)
class SpriteEntry:
    name: str
    page: int          # page index in the pack
    x: int
    y: int
    w: int
    h: int
    ox: int            # draw offset of the trimmed image inside the frame
    oy: int
    fw: int            # frame size (128x256 for 2x tiles)
    fh: int


@dataclass(frozen=True)
class PageInfo:
    name: str
    png_offset: int
    png_length: int
    has_mask: bool


class PackFormatError(Exception):
    pass


class _Reader:
    def __init__(self, f, size):
        self.f = f
        self.size = size

    def i32(self):
        b = self.f.read(4)
        if len(b) != 4:
            raise PackFormatError("unexpected end of file")
        return struct.unpack("<i", b)[0]

    def str(self):
        n = self.i32()
        if n < 0 or n > 4096:
            raise PackFormatError(f"bad string length {n} at {self.f.tell() - 4}")
        return self.f.read(n).decode("latin-1")


def scan_pack(path):
    """Read the table of contents of a pack without decoding images.

    Returns (pages, entries): list[PageInfo], dict name -> SpriteEntry. The first occurrence of a name wins.
    """
    path = Path(path)
    size = path.stat().st_size
    pages, entries = [], {}
    with open(path, "rb") as f:
        r = _Reader(f, size)
        head = f.read(4)
        legacy = head != b"PZPK"
        if legacy:
            f.seek(0)
        else:
            version = r.i32()
            if version != 1:
                raise PackFormatError(f"{path.name}: unsupported PZPK version {version}")
        npages = r.i32()
        if npages < 0 or npages > 100000:
            raise PackFormatError(f"{path.name}: bad page count {npages}")
        for pi in range(npages):
            pname = r.str()
            count = r.i32()
            mask = r.i32()
            for _ in range(count):
                name = r.str()
                x, y, w, h, ox, oy, fw, fh = struct.unpack("<8i", f.read(32))
                if name not in entries:
                    entries[name] = SpriteEntry(name, pi, x, y, w, h, ox, oy, fw, fh)
            if legacy:
                start = f.tell()
                # PNG runs up to IEND chunk (+CRC), then 0xDEADBEEF
                buf = b""
                pos = start
                while True:
                    chunk = f.read(1 << 20)
                    if not chunk:
                        raise PackFormatError(f"{path.name}: page {pname} without IEND")
                    buf += chunk
                    k = buf.find(b"IEND")
                    if k >= 0 and len(buf) >= k + 8:
                        end = start + k + 8
                        break
                f.seek(end)
                if f.read(4) != DEADBEEF:
                    f.seek(end)
                pages.append(PageInfo(pname, start, end - start, bool(mask)))
            else:
                ln = r.i32()
                start = f.tell()
                if ln <= 0 or start + ln > size:
                    raise PackFormatError(f"{path.name}: bad PNG length {ln} on page {pname}")
                pages.append(PageInfo(pname, start, ln, bool(mask)))
                f.seek(start + ln)
        if f.tell() != size:
            # trailing bytes are tolerated but reported by tests via scan_pack_strict
            pass
    return pages, entries


class Pack:
    """One .pack file with a cached JSON index and lazy page decoding."""

    def __init__(self, path, cache_dir=None):
        self.path = Path(path)
        self.cache_dir = Path(cache_dir) if cache_dir else None
        st = self.path.stat()
        self.key = f"{self.path.stem}-{st.st_size}-{int(st.st_mtime)}"
        self.pages, self.entries = self._load_index()
        self._page_cache = {}

    def _index_file(self):
        return self.cache_dir / "index" / f"{self.key}.json" if self.cache_dir else None

    def _load_index(self):
        idx = self._index_file()
        if idx and idx.exists():
            try:
                d = json.loads(idx.read_text(encoding="utf-8"))
                if d.get("v") == INDEX_VERSION:
                    pages = [PageInfo(*p) for p in d["pages"]]
                    entries = {n: SpriteEntry(n, *e) for n, e in d["entries"].items()}
                    return pages, entries
            except (ValueError, KeyError, TypeError):
                pass
        pages, entries = scan_pack(self.path)
        if idx:
            idx.parent.mkdir(parents=True, exist_ok=True)
            d = {
                "v": INDEX_VERSION,
                "pack": str(self.path),
                "pages": [[p.name, p.png_offset, p.png_length, p.has_mask] for p in pages],
                "entries": {n: [e.page, e.x, e.y, e.w, e.h, e.ox, e.oy, e.fw, e.fh] for n, e in entries.items()},
            }
            idx.write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8")
        return pages, entries

    def __contains__(self, name):
        return name in self.entries

    def page_image(self, page_index):
        from PIL import Image

        img = self._page_cache.get(page_index)
        if img is None:
            p = self.pages[page_index]
            with open(self.path, "rb") as f:
                f.seek(p.png_offset)
                data = f.read(p.png_length)
            img = Image.open(io.BytesIO(data))
            img.load()
            if img.mode != "RGBA":
                img = img.convert("RGBA")
            if len(self._page_cache) >= 6:
                self._page_cache.pop(next(iter(self._page_cache)))
            self._page_cache[page_index] = img
        return img

    def extract(self, name):
        """Trimmed RGBA image of a sprite (PIL.Image) and its SpriteEntry."""
        e = self.entries[name]
        page = self.page_image(e.page)
        return page.crop((e.x, e.y, e.x + e.w, e.y + e.h)), e
