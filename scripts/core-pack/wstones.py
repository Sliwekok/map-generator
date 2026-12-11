"""Woodland group (w-), part 2: stones - granite, sandstone, basalt, red-rock and snowy boulders, small rocks,
a boulder cluster, a terraced outcrop, standing stone, stone circle, cairn, crystal rock, river pebbles, scree,
a flat slab, stepping stones (chainable) and a dry-stone wall (chainable)."""
import math

from clib import INK, MOSS, STONE, boulder, leaves, pebbles, tuft
from lib import P, Svg, blob, blob_pts, circle, circle_d, ellipse, ellipse_d, f, f2, g, mix, path, rect, rect_d, shade, shadow, smooth, speckle, vary
from reg import asset
from terrain import box_clip
from wlib import G, dry_tuft, lichen, snow_patch, strata

GRANITE = "#8e8b84"
SANDSTONE = "#b8946a"
BASALT = "#4c4e56"
REDROCK = "#a85a3a"


def ground_grit(s, cx, cy, rx, ry, rng, col="#3b352c", op=0.25):
    return path(blob(cx, cy, rx, ry, 12, 0.2, rng), fill=col, fill_opacity=f2(op))


def stone(s, cx, cy, rx, ry, rng, kind="granite", moss=0.0, cracks=1, n=10, irr=0.22, sh=True):
    """A boulder plus the surface treatment of its rock type."""
    base = {"granite": GRANITE, "sandstone": SANDSTONE, "basalt": BASALT, "red": REDROCK, "slate": "#5e6470", "lime": "#c8c0aa"}[kind]
    base = vary(base, rng, l=0.03)
    if kind == "basalt":
        n, irr = 7, 0.3
    if kind == "sandstone":
        irr = 0.14
    parts = [boulder(s, cx, cy, rx, ry, rng, base=base, n=n, moss=moss, irr=irr, cracks=cracks, sh=sh, top=0.6 if kind == "sandstone" else 0.55)]
    cl = s.clip(ellipse_d(cx, cy, rx * 0.86, ry * 0.86))
    if kind in ("sandstone", "red"):
        parts.append(strata(cl, cx, cy, rx, ry, rng, shade(base, -0.28), n=max(4, int(ry / 7)), w=max(0.6, ry * 0.02)))
    if kind == "granite":
        parts.append(lichen(s, cl, cx - rx, cy - ry, rx * 2, ry * 2, rng, int(rx * ry / 120) + 2))
    if kind == "basalt":
        # columnar joints: a few straight fractures across the top
        d = []
        for _ in range(3):
            a = rng.uniform(0, 3.1)
            x, y = cx + rng.uniform(-rx, rx) * 0.3, cy + rng.uniform(-ry, ry) * 0.3
            d.append(f"M{f(x - math.cos(a) * rx)} {f(y - math.sin(a) * ry)}L{f(x + math.cos(a) * rx)} {f(y + math.sin(a) * ry)}")
        parts.append(g([path("".join(d), stroke="#1a1a1e", stroke_width=f2(max(0.5, rx * 0.02)), fill="none"),
                        path("".join(d), stroke="#9aa0ac", stroke_opacity="0.3", stroke_width=f2(max(0.3, rx * 0.012)), fill="none",
                             transform="translate(-0.6 -0.6)")], clip_path=cl))
    return g(parts)


def boulder_asset(aid, en, pl, tags, kind, ground=None, extra=None, moss=0.3):
    @asset(aid, G, "nature", [2, 2], en, pl, tags=["rock", "boulder", "skała", "głaz"] + tags)
    def fn(seed):
        s = Svg(200, 200, seed)
        rng = s.rng
        s.add(ground(s, rng) if ground else ground_grit(s, 100, 108, 84, 70, rng))
        big = (94, 92, 66, 54)
        small = [(158, 148, 22, 17), (48, 156, 14, 11)]
        for x, y, rx, ry in small:
            s.add(stone(s, x, y, rx, ry, rng, kind, moss=moss * 0.5, cracks=0, n=8))
        s.add(stone(s, *big, rng, kind, moss=moss, cracks=2, n=11))
        s.add(pebbles(s, 30, 130, 140, 50, 8, rng, base={"granite": GRANITE, "sandstone": SANDSTONE, "basalt": BASALT, "red": REDROCK}[kind]))
        if extra:
            s.add(extra(s, rng))
        return s.render()
    return fn


