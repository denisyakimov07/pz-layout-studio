"""Lint rules on small synthetic layouts (fake .tiles, no game needed) + one regression run on the real layout."""
import json

import pytest
from conftest import make_pack, make_tiles, needs_game

from pzls import layout as L
from pzls.lint import lint
from pzls.objects import ObjectIndex

WN, WW, WNW, WSE, DOORN, WINN = "lw_0", "lw_1", "lw_2", "lw_3", "lw_4", "lw_5"
FLOOR = "lf_0"
LOCK = {"S": "lk_0", "E": "lk_1", "N": "lk_2", "W": "lk_3"}
CHAIR = {"N": "lc_0", "E": "lc_1", "S": "lc_2", "W": "lc_3"}
TABLE = "lt_0"
CRATE = "lr_0"


@pytest.fixture
def lstore(tmp_path):
    """Fake tilesheets: walls, floor, lockers, chairs, table, a 2-cell bed in two rotations, a 2-level pole,
    wall shelves, stairs, a crate, signs. Only the floor and the signs have a texture (sprite rule, sign art height)."""
    from pzls.sprites import SpriteStore

    m = tmp_path / "lmedia"
    (m / "texturepacks").mkdir(parents=True)
    make_pack(m / "texturepacks" / "L.pack", [("lf_0", (90, 90, 90, 255), 0, 0, 128, 64, 0, 192, 128, 256),
                                              # signs: art at the foot of the frame (storefront) / high
                                              ("ln_0", (200, 200, 200, 255), 0, 64, 60, 60, 2, 160, 128, 256),
                                              ("ln_1", (200, 200, 200, 255), 64, 64, 60, 60, 2, 40, 128, 256),
                                              ("ln_2", (200, 200, 200, 255), 128, 64, 60, 60, 66, 160, 128, 256)])
    make_tiles(m / "L.tiles", [
        ("lw", 8, 1, [{"WallN": ""}, {"WallW": ""},
                      {"WallNW": "", "CornerNorthWall": "lw_0", "CornerWestWall": "lw_1"},
                      {"WallSE": ""}, {"DoorWallN": ""}, {"WindowN": ""}]),
        ("lf", 1, 1, [{"solidfloor": ""}]),
        ("lk", 4, 1, [{"GroupName": "Tall", "CustomName": "Locker", "container": "militarylocker", "solidtrans": "",
                       "Facing": f} for f in "SENW"]),
        ("lc", 4, 1, [{"GroupName": "Wooden", "CustomName": "Chair", "Facing": f} for f in "NESW"]),
        ("lt", 1, 1, [{"CustomName": "Table", "IsTable": "", "solidtrans": ""}]),
        ("lb", 4, 1, [{"GroupName": "Big", "CustomName": "Bed", "bed": "", "Facing": f, "SpriteGridPos": g}
                      for f, g in (("S", "0,0"), ("S", "0,1"), ("E", "0,0"), ("E", "1,0"))]),
        ("lp", 2, 1, [{"CustomName": "Pole", "SpriteGridPos": "0,0"},
                      {"CustomName": "Pole", "SpriteGridPos": "0,0,1"}]),
        ("ls", 2, 1, [{"GroupName": "Wall", "CustomName": "Shelf", "MoveType": "WallObject", "Facing": f}
                      for f in "SE"]),
        ("lx", 3, 1, [{"stairsBN": ""}, {"stairsMN": ""}, {"stairsTN": ""}]),
        ("lr", 1, 1, [{"CustomName": "Crate", "container": "crate", "solid": ""}]),
        ("lg", 1, 1, [{"CustomName": "Window", "MoveType": "Window", "Facing": "N", "attachedN": "", "windowN": ""}]),
        ("ln", 3, 1, [{"CustomName": "Sign", "MoveType": "WallObject", "Facing": f} for f in "EES"]),
    ])
    return SpriteStore(media_dirs=[m], game=False, cache_dir=tmp_path / "cache")


def E(x, y, sprite, z=0):
    return {"x": x, "y": y, "z": z, "sprite": sprite}


def room(x1, y1, x2, y2, z=0, door=None):
    """Walls around the squares x1..x2, y1..y2; door=(x, y) puts a DoorWallN frame on that north-wall square."""
    out = []
    for x in range(x1, x2 + 1):
        out.append(E(x, y1, DOORN if door == (x, y1) else WN, z))
        out.append(E(x, y2 + 1, WN, z))
    for y in range(y1, y2 + 1):
        out.append(E(x1, y, WW, z))
        out.append(E(x2 + 1, y, WW, z))
    return out


def run(store, entries, rules, fills=(), anchors=None, bounds=None):
    d = {"entries": entries, "fills": list(fills)}
    if anchors is not None:
        d["anchors"] = anchors
    if bounds:
        d["bounds"] = bounds
    return lint(L.validate(d, "test"), store, rules=rules)


