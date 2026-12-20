import pytest

from pzls import iso
from pzls import layout as L
from pzls.render import parse_z, pixel_to_square, render


@pytest.mark.parametrize("x,y,z", [(0, 0, 0), (8000, 11780, 0), (8060.5, 11810.25, 2), (-3, 7, 1)])
def test_projection_roundtrip(x, y, z):
    sx, sy = iso.to_screen(x, y, z)
    wx, wy = iso.to_world(sx, sy, z)
    assert wx == pytest.approx(x) and wy == pytest.approx(y)


def test_projection_axes():
    assert iso.to_screen(1, 0) == (64, 32)      # +x: lower right
    assert iso.to_screen(0, 1) == (-64, 32)     # +y: lower left
    assert iso.to_screen(0, 0, 1) == (0, -192)  # one storey up
    # a 128x256 frame sits 64 px left and 192 px above the diamond's top vertex
    assert iso.frame_origin(0, 0) == (-64, -192)
    # bigger frames are anchored bottom-centre on the diamond's bottom vertex
    fx, fy = iso.frame_origin(0, 0, 0, 384, 512)
    assert (fx + 192, fy + 512) == (0, 64)


def test_draw_order():
    k_floor_front = iso.draw_key(5, 5, 0, iso.LAYER_RANK["floor"], 9)
    k_obj_back = iso.draw_key(0, 0, 0, iso.LAYER_RANK["object"], 0)
    assert k_floor_front < k_obj_back                       # all floors of a level first
    assert iso.draw_key(0, 0, 0, 3, 0) < iso.draw_key(1, 0, 0, 3, 0) < iso.draw_key(1, 1, 0, 3, 0)
    assert iso.draw_key(9, 9, 0, 3, 0) < iso.draw_key(0, 0, 1, 0, 0)  # level 0 before level 1
    assert iso.draw_key(2, 2, 0, iso.LAYER_RANK["wall"], 5) < iso.draw_key(2, 2, 0, iso.LAYER_RANK["object"], 1)


def test_parse_z():
    assert parse_z("all") == (0, 99) and parse_z("1") == (0, 1) and parse_z("=2") == (2, 2) and parse_z("1-2") == (1, 2)


def test_layout_validate_and_expand(tmp_path):
    d = {"entries": [{"x": 1, "y": 2, "sprite": "a"}],
         "fills": [{"x1": 0, "y1": 0, "x2": 2, "y2": 1, "sprite": "f", "skip": [[1, 0, 1, 0]]}]}
    L.validate(d)
    items = L.expand(d)
    assert len(items) == 5 + 1 and items[-1]["sprite"] == "a"
    assert (1, 0) not in {(e["x"], e["y"]) for e in items if e["sprite"] == "f"}
    with pytest.raises(L.LayoutError):
        L.validate({"entries": [{"x": 1.5, "y": 0, "sprite": "a"}]})
    with pytest.raises(L.LayoutError):
        L.validate({"entries": [{"x": 1, "y": 0, "sprite": "a", "layer": "roof"}]})
    p = tmp_path / "l.json"
    L.save(d, p)
    assert L.load(p)["entries"][0]["sprite"] == "a"
    assert p.read_text().count("\n") >= 6          # one entry per line


def test_render_pixels(store):
    lay = L.validate({"name": "t", "entries": [
        {"x": 0, "y": 0, "sprite": "t_floor_0"}, {"x": 1, "y": 0, "sprite": "t_floor_0"},
        {"x": 1, "y": 1, "sprite": "t_floor_0"}, {"x": 0, "y": 1, "sprite": "t_floor_0"},
        {"x": 1, "y": 1, "sprite": "t_crate_0"},
        {"x": 0, "y": 0, "sprite": "t_wall_0"},
        {"x": 0, "y": 1, "sprite": "nope_1"},
    ]})
    img, st = render(lay, store, scale=1, title=False)
    assert st["missing"] == {"nope_1": 1}
    o = st["origin"]

    def at(wx, wy, z=0):
        sx, sy = iso.to_screen(wx, wy, z)
        return img.getpixel((int(sx - o["left"]), int(sy - o["top"])))

    assert at(1.5, 0.5) == (200, 0, 0)          # floor diamond centre
    assert at(0.5, 0.0) != (200, 0, 0)          # on the north edge of (0,0) the WallN covers the floor
    assert pixel_to_square(*[v - 0 for v in (iso.to_screen(1.5, 1.5)[0] - o["left"],
                                             iso.to_screen(1.5, 1.5)[1] - o["top"])], st) == (1, 1)


def test_render_one_floor_per_square_and_cut(store):
    lay = L.validate({"fills": [{"x1": 0, "y1": 0, "x2": 1, "y2": 1, "sprite": "t_crate_0", "layer": "floor"}],
                      "entries": [{"x": 0, "y": 0, "sprite": "t_floor_0"}, {"x": 1, "y": 0, "sprite": "t_wall_1"}]})
    img, st = render(lay, store, scale=1, title=False)
    assert st["drawn"] == 5                     # (0,0) keeps only its last floor
    full, _ = render(lay, store, scale=1, title=False, walls="full")
    cut, _ = render(lay, store, scale=1, title=False, walls="cut")
    assert full.tobytes() != cut.tobytes()
