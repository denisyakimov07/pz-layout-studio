"""Cars for the preview only (vanilla has no car sprites, cars are 3D models): simple drawn boxes in a small texture
pack beside this file, so the size of the stalls can be judged. Never part of last_show.json."""
import io
import os
import struct

from PIL import Image, ImageDraw

MEDIA = "preview_media"
COLORS = {"red": (150, 44, 38), "blue": (58, 82, 120), "white": (196, 194, 184), "tan": (156, 134, 96), "green": (70, 92, 66), "black": (52, 54, 58)}
S, FW, FH = 2, 768, 512                                      # supersampling; frame, bottom centre = S corner of the square
L, W = 4.5, 1.9


def _car(color, along):
    """One car; along 'y' (nose N) or 'x' (nose E). Its SE-most square carries the sprite."""
    im = Image.new("RGBA", (FW * S, FH * S))
    d = ImageDraw.Draw(im)
    w, l = W, L
    ox, oy = (1 - 0.05 - w, 0.75 - l) if along == "y" else (0.75 - l, 1 - 0.05 - w)

    def pt(a, b, z):                                         # a = across, b = nose to tail (0 .. l)
        x, y = (ox + a, oy + b) if along == "y" else (ox + l - b, oy + a)
        return ((FW / 2 + (x - y) * 64) * S, (FH - 64 + (x + y) * 32 - z * 192) * S)

    def poly(ps, c, k=1.0, a=255):
        d.polygon([pt(*q) for q in ps], fill=tuple(min(255, int(v * k)) for v in c) + (a,))
    poly([(-.1, -.1, 0), (w + .15, -.1, 0), (w + .15, l + .15, 0), (-.1, l + .15, 0)], (0, 0, 0), 1, 90)
    side, end = (w, l) if along == "y" else (w, 0)           # visible faces: E / S for nose N, S / E for nose E
    ks, ke = (.62, .85) if along == "y" else (.85, .62)
    poly([(side, 0, .1), (side, l, .1), (side, l, .36), (side, 0, .33)], color, ks)
    poly([(0, end, .1), (w, end, .1), (w, end, .35), (0, end, .35)], color, ke)
    poly([(0, 0, .33), (w, 0, .33), (w, l, .36), (0, l, .36)], color, 1.12)
    for b in (.85, l - .95):                                 # wheels
        x, y = pt(side, b, .1)
        d.ellipse([x - 22 * S, y - 21 * S, x + 22 * S, y + 21 * S], fill=(22, 22, 24, 255))
        d.ellipse([x - 9 * S, y - 10 * S, x + 9 * S, y + 10 * S], fill=(120, 120, 118, 255))
    f, g, i = 1.35, l - .75, .16                             # cabin from f to g, narrower by i, roof f+.55 .. g-.45
    glass = (44, 56, 62)
    a, b, e, r = f + .55, g - .4, .36, .56
    poly([(w - .03, f, e), (w - .03, g, e), (w - i, b, r), (w - i, a, r)], glass)
    if along == "y":
        poly([(.05, g, e), (w - .05, g, e), (w - i, b, r), (i, b, r)], glass, 1.35)
    else:
        poly([(.05, f, e), (w - .05, f, e), (w - i, a, r), (i, a, r)], glass, 1.35)
    poly([(i, a, r), (w - i, a, r), (w - i, b, r), (i, b, r)], color, 1.2)
    m = (a + b) / 2
    d.line([pt(w - .03, m, e), pt(w - i, m, r)], fill=tuple(int(v * .7) for v in color) + (255,), width=5 * S)
    for q in (.15, w - .4):                                  # lamps, bumper
        poly([(q, end, .24), (q + .28, end, .24), (q + .28, end, .3), (q, end, .3)], (190, 40, 30) if along == "y" else (230, 226, 200))
    poly([(0, end, .1), (w, end, .1), (w, end, .16), (0, end, .16)], (140, 140, 138))
    return im.resize((FW, FH), Image.LANCZOS)


def pack(folder):
    path = os.path.join(folder, MEDIA, "texturepacks", "town_cars.pack")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    names, ims = [], []
    for c, rgb in COLORS.items():
        for a in "xy":
            names.append("town_car_%s_%s" % (c, a))
            ims.append(_car(rgb, a))
    page = Image.new("RGBA", (FW * 4, FH * 3))
    st = lambda t: struct.pack("<i", len(t)) + t.encode("ascii")                                                  # noqa: E731
    out = b"PZPK" + struct.pack("<ii", 1, 1) + st("town_cars0") + struct.pack("<ii", len(names), 1)
    for i, (n, im) in enumerate(zip(names, ims)):
        x, y = i % 4 * FW, i // 4 * FH
        page.paste(im, (x, y))
        out += st(n) + struct.pack("<8i", x, y, FW, FH, 0, 0, FW, FH)
    b = io.BytesIO()
    page.save(b, "PNG")
    out += struct.pack("<i", len(b.getvalue())) + b.getvalue()
    if not os.path.exists(path) or open(path, "rb").read() != out:
        with open(path, "wb") as f:
            f.write(out)
    return os.path.join(folder, MEDIA)


# x, y of the SE square, axis, colour
CARS = [(8003, 11759, "y", "blue"), (8009, 11759, "y", "tan"), (8012, 11759, "y", "white"), (8021, 11759, "y", "green"), (8027, 11759, "y", "red"),
        (8006, 11770, "y", "black"), (8015, 11770, "y", "red"), (8018, 11770, "y", "white"), (8024, 11770, "y", "blue"),
        (8039, 11809, "x", "white"), (8020, 11792, "y", "tan")]


def add(layout, folder):
    layout["media"] = list(layout.get("media") or []) + [pack(os.path.join(folder, "town"))]
    for x, y, a, c in CARS:
        layout["entries"].append({"x": x, "y": y, "z": 0, "sprite": "town_car_%s_%s" % (c, a), "note": "preview: parked car"})