def only(findings, rule):
    return [f for f in findings if f.rule == rule]


# ---- multitile

def test_multitile_missing_cell(lstore):
    fs = run(lstore, [E(5, 6, "lb_1")], ["multitile"])
    assert len(fs) == 1 and fs[0].severity == "error"
    assert "add lb_0 at 5,5,0" in fs[0].fix
    assert run(lstore, [E(5, 5, "lb_0"), E(5, 6, "lb_1")], ["multitile"]) == []


def test_multitile_wrong_cell(lstore):
    # the second cell is the 0,0 sprite again: it must be lb_1
    fs = run(lstore, [E(5, 5, "lb_0"), E(5, 6, "lb_0")], ["multitile"])
    assert any("wrong cell" in f.msg and f.fix == "use lb_1 here" for f in fs)


def test_multitile_raised_part_without_base(lstore):
    fs = run(lstore, [E(3, 3, "lp_1")], ["multitile"])
    assert len(fs) == 1 and "base is missing" in fs[0].msg
    assert fs[0].fix == "move lp_1 to 3,3,1; add lp_0 at 3,3,0"
    assert run(lstore, [E(3, 3, "lp_0"), E(3, 3, "lp_1", 1)], ["multitile"]) == []


# ---- facing

def test_facing_into_wall_and_sideways(lstore):
    fs = run(lstore, [E(5, 5, WN), E(5, 5, LOCK["N"])], ["facing"])
    assert len(fs) == 1 and "straight into the north wall" in fs[0].msg and "lk_0 (faces S)" in fs[0].fix
    fs = run(lstore, [E(5, 5, WN), E(5, 5, LOCK["E"])], ["facing"])
    assert len(fs) == 1 and "sideways" in fs[0].msg and "lk_0" in fs[0].fix
    assert run(lstore, [E(5, 5, WN), E(5, 5, LOCK["S"])], ["facing"]) == []


def test_facing_seat_turned_away_from_table(lstore):
    fs = run(lstore, [E(5, 5, TABLE), E(6, 5, CHAIR["E"])], ["facing"])
    assert len(fs) == 1 and "table at 5,5,0" in fs[0].msg and "lc_3 (faces W)" in fs[0].fix
    assert run(lstore, [E(5, 5, TABLE), E(6, 5, CHAIR["W"])], ["facing"]) == []


def test_facing_front_blocked(lstore):
    fs = run(lstore, [E(5, 5, WN), E(5, 5, LOCK["S"]), E(5, 6, CRATE)], ["facing"])
    assert len(fs) == 1 and "front square is blocked" in fs[0].msg and fs[0].fix.startswith("free 5,6,0")


# ---- wallmount

def test_wallmount(lstore):
    fs = run(lstore, [E(5, 5, "ls_0")], ["wallmount"])
    assert len(fs) == 1 and fs[0].severity == "error" and "hangs in the air" in fs[0].msg
    assert run(lstore, [E(5, 5, WN), E(5, 5, "ls_0")], ["wallmount"]) == []
    # only a west wall: suggest the rotation that hangs there
    fs = run(lstore, [E(5, 5, WW), E(5, 5, "ls_0")], ["wallmount"])
    assert "use ls_1 (faces E)" in fs[0].fix
    # over a window: warn, not error
    fs = run(lstore, [E(5, 5, WINN), E(5, 5, "ls_0")], ["wallmount"])
    assert fs[0].severity == "warn"
    # the glass window itself belongs in a window frame; without a frame it hangs in the air
    assert run(lstore, [E(5, 5, WINN), E(5, 5, "lg_0")], ["wallmount"]) == []
    assert run(lstore, [E(5, 5, "lg_0")], ["wallmount"])[0].severity == "error"


def test_wallmount_storefront_sign(lstore):
    # a sign drawn at the foot of its frame lies on the floor along the wall on its own level: warn, fix = z+1
    fs = run(lstore, [E(5, 5, WW), E(5, 5, "ln_0")], ["wallmount"])
    assert len(fs) == 1 and fs[0].severity == "warn" and "foot of its west wall" in fs[0].msg
    assert fs[0].fix.startswith("move it to 5,5,1")
    # one level up it shows on top of the wall below (with or without a wall on its own level), or a door frame
    assert run(lstore, [E(5, 5, WW), E(5, 5, "ln_0", z=1)], ["wallmount"]) == []
    assert run(lstore, [E(5, 5, WW), E(5, 5, WW, z=1), E(5, 5, "ln_0", z=1)], ["wallmount"]) == []
    assert run(lstore, [E(5, 5, DOORN), E(5, 5, "ln_2", z=1)], ["wallmount"]) == []
    # nothing below it and no wall: hangs in the air
    assert run(lstore, [E(5, 5, "ln_0", z=1)], ["wallmount"])[0].severity == "error"
    # an ordinary sign (art high in the frame) hangs on its own level
    assert run(lstore, [E(5, 5, WW), E(5, 5, "ln_1")], ["wallmount"]) == []


