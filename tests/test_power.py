"""The `power` section (pzls/power.py): validation and saving, generator range, rendering with the coverage overlay,
lint rules `power` and `light` on small synthetic layouts, and the regression on SafeTown B."""
import json

import pytest
from conftest import make_pack, make_tiles, needs_game

from pzls import iso
from pzls import layout as L
from pzls.lint import lint
from pzls.power import GEN_RANGE, generator_sprite, powered_by, powers
from pzls.render import render

GEN = {"E": "pg_0", "S": "pg_1", "W": "pg_2", "N": "pg_3"}
FIRE, FLOOR, ROOF, WN, WW, FENCE_N, FRAME, LAMP, STREET, CANOPY, CRATE = (
    "pc_0", "pf_0", "pr_0", "pw_0", "pw_1", "pw_2", "pw_3", "pl_0", "pl_1", "pa_0", "px_0")


@pytest.fixture
def pstore(tmp_path):
    """Fake sheets: a 4-way generator (CustomItem Base.Generator_Yellow), a campfire, a floor, a rain-blocking roof
    tile, walls, a low fence, a lamp, a street lamp, an awning, a crate. The floor and the generator have textures."""
    from pzls.sprites import SpriteStore

    m = tmp_path / "pmedia"
    (m / "texturepacks").mkdir(parents=True)
    make_pack(m / "texturepacks" / "P.pack", [
        ("pf_0", (90, 90, 90, 255), 0, 0, 128, 64, 0, 192, 128, 256),
        ("pg_1", (20, 220, 20, 255), 0, 64, 40, 40, 44, 180, 128, 256),
        ("pc_0", (240, 120, 0, 255), 40, 64, 40, 40, 44, 180, 128, 256),
    ])
    make_tiles(m / "P.tiles", [
        ("pg", 4, 1, [{"CustomName": "Generator", "CustomItem": "Base.Generator_Yellow", "GroupName": "Yellow",
                       "Facing": f, "BlocksPlacement": ""} for f in "ESWN"]),
        ("pc", 1, 1, [{"CustomName": "Campfire", "container": "campfire", "BlocksPlacement": ""}]),
        ("pf", 1, 1, [{"solidfloor": ""}]),
        ("pr", 1, 1, [{"BlockRain": "", "WestRoofT": ""}]),
        ("pw", 4, 1, [{"WallN": "", "wall": ""}, {"WallW": "", "wall": ""},
                      {"HoppableN": "", "WallNTrans": "", "wall": ""}, {"DoorWallN": "", "wall": ""}]),
        ("pl", 2, 1, [{"CustomName": "Lamp", "lightswitch": "", "LightRadius": "24"},
                      {"lightswitch": "", "streetlight": "", "LightRadius": "16"}]),
        ("pa", 1, 1, [{"CustomName": "Canopy", "Facing": "S", "IsHigh": "", "BlocksPlacement": ""}]),
        ("px", 1, 1, [{"CustomName": "Crate", "container": "crate", "solid": ""}]),
        ("pm", 1, 1, [{"CustomName": "Outdoor Lamp", "MoveType": "WallObject", "Facing": "N", "attachedW": "",
                       "lightswitch": ""}]),
    ])
    return SpriteStore(media_dirs=[m], game=False, cache_dir=tmp_path / "cache")


def E(x, y, sprite, z=0):
    return {"x": x, "y": y, "z": z, "sprite": sprite}


def G(x, y, z=0, facing="S"):
    return {"x": x, "y": y, "z": z, "facing": facing, "item": "Base.Generator_Yellow"}


def lay(entries=(), gens=(), fires=(), fills=(), bounds=(0, 0, 40, 40)):
    d = {"entries": list(entries), "fills": list(fills),
         "bounds": dict(zip(("x1", "y1", "x2", "y2"), bounds))}
    if gens or fires:
        d["power"] = {"generators": list(gens), "campfires": list(fires)}
    return L.validate(d, "test")


def run(store, rules, **k):
    return lint(lay(**k), store, rules=rules)


# ---- format

def test_validate_defaults_and_errors():
    d = L.validate({"entries": [], "power": {"generators": [{"x": 1, "y": 2}], "campfires": [{"x": 3, "y": 4}]}})
    assert d["power"]["generators"][0] == {"x": 1, "y": 2, "z": 0, "facing": "S", "item": "Base.Generator_Yellow"}
    assert d["power"]["campfires"][0] == {"x": 3, "y": 4, "z": 0}
    assert "power" not in L.validate({"entries": []})
    for bad in ({"generators": [{"x": 1, "y": 1, "facing": "NE"}]},
                {"generators": [{"x": 1.5, "y": 1}]},
                {"generators": [{"x": 1, "y": 1}], "campfires": [{"x": 1, "y": 1}]},     # one square, two things
                {"generators": {"x": 1, "y": 1}},
                []):
        with pytest.raises(L.LayoutError):
            L.validate({"entries": [], "power": bad})


