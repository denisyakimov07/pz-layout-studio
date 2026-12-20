"""Render a layout JSON to an isometric PNG.

    python render.py layouts/safetown_plus.json -o renders/plus.png [--bounds x1,y1,x2,y2] [--z all|N|=N|A-B]
                     [--grid 10] [--scale 0.5] [--margin 0] [--media DIR ...] [--no-zones] [--no-labels]
                     [--power] [--at PX,PY]

--z N renders levels 0..N (like the game's cut-away), --z =N only level N.
--at PX,PY prints the square under a pixel of the produced image (level 0) and exits after rendering.
--power adds the generator coverage overlay: powered squares yellow, unpowered red, generator ranges outlined,
lights ringed (yellow = powered, red cross = dark). The layout's `power` section is drawn in every render.
Missing sprites are drawn as magenta placeholders and listed on stdout.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pzls import layout as L  # noqa: E402
from pzls.render import pixel_to_square, render  # noqa: E402
from pzls.sprites import SpriteStore  # noqa: E402


def parse_bounds(s):
    v = [int(p) for p in s.replace(" ", "").split(",")]
    if len(v) != 4:
        raise argparse.ArgumentTypeError("bounds: x1,y1,x2,y2")
    x1, y1, x2, y2 = v
    return min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("layout")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--bounds", type=parse_bounds)
    ap.add_argument("--z", default="all")
    ap.add_argument("--grid", type=int, default=0)
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--margin", type=int, default=0, help="extra squares around the bounds")
    ap.add_argument("--media", action="append", default=[], help="extra mod media folder (packs + .tiles)")
    ap.add_argument("--walls", choices=["full", "cut", "ghost"], default="full",
                    help="full = as in game; cut / ghost = walls cut down to see inside rooms")
    ap.add_argument("--no-zones", action="store_true")
    ap.add_argument("--no-labels", action="store_true")
    ap.add_argument("--no-title", action="store_true")
    ap.add_argument("--power", action="store_true",
                    help="generator coverage overlay (powered squares yellow, unpowered red, lights ringed)")
    ap.add_argument("--at", help="PX,PY: print the square under this pixel of the output")
    a = ap.parse_args(argv)

    lay = L.load(a.layout)
    store = SpriteStore(media_dirs=lay["media"] + a.media)
    img, st = render(lay, store, bounds=a.bounds, z=a.z, grid=a.grid, scale=a.scale, zones=not a.no_zones,
                     labels=not a.no_labels, title=not a.no_title, margin=a.margin, walls=a.walls,
                     power=a.power)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    img.save(a.out, optimize=False)
    x1, y1, x2, y2 = st["bounds"]
    print(f"{a.out}: {img.size[0]}x{img.size[1]} px, squares {x1},{y1}..{x2},{y2}, {st['entries']} entries, "
          f"{st['drawn']} drawn, {st['seconds']:.2f} s")
    if st["missing"]:
        print(f"MISSING {len(st['missing'])} sprite(s) ({sum(st['missing'].values())} entries, magenta):")
        for name, n in sorted(st["missing"].items()):
            print(f"  {name} x{n}")
    if a.at:
        pxy = [float(v) for v in a.at.split(",")]
        print("square at pixel", a.at, "=", pixel_to_square(pxy[0], pxy[1], st))
    return 0


if __name__ == "__main__":
    sys.exit(main())