# ---- overlap

def test_overlap(lstore):
    fs = run(lstore, [E(5, 5, CRATE), E(5, 5, LOCK["S"])], ["overlap"])
    assert [f.severity for f in fs] == ["error"]
    fs = run(lstore, [E(5, 5, WN), E(5, 5, WN)], ["overlap"])
    assert [f.severity for f in fs] == ["info"]


# ---- support

def test_support(lstore):
    walls = room(0, 0, 5, 5)
    ok = run(lstore, walls, ["support"], fills=[{"x1": 0, "y1": 0, "x2": 5, "y2": 5, "z": 1, "sprite": FLOOR}])
    assert ok == []
    over = run(lstore, walls, ["support"], fills=[{"x1": 0, "y1": 0, "x2": 6, "y2": 5, "z": 1, "sprite": FLOOR}])
    assert len(over) == 1 and "overhangs" in over[0].msg and "x2 -> 5" in over[0].fix
    short = run(lstore, walls, ["support"], fills=[{"x1": 1, "y1": 0, "x2": 5, "y2": 5, "z": 1, "sprite": FLOOR}])
    assert len(short) == 1 and "one tile short" in short[0].msg and "x1 -> 0" in short[0].fix
    fly = run(lstore, walls, ["support"], fills=[{"x1": 30, "y1": 30, "x2": 33, "y2": 33, "z": 1, "sprite": FLOOR}])
    assert len(fly) == 1 and fly[0].severity == "error" and "no wall or post below" in fly[0].msg


# ---- walls

def test_walls_stub_gap_stray_corner(lstore):
    base = [E(x, 0, WN) for x in range(0, 6)] + [E(0, y, WW) for y in range(0, 6)]
    assert [f for f in run(lstore, base, ["walls"]) if f.severity != "info"] == []
    fs = run(lstore, base + [E(-1, 0, WN)], ["walls"])
    assert any("sticks out one tile past the corner" in f.msg for f in fs)
    gap = [E(x, 0, WN) for x in (0, 1, 2, 4, 5, 6)]
    fs = run(lstore, gap, ["walls"])
    assert any("1-tile gap" in f.msg and (f.x, f.y) == (3, 0) for f in fs)
    fs = run(lstore, [E(10, 10, WN)], ["walls"])
    assert any("stray wall piece" in f.msg for f in fs)
    fs = run(lstore, base, ["walls"])
    assert any("replace both with lw_2" in f.fix for f in fs)


# ---- reach

def test_reach_anchor_inside_closed_room(lstore):
    bounds = {"x1": -5, "y1": -5, "x2": 10, "y2": 10}
    anchors = [{"name": "gate", "x": -4, "y": -4, "role": "gate"}, {"name": "desk", "x": 1, "y": 1, "role": "use"}]
    fs = run(lstore, room(0, 0, 3, 3), ["reach"], anchors=anchors, bounds=bounds)
    assert any(f.severity == "error" and "'desk' cannot be reached" in f.msg for f in fs)
    fs = run(lstore, room(0, 0, 3, 3, door=(1, 0)), ["reach"], anchors=anchors, bounds=bounds)
    assert fs == []
    fs = run(lstore, room(0, 0, 3, 3, door=(1, 0)) + [E(1, 1, CRATE)], ["reach"], anchors=anchors, bounds=bounds)
    assert any("stands on a blocked square" in f.msg for f in fs)


def test_reach_pocket_and_stairs(lstore):
    bounds = {"x1": -5, "y1": -5, "x2": 20, "y2": 20}
    fs = run(lstore, room(0, 0, 3, 3), ["reach"], bounds=bounds)
    assert any(f.severity == "warn" and "enclosed pocket: 16" in f.msg for f in fs)
    up = [{"name": "gate", "x": 15, "y": 15, "role": "gate"}, {"name": "landing", "x": 10, "y": 9, "z": 1}]
    floor = [{"x1": 9, "y1": 8, "x2": 11, "y2": 9, "z": 1, "sprite": FLOOR}]
    stairs = [E(10, 12, "lx_0"), E(10, 11, "lx_1"), E(10, 10, "lx_2")]
    assert run(lstore, stairs, ["reach"], fills=floor, anchors=up, bounds=bounds) == []
    fs = run(lstore, [], ["reach"], fills=floor, anchors=up, bounds=bounds)
    assert any("'landing' cannot be reached" in f.msg for f in fs)


# ---- bounds / sprite