def sand(col):
    def gr(s, rng):
        d = blob(100, 108, 92, 80, 13, 0.18, rng)
        return g([path(d, fill=s.rg([(0, col, 0.7), (0.75, col, 0.45), (1, col, 0)], cx=0.5, cy=0.5, r=0.5)),
                  speckle(s, 8, 20, 184, 170, 200, [shade(col, -0.2), shade(col, 0.15)], rmin=0.3, rmax=0.9, op=0.6, clip=s.clip(d))])
    return gr


def grass_ring(s, rng):
    return g([tuft(100 + math.cos(a) * 80, 104 + math.sin(a) * 70, rng.uniform(8, 12), rng, n=12)
              for a in [rng.uniform(0, 6.3) for _ in range(7)]])


boulder_asset("w-boulder-granite", "Granite boulder", "Granitowy głaz", ["granite", "grey", "granit", "szary"], "granite", extra=grass_ring, moss=0.4)
boulder_asset("w-boulder-sandstone", "Sandstone boulder", "Głaz z piaskowca", ["sandstone", "tan", "piaskowiec"], "sandstone", ground=sand("#c8aa78"),
              moss=0.0)
boulder_asset("w-boulder-basalt", "Basalt boulder", "Bazaltowy głaz", ["basalt", "dark", "black", "bazalt", "ciemny"], "basalt",
              ground=lambda s, rng: ground_grit(s, 100, 108, 86, 72, rng, "#1e1e22", 0.35), moss=0.2)
boulder_asset("w-boulder-red", "Red rock", "Czerwona skała", ["red", "desert", "canyon", "czerwona", "pustynia"], "red", ground=sand("#c89a68"), moss=0.0)


