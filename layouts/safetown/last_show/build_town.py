"""Build SafeTown "The Last Show" (BUILD.md): base + interiors -> last_show.json and last_show_preview.json.

    ../pz-layout-studio/.venv/Scripts/python layouts/safetown/last_show/build_town.py [--only shops_a,social]
        [--render overview plan carpark inner light | name=x1,y1,x2,y2@scale[@z] ...] [--check]

--only a,b    base + the named parts only; the files go to renders/last_show/wip/<a_b>.json (+ _preview) instead
--render      PNGs in renders/last_show/ (town_<name>.png), or renders/last_show/wip/ with --only; own crops as
              name=x1,y1,x2,y2@scale; @0 after the scale shows level 0 only with cut walls; light = the light and
              power plan of the site from above (lamps, their light, generators and their reach), texts in Russian
--check       walk, car, closed-gate and power checks + lint summary
"""
import argparse
import copy
import importlib
import json
import os
import sys
from collections import Counter, deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from town import base as T  # noqa: E402
from town.roofcheck import SHARE, Roofs  # noqa: E402
from pzls import iso  # noqa: E402
from pzls.lint import DIRS, World, _walkable, lint, shed_faults  # noqa: E402
from pzls.render import render  # noqa: E402

K = T.K
PARTS = ("shops_a", "shops_b", "service", "social")
OUT = os.path.join(K.ROOT, "renders", "last_show")
WIP = os.path.join(OUT, "wip")
REALMAP = os.path.join(WIP, "realmap.json")
VIEW = (-3893, 19736, -3722, 19893)                        # overview picture: x - y from..to, x + y from..to


# =============================================================================================== build
def build(store, parts=PARTS):
    p = T.Town(store)
    T.build(p)
    for name in parts:
        importlib.import_module("town." + name).build(p)
    p.finish()
    p.config = config(p)
    p.d["power"], p.d["anchors"], p.d["mannequins"] = p.power, p.reach, p.mannequins
    return p


def config(p):
    x1, y1, x2, y2 = T.SITE
    return {"OutpostX": 7966, "OutpostY": 11783, "OutpostZ": 0, "OutpostSize": 81, "GateWidth": 6,
            "GateNote": "gate lane is x 8029-8034 (closing line y 11792), foot gate x 8026-8028, patrol gate x 8028-8031 on y 11835; "
                        "the mod computes its gate lane at the middle of the N side, so it needs its own setting",
            "ZoneX1": x1 - 8, "ZoneY1": 11750, "ZoneX2": x2 + 8, "ZoneY2": y2 + 8,
            "ZoneNote": "NonPvp zone: town, crossing and car park",
            "IncineratorX": T.INCINERATOR[0], "IncineratorY": T.INCINERATOR[1], "IncineratorZ": 0,
            "WorkerHomeX": T.WORKER_HOME[0], "WorkerHomeY": T.WORKER_HOME[1], "WorkerHomeZ": 0,
            "LockerX": T.LOCKER[0], "LockerY": T.LOCKER[1], "LockerZ": 0, "LockerFacing": "S",
            "GuardCount": len(T.GUARDS), "Towers": True, "PatrolCount": 4, "guards": [{"name": n, "x": x, "y": y, "z": z} for n, x, y, z, *_ in T.GUARDS],
            "spawnPoints": [{"x": x, "y": y, "z": 0} for x, y in T.SPAWNS],
            "live_shops": [p.crates[i] for i in K.SHOP_IDS if i in p.crates]}