def test_bounds_and_sprite(lstore):
    fs = run(lstore, [E(50, 50, CRATE)], ["bounds"], bounds={"x1": 0, "y1": 0, "x2": 10, "y2": 10})
    assert len(fs) == 1 and fs[0].severity == "warn"
    fs = run(lstore, [E(1, 1, FLOOR), E(2, 2, "nope_3")], ["sprite"])
    assert [(f.sprite, f.severity) for f in fs] == [("nope_3", "error")]


def test_numbering_and_region(lstore):
    fs = lint(L.validate({"entries": [E(5, 5, "ls_0"), E(5, 6, "lb_1"), E(40, 40, "ls_0")]}), lstore,
              rules=["multitile", "wallmount"], region=(0, 0, 10, 10))
    assert [f.id for f in fs] == [1, 2] and all(f.x <= 10 for f in fs)


# ---- objects index

def test_variants(lstore):
    ix = ObjectIndex(lstore.tiledefs)
    vs = ix.variants(LOCK["E"])
    assert [(v["facing"], v["sprites"][0], v["this"]) for v in vs] == [
        ("N", "lk_2", False), ("E", "lk_1", True), ("S", "lk_0", False), ("W", "lk_3", False)]
    bed = ix.variants("lb_1")
    assert [v["facing"] for v in bed] == ["E", "S"] and bed[1]["this"]
    assert bed[0]["cells"] == {(0, 0, 0): "lb_2", (1, 0, 0): "lb_3"}
    assert ix.variant_for("lb_1", "E")[0] == "lb_2"     # cell 0,1 does not exist in the E rotation -> its 0,0
    assert ix.corner_piece(WN, WW) == WNW


# ---- layout anchors

def test_layout_anchors_roundtrip():
    d = L.validate({"entries": [], "anchors": [{"name": "gate", "x": 1, "y": 2, "role": "gate"}]})
    assert d["anchors"][0] == {"name": "gate", "x": 1, "y": 2, "z": 0, "role": "gate"}
    text = L.dumps(d)
    assert '"anchors": [' in text and json.loads(text)["anchors"][0]["role"] == "gate"
    assert '"anchors"' not in L.dumps(L.validate({"entries": []}))
    with pytest.raises(L.LayoutError):
        L.validate({"entries": [], "anchors": [{"x": 1, "y": 1, "role": "parking"}]})


def test_png_markers(lstore, tmp_path):
    import lint as lint_cli

    lay = L.validate({"entries": [E(5, 5, "ls_0"), E(5, 6, "lb_1")], "bounds": {"x1": 0, "y1": 0, "x2": 10, "y2": 10}})
    fs = lint(lay, lstore, rules=["multitile", "wallmount"])
    size, n = lint_cli.render_png(lay, lstore, fs, str(tmp_path / "m.png"))
    assert n == 2 and (tmp_path / "m.png").exists() and size[1] > 100


# ---- the real layout (game install needed): every known fault of SafeTown 0.9.12 is found

@needs_game
def test_safetown_plus_known_faults():
    from pathlib import Path

    from pzls.sprites import SpriteStore

    lay = L.load(Path(__file__).resolve().parent.parent / "layouts" / "safetown_plus.json")
    fs = lint(lay, SpriteStore(media_dirs=lay["media"]))
    got = {(f.rule, f.sprite) for f in fs}
    for rule, sprite in [
        ("multitile", "camping_01_12"),                     # picnic tables: one quarter of 2x2
        ("multitile", "location_community_medical_01_16"),  # clinic bed without _17
        ("multitile", "street_decoration_01_16"),           # flag poles without the base _24
        ("multitile", "location_shop_generic_01_56"), ("multitile", "location_shop_generic_01_48"),
        ("multitile", "location_shop_generic_01_84"), ("multitile", "location_shop_generic_01_74"),
        ("multitile", "furniture_shelving_01_24"),          # shop counters / shelves: single cells
        ("multitile", "camping_04_0"),                      # tents: base+0 where the last cell needs base+4
        ("facing", "crafted_05_17"), ("facing", "crafted_05_16"),   # HQ lockers sideways to the walls
        ("facing", "carpentry_01_38"),                      # makeshift chairs all facing E
        ("wallmount", "location_shop_generic_01_31"), ("wallmount", "appliances_com_01_21"),
    ]:
        assert (rule, sprite) in got, (rule, sprite)
    sup = [f.msg for f in fs if f.rule == "support"]
    assert any("x=8081, y 11800..11817" in m and "overhangs" in m for m in sup)       # HQ upper floor vs walls
    assert any("x=8005, y 11785..11813" in m and "overhangs" in m for m in sup)       # arcade roof vs posts
    assert any("x=8001" in m and "one tile short" in m for m in sup)
