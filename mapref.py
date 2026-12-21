"""Vanilla map references: decode a rectangle of the B42 map into a layout JSON, or search the map.

    python mapref.py --rect x1,y1,x2,y2 [--levels 0-1] -o out.json [--zones ParkingStall,Mannequin] [--room-zones]
    python mapref.py --find-room clothes [--near x,y] [--radius 500] [--rect ...] [--limit 40]
    python mapref.py --find-sprite street_trafficlines [--near x,y] [--radius 300] [--rect ...] [--squares]

--rect writes every tile of every square (lotpack order) as layout entries, one label per room (its name), and the
objects.lua zones of the listed types as layout zones; render it with render.py like any layout.
--find-room lists rooms whose name contains the text, grouped by building (other rooms of the building, bbox).
--find-sprite lists squares holding a sprite whose name starts with the prefix, grouped into clusters
(--squares: every square). Searches cover the whole map unless --near / --rect narrow them (sprite searches decode
every lotpack in range: about 0.1-0.3 s per cell).

Map: <game>/media/maps/Muldraugh, KY (B42 keeps the whole world there; --map for another folder). A cell is
256 x 256 squares = 32 x 32 chunks of 8 x 8; files <cx>_<cy>.lotheader and world_<cx>_<cy>.lotpack.

.lotheader (little-endian int32, line = bytes up to "\\n"):
    "LOTH" version(1) tileCount, tileCount x line (tile names), chunkW(8) chunkH(8) minLevel maxLevel,
    roomCount, room: line name, level, rectCount, rectCount x (x y w h, cell-relative), objCount, objCount x (type x y)
    buildingCount, building: roomCount, roomCount x room index;  then 1024 bytes zombie density (32 x 32)
.lotpack:
    "LOTP" version(1) chunkCount(1024), chunkCount x int64 file offset (index = chunkX * 32 + chunkY), then per chunk,
    for level minLevel..maxLevel, x 0..7, y 0..7: count; count -1 = int skip (that many squares, this one included);
    count > 1 = room index + (count - 1) tile indices into the header's name table, bottom first. The room index
    is -1 on most squares even inside buildings (42.23), so room names come from the header's room rects.
"""
import argparse
import math
import os
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pzls import config  # noqa: E402
from pzls import layout as L  # noqa: E402
from pzls.sprites import SpriteStore  # noqa: E402
from pzls.tiledefs import layer_of  # noqa: E402

CELL = 256
CHUNKS = 32
MAP_NAME = "Muldraugh, KY"


def map_dir(arg=None):
    return Path(arg) if arg else config.game_media() / "maps" / MAP_NAME


class Header:
    """A parsed .lotheader: tile names, levels, rooms (world rects) and buildings of one cell."""

    def __init__(self, path, cx, cy, names=True):
        d = Path(path).read_bytes()
        if d[:4] != b"LOTH":
            raise ValueError(f"{path}: not a LOTH header")
        self.cx, self.cy = cx, cy
        n = struct.unpack_from("<i", d, 8)[0]
        parts = d[12:].split(b"\n", n)
        self.names = [s.decode("utf-8", "replace") for s in parts[:n]] if names else []
        p = len(d) - len(parts[n])
        self.cw, _, self.zmin, self.zmax, nrooms = struct.unpack_from("<5i", d, p)
        p += 20
        bx, by = cx * CELL, cy * CELL
        self.rooms = []
        for i in range(nrooms):
            e = d.index(b"\n", p)
            name = d[p:e].decode("utf-8", "replace")
            z, nr = struct.unpack_from("<2i", d, e + 1)
            p = e + 9
            rects = []
            for k in range(nr):
                x, y, w, h = struct.unpack_from("<4i", d, p + 16 * k)
                rects.append((bx + x, by + y, bx + x + w - 1, by + y + h - 1))
            p += 16 * nr
            no = struct.unpack_from("<i", d, p)[0]
            p += 4 + 12 * no
            self.rooms.append({"id": i, "name": name, "z": z, "rects": rects, "building": -1})
        nb = struct.unpack_from("<i", d, p)[0]
        p += 4
        self.buildings = []
        for b in range(nb):
            k = struct.unpack_from("<i", d, p)[0]
            ids = struct.unpack_from(f"<{k}i", d, p + 4)
            p += 4 + 4 * k
            self.buildings.append(list(ids))
            for r in ids:
                if 0 <= r < len(self.rooms):
                    self.rooms[r]["building"] = b