def real_ground(p):
    """The decoded map round the site; beyond its edge (y > 11860, x < 7940) it is mirrored so the picture has no holes."""
    with open(REALMAP, encoding="utf-8") as f:
        m = json.load(f)
    b = m["bounds"]
    ours = {(x, y) for f in p.d["fills"] if f["z"] == 0 for x in range(f["x1"], f["x2"] + 1) for y in range(f["y1"], f["y2"] + 1)}
    cleared = lambda x, y: (T.in_site(x, y) or T.in_park(x, y) or (x, y) in ours) and not 11774 <= y <= 11779    # noqa: E731
    u1, v1, u2, v2 = VIEW
    vis = lambda x, y: u1 - 4 <= x - y <= u2 + 4 and v1 - 4 <= x + y <= v2 + 12                                  # noqa: E731
    out = []
    for e in m["entries"]:
        pts = [(e["x"], e["y"])]
        if e["y"] > b["y2"] - 34:
            pts.append((e["x"], 2 * b["y2"] + 1 - e["y"]))
        if e["x"] < b["x1"] + 30:
            pts += [(2 * b["x1"] - 1 - x, y) for x, y in list(pts)]
        for i, (x, y) in enumerate(pts):
            if not vis(x, y):
                continue
            if cleared(x, y) and (x, y) not in T.KEEP and (e.get("layer") != "floor" or (x, y) in ours):
                continue
            if (x, y) in T.KEEP and e["sprite"].startswith("blends") and e.get("layer") != "floor":
                continue
            if i and e.get("z", 0):
                continue
            out.append(dict(e, x=x, y=y))
    return out


