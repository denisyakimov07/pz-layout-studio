"""mapref.py: pure helpers and a synthetic .lotheader (no game files needed)."""
import argparse
import struct

import pytest

import mapref


def _line(s):
    return s.encode() + b"\n"


def make_header(tiles, rooms, buildings):
    """rooms: [(name, z, [(x, y, w, h)])] (cell-relative); buildings: [[room index, ...]]."""
    out = b"LOTH" + struct.pack("<ii", 1, len(tiles)) + b"".join(_line(t) for t in tiles)
    out += struct.pack("<5i", 8, 8, 0, 1, len(rooms))
    for name, z, rects in rooms:
        out += _line(name) + struct.pack("<2i", z, len(rects))
        out += b"".join(struct.pack("<4i", *r) for r in rects) + struct.pack("<i", 0)
    out += struct.pack("<i", len(buildings))
    for ids in buildings:
        out += struct.pack("<i", len(ids)) + struct.pack(f"<{len(ids)}i", *ids)
    return out


def test_parse_ints():
    assert mapref.parse_ints("1, 2,3,4", 4, "rect") == [1, 2, 3, 4]
    with pytest.raises(argparse.ArgumentTypeError):
        mapref.parse_ints("1,2", 4, "rect")


def test_overlaps_and_bbox():
    assert mapref.overlaps((0, 0, 5, 5), (5, 5, 9, 9))
    assert not mapref.overlaps((0, 0, 5, 5), (6, 0, 9, 9))
    assert mapref.bbox([(1, 2, 3, 4), (0, 5, 2, 9)]) == (0, 2, 3, 9)


def test_clusters_join_within_gap_and_split_levels():
    pts = [(0, 0, 0), (2, 1, 0), (20, 20, 0), (0, 0, 1)]
    groups = sorted(len(g) for g in mapref.clusters(pts, 4))
    assert groups == [1, 1, 2]


def test_header_rooms_buildings_and_room_at(tmp_path):
    f = tmp_path / "1_2.lotheader"
    f.write_bytes(make_header(["a_0", "b_1"], [("shop", 0, [(10, 20, 5, 4)]), ("kitchen", 0, [(15, 20, 3, 4)])],
                              [[0, 1]]))
    h = mapref.Header(f, 1, 2)
    assert h.names == ["a_0", "b_1"]
    assert h.rooms[0]["rects"] == [(256 + 10, 512 + 20, 256 + 14, 512 + 23)]   # cell-relative -> world, inclusive
    assert h.rooms[0]["building"] == 0 and h.rooms[1]["building"] == 0
    assert mapref.room_at(h, 256 + 11, 512 + 21, 0) == "shop"
    assert mapref.room_at(h, 256 + 11, 512 + 21, 1) == ""
    assert mapref.cells_in(None, tmp_path) == [(1, 2)]


def test_header_rejects_other_files(tmp_path):
    f = tmp_path / "0_0.lotheader"
    f.write_bytes(b"NOPE" + b"\0" * 20)
    with pytest.raises(ValueError):
        mapref.Header(f, 0, 0)