def bbox(rects):
    return (min(r[0] for r in rects), min(r[1] for r in rects), max(r[2] for r in rects), max(r[3] for r in rects))


def overlaps(a, b):
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


def room_at(h, x, y, z):
    """Name of the header room whose rects hold square (x, y, z), or ''."""
    for r in h.rooms:
        if r["z"] == z and any(rc[0] <= x <= rc[2] and rc[1] <= y <= rc[3] for rc in r["rects"]):
            return r["name"]
    return ""


def cells_in(rect, mdir):
    """(cx, cy) of every cell that has a header and overlaps rect (x1, y1, x2, y2); rect None = whole map."""
    out = []
    for f in mdir.glob("*.lotheader"):
        m = re.fullmatch(r"(\d+)_(\d+)", f.stem)
        if not m:
            continue
        cx, cy = int(m.group(1)), int(m.group(2))
        if rect is None or overlaps(rect, (cx * CELL, cy * CELL, cx * CELL + CELL - 1, cy * CELL + CELL - 1)):
            out.append((cx, cy))
    return sorted(out)


def read_squares(mdir, h, rect=None, levels=None):
    """{(x, y, z): (room index, [tile index, ...])} of one cell, limited to rect and levels (lo, hi)."""
    path = mdir / f"world_{h.cx}_{h.cy}.lotpack"
    out = {}
    bx, by = h.cx * CELL, h.cy * CELL
    with open(path, "rb") as f:
        head = f.read(12)
        if head[:4] != b"LOTP":
            raise ValueError(f"{path}: not a LOTP pack")
        nch = struct.unpack_from("<i", head, 8)[0]
        offs = list(struct.unpack(f"<{nch}q", f.read(8 * nch))) + [path.stat().st_size]
        side = int(round(math.sqrt(nch)))
        cw = h.cw
        for ci in range(nch):
            ox, oy = bx + (ci // side) * cw, by + (ci % side) * cw
            if rect and not overlaps(rect, (ox, oy, ox + cw - 1, oy + cw - 1)):
                continue
            f.seek(offs[ci])
            raw = f.read(offs[ci + 1] - offs[ci])
            a = memoryview(raw[: len(raw) // 4 * 4]).cast("i")
            q = skip = 0
            for z in range(h.zmin, h.zmax + 1):
                want_z = levels is None or levels[0] <= z <= levels[1]
                for x in range(cw):
                    for y in range(cw):
                        if skip > 0:
                            skip -= 1
                            continue
                        c = a[q]
                        q += 1
                        if c == -1:
                            skip = a[q] - 1
                            q += 1
                            continue
                        if c > 1:
                            if want_z:
                                wx, wy = ox + x, oy + y
                                if rect is None or (rect[0] <= wx <= rect[2] and rect[1] <= wy <= rect[3]):
                                    out[(wx, wy, z)] = (a[q], list(a[q + 1:q + c]))
                            q += c
            if q * 4 != len(raw):
                print(f"WARNING {path.name} chunk {ci}: decoded {q * 4} of {len(raw)} bytes", file=sys.stderr)
    return out


def map_zones(mdir, rect, types):
    """objects.lua zones of the given types overlapping rect: dicts with type, name, x1..y2, z, props."""
    if not types:
        return []
    text = (mdir / "objects.lua").read_text(encoding="utf-8", errors="replace")
    pat = re.compile(r'\{ name = "([^"]*)", type = "([^"]*)", x = (-?\d+), y = (-?\d+), z = (-?\d+), '
                     r'width = (\d+), height = (\d+)(.*?)(?=\n  \{)', re.S)
    out = []
    for m in pat.finditer(text + "\n  {"):
        name, typ = m.group(1), m.group(2)
        if typ not in types:
            continue
        x, y, z, w, hh = (int(m.group(i)) for i in range(3, 8))
        r = (x, y, x + w - 1, y + hh - 1)
        if rect and not overlaps(rect, r):
            continue
        props = dict(re.findall(r'(\w+) = ("[^"]*"|true|false|-?[\d.]+)', m.group(8)))
        out.append({"type": typ, "name": name, "x1": r[0], "y1": r[1], "x2": r[2], "y2": r[3], "z": z,
                    "props": {k: v.strip('"') for k, v in props.items()}})
    return out


def decode_rect(mdir, rect, levels, zone_types, room_zones, store, keep_missing=False):
    """Layout dict of the map inside rect. Tiles without a texture in any pack (B42 groundcover plants the game
    draws itself) are dropped unless keep_missing."""
    entries, labels, zones, rooms_seen = [], [], [], []
    counts, dropped = Counter(), Counter()
    td = store.tiledefs
    for cx, cy in cells_in(rect, mdir):
        h = Header(mdir / f"{cx}_{cy}.lotheader", cx, cy)
        sq = read_squares(mdir, h, rect, levels)
        for (x, y, z) in sorted(sq, key=lambda k: (k[2], k[1], k[0])):
            room, tiles = sq[(x, y, z)]
            for i, t in enumerate(tiles):
                name = h.names[t] if 0 <= t < len(h.names) else f"?tile{t}"
                if not keep_missing and name not in store:
                    dropped[name] += 1
                    continue
                e = {"x": x, "y": y, "z": z, "sprite": name}
                if layer_of(td.get(name)) == "floor":
                    e["layer"] = "floor" if i == 0 else "overlay"   # later floor tiles stack (blends, decals)
                entries.append(e)
                counts[name.rpartition("_")[0]] += 1
        for r in h.rooms:
            if levels and not levels[0] <= r["z"] <= levels[1]:
                continue
            inside = [rc for rc in r["rects"] if overlaps(rc, rect)]
            if not inside:
                continue
            big = max(r["rects"], key=lambda rc: (rc[2] - rc[0] + 1) * (rc[3] - rc[1] + 1))
            lx, ly = (big[0] + big[2]) // 2, (big[1] + big[3]) // 2
            if rect[0] <= lx <= rect[2] and rect[1] <= ly <= rect[3]:
                labels.append({"x": lx, "y": ly, "z": r["z"], "text": r["name"]})
            if room_zones:
                for rc in inside:
                    zones.append({"name": r["name"], "x1": rc[0], "y1": rc[1], "x2": rc[2], "y2": rc[3],
                                  "z": r["z"], "color": "#ffffff"})
            b = bbox(r["rects"])
            rooms_seen.append(f"{r['name']} z{r['z']} {b[0]},{b[1]}..{b[2]},{b[3]} (cell {cx}_{cy} building "
                              f"{r['building']})")
    for zn in map_zones(mdir, rect, zone_types):
        p = zn["props"]
        nm = " ".join(v for v in (zn["type"], zn["name"], p.get("Direction", ""), p.get("Script", ""),
                                  p.get("Outfit", "")) if v)
        zones.append({"name": nm, "x1": zn["x1"], "y1": zn["y1"], "x2": zn["x2"], "y2": zn["y2"], "z": zn["z"],
                      "color": "#ffd23c" if zn["type"] == "ParkingStall" else "#ff78ff"})
    lay = {"format": L.FORMAT, "name": f"map {rect[0]},{rect[1]}..{rect[2]},{rect[3]}",
           "description": "Decoded from the B42 map by mapref.py. Rooms: " + "; ".join(rooms_seen)
           + (". Dropped (no texture): " + ", ".join(f"{n} x{k}" for n, k in sorted(dropped.items()))
              if dropped else ""),
           "bounds": dict(zip(("x1", "y1", "x2", "y2"), rect)), "zones": zones, "labels": labels,
           "fills": [], "entries": entries}
    return L.validate(lay), counts


def near_rect(a):
    if a.rect:
        return a.rect
    if a.near:
        x, y = a.near
        return (x - a.radius, y - a.radius, x + a.radius, y + a.radius)
    return None


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1]) if a else 0


def cmd_find_room(a, mdir):
    """One block per building: its bbox and room names, then each matching room with its bbox."""
    rect, text = near_rect(a), a.find_room.lower()
    found = defaultdict(list)    # (cx, cy, building) -> [room]
    heads = {}
    for cx, cy in cells_in(rect, mdir):
        h = Header(mdir / f"{cx}_{cy}.lotheader", cx, cy, names=False)
        for r in h.rooms:
            if text in r["name"].lower() and (rect is None or overlaps(rect, bbox(r["rects"]))):
                key = (cx, cy, r["building"] if r["building"] >= 0 else -1 - r["id"])
                found[key].append(r)
                heads[key] = h
    rows = []
    for key, rooms in found.items():
        h = heads[key]
        ids = h.buildings[key[2]] if key[2] >= 0 else [rooms[0]["id"]]
        bb = bbox([rc for i in ids for rc in h.rooms[i]["rects"]])
        rows.append((dist(a.near, ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)), key, bb,
                     Counter(h.rooms[i]["name"] for i in ids), rooms))
    rows.sort(key=lambda t: (t[0], t[1]))
    for d, key, bb, names, rooms in rows[:a.limit]:
        print(f"building {key[0]}_{key[1]}#{key[2]} {bb[0]},{bb[1]}..{bb[2]},{bb[3]} ({bb[2] - bb[0] + 1}x"
              f"{bb[3] - bb[1] + 1})" + (f" d={d:.0f}" if a.near else "") + ": "
              + ", ".join(n + (f" x{k}" if k > 1 else "") for n, k in names.most_common()))
        for r in sorted(rooms, key=lambda r: (r["z"], bbox(r["rects"]))):
            b = bbox(r["rects"])
            print(f"    {r['name']} z{r['z']} {b[0]},{b[1]}..{b[2]},{b[3]} ({b[2] - b[0] + 1}x{b[3] - b[1] + 1})")
    if len(rows) > a.limit:
        print(f"... {len(rows) - a.limit} more building(s) (use --limit)")
    print(f"{sum(len(r[4]) for r in rows)} room(s) in {len(rows)} building(s)")


