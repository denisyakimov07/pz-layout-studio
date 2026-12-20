"""Layout files (JSON, docs/layout.md): load, validate, save with one entry per line."""
import json
from pathlib import Path

FORMAT = "pzls-layout/1"
LAYERS = ("floor", "overlay", "wall", "object")
ENTRY_KEYS = ("x", "y", "z", "sprite", "layer", "note")
# anchors: squares a player must be able to walk to (lint rule "reach"); gate/spawn anchors are where walking starts
ANCHOR_ROLES = ("gate", "spawn", "door", "use")


class LayoutError(ValueError):
    pass


def _int(v, what):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or int(v) != v:
        raise LayoutError(f"{what}: integer expected, got {v!r}")
    return int(v)


def _rect(r, what):
    if isinstance(r, (list, tuple)) and len(r) == 4:
        r = dict(zip(("x1", "y1", "x2", "y2"), r))
    if not isinstance(r, dict):
        raise LayoutError(f"{what}: rect expected")
    out = {k: _int(r.get(k), f"{what}.{k}") for k in ("x1", "y1", "x2", "y2")}
    if out["x1"] > out["x2"] or out["y1"] > out["y2"]:
        raise LayoutError(f"{what}: x1 <= x2 and y1 <= y2 expected, got {out}")
    return out


def validate(d, source="layout"):
    """Normalise a layout dict in place and return it. Raises LayoutError with the entry number on bad data."""
    if not isinstance(d, dict):
        raise LayoutError(f"{source}: JSON object expected")
    entries = d.get("entries")
    if not isinstance(entries, list):
        raise LayoutError(f"{source}: 'entries' list missing")
    for i, e in enumerate(entries):
        w = f"{source}: entries[{i}]"
        if not isinstance(e, dict):
            raise LayoutError(f"{w}: object expected")
        for k in ("x", "y"):
            e[k] = _int(e.get(k), f"{w}.{k}")
        e["z"] = _int(e.get("z", 0), f"{w}.z")
        if not isinstance(e.get("sprite"), str) or not e["sprite"]:
            raise LayoutError(f"{w}: 'sprite' string missing")
        if "layer" in e and e["layer"] not in LAYERS:
            raise LayoutError(f"{w}: layer must be one of {LAYERS}, got {e['layer']!r}")
    fills = d.get("fills") or []
    if not isinstance(fills, list):
        raise LayoutError(f"{source}: 'fills' must be a list")
    for i, f in enumerate(fills):
        w = f"{source}: fills[{i}]"
        f.update(_rect(f, w))
        f["z"] = _int(f.get("z", 0), f"{w}.z")
        if not isinstance(f.get("sprite"), str) or not f["sprite"]:
            raise LayoutError(f"{w}: 'sprite' string missing")
        f.setdefault("layer", "floor")
        if f["layer"] not in LAYERS:
            raise LayoutError(f"{w}: layer must be one of {LAYERS}")
        f["skip"] = [_rect(s, f"{w}.skip") for s in (f.get("skip") or [])]
    d["fills"] = fills
    if d.get("bounds") is not None:
        d["bounds"] = _rect(d["bounds"], f"{source}: bounds")
    zones = d.get("zones") or []
    for i, zn in enumerate(zones):
        r = _rect(zn, f"{source}: zones[{i}]")
        zn.update(r)
        zn["z"] = _int(zn.get("z", 0), f"{source}: zones[{i}].z")
        zn.setdefault("name", f"zone{i}")
    d["zones"] = zones
    labels = d.get("labels") or []
    for i, lb in enumerate(labels):
        for k in ("x", "y"):
            lb[k] = _int(lb.get(k), f"{source}: labels[{i}].{k}")
        lb["z"] = _int(lb.get("z", 0), f"{source}: labels[{i}].z")
        lb["text"] = str(lb.get("text", ""))
    d["labels"] = labels
    anchors = d.get("anchors") or []
    if not isinstance(anchors, list):
        raise LayoutError(f"{source}: 'anchors' must be a list")
    for i, an in enumerate(anchors):
        for k in ("x", "y"):
            an[k] = _int(an.get(k), f"{source}: anchors[{i}].{k}")
        an["z"] = _int(an.get("z", 0), f"{source}: anchors[{i}].z")
        an["name"] = str(an.get("name") or f"anchor{i}")
        if an.get("role") is not None and an["role"] not in ANCHOR_ROLES:
            raise LayoutError(f"{source}: anchors[{i}].role must be one of {ANCHOR_ROLES}")
    d["anchors"] = anchors
    media = d.get("media") or []
    if not isinstance(media, list) or not all(isinstance(m, str) for m in media):
        raise LayoutError(f"{source}: 'media' must be a list of folder paths")
    d["media"] = media
    if d.get("power") is not None:
        _power(d["power"], f"{source}: power")
    return d


