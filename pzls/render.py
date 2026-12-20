"""Isometric renderer: layout dict -> PIL image (daylight, no lighting)."""
import math
import time
from collections import Counter

from . import iso
from .tiledefs import layer_of

BG = (74, 78, 72)
MAGENTA = (255, 0, 255)
GRID_FINE = (255, 255, 255, 28)
GRID_MAJOR = (255, 240, 80, 150)
ZONE_COLORS = [(255, 90, 90), (90, 200, 255), (255, 200, 60), (120, 255, 120), (230, 120, 255), (255, 150, 60),
               (80, 255, 220), (255, 255, 255)]


def _font(size):
    from PIL import ImageFont

    for name in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def parse_z(spec):
    """'all' -> (0, 99); 'N' -> levels 0..N (game-like cutaway); '=N' -> only level N; 'A-B' -> A..B."""
    s = str(spec).strip()
    if s in ("", "all"):
        return 0, 99
    if s.startswith("="):
        n = int(s[1:])
        return n, n
    if "-" in s[1:]:
        a, b = s.split("-", 1)
        return int(a), int(b)
    return 0, int(s)


def entry_layer(e, tiledefs):
    lay = e.get("layer")
    if lay:
        return lay
    return layer_of(tiledefs.get(e["sprite"])) if tiledefs else "object"


WALL_MODES = {"full": None, "cut": (40, 0), "ghost": (40, 70)}