def clusters(points, gap):
    """Group (x, y, z) points: two points join when both |dx| and |dy| <= gap (same level)."""
    left, out = set(points), []
    while left:
        stack, grp = [left.pop()], []
        while stack:
            p = stack.pop()
            grp.append(p)
            near = [q for q in left if q[2] == p[2] and abs(q[0] - p[0]) <= gap and abs(q[1] - p[1]) <= gap]
            for q in near:
                left.discard(q)
            stack += near
        out.append(grp)
    return out


def cmd_find_sprite(a, mdir):
    rect, prefix = near_rect(a), tuple(t for t in a.find_sprite.split(",") if t)
    found = {}   # (x, y, z) -> (sprites, room name)
    for cx, cy in cells_in(rect, mdir):
        h = Header(mdir / f"{cx}_{cy}.lotheader", cx, cy)
        want = {i for i, n in enumerate(h.names) if n.startswith(prefix)}
        if not want:
            continue
        for k, (room, tiles) in read_squares(mdir, h, rect).items():
            hit = [h.names[t] for t in tiles if t in want]
            if hit:
                found[k] = (hit, room_at(h, *k))
    if a.squares:
        rows = sorted(found, key=lambda k: (dist(a.near, k), k))
        for k in rows[:a.limit]:
            hit, rn = found[k]
            print(f"{k[0]},{k[1]},{k[2]} {' '.join(hit)}" + (f" room={rn}" if rn else "")
                  + (f" d={dist(a.near, k):.0f}" if a.near else ""))
        if len(rows) > a.limit:
            print(f"... {len(rows) - a.limit} more (use --limit)")
    else:
        groups = []
        for g in clusters(list(found), a.gap):
            b = bbox([(p[0], p[1], p[0], p[1]) for p in g])
            c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            groups.append((dist(a.near, c), b, g))
        groups.sort(key=lambda t: (t[0], -len(t[2])) if a.near else (-len(t[2]), t[1]))
        for d, b, g in groups[:a.limit]:
            sp = Counter(s for p in g for s in found[p][0])
            rooms = Counter(found[p][1] for p in g if found[p][1])
            print(f"{b[0]},{b[1]}..{b[2]},{b[3]} z{g[0][2]} ({b[2] - b[0] + 1}x{b[3] - b[1] + 1}): {len(g)} sq"
                  + (f" d={d:.0f}" if a.near else "") + " | "
                  + ", ".join(f"{s} x{k}" for s, k in sp.most_common(6))
                  + (" | rooms " + ", ".join(rooms) if rooms else ""))
        if len(groups) > a.limit:
            print(f"... {len(groups) - a.limit} more cluster(s) (use --limit)")
        print(f"{len(found)} square(s) in {len(groups)} cluster(s)")


