"""Lint a layout JSON: incomplete multi-tile objects, wrong facings, wall objects without a wall, overlaps, upper floors
without support, wall stubs and gaps, unreachable anchors, generators / campfires outside the `power` section or not
in the open air, lights without generator power, objects outside the bounds, unknown sprites.

    python lint.py layouts/safetown_plus.json
    python lint.py layouts/safetown_plus.json --bounds 8057,11792,8083,11819 --png renders/hq_lint.png
    python lint.py layout.json --json report.json --rules multitile,facing --min-severity warn

--bounds x1,y1,x2,y2   report only findings inside this area (and render only it with --png)
--png out.png          render the area with numbered markers (red = error, orange = warn, blue = info) and a legend
--z all|N|=N|A-B       levels to draw in the PNG (like render.py; --z 0 shows the ground floor without the roofs);
                       markers are drawn only for findings on the drawn levels
--json report.json     machine-readable report: findings + counts per rule
--rules a,b            run only these rules (multitile, facing, wallmount, overlap, support, walls, reach, power,
                       light, bounds, sprite)
--min-severity S       hide findings below S (info < warn < error)

Exit code: 1 when there is at least one error, else 0. Rules and how to read the findings: docs/lint.md.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pzls import layout as L  # noqa: E402
from pzls.lint import RULES, SEVERITIES, lint, summary  # noqa: E402
from pzls.sprites import SpriteStore  # noqa: E402

SEV_COLOR = {"error": (235, 45, 45), "warn": (255, 155, 0), "info": (70, 160, 255)}


def parse_bounds(s):
    v = [int(p) for p in s.replace(" ", "").split(",")]
    if len(v) != 4:
        raise argparse.ArgumentTypeError("bounds: x1,y1,x2,y2")
    x1, y1, x2, y2 = v
    return min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)


def render_png(lay, store, findings, out, bounds=None, scale=None, z="all", legend_lines=60):
    """Render the layout with a numbered marker on every finding and a legend under the picture."""
    from PIL import Image, ImageDraw

    from pzls import iso
    from pzls.render import _font, parse_z, render

    if bounds is None and lay.get("bounds"):
        b = lay["bounds"]
        bounds = (b["x1"], b["y1"], b["x2"], b["y2"])
    if scale is None:
        w = (bounds[2] - bounds[0] + bounds[3] - bounds[1] + 2) * 64 if bounds else 4000
        scale = 0.5 if w * 0.5 <= 3200 else 0.25
    img, st = render(lay, store, bounds=bounds, z=z, scale=scale, grid=5 if scale >= 0.5 else 10, margin=1)
    zlo, zhi = parse_z(z)
    o = st["origin"]
    x1, y1, x2, y2 = st["bounds"]

    def px(x, y, z):
        sx, sy = iso.to_screen(x + 0.5, y + 0.5, z)
        return (sx - o["left"]) * o["scale"], (sy - o["top"]) * o["scale"] + o["title_h"]

    img = img.convert("RGBA")
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    font = _font(13)
    r = 11
    stack = {}
    shown = [f for f in findings if x1 <= f.x <= x2 and y1 <= f.y <= y2 and zlo <= f.z <= zhi]
    for f in sorted(shown, key=lambda f: -f.id):
        k = (f.x, f.y, f.z)
        n = stack.get(k, 0)
        stack[k] = n + 1
        cx, cy = px(f.x, f.y, f.z)
        cx += n * (2 * r + 2)
        col = SEV_COLOR[f.severity]
        d.line([(cx, cy), (cx, cy - 4)], fill=col + (255,), width=2)
        d.ellipse((cx - r, cy - 2 * r - 4, cx + r, cy - 4), fill=col + (235,), outline=(0, 0, 0, 255), width=2)
        t = str(f.id)
        tw = d.textlength(t, font=font)
        d.text((cx - tw / 2, cy - 2 * r - 4 + (2 * r - 15) / 2), t, fill=(255, 255, 255, 255), font=font)
    img = Image.alpha_composite(img, over).convert("RGB")
    # legend
    lines = [f"{f.id:>3} {f.severity:5s} {f.rule:9s} {f.x},{f.y},{f.z}  {f.sprite or '-'}: {f.msg}" for f in shown]
    if len(lines) > legend_lines:
        lines = lines[:legend_lines] + [f"... {len(shown) - legend_lines} more: see the text / JSON report"]
    if lines:
        lf = _font(14)
        lh = 18
        h = lh * len(lines) + 12
        leg = Image.new("RGB", (img.width, img.height + h), (24, 24, 24))
        leg.paste(img, (0, 0))
        ld = ImageDraw.Draw(leg)
        for i, s in enumerate(lines):
            sev = s.split()[1] if len(s.split()) > 1 else "info"
            ld.text((8, img.height + 6 + i * lh), s, fill=SEV_COLOR.get(sev, (220, 220, 220)), font=lf)
        img = leg
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out)
    return img.size, len(shown)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("layout")
    ap.add_argument("--bounds", type=parse_bounds)
    ap.add_argument("--png")
    ap.add_argument("--json")
    ap.add_argument("--rules", help="comma-separated rule ids")
    ap.add_argument("--min-severity", choices=SEVERITIES, default="info")
    ap.add_argument("--scale", type=float, help="PNG scale (default 0.5, 0.25 for big areas)")
    ap.add_argument("--z", default="all", help="levels drawn in the PNG: all, N (0..N), =N, A-B")
    ap.add_argument("--media", action="append", default=[], help="extra mod media folder (packs + .tiles)")
    ap.add_argument("-q", "--quiet", action="store_true", help="summary only")
    a = ap.parse_args(argv)

    rules = None
    if a.rules:
        rules = [r.strip() for r in a.rules.split(",") if r.strip()]
        bad = [r for r in rules if r not in RULES]
        if bad:
            ap.error(f"unknown rule(s) {bad}; known: {', '.join(RULES)}")
    lay = L.load(a.layout)
    store = SpriteStore(media_dirs=lay["media"] + a.media)
    findings = lint(lay, store, rules=rules, region=a.bounds, min_severity=a.min_severity)
    per = summary(findings)
    if not a.quiet:
        print(f"{lay.get('name') or a.layout}: {len(findings)} finding(s)")
        for f in findings:
            print(f.line())
    print("summary:" if findings else "summary: clean")
    for r in RULES:
        if r in per:
            c = per[r]
            print(f"  {r:9s} " + "  ".join(f"{s} {c[s]}" for s in SEVERITIES if c[s]))
    tot = {s: sum(per[r][s] for r in per) for s in SEVERITIES}
    print("  total     " + "  ".join(f"{s} {tot[s]}" for s in SEVERITIES))
    if a.json:
        rep = {"layout": a.layout, "name": lay.get("name"), "counts": {r: dict(per[r]) for r in per},
               "totals": tot, "findings": [f.as_dict() for f in findings]}
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(rep, fh, indent=1, ensure_ascii=False)
        print(f"{a.json}: {len(findings)} finding(s)")
    if a.png:
        size, n = render_png(lay, store, findings, a.png, bounds=a.bounds, scale=a.scale, z=a.z)
        print(f"{a.png}: {size[0]}x{size[1]} px, {n} marker(s)")
    return 1 if tot["error"] else 0


if __name__ == "__main__":
    sys.exit(main())
