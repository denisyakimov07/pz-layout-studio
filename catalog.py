"""Sprite catalog: find the right sprite and rotation before placing it.

    python catalog.py search <text> [more terms] [--limit 60]
        terms match the sprite name, CustomName, GroupName or MaterialType (case-insensitive substring); a term with ':' or '='
        filters by property: 'WallN:' (has property), 'Facing=E', 'container=militarylocker', 'CustomName=Locker'.
        All terms must match.
    python catalog.py info <sprite> [...]          all properties + pack, frame and draw offset
    python catalog.py sheets <text>                list tilesheet names containing text
    python catalog.py sheet <tilesheet> -o sheet.png [--scale 0.75] [--cols 8]
        contact sheet: every tile of the sheet on its floor diamond, index + key properties under it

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
    a = ap.parse_args(argv)
    store = SpriteStore(media_dirs=a.media)
    if a.cmd == "search":
        cmd_search(store, a.terms, a.limit)
    elif a.cmd == "info":
        cmd_info(store, a.names)
    elif a.cmd == "sheets":
        cmd_sheets(store, a.text)
    else:
        return cmd_sheet(store, a.sheet, a.out, a.scale, a.cols)
    return 0


if __name__ == "__main__":
    sys.exit(main())