@asset("w-boulder-snowy", G, "nature", [2, 2], "Snowy boulder", "Ośnieżony głaz", tags=["rock", "boulder", "snow", "winter", "skała", "głaz", "śnieg", "zima"])
def boulder_snowy(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(snow_patch(s, 104, 110, 78, 64, rng, n=13, op=0.55))
    for x, y, rx, ry in ((158, 150, 22, 17), (94, 92, 66, 54)):
        s.add(stone(s, x, y, rx, ry, rng, "granite", cracks=1))
        # snow cap on the lit top facet, drifting down the shadow side
        d = blob(x - rx * 0.12, y - ry * 0.18, rx * 0.62, ry * 0.52, 11, 0.25, rng)
        cl = s.clip(ellipse_d(x, y, rx * 0.9, ry * 0.88))
        s.add(g([path(d, fill="#9fb4c4", transform=f"translate({f2(rx * 0.04)} {f2(ry * 0.06)})"),
                 path(d, fill=s.rg([(0, "#ffffff"), (0.7, "#eef4f8"), (1, "#c8d8e4")], cx=0.38, cy=0.34, r=0.7))], clip_path=cl))
    s.add(snow_patch(s, 46, 156, 22, 12, rng))
    return s.render()


@asset("w-rocks", G, "nature", [1, 1], "Small rocks", "Małe skały", tags=["rock", "stones", "small", "skała", "kamienie"], layer="terrain")
def rocks(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground_grit(s, 52, 56, 42, 34, rng, op=0.18))
    for x, y, rx, ry in ((40, 44, 22, 18), (70, 64, 14, 11), (34, 74, 9, 7)):
        s.add(stone(s, x, y, rx, ry, rng, "granite", moss=0.5 if rng.random() < 0.5 else 0, cracks=1, n=9))
    s.add(pebbles(s, 14, 18, 72, 70, 6, rng))
    s.add(tuft(74, 34, 9, rng, n=12))
    return s.render()


@asset("w-rocks-dark", G, "nature", [1, 1], "Dark rocks", "Ciemne skały", tags=["rock", "stones", "dark", "slate", "skała", "kamienie", "łupek"], layer="terrain")
def rocks_dark(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground_grit(s, 52, 56, 42, 34, rng, col="#1e1e22", op=0.25))
    for x, y, rx, ry, k in ((44, 40, 22, 17, "slate"), (68, 66, 15, 12, "basalt"), (30, 70, 10, 8, "slate")):
        s.add(stone(s, x, y, rx, ry, rng, k, cracks=1, n=8))
    s.add(pebbles(s, 14, 18, 72, 70, 7, rng, base="#5e6470"))
    return s.render()


@asset("w-boulder-cluster", G, "nature", [3, 2], "Boulder cluster", "Skupisko głazów", tags=["rock", "boulders", "skały", "głazy"])
def boulder_cluster(seed):
    s = Svg(300, 200, seed)
    rng = s.rng
    s.add(ground_grit(s, 150, 108, 136, 84, rng, op=0.22))
    bl = [(96, 84, 58, 48, 0.8), (188, 104, 50, 42, 0.5), (130, 150, 34, 26, 0.3), (240, 58, 28, 22, 0.2), (52, 150, 24, 19, 0.4),
          (250, 158, 20, 15, 0), (176, 36, 16, 13, 0)]
    for x, y, rx, ry, m in sorted(bl, key=lambda b: b[1] + b[0] * 0.2):
        s.add(stone(s, x, y, rx, ry, rng, rng.choice(["granite", "granite", "slate"]), moss=m, cracks=2 if rx > 30 else 1))
    s.add(pebbles(s, 30, 30, 240, 150, 16, rng))
    for _ in range(9):
        s.add(tuft(rng.uniform(30, 270), rng.uniform(30, 180), rng.uniform(7, 11), rng, n=11))
    return s.render()


@asset("w-outcrop", G, "nature", [3, 3], "Rock outcrop", "Wychodnia skalna", tags=["rock", "cliff", "outcrop", "ledge", "skała", "wychodnia", "półka"])
def outcrop(seed):
    """Terraced rock shelf: each higher layer shrinks toward the peak, casts a shadow on the one below and gets
    lit top-left edges, cracks, speckle; moss and grass on the lower ledges, scree at the foot."""
    s = Svg(300, 300, seed)
    rng = s.rng
    cx, cy = 150, 150
    peak = (128, 120)
    base = blob_pts(cx, cy, 128, 116, 15, 0.18, rng, rot=rng.uniform(0, 6.3))
    s.add(path(blob(cx + 6, cy + 10, 140, 128, 15, 0.15, rng), fill="#3b352c", fill_opacity="0.25"))
    s.add(pebbles(s, 20, 30, 260, 250, 40, rng, rmin=1.5, rmax=3.6))
    cols = ["#6e6a62", "#848076", "#9a958a", "#aea89c"]
    levels = 4
    shapes = []
    for k in range(levels):
        if k == 0:
            pts = base
        else:
            # each ledge is its own rough shape, pulled toward the peak and to one side, not a scaled copy
            q = 1 - k * 0.24
            ox = peak[0] + rng.uniform(-14, 14) * k
            oy = peak[1] + rng.uniform(-14, 14) * k
            pts = blob_pts(cx + (ox - cx) * (k / levels) * 1.6, cy + (oy - cy) * (k / levels) * 1.6, 128 * q * rng.uniform(0.85, 1.05),
                           116 * q * rng.uniform(0.8, 1.0), 13, 0.26, rng, rot=rng.uniform(0, 6.3))
        shapes.append(pts)
    for k, pts in enumerate(shapes):
        d = smooth(pts, t=0.3)
        col = cols[k]
        s.add(shadow(d, 7 if k else 10, 9 if k else 12, 0.5 if k else 0.45, soft=3))
        s.add(path(d, fill=s.lg([(0, shade(col, 0.08)), (1, shade(col, -0.1))], 0, 0, 1, 1), stroke=INK, stroke_width="1.4", stroke_linejoin="round"))
        cl = s.clip(d)
        det = [speckle(s, 20, 20, 260, 260, 500 - k * 70, [shade(col, -0.25), shade(col, 0.18), shade(col, -0.1)], rmin=0.3, rmax=1.2, op=0.5)]
        cr = []
        for _ in range(4):
            x, y = rng.uniform(60, 240), rng.uniform(60, 240)
            a = rng.uniform(0, 6.3)
            seg = [(x, y)]
            for _ in range(5):
                a += rng.uniform(-0.6, 0.6)
                x += math.cos(a) * 9
                y += math.sin(a) * 9
                seg.append((x, y))
            cr.append(P(seg, close=False))
        det.append(path("".join(cr), stroke=shade(col, -0.4), stroke_width="0.9", fill="none", stroke_linejoin="round"))
        det.append(path("".join(cr), stroke="#fff", stroke_opacity="0.2", stroke_width="0.6", fill="none", transform="translate(0.6 0.7)"))
        if k in (0, 1):
            for _ in range(4):
                i = rng.randrange(len(pts))
                x, y = pts[i]
                mx, my = x + (peak[0] - x) * 0.07, y + (peak[1] - y) * 0.07
                det.append(path(blob(mx, my, rng.uniform(8, 14), rng.uniform(5, 8), 8, 0.4, rng, rot=rng.uniform(0, 6.3)), fill=MOSS[1], fill_opacity="0.85"))
                det.append(leaves(mx, my, 9, rng, 26, [MOSS[2], MOSS[0], "#a9c255"], L=(0.8, 1.6)))
        s.add(g(det, clip_path=cl))
        # bright rim on the lit edge of each ledge
        s.add(path(d, fill="none", stroke="#fff", stroke_opacity="0.28", stroke_width="1.4", transform="translate(-1 -1.2)", clip_path=cl))
    for _ in range(10):
        a = rng.uniform(0, 6.3)
        s.add(tuft(cx + math.cos(a) * 130, cy + math.sin(a) * 118, rng.uniform(8, 13), rng, n=12))
    return s.render()


def long_shadow(d, dx, dy, op=0.45):
    return shadow(d, dx, dy, op, soft=8)


def menhir(s, cx, cy, rx, ry, rng, runes=True, rot=None):
    pts = blob_pts(cx, cy, rx, ry, 9, 0.16, rng, rot=rot if rot is not None else rng.uniform(-0.3, 0.3))
    d = smooth(pts, t=0.4)
    parts = [shadow(d, rx * 1.3 + 6, ry * 1.1 + 8, 0.75, soft=7)]
    parts.append(stone(s, cx, cy, rx, ry, rng, "granite", moss=0.25, cracks=1, n=9, sh=False))
    if runes:
        rr = []
        for k in range(3):
            x, y = cx - rx * 0.35 + k * rx * 0.32, cy - ry * 0.1 + rng.uniform(-2, 2)
            h = ry * 0.22
            rr.append(f"M{f(x)} {f(y - h)}v{f(2 * h)}m0 {f(-h * 1.4)}l{f(h * 0.6 * rng.choice([-1, 1]))} {f(-h * 0.5)}")
        d2 = "".join(rr)
        parts.append(path(d2, stroke="#2a2a2a", stroke_width="1", fill="none", stroke_linecap="round"))
        parts.append(path(d2, stroke="#9ad8ff", stroke_width="0.4", fill="none", stroke_opacity="0.6", transform="translate(0.4 0.4)"))
    return g(parts)


@asset("w-standing-stone", G, "nature", [1, 1], "Standing stone", "Menhir", tags=["rock", "menhir", "standing stone", "runes", "skała", "menhir", "runy"])
def standing_stone(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(blob(46, 46, 26, 24, 10, 0.2, rng), fill="#4a3a26", fill_opacity="0.35"))
    for _ in range(5):
        a = rng.uniform(0, 6.3)
        s.add(tuft(46 + math.cos(a) * 24, 46 + math.sin(a) * 22, rng.uniform(7, 10), rng, n=11))
    s.add(menhir(s, 42, 42, 21, 27, rng))
    return s.render()


@asset("w-stone-circle", G, "nature", [3, 3], "Stone circle", "Kamienny krąg", tags=["stones", "circle", "henge", "ritual", "druid", "kamienie", "krąg", "rytuał"])
def stone_circle(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    c = 146
    # worn earth ring where feet have walked for centuries
    s.add(circle(c, c, 112, fill="none", stroke="#5a4630", stroke_width="34", stroke_opacity="0.25"))
    s.add(circle(c, c, 112, fill="none", stroke="#7a6444", stroke_width="14", stroke_opacity="0.25"))
    s.add(speckle(s, 20, 20, 260, 260, 400, ["#4a3a26", "#8a7450"], rmin=0.4, rmax=1.1, op=0.4,
                  clip=s.clip(circle_d(c, c, 128))))
    # altar slab in the middle
    al = blob(c, c, 22, 15, 8, 0.1, rng, rot=0.3)
    s.add(shadow(al, 3, 4, 0.45))
    s.add(path(al, fill=s.lg([(0, "#b0aa9c"), (1, "#787266")], 0, 0, 1, 1), stroke=INK, stroke_width="1.2"))
    s.add(path(al, fill="none", stroke="#fff", stroke_opacity="0.3", stroke_width="1", transform="translate(-0.8 -0.8)"))
    s.add(path(f"M{c - 10} {c - 3}h20M{c} {c - 9}v14", stroke="#5a1e14", stroke_width="1.4", stroke_opacity="0.6", stroke_linecap="round"))
    n = 11
    fallen = {3, 8}
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2 + rng.uniform(-0.05, 0.05)
        x, y = c + math.cos(a) * 112, c + math.sin(a) * 112
        if i in fallen:
            fa = a + math.pi / 2 + rng.uniform(-0.3, 0.3)
            s.add(stone(s, x, y, 28, 12, rng, "granite", moss=0.6, cracks=1, n=10))
        else:
            s.add(menhir(s, x, y, rng.uniform(14, 17), rng.uniform(11, 14), rng, runes=rng.random() < 0.4))
    for _ in range(14):
        a = rng.uniform(0, 6.3)
        rr = rng.uniform(60, 140)
        s.add(tuft(c + math.cos(a) * rr, c + math.sin(a) * rr, rng.uniform(7, 11), rng, n=11))
    return s.render()


@asset("w-cairn", G, "nature", [1, 1], "Cairn", "Kopiec z kamieni", tags=["stones", "cairn", "marker", "kamienie", "kopiec", "kurhan"])
def cairn(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground_grit(s, 52, 54, 40, 36, rng, op=0.2))
    s.add(pebbles(s, 16, 18, 70, 70, 10, rng))
    base = [(32, 36, 18, 14), (66, 38, 17, 13), (34, 66, 17, 13), (68, 66, 18, 14), (50, 30, 12, 9), (50, 74, 12, 9)]
    for x, y, rx, ry in sorted(base, key=lambda b: b[1]):
        s.add(stone(s, x, y, rx, ry, rng, "granite", cracks=0, n=8))
    mid = [(40, 46, 15, 12), (60, 50, 15, 12), (48, 60, 13, 10)]
    for x, y, rx, ry in mid:
        s.add(stone(s, x, y, rx, ry, rng, "granite", cracks=0, n=8))
    s.add(stone(s, 49, 49, 12, 9.5, rng, "granite", cracks=0, n=8))
    s.add(stone(s, 48, 47, 7, 5.5, rng, "lime", cracks=0, n=7))
    return s.render()


@asset("w-crystal-rock", G, "nature", [1, 1], "Crystal rock", "Skała z kryształami",
       tags=["rock", "crystal", "amethyst", "magic", "skała", "kryształ", "ametyst", "magia"])
def crystal_rock(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(circle(48, 46, 44, fill=s.rg([(0, "#c89aff", 0.45), (0.5, "#8a4ad0", 0.15), (1, "#5a1e9a", 0)])))
    s.add(stone(s, 50, 56, 36, 28, rng, "slate", cracks=1, n=10))
    cr = []
    for _ in range(9):
        bx, by = 46 + rng.uniform(-14, 10), 48 + rng.uniform(-10, 10)
        a = math.atan2(by - 54, bx - 50) + rng.uniform(-0.5, 0.5) - 0.6
        cr.append((bx, by, a, rng.uniform(18, 32), rng.uniform(3.8, 6)))
    cr.sort(key=lambda c: -(math.cos(c[2]) + math.sin(c[2])))
    for bx, by, a, L, w in cr:
        c, s_ = math.cos(a), math.sin(a)
        nx, ny = -s_, c
        base_l, base_r = (bx + nx * w, by + ny * w), (bx - nx * w, by - ny * w)
        mid_l, mid_r = (bx + c * L * 0.72 + nx * w, by + s_ * L * 0.72 + ny * w), (bx + c * L * 0.72 - nx * w, by + s_ * L * 0.72 - ny * w)
        tip = (bx + c * L, by + s_ * L)
        ridge0, ridge1 = (bx, by), (bx + c * L * 0.72, by + s_ * L * 0.72)
        full = P([base_l, mid_l, tip, mid_r, base_r])
        s.add(path(full, fill="#000", fill_opacity="0.35", transform="translate(2 2.6)"))
        lit_side = (nx + ny) < 0
        s.add(path(P([base_l, mid_l, tip, ridge1, ridge0]), fill="#e0c4ff" if lit_side else "#7a3ac0"))
        s.add(path(P([base_r, mid_r, tip, ridge1, ridge0]), fill="#7a3ac0" if lit_side else "#e0c4ff"))
        s.add(path(full, fill="none", stroke="#2a0a4a", stroke_width="0.7", stroke_linejoin="round"))
        s.add(path(P([ridge0, ridge1, tip], close=False), stroke="#fff", stroke_opacity="0.6", stroke_width="0.5", fill="none"))
    sp = "".join(circle_d(rng.uniform(20, 80), rng.uniform(18, 78), rng.uniform(0.4, 0.9)) for _ in range(14))
    s.add(path(sp, fill="#f4e8ff"))
    return s.render()


@asset("w-pebbles", G, "terrain", [1, 1], "River pebbles", "Otoczaki", tags=["pebbles", "stones", "river", "otoczaki", "kamyki", "rzeka"])
def river_pebbles(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    d = blob(50, 52, 42, 36, 11, 0.18, rng)
    s.add(path(d, fill=s.rg([(0, "#b8a888", 0.7), (0.7, "#a89a7a", 0.45), (1, "#a89a7a", 0)], cx=0.5, cy=0.5, r=0.5)))
    cols = ["#8e8b84", "#a8a094", "#6e6a64", "#b89a7a", "#7a8088", "#c8c0b0", "#9a6a4a"]
    pts = []
    for _ in range(46):
        a, rr = rng.uniform(0, 6.3), 38 * math.sqrt(rng.random())
        pts.append((50 + math.cos(a) * rr, 52 + math.sin(a) * rr * 0.85, rng.uniform(2.2, 5.8)))
    for x, y, r in sorted(pts, key=lambda p: p[1]):
        c = rng.choice(cols)
        rot = rng.uniform(0, 180)
        ry = r * rng.uniform(0.6, 0.85)
        gr = s.rg([(0, shade(c, 0.22)), (0.6, c), (1, shade(c, -0.22))], cx=0.36, cy=0.32, r=0.75)
        s.add(ellipse(x + 0.7, y + 0.9, r, ry, fill="#000", fill_opacity="0.35", transform=f"rotate({f(rot)} {f(x + 0.7)} {f(y + 0.9)})"))
        s.add(ellipse(x, y, r, ry, fill=gr, stroke=shade(c, -0.45), stroke_width="0.35", transform=f"rotate({f(rot)} {f(x)} {f(y)})"))
        if r > 4 and rng.random() < 0.3:
            s.add(path(f"M{f(x - r * 0.6)} {f(y)}Q{f(x)} {f(y - ry * 0.4)} {f(x + r * 0.6)} {f(y)}", stroke="#e8e0d0", stroke_width="0.5", fill="none",
                       stroke_opacity="0.7", transform=f"rotate({f(rot)} {f(x)} {f(y)})"))
    return s.render()


@asset("w-scree", G, "terrain", [2, 2], "Scree", "Piarg", tags=["rocks", "gravel", "rubble", "scree", "żwir", "piarg", "kamienie"])
def scree(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    d = blob(100, 100, 90, 82, 14, 0.2, rng)
    s.add(path(d, fill=s.rg([(0, "#7a7264", 0.6), (0.75, "#7a7264", 0.35), (1, "#7a7264", 0)], cx=0.5, cy=0.5, r=0.5)))
    s.add(speckle(s, 10, 10, 180, 180, 500, ["#4a4438", "#a8a090", "#6a6458"], rmin=0.3, rmax=1.0, op=0.6, clip=s.clip(d)))
    pts = []
    for _ in range(150):
        a, rr = rng.uniform(0, 6.3), 84 * math.sqrt(rng.random())
        r = rng.uniform(1.6, 6.5) * (1.2 - rr / 120)
        pts.append((100 + math.cos(a) * rr, 100 + math.sin(a) * rr * 0.92, r))
    for x, y, r in sorted(pts, key=lambda p: p[1]):
        c = vary(rng.choice(["#8e8b84", "#7a776f", "#a39e93", "#6a6862"]), rng, l=0.05)
        pp = blob_pts(x, y, r, r * rng.uniform(0.6, 0.95), rng.choice([5, 6]), 0.25, rng, rot=rng.uniform(0, 6.3))
        dd = P(pp)
        s.add(path(dd, fill="#000", fill_opacity="0.35", transform="translate(0.7 0.9)"))
        s.add(path(dd, fill=c, stroke=shade(c, -0.45), stroke_width="0.35", stroke_linejoin="round"))
        # lit facet: triangle toward the top-left
        i = min(range(len(pp)), key=lambda k: pp[k][0] + pp[k][1])
        s.add(path(P([pp[i - 1], pp[i], (x, y)]), fill="#fff", fill_opacity="0.22"))
    return s.render()


@asset("w-flat-stone", G, "terrain", [1, 1], "Flat stone slab", "Płaski kamień", tags=["stone", "slab", "flat", "kamień", "płyta"])
def flat_stone(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    d = blob(48, 48, 36, 29, 11, 0.16, rng, rot=rng.uniform(0, 6.3))
    s.add(shadow(d, 1.6, 2.2, 0.5, soft=2))
    s.add(path(d, fill=s.lg([(0, "#a8a296"), (1, "#7a756a")], 0, 0, 1, 1), stroke=INK, stroke_width="1.1"))
    cl = s.clip(d)
    det = [speckle(s, 10, 14, 80, 70, 260, ["#5a564e", "#c8c2b4", "#6e6a60"], rmin=0.3, rmax=1.0, op=0.5)]
    cr = []
    for _ in range(3):
        x, y = rng.uniform(30, 66), rng.uniform(30, 66)
        a = rng.uniform(0, 6.3)
        seg = [(x, y)]
        for _ in range(5):
            a += rng.uniform(-0.6, 0.6)
            x += math.cos(a) * 7
            y += math.sin(a) * 7
            seg.append((x, y))
        cr.append(P(seg, close=False))
    det.append(path("".join(cr), stroke=MOSS[1], stroke_width="2.2", fill="none", stroke_linejoin="round", stroke_opacity="0.8"))
    det.append(path("".join(cr), stroke="#2a2620", stroke_width="0.8", fill="none", stroke_linejoin="round"))
    det.append(lichen(s, None, 18, 18, 64, 60, rng, 5))
    s.add(g(det, clip_path=cl))
    s.add(path(d, fill="none", stroke="#fff", stroke_opacity="0.3", stroke_width="1.1", transform="translate(-0.8 -0.8)", clip_path=cl))
    for _ in range(6):
        a = rng.uniform(0, 6.3)
        s.add(tuft(48 + math.cos(a) * 36, 48 + math.sin(a) * 29, rng.uniform(6, 9), rng, n=10))
    return s.render()


@asset("w-stepping-stones", G, "terrain", [1, 2], "Stepping stones", "Kamienie do przejścia",
       tags=["stones", "stepping", "path", "ford", "kamienie", "przejście", "bród", "ścieżka"])
def stepping_stones(seed):
    """Four flat stones on the centre line (x=50), one every half cell, so pieces chain end to end."""
    s = Svg(100, 200, seed)
    rng = s.rng
    for k in range(4):
        x, y = 50 + rng.uniform(-5, 5), 25 + 50 * k + rng.uniform(-3, 3)
        rx, ry = rng.uniform(17, 20), rng.uniform(14, 17)
        d = blob(x, y, rx, ry, 10, 0.12, rng, rot=rng.uniform(0, 6.3))
        s.add(path(d, fill="none", stroke="#1e2a26", stroke_opacity="0.3", stroke_width="6"))
        s.add(shadow(d, 1.4, 2, 0.5, soft=2))
        c = vary("#9a958a", rng, l=0.05)
        s.add(path(d, fill=s.rg([(0, shade(c, 0.12)), (0.7, c), (1, shade(c, -0.18))], cx=0.38, cy=0.34, r=0.75), stroke=INK, stroke_width="1"))
        cl = s.clip(d)
        s.add(g([speckle(s, x - rx, y - ry, rx * 2, ry * 2, 70, [shade(c, -0.3), shade(c, 0.25)], rmin=0.3, rmax=0.8, op=0.5),
                 path(blob(x + rx * 0.4, y + ry * 0.5, rx * 0.4, ry * 0.25, 7, 0.4, rng), fill=MOSS[1], fill_opacity="0.75")], clip_path=cl))
        s.add(path(d, fill="none", stroke="#fff", stroke_opacity="0.3", stroke_width="1", transform="translate(-0.7 -0.7)", clip_path=cl))
    return s.render()


@asset("w-stone-wall", G, "structures", [3, 0.6], "Dry-stone wall", "Mur z kamienia polnego",
       tags=["wall", "stone", "field", "fence", "mur", "kamień", "pole", "ogrodzenie"])
def stone_wall(seed):
    """Field wall seen from above: battered sides of packed fieldstones, a line of coping stones set on edge
    along the top, moss and grass at the foot. Cut square at both ends so pieces chain."""
    s = Svg(300, 60, seed)
    rng = s.rng
    parts = []
    y0, y1 = 12, 48
    body = f"M-6 {y0}" + "".join(f"L{f(x)} {f(y0 + rng.uniform(-1.5, 1.5))}" for x in range(10, 300, 20)) + f"L306 {y0}L306 {y1}" + \
           "".join(f"L{f(x)} {f(y1 + rng.uniform(-1.5, 1.5))}" for x in range(290, 0, -20)) + f"L-6 {y1}Z"
    parts.append(path(body, fill="#000", fill_opacity="0.4", transform="translate(3 5)"))
    parts.append(path(body, fill="#2e2a24"))
    # packed side stones in two courses (top + bottom flank)
    for ya, yb in ((y0, y0 + 13), (y1 - 13, y1)):
        x = -8
        while x < 306:
            w = rng.uniform(10, 20)
            c = vary(rng.choice(["#8e8b84", "#7e7a72", "#9a958a", "#a39a88"]), rng, l=0.05)
            d = blob(x + w / 2, (ya + yb) / 2, w / 2 - 0.6, (yb - ya) / 2 - 0.4, 8, 0.15, rng)
            parts.append(path(d, fill=c, stroke=INK, stroke_width="0.6"))
            parts.append(path(d, fill=s.lg([(0, "#fff", 0.25), (0.5, "#fff", 0), (1, "#000", 0.3)], 0, 0, 1, 1)))
            x += w
    # coping stones on edge along the centre
    x = -4
    while x < 304:
        w = rng.uniform(4, 7)
        c = vary("#8a867c", rng, l=0.06)
        ya, yb = y0 + 9 + rng.uniform(-1, 1), y1 - 9 + rng.uniform(-1, 1)
        d = rect_d(x + 0.4, ya, w - 0.8, yb - ya, 1.2)
        parts.append(path(d, fill="#000", fill_opacity="0.45", transform="translate(1 1.2)"))
        parts.append(path(d, fill=c, stroke=INK, stroke_width="0.5"))
        parts.append(path(f"M{f(x + 0.9)} {f(yb - 1)}V{f(ya + 0.9)}", stroke="#fff", stroke_opacity="0.35", stroke_width="0.7"))
        x += w
    ms = "".join(blob(rng.uniform(10, 290), rng.choice([y0 + 4, y1 - 4]), rng.uniform(6, 12), rng.uniform(2.5, 4), 7, 0.35, rng) for _ in range(8))
    parts.append(path(ms, fill=MOSS[1], fill_opacity="0.85"))
    parts.append(leaves(150, 30, 150, rng, 120, [MOSS[2], MOSS[0]], L=(0.7, 1.4)))
    for _ in range(12):
        x = rng.uniform(12, 288)
        parts.append(tuft(x, rng.choice([y0 - 1, y1 + 2]), rng.uniform(6, 9), rng, n=10))
    s.add(g(parts, clip_path=box_clip(s, 300, 60)))
    return s.render()