def write(p, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    p.save(path)
    pv = copy.deepcopy(p.d)
    pv["name"] = p.d["name"] + " - PREVIEW with the real ground and mod objects (render only, never apply)"
    ground = real_ground(p)
    pv["bounds"] = dict(x1=7925, y1=11725, x2=8110, y2=11893)
    pv["entries"] = pv["entries"] + copy.deepcopy(p.preview)
    # floors: fills are laid before entries, so the map's floors go in as 1x1 fills in front of ours
    fl = [dict(x1=e["x"], y1=e["y"], x2=e["x"], y2=e["y"], z=e.get("z", 0), sprite=e["sprite"], layer="floor") for e in ground if e.get("layer") == "floor"]
    pv["fills"] = fl + pv["fills"]
    pv["entries"] = [e for e in ground if e.get("layer") != "floor"] + pv["entries"]
    pv.pop("clear", None)
    try:
        from town import cars
        cars.add(pv, HERE)
    except ImportError:
        pass
    ppath = path[:-5] + "_preview.json"
    K.L.validate(pv, ppath)
    K.L.save(pv, ppath)
    return ppath


# =============================================================================================== pictures
def crop(img, scale, bounds, view=VIEW):
    x1, y1, x2, y2 = bounds
    left, bottom = iso.to_screen(x1, y2 + 1)[0], iso.to_screen(x2 + 1, y2 + 1)[1]
    u1, v1, u2, v2 = view
    top = img.height - (bottom - v1 * iso.HALF_H) * scale
    return img.crop((round((u1 * iso.HALF_W - left) * scale), round(top), round((u2 * iso.HALF_W - left) * scale),
                     round(top + (v2 - v1) * iso.HALF_H * scale)))


JOBS = {"overview": dict(scale=0.25), "plan": dict(scale=0.25, grid=10),            # view: x - y and x + y ranges
        "carpark": dict(view=(-3777, 19746, -3725, 19814), scale=0.5), "inner": dict(view=(-3853, 19757, -3777, 19850), scale=0.5)}


def pictures(ppath, store, names, out):
    lay = K.L.load(ppath)
    b = lay["bounds"]
    full = (b["x1"], b["y1"], b["x2"], b["y2"])
    if lay.get("media"):
        store = K.SpriteStore(media_dirs=[os.path.join(os.path.dirname(ppath), m) for m in lay["media"]])
    for a in names:
        if a == "light":
            light_plan(lay, store, os.path.join(out, "town_light.png"))
            continue
        clean = dict(zones=False, labels=False, title=False)
        if "=" in a:
            name, rest = a.split("=")
            q = rest.split("@")
            kw = dict(clean, bounds=tuple(map(int, q[0].split(","))), scale=float(q[1]) if len(q) > 1 else 0.4)
            if len(q) > 2:
                kw.update(z=q[2], walls="cut", labels=True)
        else:
            name = a
            kw = dict(JOBS[a]) if a == "plan" else dict(clean, **JOBS[a])
            if a == "plan":
                kw["title"] = False
        view = kw.pop("view", VIEW)
        img, st = render(lay, store, **kw)
        if "bounds" not in kw:
            img = crop(img, kw["scale"], full, view)
        f = os.path.join(out, "town_" + name + ".png")
        img.save(f)
        print("png", f, img.size, "missing:", dict(st.get("missing") or {}))


RU = {"shop1": "1 Еда", "shop2": "2 Аптека", "shop3": "3 Одежда", "shop4": "4 Книги", "shop5": "5 Запчасти", "shop6": "6 Инструмент",
      "shop7": "7 Туризм", "shop8": "8 Находки", "shop9": "9 Броня", "shop10": "10 Оружие", "diner": "Закусочная", "greenhouse": "Теплица",
      "lockers": "Шкафчики / охрана", "garage": "Гараж", "gate_office": "КПП", "guardhouse": "Караулка", "parts": "Склад шин",
      "bunkhouse": "Рабочие", "trailer": "Фура", "clinic": "Клиника", "bar": "Бар", "booth": "Будка", "workshop": "Мастерская",
      "brewhouse": "Пивоварня", "henhouse": "Курятник", "cottage": "Дом садовника", "lookout": "Пост Ю"}


def light_plan(lay, store, path, q=18):
    """Top view for the owner: every lamp that a generator can light with its light, dead signs, generators and their reach."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
    from pzls import power as PW
    X1, Y1, X2, Y2, side, ss = 7941, 11732, 8064, 11867, 560, 2
    k = q * ss
    W, H = (X2 - X1 + 1) * k, (Y2 - Y1 + 1) * k
    font = lambda n, b=False: ImageFont.truetype("arialbd.ttf" if b else "arial.ttf", n * ss)                    # noqa: E731
    at = lambda x, y: ((x - X1) * k, (y - Y1) * k)                                                               # noqa: E731
    mid = lambda x, y: ((x - X1 + .5) * k, (y - Y1 + .5) * k)                                                    # noqa: E731
    gens = lay["power"]["generators"]
    # what is a lamp: ceiling fittings are 3 lamps in a row and count as one
    lamps, dead, seen = [], [], set()
    for e in lay["entries"]:
        if e["y"] < 11753 or e["y"] < 11774 and e["x"] < 7998 or e["y"] == 11773 and e["x"] == 8010:
            continue                                       # the neighbours' mobile homes and the town's own street lamps
        pr = store.tiledefs.get(e["sprite"])
        if PW.is_streetlight(pr):
            dead.append(e)
        if not PW.is_powered_light(pr):
            continue
        z, note = e.get("z", 0), e.get("note", "")
        kind = "ceil" if note.startswith("ceiling light") else "pole" if e["sprite"] in K.PILLAR.values() else \
            "flood" if e["sprite"] in K.FLOOD.values() else "wall" if "IsHigh" in pr or pr.get("MoveType") == "WallObject" else "room"
        if kind == "ceil":
            if any((e["x"] + a, e["y"] + b, z) in seen for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) if not (a and b)):
                seen.add((e["x"], e["y"], z))
                continue
            seen.add((e["x"], e["y"], z))
        lamps.append((kind, e["x"], e["y"], z, float(pr.get("LightRadius", 6)), bool(PW.powered_by(gens, e["x"], e["y"], z))))
    # ground
    img = Image.new("RGB", (W, H), (30, 36, 34))
    d = ImageDraw.Draw(img)

    def box(x1, y1, x2, y2, fill=None, line=None, w=1):
        a, b = at(x1, y1), at(x2 + 1, y2 + 1)
        d.rectangle([a[0], a[1], b[0], b[1]], fill=fill, outline=line, width=w * ss)
    for x in range(X1, X2 + 1):
        for y in range(Y1, Y2 + 1):
            if T.in_site(x, y) and y > 11779:
                box(x, y, x, y, (43, 54, 45))
    road, cars, feet = (52, 55, 60), (62, 65, 70), (70, 68, 62)
    box(X1, 11774, X2, 11779, road)
    box(8029, Y1, 8034, 11791, road)
    box(7998, 11755, 8028, 11770, cars)
    box(7998, 11771, 8028, 11773, feet)
    box(8014, 11753, 8016, 11754, feet)
    box(7975, 11796, 8016, 11830, feet)
    box(8008, 11823, 8026, 11830, feet)
    box(8029, 11792, 8040, 11814, cars)
    box(8017, 11794, 8028, 11802, cars)
    box(8026, 11780, 8028, 11814, feet)
    box(8017, 11812, 8026, 11814, feet)
    box(7988, 11824, 8006, 11834, (52, 70, 50))
    box(7980, 11836, 8002, 11846, (52, 70, 50))
    # light: warm glow falling off with the distance, the strongest lamp on a place counts
    glow = Image.new("L", (W // 4, H // 4), 0)
    for kind, x, y, z, rad, on in lamps:
        if not on or z > 1:
            continue
        rr = min(rad, 14) * k / 4
        layer = Image.new("L", glow.size, 0)
        ld = ImageDraw.Draw(layer)
        cx, cy = (v / 4 for v in mid(x, y))
        for i in range(14):
            t = rr * (1 - i / 14.0)
            ld.ellipse([cx - t, cy - t, cx + t, cy + t], fill=int(12 + 9 * i))
        glow = ImageChops.lighter(glow, layer)
    glow = glow.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)
    img = Image.composite(Image.new("RGB", (W, H), (255, 214, 120)), img, glow)
    d = ImageDraw.Draw(img)
    for key, room in T.ROOMS.items():
        if room["z"] == 0:
            x1, y1, x2, y2 = room["rect"]
            box(x1, y1, x2, y2, None, (226, 224, 214), 2)
    x1, y1, x2, y2 = 8026, 11783, 8034, 11791
    box(x1, y1, x2, y2, None, (150, 150, 146), 1)
    # generator reach: thin circles, thick line round all of them
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for g in gens:
        c, t = mid(g["x"], g["y"]), 20 * k
        md.ellipse([c[0] - t, c[1] - t, c[0] + t, c[1] + t], fill=255)
        d.ellipse([c[0] - t, c[1] - t, c[0] + t, c[1] + t], outline=(74, 112, 140), width=ss)
    edge = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(4 * ss + 1)))
    img.paste((92, 190, 255), (0, 0), edge)
    d = ImageDraw.Draw(img)

    def text(x, y, t, f, fill=(255, 255, 255), anchor="mm"):
        d.text((x, y), t, font=f, fill=fill, anchor=anchor, stroke_width=2 * ss, stroke_fill=(18, 20, 22))
    # signs that no generator lights, lamps, generators, fire
    for x, y in {(e["x"], e["y"]) for e in dead}:
        c = mid(x, y)
        d.rectangle([c[0] - 4 * ss, c[1] - 4 * ss, c[0] + 4 * ss, c[1] + 4 * ss], fill=(150, 92, 170))
    COL = dict(pole=(255, 226, 96), flood=(255, 255, 255), wall=(255, 160, 60), ceil=(255, 246, 200), room=(255, 200, 150))

    def lamp(c, kind, z, on):
        r_ = {"pole": 8, "flood": 9, "wall": 6, "ceil": 4, "room": 4}[kind] * ss
        col = COL[kind] if on else (255, 40, 40)
        if kind == "flood":
            d.polygon([(c[0], c[1] - r_), (c[0] + r_, c[1] + r_), (c[0] - r_, c[1] + r_)], fill=col, outline=(20, 20, 20))
        elif kind == "ceil":
            d.rectangle([c[0] - r_ * 1.7, c[1] - r_ * .8, c[0] + r_ * 1.7, c[1] + r_ * .8], fill=col if not z else None, outline=(20, 20, 20) if not z else col, width=ss)
        else:
            d.ellipse([c[0] - r_, c[1] - r_, c[0] + r_, c[1] + r_], fill=col, outline=(20, 20, 20), width=ss)
    for kind, x, y, z, rad, on in sorted(lamps, key=lambda t: ("ceil", "room", "wall", "pole", "flood").index(t[0])):
        c = mid(x, y)
        lamp((c[0] + (z > 0) * 4 * ss, c[1] - (z > 0) * 4 * ss), kind, z, on)

    def gen(c, i):
        d.rounded_rectangle([c[0] - 13 * ss, c[1] - 11 * ss, c[0] + 13 * ss, c[1] + 11 * ss], 4 * ss, fill=(20, 104, 176), outline=(255, 255, 255), width=2 * ss)
        d.text(c, "Г%d" % i, font=font(13, True), fill=(255, 255, 255), anchor="mm")
    for i, g in enumerate(gens):
        gen(mid(g["x"], g["y"]), i + 1)

    def fire(c):
        d.polygon([(c[0], c[1] - 12 * ss), (c[0] + 9 * ss, c[1] + 8 * ss), (c[0] - 9 * ss, c[1] + 8 * ss)], fill=(255, 92, 30), outline=(255, 230, 120))
    for f in lay["power"].get("campfires", []):
        fire(mid(f["x"], f["y"]))
    for key, name in RU.items():
        x1, y1, x2, y2 = T.ROOMS[key]["rect"]
        c, w = at((x1 + x2 + 1) / 2, (y1 + y2 + 1) / 2), (x2 - x1 + 1) * k - 6 * ss
        n = 13
        while n > 8 and d.textlength(name, font=font(n, True)) > w and " " not in name:
            n -= 1
        parts = name.split(" ", 1) if d.textlength(name, font=font(n, True)) > w and " " in name else [name]
        for i, t in enumerate(parts):
            text(c[0], c[1] + (i - (len(parts) - 1) / 2) * (n + 2) * ss, t, font(n, True))
    for x, y, t in ((8013, 11762.5, "ПАРКОВКА НА 20 МЕСТ"), (7972, 11777, "улица"), (8031.9, 11745, "к Роузвуду"), (8007, 11806, "КИНО"), (7990.5, 11819.6, "костёр"), (7998, 11809.5, "между кругами питания нет,"), (7998, 11810.9, "сюда светят соседние фонари"),
                    (8034.5, 11803, "двор машин"), (7998, 11831.5, "лужайка"), (7990, 11843, "огород"), (8016.5, 11828.8, "пивной сад"),
                    (8030, 11787.5, "ворота")):
        text(*mid(x, y), t, font(13), (214, 222, 220))
    # legend
    full = Image.new("RGB", (W + side * ss, H), (22, 25, 27))
    full.paste(img, (0, 0))
    d = ImageDraw.Draw(full)
    x, y = W + 26 * ss, 30 * ss
    d.text((x, y), "Свет и питание", font=font(30, True), fill=(255, 255, 255))
    y += 44 * ss
    d.text((x, y), "«Последний сеанс», вид сверху, север вверху", font=font(16), fill=(180, 188, 190))
    y += 44 * ss
    num = Counter(t[0] for t in lamps)
    rows = [("pole", "Фонарь на столбе"), ("flood", "Прожектор на крыше"), ("wall", "Настенный фонарь"), ("ceil", "Потолочный свет (контур = 2-й этаж)"),
            ("room", "Торшер или настольная лампа")]
    for kind, t in rows:
        lamp((x + 14 * ss, y + 10 * ss), kind, 0, True)
        d.text((x + 42 * ss, y), "%s: %d" % (t, num[kind]), font=font(18), fill=(235, 235, 230))
        y += 32 * ss
    off = [t for t in lamps if not t[5]]
    d.rectangle([x + 10 * ss, y + 6 * ss, x + 18 * ss, y + 14 * ss], fill=(150, 92, 170))
    d.text((x + 42 * ss, y), "Светящаяся вывеска: горит только от городской\nсети, от генератора нет. Рядом стоят фонари", font=font(18), fill=(235, 235, 230))
    y += 58 * ss
    fire((x + 14 * ss, y + 10 * ss))
    d.text((x + 42 * ss, y), "Костёр, горит всегда", font=font(18), fill=(235, 235, 230))
    y += 36 * ss
    gen((x + 14 * ss, y + 11 * ss), 1)
    d.text((x + 42 * ss, y), "Генератор в сарайчике, тянет на 20 клеток", font=font(18), fill=(235, 235, 230))
    y += 36 * ss
    d.line([x, y + 11 * ss, x + 28 * ss, y + 11 * ss], fill=(92, 190, 255), width=4 * ss)
    d.text((x + 42 * ss, y), "Внутри этой линии есть питание", font=font(18), fill=(235, 235, 230))
    y += 36 * ss
    d.rectangle([x, y, x + 28 * ss, y + 20 * ss], fill=(214, 182, 108))
    d.text((x + 42 * ss, y), "Освещено (чем ярче, тем ближе лампа)", font=font(18), fill=(235, 235, 230))
    y += 50 * ss
    d.text((x, y), "Генераторы", font=font(22, True), fill=(255, 255, 255))
    y += 36 * ss
    where = ["двор склада за магазином 6", "задний двор за книжным", "площадка у неона, с улицы", "снаружи за оружейной",
             "проход у пивоварни", "южный край двора машин", "снаружи за караулкой", "снаружи у южного поста", "у парковки, с севера"]
    for i, g in enumerate(gens):
        n = sum(PW.powers(g, t[1], t[2], t[3]) for t in lamps)
        d.text((x, y), "Г%d" % (i + 1), font=font(18, True), fill=(120, 200, 255))
        d.text((x + 42 * ss, y), "%s, ламп: %d" % (where[i], n), font=font(18), fill=(235, 235, 230))
        y += 29 * ss
    y += 22 * ss
    d.text((x, y), "Без питания ламп: %d из %d" % (len(off), len(lamps)), font=font(20, True), fill=(130, 230, 150) if not off else (255, 90, 80))
    full = full.resize((full.width // ss, full.height // ss), Image.LANCZOS)
    full.save(path)
    print("png", path, full.size, "lamps", dict(num), "without power", len(off))


# =============================================================================================== checks
def walk(w, starts, shut=()):
    """Squares (x, y, z) a person can reach; shut = closed WallN edges (x, y)."""
    shut = set(shut)
    seen, todo = set(starts), deque(starts)
    up = {}
    flights = [(o.x, o.y - 1, o.z) for o in w.objs if "stairsTN" in o.props]       # the objects, not the table
    for x, y, z in flights:
        up[(x, y + 1, z)] = (x, y, z + 1)
        up[(x, y, z + 1)] = (x, y + 1, z)
    b = (7940, 11735, 8079, 11859)
    step = {(x, y + i, z) for x, y, z in flights for i in (1, 2, 3)}
    while todo:
        x, y, z = q = todo.popleft()
        nxt = [up[q]] if q in up else []
        for d, (dx, dy) in DIRS.items():
            n = (x + dx, y + dy, z)
            if not (b[0] <= n[0] <= b[2] and b[1] <= n[1] <= b[3]) or w.blocked(x, y, z, d):
                continue
            if z == 0 and dy and (x, max(y, n[1])) in shut:
                continue
            if (q in step or n in step) and dx:            # a flight is entered from its foot only
                continue
            if z and n not in w.floors and n not in step:
                continue
            if n in step and n[1] == y + 1 and q not in step:      # not from the top side on the lower level
                continue
            nxt.append(n)
        for n in nxt:
            if n not in seen and _walkable(w, n) or n in step and n not in seen:
                seen.add(n)
                todo.append(n)
    return seen


def drive(w, start, blocked=(), size=3):
    """Upper-left squares of a size x size car body that can be reached from `start` without touching anything."""
    blocked = set(blocked)

    def free(x, y):
        if any((x + i, y + j) in blocked or not _walkable(w, (x + i, y + j, 0)) for i in range(size) for j in range(size)):
            return False
        return not any(w.edge_kinds((s, x + i, y + j, 0)) & {"wall", "window", "trans", "tallfence", "lowfence", "doorframe"}
                       for i in range(size) for j in range(size) for s in "NW" if (s == "N" and j) or (s == "W" and i))

    def cross(x, y, d):
        ex, ey = (x + size if d == "E" else x), (y + size if d == "S" else y)
        side = "W" if d in "EW" else "N"
        return any(w.edge_kinds((side, ex + (0 if side == "W" else i), ey + (i if side == "W" else 0), 0))
                   & {"wall", "window", "trans", "tallfence", "lowfence", "doorframe"} for i in range(size))
    seen, todo = {start}, deque([start])
    if not free(*start):
        return set()
    while todo:
        x, y = todo.popleft()
        for d, (dx, dy) in DIRS.items():
            n = (x + dx, y + dy)
            if n in seen or not (7990 <= n[0] <= 8048 and 11745 <= n[1] <= 11820) or cross(x, y, d) or not free(*n):
                continue
            seen.add(n)
            todo.append(n)
    return seen


ROOF_STAYS = {"greenhouse": "glass roof, open to the diner wall"}      # rooms whose roof may stay drawn, and why
if not T.GARAGE_SHUT:
    ROOF_STAYS["garage"] = "both bays stand open"


def roof_check(p, d, td, say):
    """Every room must lose its roof when a player stands inside (town/roofcheck.py), and no generator shed may join a room."""
    f = Roofs(d, td)
    bad, fine = [], 0
    for key, room in T.ROOMS.items():
        closed, share, left = f.room(*room["rect"], room["z"])
        why = [] if closed else ["not closed"]
        if closed and share < SHARE and (room["z"] == 0 or left):       # an upper storey may go with the house below
            why.append("floor over %d%% of it" % round(100 * share))
        if left and not why:
            why.append("%d%% of what is above stays" % round(100 * left))
        if why and key not in ROOF_STAYS:
            bad.append("%s: %s" % (key, ", ".join(why)))
        elif not why:
            fine += 1
        p.roofs = getattr(p, "roofs", []) + [(key, closed, share, left, key in ROOF_STAYS)]
    say(not bad, "roofs: %d of %d rooms hide theirs, exceptions: %s" % (fine, len(T.ROOMS), ", ".join(ROOF_STAYS)) +
        "".join("\n         " + t for t in bad))
    pillars = [q for q, v in f.props.items() if "WallSE" in v and v & T.WALL_W and T.beside_room(*q)]
    say(not pillars, "corner pillars that open the W wall of a room: %d %s" % (len(pillars), pillars or ""))
    joined = []
    for g in p.power["generators"]:
        q = (g["x"], g["y"], g["z"])
        r = f.regions[f.region[q]]
        mates = {f.building(n) for n in f.region if f.building(n) is not None and max(abs(n[0] - q[0]), abs(n[1] - q[1])) == 1}
        if len(r["sq"]) != 1 or not r["closed"] or f.building(q) in mates:
            joined.append(q[:2])
    say(not joined, "generator sheds: each is a closed region of its own" + (", not: %s" % joined if joined else ""))


def check(p, store):
    d = K.L.validate(copy.deepcopy(p.d), "last_show")
    w = World(d, store)
    bad = 0

    def say(ok, text):
        nonlocal bad
        bad += not ok
        print("  %s %s" % ("ok  " if ok else "FAIL", text))
    lane = (8031, 11772, 0)
    r = walk(w, [lane])
    miss = [a for a in p.reach if (a["x"], a["y"], a.get("z", 0)) not in r]
    say(not miss, "walk from the lane: %d of %d anchors%s" % (len(p.reach) - len(miss), len(p.reach), "" if not miss else ", not: " +
        "; ".join("%s %d,%d,%d" % (a["name"], a["x"], a["y"], a.get("z", 0)) for a in miss)))
    for key, room in T.ROOMS.items():
        x1, y1, x2, y2 = room["rect"]
        sq = [(x, y, room["z"]) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)]
        n = sum(q in r for q in sq)
        if n * 2 < len(sq):
            say(False, "room %s: only %d of %d squares can be walked" % (key, n, len(sq)))
    for i, (n, x, y, z, way, foot) in enumerate(T.GUARDS):
        say((x, y, z) in r, "guard post %d %s (%s)" % (i + 1, n, way))
    shut = [(x, g["y"]) for g in T.GATES.values() for x in range(g["x"][0], g["x"][1] + 1)]
    c = walk(w, [lane, (7955, 11800, 0), (8055, 11830, 0), (8000, 11855, 0)], shut)
    inside = [(8000, 11813, 0), (8035, 11800, 0), (8020, 11798, 0), (7990, 11840, 0), (8030, 11828, 0), (7978, 11790, 0), (8036, 11832, 0)]
    leak = [q for q in inside if q in c]
    say(not leak, "closed when both gates are shut" + (": can still reach %s" % leak if leak else ""))
    # cars: body 3 x 3 (a car is 2 wide); turning = a free 7 x 7 field
    a = drive(w, (8030, 11772))
    bay = lambda i: {(8018 + 4 * i + j, y) for j in range(3) for y in range(11784, 11794)}                       # noqa: E731
    say((8018, 11787) in a and (8022, 11787) in a, "car: lane -> gate -> garage bay 1 and 2")
    for i in (0, 1):
        o = drive(w, (8030, 11772), bay(i))
        turn = drive(w, (8029, 11796), bay(i) | {(x, y) for x in range(8036, 8041) for y in range(11808, 11814)}, 7)
        say((8018 + 4 * (1 - i), 11787) in o and bool(turn), "car: bay %d occupied: bay %d free to use, service places full: a 7 x 7 circle fits at %d positions, way out" % (i + 1, 2 - i, len(turn)))
    say((8033, 11810) in a and (8027, 11805) in a, "car: S end of the court and the clinic drop-off")
    stalls = [(7998 + 3 * i, y) for i in range(10) for y in (11756, 11767)]
    ng = [s for s in stalls if s not in a]
    say(not ng, "car: lane -> car park, %d of %d stalls%s" % (len(stalls) - len(ng), len(stalls), " not: %s" % ng if ng else ""))
    say(not any(7999 <= x <= 8015 and y >= 11800 for x, y in a), "cars cannot reach the cinema, passage or inner court")
    # power
    from pzls import power as PW
    g = p.power["generators"]
    dark = Counter()
    for key, room in T.ROOMS.items():
        x1, y1, x2, y2 = room["rect"]
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                if not PW.powered_by(g, x, y, room["z"]):
                    dark[key] += 1
    say(not dark, "power in every room" + (": dark squares %s" % dict(dark) if dark else ""))
    # engine classes that crash the server when the mod strips their container
    crash = ["%s %s at %d,%d,%g" % (td, e["sprite"], e["x"], e["y"], e.get("z", 0)) for e in d["entries"] if e.get("layer") != "overlay"
             for td in [store.tiledefs.get(e["sprite"]).get("IsoType")] if td in T.CRASH_TYPES]
    say(T.SAFE_APPLIANCES or not crash, "washers and wood stoves: %d%s" % (len(crash), "" if T.SAFE_APPLIANCES else
        ", none allowed while SAFE_APPLIANCES is off") + "".join("\n         " + t for t in crash if not T.SAFE_APPLIANCES))
    roof_check(p, d, store.tiledefs, say)
    # generator sheds: 1x1, a door, 1 free square to every roof, upper floor, awning and foreign wall (B42 joins what touches)
    sheds = {(q["x"], q["y"]): shed_faults(w, q["x"], q["y"], q["z"]) for q in g}
    near = ["%d,%d %s" % (*q, "is no closed 1x1 shed with a door" if f is None else "; ".join(f)) for q, f in sheds.items() if f != []]
    say(not near, "generator sheds: %d of %d stand 1 free square from every building" % (len(g) - len(near), len(g)) +
        "".join("\n         " + t for t in near))
    good = tuple("open sky: generator at %d,%d " % q for q, f in sheds.items() if f == [])      # core.py knows no sheds
    probs = [t for t in K.check(p, True) if not (good and t.startswith(good))]
    say(not probs, "core.check: %d" % len(probs))
    for x in probs[:40]:
        print("       ", x)
    f = lint(d, store)
    cnt = Counter((x.severity, x.rule) for x in f)
    print("  lint:", dict(Counter(x.severity for x in f)), {"%s %s" % k: v for k, v in sorted(cnt.items())})
    shown = Counter()
    for x in f:
        if x.severity == "info" or x.rule == "light" and "streetlight" in x.msg:
            continue
        key = (x.rule, x.sprite.rsplit("_", 1)[0], x.msg[:40])
        shown[key] += 1
        if shown[key] <= 3:
            print("   ", x.severity, x.rule, "%d,%d,%d" % (x.x, x.y, x.z), x.sprite, x.msg[:170], "|", x.note[:50])
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", default=None)
    ap.add_argument("--render", nargs="*", default=[])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    store = K.SpriteStore()
    parts = PARTS if a.only is None else tuple(x for x in a.only.split(",") if x)
    p = build(store, parts)
    gone = sorted({e["sprite"] for e in p.d["entries"] + p.d["fills"] + p.preview if e["sprite"] not in store})
    if gone:
        print("MISSING SPRITES:", gone)
    path = os.path.join(HERE, "last_show.json") if a.only is None else os.path.join(WIP, "town_" + "_".join(parts or ("base",)) + ".json")
    ppath = write(p, path)
    print("wrote", path, "+ preview:", len(p.d["fills"]), "fills", len(p.d["entries"]), "entries")
    if a.check:
        print("checks:", check(p, store), "failed")
    if a.render:
        pictures(ppath, store, a.render, OUT if a.only is None else WIP)


if __name__ == "__main__":
    main()