def test_save_one_item_per_line(tmp_path):
    d = L.validate({"name": "p", "entries": [], "power": {"generators": [G(1, 2), G(30, 2, facing="W")],
                                                           "campfires": [{"x": 5, "y": 5}]}})
    p = tmp_path / "p.json"
    L.save(d, p)
    text = p.read_text(encoding="utf-8")
    assert '      {"x": 30, "y": 2, "z": 0, "facing": "W", "item": "Base.Generator_Yellow"}' in text.splitlines()
    back = L.load(p)
    assert back["power"] == json.loads(json.dumps(d["power"]))


# ---- mechanics

def test_range_and_levels():
    g = {"x": 0, "y": 0, "z": 1}
    assert powers(g, 20, 0, 1) and powers(g, 12, 16, 1)            # exactly 20 squares (centre to centre)
    assert not powers(g, 21, 0, 1) and not powers(g, 15, 14, 1)    # 20.5
    assert powers(g, 0, 0, 4) and powers(g, 0, 0, 0) and not powers(g, 0, 0, 5)
    assert powered_by([g, {"x": 30, "y": 0, "z": 0}], 15, 0, 0) == [0, 1]
    assert GEN_RANGE == 20


def test_generator_sprite(pstore):
    assert generator_sprite("Base.Generator_Yellow", "W", pstore.tiledefs) == "pg_2"
    assert generator_sprite("Base.Generator_Yellow", "N") == "appliances_misc_01_11"      # vanilla fallback
    assert generator_sprite("Base.Generator_Blue", "S") == "appliances_misc_01_12"
    assert generator_sprite("Base.Nope", "S", pstore.tiledefs) is None


# ---- lint: power

def test_power_objects_belong_in_the_section(pstore):
    fs = run(pstore, ["power"], entries=[E(5, 5, GEN["E"]), E(8, 8, FIRE)])
    assert [(f.sprite, f.severity) for f in fs] == [(GEN["E"], "error"), (FIRE, "error")]
    assert '"facing": "E", "item": "Base.Generator_Yellow"' in fs[0].fix and "power.generators" in fs[0].fix
    assert "power.campfires" in fs[1].fix
    assert run(pstore, ["power"], gens=[G(5, 5)], fires=[{"x": 8, "y": 8}]) == []


def test_power_pad_must_be_open_air(pstore):
    # a deck floor or a rain-blocking roof tile on any level above, or an awning on the square
    for extra in ([E(5, 5, FLOOR, 1)], [E(5, 5, ROOF, 2)], [E(5, 5, CANOPY)]):
        fs = [f for f in run(pstore, ["power"], entries=extra, gens=[G(5, 5)]) if "open air" in f.msg]
        assert len(fs) == 1 and fs[0].severity == "error", extra
    # a roof next to the pad is fine
    assert run(pstore, ["power"], entries=[E(6, 5, FLOOR, 1)], gens=[G(5, 5)]) == []


def _box(x1, y1, x2, y2, north=WN):
    out = [E(x, y1, north) for x in range(x1, x2 + 1)] + [E(x, y2 + 1, WN) for x in range(x1, x2 + 1)]
    out += [E(x1, y, WW) for y in range(y1, y2 + 1)] + [E(x2 + 1, y, WW) for y in range(y1, y2 + 1)]
    return out


def test_power_pad_not_in_a_closed_shed(pstore):
    fs = run(pstore, ["power"], entries=_box(4, 4, 6, 6), gens=[G(5, 5)])
    assert len(fs) == 1 and "closed walled area of 9" in fs[0].msg
    # a low fence instead of the north wall keeps it open air; so does a gap
    assert run(pstore, ["power"], entries=_box(4, 4, 6, 6, north=FENCE_N), gens=[G(5, 5)]) == []
    assert run(pstore, ["power"], entries=_box(4, 4, 6, 6)[1:], gens=[G(5, 5)]) == []


def test_power_generator_shed(pstore):
    """A 1x1 shed with a door and 1 free square all round is fine; every other roof or closed room stays an error."""
    def msgs(*extra, shed=None, g=G(5, 5)):
        return [f.msg for f in run(pstore, ["power"], entries=(shed or good) + list(extra), gens=[g])]

    good = _box(5, 5, 5, 5, north=FRAME) + [E(5, 5, ROOF, 1)]
    assert msgs() == []
    assert msgs(shed=good[:-1]) == []                                               # without a roof
    # another building 1 free square away is fine, its wall may stand on the far edge of the free square
    assert msgs(*_box(7, 4, 9, 6), E(7, 5, FLOOR, 1)) == []
    # touching: side, corner, a roof edge over the free square, an awning, a wall that meets the shed's corner
    for extra in ([E(6, 5, FLOOR, 1)], [E(6, 6, ROOF, 1)], [E(4, 4, FLOOR, 2)], [E(5, 4, CANOPY)], [E(6, 6, WN)],
                  [E(4, 5, WN)], [E(5, 4, WW)], [E(6, 6, WW)]):
        m = msgs(*extra)
        assert len(m) == 1 and "its shed touches" in m[0], extra
    assert msgs(E(6, 6, FENCE_N)) == []                                             # a fence does not join buildings
    # no door, two squares, a second storey over it: not a shed
    assert [("open air" in m, "closed walled" in m) for m in msgs(shed=_box(5, 5, 5, 5) + good[-1:])] == [
        (True, False), (False, True)]
    assert len(msgs(shed=_box(5, 5, 6, 5, north=FRAME) + good[-1:])) == 2
    assert len(msgs(E(5, 5, FLOOR, 2))) == 2
    assert len(msgs(shed=good[1:])) == 1                                            # roof on, one side open