def parse_ints(s, n, what):
    v = [int(p) for p in s.replace(" ", "").split(",")]
    if len(v) != n:
        raise argparse.ArgumentTypeError(f"{what}: {n} integers expected")
    return v


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rect", type=lambda s: (lambda v: (min(v[0], v[2]), min(v[1], v[3]), max(v[0], v[2]),
                                                         max(v[1], v[3])))(parse_ints(s, 4, "rect")))
    ap.add_argument("-o", "--out", help="layout JSON to write (with --rect)")
    ap.add_argument("--levels", default="0-7", help="levels to decode, A-B (default 0-7)")
    ap.add_argument("--zones", default="ParkingStall,Mannequin",
                    help="objects.lua zone types to add as layout zones (comma list, '' = none)")
    ap.add_argument("--room-zones", action="store_true", help="also draw every room rect as a zone")
    ap.add_argument("--keep-missing", action="store_true", help="keep tiles that have no texture (magenta)")
    ap.add_argument("--find-room", help="list rooms whose name contains this text ('' = all rooms)")
    ap.add_argument("--find-sprite", help="list squares holding a sprite whose name starts with this prefix "
                                          "(comma list = any of them)")
    ap.add_argument("--near", type=lambda s: parse_ints(s, 2, "near"), help="X,Y: search around this square")
    ap.add_argument("--radius", type=int, default=500, help="with --near (default 500)")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--squares", action="store_true", help="--find-sprite: one line per square, not clusters")
    ap.add_argument("--gap", type=int, default=4, help="--find-sprite: cluster gap in squares (default 4)")
    ap.add_argument("--map", help="map folder (default <game>/media/maps/Muldraugh, KY)")
    a = ap.parse_args(argv)
    mdir = map_dir(a.map)
    if a.find_room is not None:      # "" lists every room in range
        return cmd_find_room(a, mdir)
    if a.find_sprite:
        return cmd_find_sprite(a, mdir)
    if not (a.rect and a.out):
        ap.error("--rect and -o are required (or use --find-room / --find-sprite)")
    lo, _, hi = a.levels.partition("-")
    levels = (int(lo), int(hi or lo))
    lay, counts = decode_rect(mdir, a.rect, levels, [t for t in a.zones.split(",") if t], a.room_zones,
                              SpriteStore(), a.keep_missing)
    L.save(lay, a.out)
    print(f"{a.out}: {len(lay['entries'])} entries, {len(lay['labels'])} room labels, {len(lay['zones'])} zones; "
          f"top sheets: " + ", ".join(f"{s} {k}" for s, k in counts.most_common(8)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
