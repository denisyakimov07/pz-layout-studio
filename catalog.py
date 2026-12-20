"""Sprite catalog: find the right sprite and rotation before placing it.

    python catalog.py search <text> [more terms] [--limit 60]
        terms match the sprite name, CustomName, GroupName or MaterialType (case-insensitive substring); a term with ':' or '='
        filters by property: 'WallN:' (has property), 'Facing=E', 'container=militarylocker', 'CustomName=Locker'.
        All terms must match.
    python catalog.py info <sprite> [...]          all properties + pack, frame and draw offset
    python catalog.py sheets <text>                list tilesheet names containing text
    python catalog.py sheet <tilesheet> -o sheet.png [--scale 0.75] [--cols 8]
        contact sheet: every tile of the sheet on its floor diamond, index + key properties under it
    python catalog.py variants <sprite> [-o variants.png] [--scale 0.5]
        every rotation of the object the sprite belongs to (same tilesheet + GroupName + CustomName): its Facing, the
        sprite of each rotation, and for multi-tile objects every cell with its offset; -o renders them side by side,
        assembled, with an arrow for the facing (where a chair's sitter / a locker's doors look)

--media DIR adds a mod's media folder (its packs and .tiles) to the lookup.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pzls import iso  # noqa: E402
from pzls.render import _font  # noqa: E402
from pzls.sprites import SpriteStore  # noqa: E402
from pzls.tiledefs import KEY_PROPS, wall_kind  # noqa: E402

SHOW = ["CustomName", "GroupName", "Facing", "SpriteGridPos", "container", "IsoType", "solid", "solidtrans",
        "BlocksPlacement", "solidfloor", "IsLow", "IsHigh", "IsTable", "IsTableTop", "invisible"]


def natural_key(name):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]


def summary(name, props, store):
    bits = []
    wk = wall_kind(props)
    if wk:
        bits.append(f"wall={wk}")
    for k in SHOW:
        if k in props:
            v = props[k]
            bits.append(k if v == "" else f"{k}={v}")
    pack = store.find(name)
    where = pack.path.name if pack else "NO TEXTURE"
    return f"{name:44s} [{where}] " + " ".join(bits)


def match(name, props, term):
    if "=" in term:
        k, v = term.split("=", 1)
        return props.get(k) is not None and props.get(k).lower() == v.lower()
    if term.endswith(":"):
        return term[:-1] in props
    t = term.lower()
    return (t in name.lower() or t in props.get("CustomName", "").lower()
            or t in props.get("GroupName", "").lower() or t in props.get("MaterialType", "").lower())


def cmd_search(store, terms, limit):
    names = set(store.tiledefs.props) | store.names()
    hits = []
    for n in names:
        p = store.tiledefs.get(n)
        if all(match(n, p, t) for t in terms):
            hits.append(n)
    hits.sort(key=natural_key)
    for n in hits[:limit]:
        print(summary(n, store.tiledefs.get(n), store))
    if len(hits) > limit:
        print(f"... {len(hits) - limit} more (use --limit)")
    print(f"{len(hits)} match(es)")


def cmd_info(store, names):
    for n in names:
        pack = store.find(n)
        print(n)
        if pack:
            e = pack.entries[n]
            print(f"  texture: {pack.path.name} page {e.page} rect {e.x},{e.y} {e.w}x{e.h} "
                  f"offset {e.ox},{e.oy} frame {e.fw}x{e.fh}")
        else:
            print("  texture: NOT FOUND in any pack")
        props = store.tiledefs.get(n)
        if not props:
            print("  properties: none (not in the loaded .tiles)")
        for k in sorted(props):
            v = props[k]
            print(f"  {k}" + (f" = {v}" if v != "" else ""))


def cmd_sheets(store, text):
    t = text.lower()
    rows = [ts for name, ts in store.tiledefs.tilesets.items() if t in name.lower()]
    for ts in sorted(rows, key=lambda s: natural_key(s.name)):
        print(f"{ts.name:40s} {ts.cols}x{ts.rows} = {ts.count} tiles  ({ts.source})")
    print(f"{len(rows)} sheet(s)")


def _fit(d, text, font, width):
    """Cut text to fit `width` px (ends with '~' when cut)."""
    if d.textlength(text, font=font) <= width:
        return text
    while text and d.textlength(text + "~", font=font) > width:
        text = text[:-1]
    return text + "~"


def sheet_names(store, sheet):
    ts = store.tiledefs.tilesets.get(sheet)
    if ts:
        return [f"{sheet}_{i}" for i in range(ts.count)], ts.cols
    rx = re.compile(re.escape(sheet) + r"_(\d+)$")
    found = sorted((int(m.group(1)) for n in store.names() for m in [rx.match(n)] if m))
    if not found:
        return [], 8
    return [f"{sheet}_{i}" for i in range(found[-1] + 1)], 8


def cmd_sheet(store, sheet, out, scale, cols):
    from PIL import Image, ImageDraw

    names, sheet_cols = sheet_names(store, sheet)
    if not names:
        print(f"no tilesheet {sheet!r} (try: catalog.py sheets <text>)")
        return 1
    cols = cols or sheet_cols or 8
    fw, fh = round(iso.FRAME_W * scale), round(iso.FRAME_H * scale)
    pad = 6
    text_h = max(44, int(66 * scale))
    font = _font(max(10, int(15 * scale)))
    bold = _font(max(11, int(18 * scale)))
    # jumbo frames: size the cell by the biggest frame of the sheet
    maxw, maxh = fw, fh
    for n in names:
        s = store.get(n)
        if s is not None:
            maxw, maxh = max(maxw, round(s.fw * scale)), max(maxh, round(s.fh * scale))
    cw, ch = maxw + 2 * pad, maxh + text_h + 2 * pad
    rows = (len(names) + cols - 1) // cols
    head = 30
    img = Image.new("RGB", (cols * cw, rows * ch + head), (60, 64, 60))
    d = ImageDraw.Draw(img)
    d.text((8, 6), f"{sheet}: {len(names)} tiles, scale {scale}  (diamond = the tile's square; "
                   f"wall=N/W/NW/SE edge type, F=Facing, grid=SpriteGridPos, C=container)", fill=(240, 240, 240),
           font=bold)
    for i, n in enumerate(names):
        cx, cy = (i % cols) * cw + pad, (i // cols) * ch + pad + head
        d.rectangle((cx - pad + 1, cy - pad + 1, cx + cw - pad - 2, cy + ch - pad - 2), outline=(40, 40, 40))
        s = store.get(n)
        props = store.tiledefs.get(n)
        # frame origin for a 128x256 frame centred in the cell's frame area, bottom aligned
        fx = cx + (maxw - fw) // 2
        fy = cy + maxh - fh
        dia = [(fx + fw / 2, fy + fh - 64 * scale), (fx + fw, fy + fh - 32 * scale), (fx + fw / 2, fy + fh),
               (fx, fy + fh - 32 * scale)]
        d.polygon(dia, outline=(150, 150, 120))
        # N edge (top -> right) yellow, W edge (top -> left) cyan: where WallN / WallW sprites stand
        d.line([dia[0], dia[1]], fill=(230, 210, 60), width=2)
        d.line([dia[0], dia[3]], fill=(60, 200, 230), width=2)
        if s is not None:
            sp = store.scaled(n, scale)
            im, dx, dy = sp
            ox = cx + (maxw - round(s.fw * scale)) // 2
            oy = cy + maxh - round(s.fh * scale)
            img.paste(im, (ox + dx, oy + dy), im)
        else:
            d.text((fx + 4, fy + fh // 2), "no texture", fill=(255, 0, 255), font=font)
        ty = cy + maxh + 2
        d.text((cx, ty), f"{i}", fill=(255, 240, 120), font=bold)
        line1 = []
        wk = wall_kind(props)
        if wk:
            line1.append(wk)
        if "Facing" in props:
            line1.append("F" + props["Facing"])
        if "SpriteGridPos" in props:
            line1.append("g" + props["SpriteGridPos"])
        if "container" in props:
            line1.append("C")
        if "solidfloor" in props:
            line1.append("floor")
        if "invisible" in props:
            line1.append("invis")
        idx_w = d.textlength(f"{i} ", font=bold)
        d.text((cx + idx_w, ty), _fit(d, " ".join(line1), font, cw - 2 * pad - idx_w), fill=(220, 220, 220),
               font=font)
        nm = props.get("CustomName", "") or props.get("GroupName", "")
        if props.get("GroupName") and props.get("CustomName"):
            nm = props["GroupName"] + " " + props["CustomName"]
        line_h = (bold.getbbox("0")[3] if hasattr(bold, "getbbox") else 12) + 4
        d.text((cx, ty + line_h), _fit(d, nm, font, cw - 2 * pad), fill=(190, 200, 190), font=font)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out)
    print(f"{out}: {img.size[0]}x{img.size[1]} px, {len(names)} tiles")
    return 0


def _variant_lines(ix, sprite):
    from pzls.objects import cells_text, display_name

    props = ix.td.get(sprite)
    vs = ix.variants(sprite)
    head = f"{sprite}: {display_name(props) or '-'}"
    if not vs:
        inst = ix.instance(sprite)
        if inst and ix.is_multi(sprite):
            return [head + " (no Facing: one rotation)", "  cells: " + cells_text(ix.cells(inst[0]))], vs
        return [head + " (no Facing, single tile: nothing to rotate)"], vs
    lines = [head + f" - {len(vs)} rotation(s)"]
    for v in vs:
        mark = "  <- this" if v["this"] else ""
        if v["cells"]:
            xs = [p[0] for p in v["cells"]]
            ys = [p[1] for p in v["cells"]]
            size = f"{max(xs) - min(xs) + 1}x{max(ys) - min(ys) + 1}"
            lines.append(f"  faces {v['facing']}: {size} cells {cells_text(v['cells'])}{mark}")
        else:
            lines.append(f"  faces {v['facing']}: {v['sprites'][0]}{mark}")
    return lines, vs


def cmd_variants(store, sprite, out, scale):
    from pzls.objects import DIRS, ObjectIndex

    if sprite not in store.tiledefs.props:
        print(f"{sprite}: not in any .tiles file (try: catalog.py search <text>)")
        return 1
    ix = ObjectIndex(store.tiledefs)
    lines, vs = _variant_lines(ix, sprite)
    print("\n".join(lines))
    if not out:
        return 0
    from PIL import Image, ImageDraw

    from pzls import layout as L
    from pzls.render import render

    if not vs:
        inst = ix.instance(sprite)
        cells = ix.cells(inst[0]) if inst else {(0, 0, 0): sprite}
        vs = [{"facing": None, "cells": cells, "sprites": list(cells.values()), "this": True}]
    ox, oy = 10, 10
    tiles = []
    for v in vs:
        cells = v["cells"] or {(0, 0, 0): v["sprites"][0]}
        xs, ys = [p[0] for p in cells], [p[1] for p in cells]
        entries = [{"x": ox + p[0], "y": oy + p[1], "z": p[2], "sprite": n, "layer": "object"}
                   for p, n in cells.items()]
        b = (ox + min(xs) - 1, oy + min(ys) - 1, ox + max(xs) + 1, oy + max(ys) + 1)
        lay = L.validate({"name": v["facing"] and f"faces {v['facing']}" or sprite,
                          "fills": [{"x1": b[0], "y1": b[1], "x2": b[2], "y2": b[3], "z": 0,
                                     "sprite": "blends_natural_01_64", "layer": "floor"}],
                          "entries": entries}, "variants")
        img, st = render(lay, store, bounds=b, scale=scale, grid=0, zones=False, labels=False, title=False)
        img = img.convert("RGB")
        d = ImageDraw.Draw(img)
        o = st["origin"]

        def px(x, y):
            sx, sy = iso.to_screen(x, y, 0)
            return (sx - o["left"]) * o["scale"], (sy - o["top"]) * o["scale"] + o["title_h"]

        if v["facing"] in DIRS:
            # arrow on the floor from the object's centre out of its front side
            cx, cy = ox + (min(xs) + max(xs) + 1) / 2, oy + (min(ys) + max(ys) + 1) / 2
            dx, dy = DIRS[v["facing"]]
            hx, hy = (max(xs) - min(xs) + 1) / 2, (max(ys) - min(ys) + 1) / 2
            a = px(cx + dx * hx, cy + dy * hy)
            e = px(cx + dx * (hx + 0.9), cy + dy * (hy + 0.9))
            d.line([a, e], fill=(255, 60, 60), width=max(2, int(6 * scale)))
            d.ellipse((e[0] - 6, e[1] - 6, e[0] + 6, e[1] + 6), fill=(255, 60, 60))
        tiles.append((img, v))
    font = _font(15)
    measure = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    cols = []
    for img, v in tiles:
        cells = v["cells"] or {(0, 0, 0): v["sprites"][0]}
        cap = [(f"faces {v['facing']}" if v["facing"] else "one rotation") + ("  (this)" if v["this"] else "")]
        for p, n in sorted(cells.items(), key=lambda c: (c[0][2], c[0][1], c[0][0]))[:9]:
            cap.append(f"+{p[0]},{p[1]}" + (f",+{p[2]}" if p[2] else "") + f" {n}")
        width = max([img.width] + [int(measure.textlength(t, font=font)) + 4 for t in cap])
        cols.append((img, v, cap, width))
    cap_h = 4 + 18 * max(len(c[2]) for c in cols)
    W = sum(c[3] for c in cols) + 10 * (len(cols) + 1)
    H = max(c[0].height for c in cols) + cap_h + 44
    sheet = Image.new("RGB", (max(W, int(measure.textlength(lines[0], font=_font(17))) + 20), H), (50, 54, 50))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), lines[0], fill=(240, 240, 240), font=_font(17))
    x = 10
    for img, v, cap, width in cols:
        sheet.paste(img, (x + (width - img.width) // 2, 34))
        y = 34 + img.height + 4
        for i, t in enumerate(cap):
            col = ((255, 240, 120) if v["this"] else (230, 230, 230)) if i == 0 else (200, 210, 200)
            d.text((x, y + 18 * i + (2 if i else 0)), t, fill=col, font=font)
        x += width + 10
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.save(out)
    print(f"{out}: {sheet.width}x{sheet.height} px, {len(tiles)} rotation(s)")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--media", action="append", default=[], help="extra mod media folder")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("terms", nargs="+")
    s.add_argument("--limit", type=int, default=60)
    s = sub.add_parser("info")
    s.add_argument("names", nargs="+")
    s = sub.add_parser("sheets")
    s.add_argument("text")
    s = sub.add_parser("sheet")
    s.add_argument("sheet")
    s.add_argument("-o", "--out", required=True)
    s.add_argument("--scale", type=float, default=0.75)
    s.add_argument("--cols", type=int, default=0)
    s = sub.add_parser("variants")
    s.add_argument("sprite")
    s.add_argument("-o", "--out")
    s.add_argument("--scale", type=float, default=0.5)
    a = ap.parse_args(argv)
    store = SpriteStore(media_dirs=a.media)
    if a.cmd == "search":
        cmd_search(store, a.terms, a.limit)
    elif a.cmd == "info":
        cmd_info(store, a.names)
    elif a.cmd == "sheets":
        cmd_sheets(store, a.text)
    elif a.cmd == "variants":
        return cmd_variants(store, a.sprite, a.out, a.scale)
    else:
        return cmd_sheet(store, a.sheet, a.out, a.scale, a.cols)
    return 0


if __name__ == "__main__":
    sys.exit(main())
