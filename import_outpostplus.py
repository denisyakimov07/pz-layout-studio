"""Import the ORIGINAL SafeTownOutpostPlus design (the old local mod the SafeTown "plus" layout was ported from).

    python -I import_outpostplus.py [--mod <SafeTownOutpostPlus/42>] [--safetown-lua <SafeTown/42/media/lua>]
                                    [-o layouts/outpostplus_original.json] [--perimeter concrete|code] [--regex]

The mod folder is untrusted data: it is only read. Its Lua runs in the sandboxed interpreter (pzls/luamini.py: no
file, OS or network access; unknown game APIs are inert stubs), so the loops of buildMilQueue() expand exactly:

    media/lua/shared/SafeTownOutpostPlus/SafeTownOutpostPlus_Layout.lua  L.walls() perimeter, L.plan() floors,
                                                                         L.parking(), L.SHOPS + L.cratePos()
    media/lua/server/SafeTownOutpostPlus_Server.lua  buildMilQueue() -> every addMilWall / addMilDecor /
                                                     addMilFloor / addMilProp; buildForestCandidates();
                                                     SHOP_FACING_SPRITE / SHOP_OVERLAY (counters)
    ensureHQUpstairs() z 1 furniture: regex-extracted ({ x, y, "sprite", "name" } rows)
    the NW watchtower + HQ stairs: SafeTown's own Outpost.makeTowerPlan (the old mod called it too)

--regex falls back to extracting only the literal addMil*(...) calls (no loops) if the interpreter fails.
--perimeter: the code's L.walls() uses brick (walls_exterior_house_01_20/21); the live world save had the
weathered concrete walls_garage_01_32..35 of an earlier generation (snapshot-study sprite counts), so the
default is concrete on the same squares/faces.
Ground: a grass base, the paveApron() asphalt rectangles (regex), L.plan() wood, then buildMilQueue() floors and
the parking lot floor (st_parking_*). restoreOuterGround / restoreInnerGround (world-dependent) are not modelled.
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from import_safetown_plus import DEFAULT_LUA, load_runtime, tower_entries  # noqa: E402
from pzls import layout as L  # noqa: E402
from pzls.luamini import LuaTable, Runtime, to_py  # noqa: E402

DEFAULT_MOD = Path(r"C:\Users\Denis\AppData\Local\Temp\claude\s\490363728743\scratchpad\snapshot-study\extract"
                   r"\Zomboid\mods\SafeTownOutpostPlus\42")
CONCRETE = {"walls_exterior_house_01_20": "walls_garage_01_32", "walls_exterior_house_01_21": "walls_garage_01_33"}
CALL_RX = re.compile(r'addMil(Wall|Decor|Floor|Prop)\(\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*'
                     r'(?:"([^"]+)"|([A-Z_][A-Z0-9_]*))\s*(?:,\s*(true|false|"[^"]*"))?\s*\)')


def func_body(src, name):
    """Text of `local function <name>(...)` up to the next top-level function (good enough for regexes)."""
    m = re.search(r"^local function " + re.escape(name) + r"\b.*?$", src, re.M)
    if not m:
        return ""
    nxt = re.search(r"^(local function |function )", src[m.end():], re.M)
    return src[m.start(): m.end() + (nxt.start() if nxt else len(src))]


def regex_queue(src):
    """Literal addMil* calls only (fallback): list of dicts like milQueue."""
    consts = dict(re.findall(r'^local (MIL_[A-Z_]+)\s*=\s*"([^"]+)"', src, re.M))
    out = []
    for t, x, y, z, lit, const, extra in CALL_RX.findall(func_body(src, "buildMilQueue")):
        sprite = lit or consts.get(const, const)
        q = {"t": t.lower(), "x": int(x), "y": int(y), "z": int(z), "sprite": sprite}
        if extra in ("true", "false"):
            q["north"] = extra == "true"
        elif extra:
            q["name"] = extra.strip('"')
        out.append(q)
    return out


def build(mod, safetown_lua, perimeter="concrete", use_regex=False):
    media = mod / "media"
    layout_lua = media / "lua/shared/SafeTownOutpostPlus/SafeTownOutpostPlus_Layout.lua"
    server_lua = media / "lua/server/SafeTownOutpostPlus_Server.lua"
    src = server_lua.read_text(encoding="utf-8-sig", errors="replace")
    warnings = []

    rt = Runtime(stub_unknown=True, globals_={"SafeTownPlusLayout": LuaTable(), "SafeTown": LuaTable()})
    rt.run_file(layout_lua)
    Lt = rt.G["SafeTownPlusLayout"]
    cfg = LuaTable({"OutpostX": 8000, "OutpostY": 11782, "OutpostZ": 0, "OutpostSize": 40, "GateWidth": 3})

    queue, scope = None, None
    if not use_regex:
        try:
            scope = rt.run(src, str(server_lua))
            rt.call(scope.vars["buildMilQueue"])
            queue = to_py(scope.vars["milQueue"])
        except Exception as ex:  # noqa: BLE001 - any interpreter failure -> regex fallback
            warnings.append(f"interpreter failed ({ex}); regex fallback")
    if queue is None:
        queue = regex_queue(src)

    fills, entries, labels = [], [], []
    bx1, by1, bx2, by2 = 7984, 11764, 8100, 11838
    fills.append({"x1": bx1, "y1": by1, "x2": bx2, "y2": by2, "z": 0, "sprite": "blends_natural_01_23",
                  "layer": "floor", "note": "assumed grass base"})
    for x1, x2, y1, y2 in re.findall(r"\{\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\s*\}", func_body(src, "paveApron")):
        fills.append({"x1": int(x1), "y1": int(y1), "x2": int(x2), "y2": int(y2), "z": 0,
                      "sprite": "blends_street_01_86", "layer": "floor", "note": "paveApron"})
    plan = to_py(rt.call(Lt["plan"], [cfg])[0])
    for k in plan["order"]:
        p = plan["squares"][k]
        if p.get("floor"):
            entries.append({"x": p["x"], "y": p["y"], "z": p["z"], "sprite": p["floor"], "layer": "floor",
                            "note": "L.plan floor"})
    # parking lot (buildParking): st_parking_<(y - lotY1) * 17 + (x - lotX1)> on the lot, entry row asphalt
    pk = to_py(rt.call(Lt["parking"], [cfg])[0])
    for y in range(pk["lotY1"], pk["lotY2"] + 1):
        for x in range(pk["lotX1"], pk["lotX2"] + 1):
            entries.append({"x": x, "y": y, "z": 0, "layer": "floor", "note": "parking lot",
                            "sprite": f"st_parking_{(y - pk['lotY1']) * 17 + (x - pk['lotX1'])}"})

    # perimeter (L.walls)
    walls = to_py(rt.call(Lt["walls"], [cfg])[0])
    for k, specs in walls.items():
        x, y, z = (int(v) for v in k.split(","))
        for s in specs:
            spr = CONCRETE.get(s["sprite"], s["sprite"]) if perimeter == "concrete" else s["sprite"]
            entries.append({"x": x, "y": y, "z": z, "sprite": spr, "layer": "wall", "note": "perimeter L.walls",
                            "north": s["north"]})

    # buildMilQueue: floors / walls / decor walls / props in queue order
    kinds = {"floor": "floor", "wall": "wall", "decor": "wall", "prop": "object"}
    for q in queue:
        e = {"x": q["x"], "y": q["y"], "z": q["z"], "sprite": q["sprite"], "layer": kinds[q["t"]],
             "note": q.get("name") or f"addMil{q['t'].capitalize()}"}
        if "north" in q and q["t"] in ("wall", "decor"):
            e["north"] = q["north"]
        entries.append(e)

    # tower + HQ stairs (SafeTown code, as the old mod's ensureNorthTower / ensureHQUpstairs)
    try:
        st = load_runtime(safetown_lua)
        entries += tower_entries(st)
    except Exception as ex:  # noqa: BLE001
        warnings.append(f"tower skipped: {ex}")
    for lvl, s in enumerate(("carpentry_02_96", "carpentry_02_97", "carpentry_02_98")):
        entries.append({"x": 8072, "y": 11816 - lvl, "z": 0, "sprite": s, "layer": "object",
                        "note": f"HQ stairs level {lvl}"})
    hq_up = func_body(src, "ensureHQUpstairs")
    for x, y, s, name in re.findall(r'\{\s*(\d+),\s*(\d+),\s*"([^"]+)",\s*"([^"]+)"\s*\}', hq_up):
        entries.append({"x": int(x), "y": int(y), "z": 1, "sprite": s, "layer": "object", "note": name})
    # HQ first floor (ensureHQUpstairs adds z1 floors: the queue already has them)

    # shop counters: L.SHOPS id + crate -> L.cratePos, sprite SHOP_FACING_SPRITE, overlay SHOP_OVERLAY
    if scope is not None:
        facing = to_py(scope.vars.get("SHOP_FACING_SPRITE")) or {}
        overlay = to_py(scope.vars.get("SHOP_OVERLAY")) or {}
    else:
        facing, overlay = {}, {}
    for sh in to_py(Lt["SHOPS"]) or []:
        pos = rt.call(Lt["cratePos"], [cfg, sh["crate"]])
        if not pos or pos[0] is None:
            continue
        x, y, z = pos[0], pos[1], pos[2] if len(pos) > 2 else 0
        entries.append({"x": x, "y": y, "z": z, "sprite": facing.get(sh["id"], "carpentry_01_19"),
                        "layer": "object", "note": f"shop counter {sh['crate']} {sh['id']}"})
        if sh["id"] in overlay:
            entries.append({"x": x, "y": y, "z": z, "sprite": overlay[sh["id"]], "layer": "object",
                            "note": f"{sh['id']} merchandise overlay"})
        labels.append({"x": x, "y": y, "z": 0, "text": sh["id"]})
    entries.append({"x": 8002, "y": 11804, "z": 0, "sprite": "security_01_0", "layer": "object",
                    "note": "locker terminal"})
    labels.append({"x": 8002, "y": 11804, "z": 0, "text": "lockers"})
    entries.append({"x": 8036, "y": 11771, "z": 0, "sprite": "industry_03_104", "layer": "object",
                    "note": "incinerator"})
    # campfire 3x3 (CAMPFIRE_POINTS) and well (ensureWell)
    cps = to_py(scope.vars.get("CAMPFIRE_POINTS")) if scope is not None else None
    for c in cps or []:
        entries.append({"x": c[0], "y": c[1], "z": 0, "sprite": "camping_01_6", "layer": "object",
                        "note": "campfire"})
    # forest ring
    if scope is not None and scope.vars.get("buildForestCandidates"):
        for t in to_py(rt.call(scope.vars["buildForestCandidates"])[0]):
            if bx1 <= t["x"] <= bx2 and by1 <= t["y"] <= by2 and t["x"] <= 8110 and t["y"] <= 11870:
                entries.append({"x": t["x"], "y": t["y"], "z": 0, "sprite": t["sprite"], "layer": "object",
                                "note": f"tree {t['kind']}"})

    entries = [e for e in entries if bx1 <= e["x"] <= bx2 and by1 <= e["y"] <= by2]
    zones = [
        {"name": "Market arcade", "x1": 8001, "y1": 11784, "x2": 8006, "y2": 11815},
        {"name": "HQ (2 floors + helipad)", "x1": 8060, "y1": 11800, "x2": 8081, "y2": 11817},
        {"name": "Clinic", "x1": 8007, "y1": 11815, "x2": 8012, "y2": 11819},
        {"name": "Tent camp", "x1": 8013, "y1": 11810, "x2": 8034, "y2": 11821},
        {"name": "Motor pool", "x1": 8037, "y1": 11810, "x2": 8058, "y2": 11817},
        {"name": "Parking", "x1": pk["lotX1"], "y1": pk["lotY1"], "x2": pk["lotX2"], "y2": pk["lotY2"]},
        {"name": "HQ field camp", "x1": 8063, "y1": 11794, "x2": 8076, "y2": 11799},
    ]
    return {
        "name": "SafeTownOutpostPlus (original)",
        "description": "Imported by import_outpostplus.py from the old mod's buildMilQueue() and layout code. "
                       + ("; ".join(warnings) if warnings else ""),
        "source": str(mod),
        "media": [str(media)],
        "bounds": {"x1": bx1, "y1": by1, "x2": bx2, "y2": by2},
        "zones": zones,
        "labels": labels,
        "fills": fills,
        "entries": entries,
    }, warnings, len(queue)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mod", type=Path, default=DEFAULT_MOD, help="SafeTownOutpostPlus/42 folder (read only)")
    ap.add_argument("--safetown-lua", type=Path, default=DEFAULT_LUA, help="SafeTown/42/media/lua (tower code)")
    ap.add_argument("-o", "--out", default=str(Path(__file__).resolve().parent / "layouts" / "outpostplus_original.json"))
    ap.add_argument("--perimeter", choices=["concrete", "code"], default="concrete")
    ap.add_argument("--regex", action="store_true", help="literal addMil* calls only (no interpreter)")
    a = ap.parse_args(argv)
    d, warnings, nq = build(a.mod, a.safetown_lua, a.perimeter, a.regex)
    L.validate(d, "import")
    L.save(d, a.out)
    kinds = {}
    for e in d["entries"]:
        kinds[e["layer"]] = kinds.get(e["layer"], 0) + 1
    print(f"{a.out}: buildMilQueue {nq} pieces; {len(d['entries'])} entries {kinds}, {len(d['fills'])} fills")
    for w in warnings:
        print("WARNING:", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
