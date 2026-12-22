import pytest
from conftest import GAME_MEDIA, make_pack, make_tiles, needs_game

from pzls.pzpack import Pack, PackFormatError, scan_pack
from pzls.tiledefs import TileDefFormatError, TileDefs, layer_of, read_tiles, wall_kind


def test_pzpk_toc_and_extract(media, tmp_path):
    p = Pack(media / "texturepacks" / "Test.pack", tmp_path / "cache")
    assert len(p.pages) == 1 and set(p.entries) == {"t_floor_0", "t_wall_0", "t_wall_1", "t_crate_0"}
    e = p.entries["t_wall_0"]
    assert (e.x, e.y, e.w, e.h, e.ox, e.oy, e.fw, e.fh) == (128, 0, 66, 226, 60, 0, 128, 256)
    img, _ = p.extract("t_crate_0")
    assert img.size == (40, 40) and img.getpixel((5, 5)) == (250, 250, 0, 255)
    # the index is cached and reloads identically
    p2 = Pack(media / "texturepacks" / "Test.pack", tmp_path / "cache")
    assert p2.entries == p.entries and (tmp_path / "cache" / "index").is_dir()


def test_legacy_pack(tmp_path):
    path = make_pack(tmp_path / "Old.pack", [("a_0", (1, 2, 3, 255), 0, 0, 10, 10, 5, 6, 128, 256)], legacy=True)
    pages, entries = scan_pack(path)
    assert entries["a_0"].ox == 5 and pages[0].png_length > 0


def test_bad_pack(tmp_path):
    bad = tmp_path / "bad.pack"
    bad.write_bytes(b"PZPK" + (7).to_bytes(4, "little") + b"\0" * 8)
    with pytest.raises(PackFormatError):
        scan_pack(bad)


def test_tiles_parse_and_props(media):
    sets = read_tiles(media / "Test.tiles")
    assert [s.name for s in sets] == ["t_floor", "t_wall", "t_crate"]
    td = TileDefs([media / "Test.tiles"])
    assert "WallW" in td.get("t_wall_1") and td.get("t_crate_0")["Facing"] == "E"
    assert td.tileset_of("t_wall_1") == ("t_wall", 1)
    assert wall_kind(td.get("t_wall_0")) == "N" and wall_kind(td.get("t_wall_1")) == "W"
    assert layer_of(td.get("t_floor_0")) == "floor"
    assert layer_of(td.get("t_wall_0")) == "wall"
    assert layer_of(td.get("t_crate_0")) == "object"


def test_tiles_patch_merges(tmp_path, media):
    patch = make_tiles(tmp_path / "patch.tiles", [("t_crate", 1, 1, [{"Facing": "S", "IsLow": ""}])])
    td = TileDefs([media / "Test.tiles", patch])
    assert td.get("t_crate_0") == {"CustomName": "Crate", "Facing": "S", "container": "crate", "IsLow": ""}


def test_tiles_trailing_bytes(tmp_path, media):
    p = tmp_path / "x.tiles"
    p.write_bytes((media / "Test.tiles").read_bytes() + b"junk")
    with pytest.raises(TileDefFormatError):
        read_tiles(p)


@needs_game
def test_game_files(tmp_path):
    pages, entries = scan_pack(GAME_MEDIA / "texturepacks" / "Tiles2x.floor.pack")
    e = entries["blends_street_01_86"]
    assert (e.fw, e.fh, e.ox, e.oy) == (128, 256, 0, 192)          # floor diamond at the frame bottom
    td = TileDefs([GAME_MEDIA / "tile_definitions" / "newtiledefinitions.tiles"])
    assert "WallN" in td.get("walls_garage_01_33") and "WallW" in td.get("walls_garage_01_32")
    assert "WallNW" in td.get("walls_garage_01_34") and "WallSE" in td.get("walls_garage_01_35")
    assert td.get("camping_04_3")["SpriteGridPos"] == "0,0"


def test_closed_garage_door_is_a_door():
    from pzls.objects import edge_pieces
    assert edge_pieces({"GarageDoor": "1", "WallN": "", "doorN": ""}) == [("N", "door")]
    assert edge_pieces({"GarageDoor": "4", "doorW": ""}) == [("W", "door")]
    assert edge_pieces({"WallN": ""}) == [("N", "wall")]