def render(layout, store, bounds=None, z="all", grid=0, scale=0.5, zones=True, labels=True, title=True,
           margin=0, walls="full", power=False):
    """Render a validated layout dict. Returns (PIL.Image RGB, stats dict).

    bounds: (x1, y1, x2, y2) inclusive squares or None (layout bounds, else the extent of the entries).
    walls: full (as in game), cut (walls cut to a 40 px stub, like the game's cut-away, to see inside rooms) or
    ghost (stub + the rest of the wall at low opacity).
    The layout's `power` section (generators, lit campfires) is always drawn. power=True adds the coverage overlay:
    squares a generator powers tinted yellow, unpowered squares red, each generator's range outlined, every light
    ringed (yellow = powered, red cross = dark).
    """
    cut = WALL_MODES[walls]
    from PIL import Image, ImageDraw

    from .layout import expand
    from .power import power_entries

    t0 = time.perf_counter()
    zlo, zhi = parse_z(z)
    if bounds is None:
        b = layout.get("bounds")
        if b:
            bounds = (b["x1"], b["y1"], b["x2"], b["y2"])
        else:
            pts = [(e["x"], e["y"]) for e in layout["entries"]]
            for f in layout.get("fills") or []:
                pts += [(f["x1"], f["y1"]), (f["x2"], f["y2"])]
            bounds = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts),
                      max(p[1] for p in pts)) if pts else (0, 0, 9, 9)
    x1, y1, x2, y2 = bounds
    x1, y1, x2, y2 = x1 - margin, y1 - margin, x2 + margin, y2 + margin
    entries = [e for e in expand(layout, (x1, y1, x2, y2)) + power_entries(layout, store.tiledefs)
               if zlo <= e.get("z", 0) <= zhi and x1 <= e["x"] <= x2 and y1 <= e["y"] <= y2]
    # one floor per square: the last floor listed wins (fills first, then entries)
    layers = [entry_layer(e, store.tiledefs) for e in entries]
    last_floor = {}
    for i, (e, lay) in enumerate(zip(entries, layers)):
        if lay == "floor":
            last_floor[(e["x"], e["y"], e.get("z", 0))] = i
    keep = [i for i, (e, lay) in enumerate(zip(entries, layers))
            if lay != "floor" or last_floor[(e["x"], e["y"], e.get("z", 0))] == i]
    entries = [entries[i] for i in keep]
    layers = [layers[i] for i in keep]
    zmax = max([e.get("z", 0) for e in entries] + [0])

    # tallest frame decides the headroom above the top storey
    head = iso.FRAME_H - iso.TILE_H
    for e in entries:
        s = store.get(e["sprite"])
        if s is not None:
            head = max(head, s.fh - iso.TILE_H)
    left, top, right, bottom = iso.screen_bounds(x1, y1, x2, y2, zmax, head)
    title_h = 0
    if title:
        title_h = max(18, int(40 * scale))
    W = max(1, math.ceil((right - left) * scale))
    H = max(1, math.ceil((bottom - top) * scale)) + title_h
    if W * H > 400_000_000:
        raise ValueError(f"canvas {W}x{H} too large: lower --scale or narrow --bounds")
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    def px(sx, sy):
        return (sx - left) * scale, (sy - top) * scale + title_h

    keyed = []
    for i, (e, lay) in enumerate(zip(entries, layers)):
        keyed.append((iso.draw_key(e["x"], e["y"], e.get("z", 0), iso.LAYER_RANK.get(lay, 3), i), e, lay))
    keyed.sort(key=lambda t: t[0])

    missing = Counter()
    drawn = 0
    for _, e, lay in keyed:
        x, y, zz = e["x"], e["y"], e.get("z", 0)
        sp = store.scaled(e["sprite"], scale, cut if lay == "wall" else None)
        if sp is None:
            missing[e["sprite"]] += 1
            _placeholder(draw, px, x, y, zz, lay)
            continue
        s = store.get(e["sprite"])
        fx, fy = iso.frame_origin(x, y, zz, s.fw, s.fh)
        ox, oy = px(fx, fy)
        im, dx, dy = sp
        img.paste(im, (round(ox) + dx, round(oy) + dy), im)
        drawn += 1

    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    font = _font(max(10, int(26 * scale)))
    small = _font(max(9, int(20 * scale)))
    if grid:
        _grid(od, px, x1, y1, x2, y2, grid, scale, small)
    if power:
        _power_overlay(od, px, layout, entries, layers, store, (x1, y1, x2, y2), zlo, zhi, scale, font)
    if zones:
        for zi, zn in enumerate(layout.get("zones") or []):
            if zn["x2"] < x1 or zn["x1"] > x2 or zn["y2"] < y1 or zn["y1"] > y2:
                continue
            col = _color(zn.get("color")) or ZONE_COLORS[zi % len(ZONE_COLORS)]
            pts = [px(*p) for p in iso.diamond(zn["x1"], zn["y1"], zn.get("z", 0),
                                                zn["x2"] - zn["x1"] + 1, zn["y2"] - zn["y1"] + 1)]
            od.polygon(pts, outline=col + (230,), width=max(1, int(4 * scale)))
            tx, ty = pts[0]
            _text(od, (tx + 4, ty + 2), zn["name"], font, col)
    if labels:
        for lb in layout.get("labels") or []:
            if not (x1 <= lb["x"] <= x2 and y1 <= lb["y"] <= y2):
                continue
            cx, cy = iso.to_screen(lb["x"] + 0.5, lb["y"] + 0.5, lb.get("z", 0))
            p = px(cx, cy)
            od.ellipse((p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3), fill=(255, 255, 255, 230))
            _text(od, (p[0] + 5, p[1] - 6), lb["text"], small, (255, 255, 255))
        for an in layout.get("anchors") or []:
            if not (x1 <= an["x"] <= x2 and y1 <= an["y"] <= y2):
                continue
            cx, cy = iso.to_screen(an["x"] + 0.5, an["y"] + 0.5, an.get("z", 0))
            p = px(cx, cy)
            r = max(4, int(10 * scale))
            od.polygon([(p[0], p[1] - r), (p[0] + r, p[1] + r // 2), (p[0] - r, p[1] + r // 2)],
                       fill=(90, 230, 120, 230), outline=(20, 60, 30, 255))
            _text(od, (p[0] + r + 2, p[1] - 6), an.get("name", ""), small, (150, 255, 170))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    if title:
        d2 = ImageDraw.Draw(img)
        d2.rectangle((0, 0, W, title_h - 1), fill=(20, 20, 20))
        name = layout.get("name") or "layout"
        txt = (f"{name} | squares {x1},{y1}..{x2},{y2} | z {zlo}..{min(zhi, zmax)} | scale {scale} | "
               f"{drawn} drawn, {sum(missing.values())} missing")
        if power:
            txt += " | power: yellow = powered, red = no power, ring = light"
        d2.text((6, max(1, title_h // 2 - int(14 * scale) - 2)), txt, fill=(235, 235, 235),
                font=_font(max(11, int(26 * scale))))
    stats = {
        "bounds": (x1, y1, x2, y2), "entries": len(entries), "drawn": drawn, "missing": missing,
        "size": img.size, "seconds": time.perf_counter() - t0,
        "origin": {"left": left, "top": top, "scale": scale, "title_h": title_h},
    }
    return img, stats


def pixel_to_square(px_, py_, stats, z=0):
    """Square (x, y) under a pixel of a rendered image (inverse projection), on level z."""
    o = stats["origin"]
    sx = px_ / o["scale"] + o["left"]
    sy = (py_ - o["title_h"]) / o["scale"] + o["top"]
    wx, wy = iso.to_world(sx, sy, z)
    return math.floor(wx), math.floor(wy)


POWER_ON = (255, 214, 40, 70)       # square powered by a generator
POWER_OFF = (235, 40, 40, 60)       # square without power
POWER_RANGE = (255, 160, 0, 235)
LIGHT_ON = (255, 235, 70, 255)
LIGHT_OFF = (255, 45, 45, 255)


def _power_overlay(od, px, layout, entries, layers, store, bounds, zlo, zhi, scale, font):
    """Coverage overlay (render(power=True)): every square of level 0 in the bounds and every drawn upper floor
    tinted by whether a generator powers it, each generator's range outlined with its number and facing, every
    light ringed: yellow = gets power, red with a cross = dark (no generator in range, or a street light)."""
    from .power import GEN_RANGE, is_powered_light, is_streetlight, powered_by, section

    gens, _ = section(layout)
    x1, y1, x2, y2 = bounds
    squares = [(x, y, 0) for y in range(y1, y2 + 1) for x in range(x1, x2 + 1)] if zlo <= 0 <= zhi else []
    squares += sorted({(e["x"], e["y"], e.get("z", 0)) for e, lay in zip(entries, layers)
                       if lay == "floor" and e.get("z", 0) > 0})
    for (x, y, z) in squares:
        pts = [px(*p) for p in iso.diamond(x, y, z)]
        od.polygon(pts, fill=POWER_ON if powered_by(gens, x, y, z) else POWER_OFF)
    lw = max(1, int(4 * scale))
    for i, g in enumerate(gens):
        if not zlo <= g["z"] <= zhi:
            continue
        ring = [px(*iso.to_screen(g["x"] + 0.5 + GEN_RANGE * math.cos(t), g["y"] + 0.5 + GEN_RANGE * math.sin(t),
                                  g["z"])) for t in (2 * math.pi * k / 120 for k in range(121))]
        od.line(ring, fill=POWER_RANGE, width=lw)
        c = px(*iso.to_screen(g["x"] + 0.5, g["y"] + 0.5, g["z"]))
        r = max(5, int(18 * scale))
        od.ellipse((c[0] - r, c[1] - r / 2, c[0] + r, c[1] + r / 2), outline=POWER_RANGE, width=lw)
        _text(od, (c[0] + r + 2, c[1] - r), f"G{i + 1} {g['facing']}", font, POWER_RANGE[:3])
    for e, lay in zip(entries, layers):
        props = store.tiledefs.get(e["sprite"]) if store.tiledefs else {}
        street = is_streetlight(props)
        if not (street or is_powered_light(props)):
            continue
        z = e.get("z", 0)
        c = px(*iso.to_screen(e["x"] + 0.5, e["y"] + 0.5, z))
        r = max(5, int(16 * scale))
        lit = not street and powered_by(gens, e["x"], e["y"], z)
        col = LIGHT_ON if lit else LIGHT_OFF
        od.ellipse((c[0] - r, c[1] - r / 2, c[0] + r, c[1] + r / 2), outline=col, width=lw + 1)
        if not lit:
            od.line([(c[0] - r, c[1] - r / 2), (c[0] + r, c[1] + r / 2)], fill=col, width=lw + 1)
            od.line([(c[0] - r, c[1] + r / 2), (c[0] + r, c[1] - r / 2)], fill=col, width=lw + 1)


def _color(c):
    if isinstance(c, str) and c.startswith("#") and len(c) == 7:
        return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    if isinstance(c, (list, tuple)) and len(c) == 3:
        return tuple(int(v) for v in c)
    return None


def _text(d, pos, text, font, color):
    x, y = pos
    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)):
        d.text((x + ox, y + oy), text, fill=(0, 0, 0, 220), font=font)
    d.text((x, y), text, fill=tuple(color) + (255,), font=font)


def _placeholder(draw, px, x, y, z, lay):
    pts = [px(*p) for p in iso.diamond(x, y, z)]
    if lay in ("floor", "overlay"):
        draw.polygon(pts, fill=MAGENTA, outline=(0, 0, 0))
        return
    # a magenta pillar on the square: diamond + box 1 storey tall (half for objects)
    hgt = iso.LEVEL_H * (1.0 if lay == "wall" else 0.5)
    (tx, ty), (rx, ry), (bx, by), (lx, ly) = pts
    h = hgt * ((by - ty) / iso.TILE_H)
    cx = (lx + rx) / 2
    cy = (ty + by) / 2
    w = (rx - lx) * 0.25
    draw.rectangle((cx - w, cy - h, cx + w, cy), fill=MAGENTA, outline=(0, 0, 0))


def _grid(od, px, x1, y1, x2, y2, n, scale, font):
    fine = scale >= 0.2
    for x in range(x1, x2 + 2):
        major = x % n == 0
        if not major and not fine:
            continue
        a, b = px(*iso.to_screen(x, y1)), px(*iso.to_screen(x, y2 + 1))
        od.line([a, b], fill=GRID_MAJOR if major else GRID_FINE, width=2 if major else 1)
    for y in range(y1, y2 + 2):
        major = y % n == 0
        if not major and not fine:
            continue
        a, b = px(*iso.to_screen(x1, y)), px(*iso.to_screen(x2 + 1, y))
        od.line([a, b], fill=GRID_MAJOR if major else GRID_FINE, width=2 if major else 1)
    for x in range(x1, x2 + 2):
        if x % n:
            continue
        for y in range(y1, y2 + 2):
            if y % n:
                continue
            p = px(*iso.to_screen(x, y))
            od.ellipse((p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3), fill=(255, 240, 80, 255))
            _text(od, (p[0] + 4, p[1] + 1), f"{x},{y}", font, (255, 240, 80))