def _power(p, w):
    """The `power` section (generators and campfires the game bridge builds itself, docs/layout.md)."""
    from .power import DEFAULT_ITEM, FACINGS

    if not isinstance(p, dict):
        raise LayoutError(f"{w}: object expected")
    taken = {}
    for key in ("generators", "campfires"):
        items = p.get(key) or []
        if not isinstance(items, list):
            raise LayoutError(f"{w}.{key}: list expected")
        for i, g in enumerate(items):
            ww = f"{w}.{key}[{i}]"
            if not isinstance(g, dict):
                raise LayoutError(f"{ww}: object expected")
            for k in ("x", "y"):
                g[k] = _int(g.get(k), f"{ww}.{k}")
            g["z"] = _int(g.get("z", 0), f"{ww}.z")
            if key == "generators":
                g["facing"] = g.get("facing", "S")
                if g["facing"] not in FACINGS:
                    raise LayoutError(f"{ww}.facing must be one of {FACINGS}, got {g['facing']!r}")
                g["item"] = g.get("item") or DEFAULT_ITEM
                if not isinstance(g["item"], str):
                    raise LayoutError(f"{ww}.item: item type string expected (e.g. {DEFAULT_ITEM})")
            sq = (g["x"], g["y"], g["z"])
            if sq in taken:
                raise LayoutError(f"{ww}: square {sq[0]},{sq[1]},{sq[2]} already holds {taken[sq]}")
            taken[sq] = f"{key}[{i}]"
        p[key] = items


def expand(d, bounds=None):
    """All placed objects in draw-list order: the fills (rectangles, in order) then the entries.

    bounds (x1, y1, x2, y2) limits the expansion of fills. Each item is a dict with x, y, z, sprite and maybe layer
    and note. Floors are NOT de-duplicated here (the renderer keeps the last floor of a square).
    """
    out = []
    for f in d.get("fills") or []:
        x1, y1, x2, y2 = f["x1"], f["y1"], f["x2"], f["y2"]
        if bounds:
            x1, y1, x2, y2 = max(x1, bounds[0]), max(y1, bounds[1]), min(x2, bounds[2]), min(y2, bounds[3])
        skip = f.get("skip") or []
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if any(s["x1"] <= x <= s["x2"] and s["y1"] <= y <= s["y2"] for s in skip):
                    continue
                out.append({"x": x, "y": y, "z": f["z"], "sprite": f["sprite"], "layer": f["layer"],
                            "note": f.get("note")})
    out.extend(d["entries"])
    return out


def load(path):
    path = Path(path)
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as ex:
        raise LayoutError(f"{path}: invalid JSON: {ex}") from ex
    d = validate(d, str(path))
    # relative media paths are relative to the layout file
    d["media"] = [str((path.parent / m).resolve()) if not Path(m).is_absolute() else m for m in d["media"]]
    return d


def _entry_json(e):
    o = {k: e[k] for k in ENTRY_KEYS if k in e and e[k] is not None}
    for k, v in e.items():
        if k not in o:
            o[k] = v
    return json.dumps(o, ensure_ascii=False, separators=(", ", ": "))


def _power_json(p):
    """The power section with one generator / campfire per line."""
    parts = []
    for k, v in p.items():
        if isinstance(v, list) and v:
            body = ",\n".join("      " + json.dumps(g, ensure_ascii=False, separators=(", ", ": ")) for g in v)
            parts.append(f"    {json.dumps(k)}: [\n{body}\n    ]")
        else:
            parts.append(f"    {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}")
    return '  "power": {\n' + ",\n".join(parts) + "\n  }"


def dumps(d):
    """JSON text with one entry / zone / label per line (diff-friendly)."""
    head = {"format": FORMAT}
    head.update({k: v for k, v in d.items() if k not in ("entries", "zones", "labels", "anchors", "fills")})
    lines = ["{"]
    items = [_power_json(v) if k == "power" and isinstance(v, dict) else
             f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in head.items()]
    for key in ("zones", "labels", "anchors", "fills", "entries"):
        lst = d.get(key) or []
        if key == "anchors" and not lst:
            continue  # optional: layouts without anchors keep their old text
        if not lst:
            items.append(f"  {json.dumps(key)}: []")
            continue
        body = ",\n".join("    " + _entry_json(e) for e in lst)
        items.append(f"  {json.dumps(key)}: [\n{body}\n  ]")
    lines.append(",\n".join(items))
    lines.append("}")
    return "\n".join(lines) + "\n"


def save(d, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(dumps(d), encoding="utf-8")
