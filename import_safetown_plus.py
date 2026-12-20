"""Import the SafeTown "plus" compound (v0.9.12) into a layout JSON.

    python import_safetown_plus.py [--lua <SafeTown/42/media/lua>] [-o layouts/safetown_plus.json]
                                   [--bounds x1,y1,x2,y2]

It RUNS the mod's own data code with the sandboxed Lua interpreter (pzls/luamini.py, no I/O):
shared/SafeTown/SafeTown_Plus.lua, SafeTown_Layout.lua, server/SafeTown/SafeTown_Outpost.lua and
SafeTown_PlusBuild.lua, then reads the builder's own expansions:
    Build.wallPieces()      -> walls (IsoThumpable)              layer wall
    Build.propPieces()      -> props + 2x4 tents (IsoObject)     layer object
    Plus.FLOORS + HELIPAD   -> fills (last rule wins, like Build.floorRule)
    Plus.forestSpots()      -> trees (IsoTree)
    Outpost.makeTowerPlan   -> the NW watchtower (supports, deck, rails, stairs), HQ stairs from Build.makePlan
    Plus.CRATE_X/Y + Build.COUNTERS / DISPLAYS -> the 18 shop counters (+ merchandise overlay), locker, incinerator
    Plus.AREAS              -> zones
Assumption: the world ground under the compound is natural, so every floor mode (ifnone / natural / pave / force)
applies; on the server a rule whose mode does not match the existing floor leaves that floor as it was.
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pzls import layout as L  # noqa: E402
from pzls.luamini import LuaTable, Runtime, to_py  # noqa: E402

DEFAULT_LUA = Path(r"C:\Users\Denis\Desktop\Clode_local\pz-safetown-plus\SafeTown\42\media\lua")


def load_runtime(lua_dir):
    rt = Runtime(stub_unknown=True, globals_={"SafeTown": LuaTable()})
    for rel in ("shared/SafeTown/SafeTown_Plus.lua", "shared/SafeTown/SafeTown_Layout.lua",
                "server/SafeTown/SafeTown_Outpost.lua", "server/SafeTown/SafeTown_PlusBuild.lua"):
        rt.run_file(lua_dir / rel)
    return rt


def tower_entries(rt):
    """The NW watchtower pieces: SafeTown.Outpost.makeTowerPlan with OutpostY - 2 (PlusBuild.makePlan, and the old
    OutpostPlus ensureNorthTower). Supports + rails are thumpable edge pieces (layer wall), the deck is z 1 floor."""
    O = rt.G["SafeTown"]["Outpost"]
    cfg = LuaTable({"OutpostX": 8000, "OutpostY": 11782 - 2, "OutpostZ": 0, "OutpostSize": 40, "GateWidth": 3,
                    "PlusLayout": True})
    tp = to_py(rt.call(O["makeTowerPlan"], [cfg])[0])
    out = []
    for p in tp["squares"]["NW"]["pieces"]:
        t = p.get("type")
        if t == "floor":
            out.append({"x": p["x"], "y": p["y"], "z": p["z"], "sprite": p["sprite"], "layer": "floor",
                        "note": "tower deck"})
        elif t == "thump":
            out.append({"x": p["x"], "y": p["y"], "z": p["z"], "sprite": p["sprite"], "layer": "wall",
                        "note": f"tower {p['kind']}", "north": p["north"]})
        elif t == "stairs":
            out.append({"x": p["x"], "y": p["y"], "z": p["z"], "sprite": p["sprite"], "layer": "object",
                        "note": f"tower stairs level {p['level']}"})
    return out


def shop_ids(lua_dir):
    """Shop crate index -> shop id, from server/SafeTown/SafeTown_ShopCatalog.lua (`id = "x", crate = N`)."""
    txt = (lua_dir / "server/SafeTown/SafeTown_ShopCatalog.lua").read_text(encoding="utf-8", errors="replace")
    return {int(n): i for i, n in re.findall(r'id\s*=\s*"(\w+)"\s*,\s*crate\s*=\s*(\d+)', txt)}


def build(lua_dir, bounds=None):
    rt = load_runtime(lua_dir)
    S = rt.G["SafeTown"]
    P, B = S["Plus"], S["PlusBuild"]
    spr = to_py(P["SPR"])
    zone = to_py(P["ZONE"])
    per = to_py(P["PERIMETER"])
    if bounds is None:
        bounds = (per["x1"] - 16, per["y1"] - 16, per["x2"] + 16, per["y2"] + 16)
    bx1, by1, bx2, by2 = bounds

    def inside(x, y):
        return zone["x1"] <= x <= zone["x2"] and zone["y1"] <= y <= zone["y2"]

    entries, fills = [], []

    # ---- floors (Plus.FLOORS in order: the renderer keeps the last floor of a square, like Build.floorRule)
    for f in to_py(P["FLOORS"]):
        x1, y1 = max(f["x1"], zone["x1"], bx1), max(f["y1"], zone["y1"], by1)
        x2, y2 = min(f["x2"], zone["x2"], bx2), min(f["y2"], zone["y2"], by2)
        if x1 > x2 or y1 > y2:
            continue
        fills.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2, "z": f["z"], "sprite": spr.get(f["sprite"], f["sprite"]),
                      "layer": "floor", "note": f"FLOORS {f['sprite']} mode={f['mode']}",
                      "skip": [{"x1": s[0], "y1": s[1], "x2": s[2], "y2": s[3]} for s in (f.get("skip") or [])]})
    hp = to_py(P["HELIPAD"])
    hset = set(hp["h"])
    for j in range(hp["size"]):
        for i in range(hp["size"]):
            if f"{i},{j}" in hset:
                entries.append({"x": hp["x1"] + i, "y": hp["y1"] + j, "z": 2, "sprite": spr["concrete"],
                                "layer": "floor", "note": "helipad H"})

    # ---- NW watchtower (Outpost.makeTowerPlan with OutpostY - 2, as Build.makePlan does)
    entries += tower_entries(rt)

    # ---- walls
    for w in to_py(rt.call(B["wallPieces"])[0]):
        entries.append({"x": w["x"], "y": w["y"], "z": w["z"], "sprite": w["sprite"], "layer": "wall",
                        "note": w["kind"], "north": w["north"]})

    # ---- HQ stairs (Build.makePlan special unit)
    hs = to_py(P["HQ_STAIRS"])
    for lvl, spr_name in enumerate(("carpentry_02_96", "carpentry_02_97", "carpentry_02_98")):
        entries.append({"x": hs["x"], "y": hs["bottom"] - lvl, "z": 0, "sprite": spr_name, "layer": "object",
                        "note": f"HQ stairs level {lvl}"})

    # ---- props + tents
    for p in to_py(rt.call(B["propPieces"])[0]):
        entries.append({"x": p["x"], "y": p["y"], "z": p["z"], "sprite": p["sprite"], "layer": "object",
                        "note": p["name"]})

    # ---- shop counters on the arcade (crate index -> shop id -> counter sprite + merchandise overlay)
    ids = shop_ids(lua_dir)
    counters, displays = to_py(B["COUNTERS"]), to_py(B["DISPLAYS"])
    labels = []
    for idx, y in enumerate(to_py(P["CRATE_Y"]), start=1):
        sid = ids.get(idx, f"shop{idx}")
        x = P["CRATE_X"]
        entries.append({"x": x, "y": y, "z": 0, "sprite": counters.get(sid, "carpentry_01_19"), "layer": "object",
                        "note": f"shop counter {idx} {sid}"})
        if sid in displays:
            entries.append({"x": x, "y": y, "z": 0, "sprite": displays[sid], "layer": "object",
                            "note": f"{sid} merchandise overlay"})
        labels.append({"x": x, "y": y, "z": 0, "text": sid})
    lk, inc = to_py(P["LOCKER"]), to_py(P["INCINERATOR"])
    entries.append({"x": lk["x"], "y": lk["y"], "z": 0, "sprite": "security_01_0", "layer": "object",
                    "note": "locker terminal"})
    labels.append({"x": lk["x"], "y": lk["y"], "z": 0, "text": "lockers"})
    entries.append({"x": inc["x"], "y": inc["y"], "z": 0, "sprite": "industry_03_104", "layer": "object",
                    "note": "incinerator"})

    # ---- campfire (SCampfireSystem objects use camping_01_6, vanilla SCampfireGlobalObject.lua:73)
    for c in to_py(P["CAMPFIRES"]):
        entries.append({"x": c[0], "y": c[1], "z": 0, "sprite": "camping_01_6", "layer": "object",
                        "note": "campfire (SCampfireSystem)"})

    # ---- forest ring
    for t in to_py(rt.call(P["forestSpots"])[0]):
        if inside(t["x"], t["y"]):
            entries.append({"x": t["x"], "y": t["y"], "z": 0, "sprite": t["sprite"], "layer": "object",
                            "note": f"tree {t['kind']}"})

    entries = [e for e in entries if bx1 <= e["x"] <= bx2 and by1 <= e["y"] <= by2]
    zones = [{"name": a["label"], "x1": a["x1"], "y1": a["y1"], "x2": a["x2"], "y2": a["y2"], "z": 0}
             for a in to_py(P["AREAS"])]
    for g in to_py(P["GATES"]):
        labels.append({"x": (g["x1"] + g["x2"]) // 2, "y": per["y1"], "z": 0, "text": f"gate {g['id']}"})
    # anchors (lint rule "reach"): walking starts outside the gates; the shop/locker squares are where players stand
    anchors = [{"name": f"gate {g['id']}", "x": (g["x1"] + g["x2"]) // 2, "y": per["y1"] - 1, "z": 0, "role": "gate"}
               for g in to_py(P["GATES"])]
    cys = to_py(P["CRATE_Y"])
    anchors += [{"name": "shops north", "x": P["CRATE_X"] + 1, "y": min(cys), "z": 0, "role": "use"},
                {"name": "shops south", "x": P["CRATE_X"] + 1, "y": max(cys), "z": 0, "role": "use"},
                {"name": "locker terminal", "x": lk["x"] + 1, "y": lk["y"], "z": 0, "role": "use"},
                {"name": "HQ upstairs landing", "x": hs["x"], "y": hs["landing"], "z": 1}]
    return {
        "name": "SafeTown plus 0.9.12 (current)",
        "description": "Imported from SafeTown_Plus.lua / SafeTown_PlusBuild.lua by import_safetown_plus.py. "
                       "Floors assume natural world ground (all floor modes apply).",
        "source": str(lua_dir),
        "bounds": {"x1": bx1, "y1": by1, "x2": bx2, "y2": by2},
        "zones": zones,
        "labels": labels,
        "anchors": anchors,
        "fills": fills,
        "entries": entries,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lua", type=Path, default=DEFAULT_LUA, help="SafeTown/42/media/lua folder")
    ap.add_argument("-o", "--out", default=str(Path(__file__).resolve().parent / "layouts" / "safetown_plus.json"))
    ap.add_argument("--bounds", help="x1,y1,x2,y2 (default: perimeter + 16)")
    a = ap.parse_args(argv)
    bounds = tuple(int(v) for v in a.bounds.split(",")) if a.bounds else None
    d = build(a.lua, bounds)
    L.validate(d, "import")
    L.save(d, a.out)
    kinds = {}
    for e in d["entries"]:
        kinds[e["layer"]] = kinds.get(e["layer"], 0) + 1
    print(f"{a.out}: {len(d['entries'])} entries {kinds}, {len(d['fills'])} fills, {len(d['zones'])} zones")
    return 0


if __name__ == "__main__":
    sys.exit(main())