def test_power_square_free_and_item_known(pstore):
    fs = run(pstore, ["power"], entries=[E(5, 5, CRATE)], gens=[G(5, 5)])
    assert len(fs) == 1 and "shares its square" in fs[0].msg
    d = lay(gens=[G(5, 5)])
    d["power"]["generators"][0]["item"] = "Base.Nope"
    fs = lint(d, pstore, rules=["power"])
    assert len(fs) == 1 and "no generator sprite" in fs[0].msg
    fs = run(pstore, ["power"], gens=[G(5, 5, z=1)])
    assert len(fs) == 1 and "no floor" in fs[0].msg


# ---- lint: light

def test_light_needs_a_generator_in_range(pstore):
    fs = run(pstore, ["light"], entries=[E(20, 0, LAMP), E(21, 0, LAMP), E(2, 2, STREET)], gens=[G(0, 0)])
    got = sorted((f.x, f.severity, "street light" in f.msg) for f in fs)
    assert got == [(2, "warn", True), (21, "warn", False)]
    far = [f for f in fs if f.x == 21][0]
    assert "nearest: generator 1 at 0,0 (21.0 squares)" in far.msg
    assert len(run(pstore, ["light"], entries=[E(3, 3, LAMP)])) == 1          # no generator at all


def test_wall_lamp_hangs_by_facing(pstore):
    # vanilla places a WallObject by its Facing (getWallForFacing): facing N = on the wall south of its square,
    # even when the tile says attachedW (lighting_outdoor_01_28 / _30)
    assert run(pstore, ["wallmount"], entries=[E(5, 5, "pm_0"), E(5, 6, WN)]) == []
    fs = run(pstore, ["wallmount"], entries=[E(5, 5, "pm_0"), E(5, 5, WW)])
    assert len(fs) == 1 and fs[0].severity == "error" and "south side" in fs[0].msg


# ---- render

def test_render_power_and_overlay(pstore):
    d = lay(entries=[E(x, y, FLOOR) for x in range(0, 30) for y in range(0, 3)] + [E(1, 1, LAMP), E(28, 1, LAMP)],
            gens=[G(2, 1)], fires=[{"x": 6, "y": 1}], bounds=(0, 0, 29, 2))
    img, st = render(d, pstore, scale=1, title=False, zones=False, labels=False)
    assert st["drawn"] == 91                                         # 90 floors + the generator (facing S)
    assert set(st["missing"]) == {LAMP, "camping_01_5"}              # no texture in the fake pack
    over, st2 = render(d, pstore, scale=1, title=False, zones=False, labels=False, power=True)
    o = st2["origin"]

    def at(im, wx, wy):
        sx, sy = iso.to_screen(wx, wy)
        return im.getpixel((int(sx - o["left"]), int(sy - o["top"])))

    near, far = at(over, 12.5, 2.5), at(over, 26.5, 2.5)             # 10.0 and 24.0 squares from the generator
    assert near[0] > near[2] + 40 and near[1] > near[2] + 40          # yellow tint
    assert far[0] > far[1] + 40                                        # red tint
    assert at(img, 12.5, 2.5) == (90, 90, 90)                         # no overlay without power=True


# ---- the real layout (game install needed)

@needs_game
def test_safetown_b_power():
    from pathlib import Path

    from pzls.power import is_powered_light, is_streetlight, section
    from pzls.sprites import SpriteStore

    lay_b = L.load(Path(__file__).resolve().parent.parent / "layouts" / "safetown" / "b" / "safetown_b.json")
    store = SpriteStore(media_dirs=lay_b["media"])
    fs = lint(lay_b, store)
    assert [f.line() for f in fs if f.severity in ("error", "warn")] == []
    gens, fires = section(lay_b)
    assert len(gens) == 4 and len(fires) == 2
    assert "live_lights_points" not in lay_b.get("mod_config", {})
    # 100 % of the palisade interior and every tower deck (level 1) is powered
    inside = [(x, y, 0) for x in range(7998, 8042) for y in range(11782, 11826)]
    decks = [(f["x"], f["y"], 1) for f in L.expand(lay_b) if f.get("z") == 1 and f.get("layer") == "floor"]
    dark = [sq for sq in inside + decks if not powered_by(gens, *sq)]
    assert dark == []
    for e in lay_b["entries"]:
        props = store.tiledefs.get(e["sprite"])
        assert not is_streetlight(props), e
        if is_powered_light(props):
            assert powered_by(gens, e["x"], e["y"], e.get("z", 0)), e
