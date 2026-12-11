"""Underdark group (u-), part 3: spider silk - corner web (anchored in the top-left corner, rotate for the others),
large orb web, a web blocking a passage, a ground sheet of silk, funnel-web lair, a wrapped cocoon, a cluster of
cocoons and an egg sac."""
import math

from hlib import bone, skull
from lib import P, Svg, blob, blob_pts, circle, circle_d, ellipse, f, f2, g, path, shade, shadow, smooth, speckle
from reg import asset
from terrain import box_clip
from ulib import G, SILK, SILK_SH, dangling, orb_web, sag, silk, silk_sheet, specks

WEB = ["web", "spider", "silk", "cobweb", "underdark", "pajęczyna", "pająk", "sieć", "podmrok"]


def T(*extra):
    return WEB + list(extra)


def quad_pts(p0, c, p1, n):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])
            for t in [k / (n - 1) for k in range(n)]]


def caught(s, x, y, rng, r=4.0):
    """A small silk-wrapped bundle stuck in the web."""
    d = blob(x, y, r, r * 0.65, 8, 0.2, rng, rot=rng.uniform(0, 6.3))
    return g([path(d, fill=SILK_SH, fill_opacity="0.35", transform="translate(1.6 2.2)"),
              path(d, fill=s.rg([(0, "#ffffff"), (1, "#a8a49a")], cx=0.38, cy=0.35, r=0.7), stroke="#4a463e", stroke_width="0.4"),
              path(f"M{f(x - r)} {f(y - r * 0.2)}L{f(x + r)} {f(y + r * 0.3)}M{f(x - r * 0.8)} {f(y + r * 0.4)}L{f(x + r * 0.7)} {f(y - r * 0.4)}",
                   stroke="#8a8478", stroke_width="0.35")])


@asset("u-web-corner", G, "dungeon", [2, 2], "Corner web", "Pajęczyna w rogu",
       tags=T("corner", "róg", "narożnik"))
def web_corner(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    cl = box_clip(s, 200, 200)
    hub = (52, 50)
    edge = quad_pts((196, 0), (128, 128), (0, 196), 9)
    anchors = [(0, 0), (22, 0), (70, 0), (130, 0)] + edge + [(0, 130), (0, 70), (0, 22)]
    # silk film thickest in the corner
    s.add(silk_sheet(s, P([(0, 0), (150, 0)] + quad_pts((150, 0), (60, 60), (0, 150), 8)[1:] + [(0, 0)]), 0.13))
    spokes, spiral = orb_web(hub[0], hub[1], anchors, rng, rings=13, start=0.08, broken=0.1, sagk=0.1)
    s.add(g([silk(spokes, 0.9, 0.85), silk(spiral, 0.6, 0.7),
             silk(smooth(edge, close=False), 1.1, 0.9),
             silk(dangling(*edge[5], rng, 3, (10, 26)) + dangling(*edge[2], rng, 2, (8, 18)), 0.5, 0.55)], clip_path=cl))
    s.add(circle(hub[0], hub[1], 4, fill=SILK, fill_opacity="0.55"))
    s.add(caught(s, 98, 66, rng, 5))
    s.add(caught(s, 62, 112, rng, 3.5))
    s.add(specks(70, 70, 80, rng, 30, "#ffffff", 0.3, 0.7, 0.6))
    return s.render()


@asset("u-web-orb", G, "dungeon", [3, 3], "Large orb web", "Duża sieć pajęcza", tags=T("orb", "large", "duża", "koło"))
def web_orb(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    cl = box_clip(s, 300, 300)
    hub = (146, 150)
    anchors = []
    n = 22
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.08, 0.08)
        R = rng.uniform(118, 142)
        anchors.append((150 + math.cos(a) * R, 150 + math.sin(a) * R))
    # frame threads between neighbouring anchors, bracing lines to the edges
    frame = "".join(sag(anchors[k], anchors[(k + 1) % n], 3, hub) for k in range(n))
    braces = "".join(f"M{f(x)} {f(y)}L{f(150 + (x - 150) * 1.4)} {f(150 + (y - 150) * 1.4)}" for x, y in anchors[::3])
    spokes, spiral = orb_web(hub[0], hub[1], anchors, rng, rings=17, start=0.06, broken=0.07, sagk=0.07)
    s.add(silk_sheet(s, circle_d(hub[0], hub[1], 16), 0.25))
    s.add(g([silk(braces, 0.9, 0.7), silk(frame, 1.1, 0.85), silk(spokes, 0.95, 0.85), silk(spiral, 0.6, 0.72)], clip_path=cl))
    # a torn hole
    hx, hy = 200, 200
    s.add(silk(dangling(hx, hy, rng, 5, (8, 20)), 0.5, 0.6))
    for x, y, r in ((106, 96, 6), (190, 120, 4), (120, 206, 4.5), (214, 186, 3)):
        s.add(caught(s, x, y, rng, r))
    s.add(path("".join(circle_d(x, y, rng.uniform(0.5, 1.1)) for x, y in
                       ((rng.uniform(40, 260), rng.uniform(40, 260)) for _ in range(50))), fill="#ffffff", fill_opacity="0.55"))
    return s.render()


@asset("u-web-barrier", G, "dungeon", [2, 1], "Web across a passage", "Pajęczyna w przejściu",
       tags=T("barrier", "passage", "block", "corridor", "przejście", "korytarz", "blokada"))
def web_barrier(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    cl = box_clip(s, 200, 100)
    # translucent sheets
    sh = [blob(rng.uniform(40, 160), rng.uniform(30, 70), rng.uniform(24, 46), rng.uniform(14, 26), 9, 0.3, rng) for _ in range(5)]
    s.add(silk_sheet(s, "".join(sh), 0.12))
    hubs = [(64, 46), (138, 54)]
    a1 = [(0, 8), (0, 34), (0, 62), (0, 90), (26, 0), (60, 0), (102, 0), (102, 100), (60, 100), (24, 100), (104, 50)]
    a2 = [(200, 92), (200, 66), (200, 38), (200, 10), (172, 0), (138, 0), (98, 0), (98, 100), (138, 100), (176, 100), (96, 52)]
    sp_all, spi_all = "", ""
    for hub, an in zip(hubs, (a1, a2)):
        sp, spi = orb_web(hub[0], hub[1], an, rng, rings=9, start=0.1, broken=0.12, sagk=0.12)
        sp_all += sp
        spi_all += spi
    fine = []
    for _ in range(30):
        x0, y0 = rng.uniform(0, 200), rng.uniform(0, 100)
        a = rng.uniform(0, 6.283)
        L = rng.uniform(10, 26)
        fine.append(f"M{f(x0)} {f(y0)}Q{f(x0 + math.cos(a + 0.4) * L * 0.5)} {f(y0 + math.sin(a + 0.4) * L * 0.5)} "
                    f"{f(x0 + math.cos(a) * L)} {f(y0 + math.sin(a) * L)}")
    s.add(g([silk(sp_all, 0.9, 0.85), silk(spi_all, 0.6, 0.7), silk("".join(fine), 0.45, 0.5)], clip_path=cl))
    # anchor knots on both walls
    s.add(path("".join(circle_d(x, rng.uniform(8, 92), rng.uniform(1.5, 3)) for x in (2, 2, 2, 198, 198, 198)), fill=SILK, fill_opacity="0.7"))
    s.add(caught(s, 82, 62, rng, 5))
    s.add(caught(s, 150, 34, rng, 3.5))
    return s.render()


@asset("u-web-sheet", G, "terrain", [3, 3], "Silk-covered ground", "Ziemia pokryta pajęczyną",
       tags=T("sheet", "ground", "floor", "lair", "ziemia", "podłoga", "legowisko"))
def web_sheet(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    outer = blob(150, 150, 136, 126, 16, 0.18, rng)
    s.add(silk_sheet(s, outer, 0.1))
    mem = [blob(rng.uniform(60, 240), rng.uniform(60, 240), rng.uniform(26, 56), rng.uniform(18, 40), 10, 0.35, rng, rot=rng.uniform(0, 6.3))
           for _ in range(12)]
    s.add(silk_sheet(s, "".join(mem[:6]), 0.16))
    s.add(silk_sheet(s, "".join(mem[6:]), 0.14))
    # debris trapped under the silk
    s.add(g([bone(rng.uniform(70, 230), rng.uniform(70, 230), rng.uniform(14, 22), 3, rng.uniform(0, 180)) for _ in range(5)] +
            [skull(s, 196, 112, 8, 25), skull(s, 96, 196, 6, -35)], opacity="0.75"))
    s.add(silk_sheet(s, blob(196, 112, 12, 10, 8, 0.2, rng) + blob(110, 160, 22, 12, 8, 0.3, rng), 0.3))
    tang = []
    for _ in range(140):
        a, q = rng.uniform(0, 6.283), 125 * math.sqrt(rng.random())
        x, y = 150 + math.cos(a) * q, 150 + math.sin(a) * q
        b = rng.uniform(0, 6.283)
        L = rng.uniform(10, 34)
        tang.append(f"M{f(x)} {f(y)}Q{f(x + math.cos(b + 0.5) * L * 0.6)} {f(y + math.sin(b + 0.5) * L * 0.6)} {f(x + math.cos(b) * L)} {f(y + math.sin(b) * L)}")
    s.add(silk("".join(tang), 0.55, 0.55, sh=(0.8, 1.1), shop=0.25))
    long_ = []
    for _ in range(9):
        a0, a1 = rng.uniform(0, 6.283), rng.uniform(0, 6.283)
        p0 = (150 + math.cos(a0) * 125, 150 + math.sin(a0) * 118)
        p1 = (150 + math.cos(a1) * 125, 150 + math.sin(a1) * 118)
        long_.append(sag(p0, p1, rng.uniform(18, 40), (150, 150)))
    s.add(silk("".join(long_), 0.7, 0.6))
    for x, y, r in ((84, 104, 6), (214, 206, 7), (160, 236, 4)):
        s.add(caught(s, x, y, rng, r))
    s.add(path("".join(circle_d(rng.uniform(30, 270), rng.uniform(30, 270), rng.uniform(0.5, 1.1)) for _ in range(60)), fill="#fff", fill_opacity="0.5"))
    return s.render()


@asset("u-web-funnel", G, "dungeon", [2, 2], "Funnel-web lair", "Lejkowate legowisko pająka",
       tags=T("funnel", "lair", "hole", "nest", "lejek", "legowisko", "nora", "gniazdo"))
def web_funnel(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    cl = box_clip(s, 200, 200)
    cx, cy = 104, 104
    s.add(path(blob(cx, cy, 90, 84, 14, 0.15, rng), fill="#0e0a12", fill_opacity="0.35"))
    # funnel sheet: rings of silk film getting denser toward the throat
    for k, (R, op) in enumerate(((88, 0.08), (70, 0.1), (52, 0.14), (36, 0.2))):
        s.add(silk_sheet(s, blob(cx + k * 1.2, cy + k * 1.2, R, R * 0.92, 14, 0.12, rng), op))
    # the burrow: dark throat with silk lip, lit on the far (bottom-right) inner wall
    s.add(circle(cx + 2, cy + 2, 22, fill=s.rg([(0, "#000000"), (0.6, "#08060a"), (0.85, "#3a3640"), (1, "#8a8690")], cx=0.38, cy=0.36, r=0.66)))
    s.add(circle(cx + 2, cy + 2, 22, fill="none", stroke=SILK, stroke_width="2.2", stroke_opacity="0.75"))
    # radial guy-lines and ring threads
    rad = []
    for k in range(26):
        a = 2 * math.pi * k / 26 + rng.uniform(-0.05, 0.05)
        R = rng.uniform(80, 104)
        rad.append(f"M{f(cx + math.cos(a) * 22)} {f(cy + math.sin(a) * 22)}L{f(cx + math.cos(a) * R)} {f(cy + math.sin(a) * R)}")
    rings = []
    for k in range(10):
        R = 26 + k * 7.5 + rng.uniform(-1.5, 1.5)
        rings.append(smooth(blob_pts(cx, cy, R, R * 0.95, 24, 0.04, rng), t=0.9))
    s.add(g([silk("".join(rad), 0.8, 0.75), silk("".join(rings), 0.55, 0.55)], clip_path=cl))
    s.add(g([bone(40, 154, 20, 3.2, 35), bone(150, 44, 16, 2.6, -20), skull(s, 160, 160, 7, 40)], opacity="0.85"))
    s.add(silk(dangling(160, 160, rng, 3, (6, 14)), 0.5, 0.6))
    return s.render()


def cocoon(s, cx, cy, L, W, ang, rng, boot=False):
    """A silk-wrapped body: spindle with a head bulge, criss-cross binding, sheen and anchor strands."""
    c, s_ = math.cos(ang), math.sin(ang)

    def tr(u, v):
        return (cx + u * c - v * s_, cy + u * s_ + v * c)
    prof = [(-0.5, 0), (-0.44, 0.26), (-0.32, 0.36), (-0.22, 0.3), (-0.1, 0.42), (0.12, 0.48), (0.3, 0.42), (0.44, 0.24), (0.5, 0)]
    top = [tr(u * L, v * W) for u, v in prof]
    bot = [tr(u * L, -v * W * rng.uniform(0.9, 1.05)) for u, v in reversed(prof[1:-1])]
    d = smooth(top + bot)
    out = [shadow(d, 3.5, 4.5, 0.5, soft=3),
           path(d, fill=s.rg([(0, "#ffffff"), (0.5, "#e2ddd0"), (1, "#8e887a")], cx=0.38, cy=0.34, r=0.72), stroke="#3a362e", stroke_width="0.8")]
    cl = s.clip(d)
    wr = []
    for k in range(-14, 15):
        u0 = k / 14 * 0.55 * L
        for sgn in (1, -1):
            p0, p1 = tr(u0 - W * 0.7 * sgn, -W * 0.6), tr(u0 + W * 0.7 * sgn, W * 0.6)
            mid = tr(u0 + rng.uniform(-2, 2), rng.uniform(-2, 2) + W * 0.08)
            wr.append(f"M{f(p0[0])} {f(p0[1])}Q{f(mid[0])} {f(mid[1])} {f(p1[0])} {f(p1[1])}")
    out.append(path("".join(wr), fill="none", stroke="#7a7466", stroke_width="0.6", stroke_opacity="0.6", clip_path=cl))
    out.append(path("".join(wr), fill="none", stroke="#ffffff", stroke_width="0.4", stroke_opacity="0.5", transform="translate(-0.5 -0.5)", clip_path=cl))
    sheen = P([tr(-0.4 * L, W * 0.1), tr(0.35 * L, W * 0.2), tr(0.3 * L, W * 0.3), tr(-0.36 * L, W * 0.18)])
    out.append(path(sheen, fill="#fff", fill_opacity="0.28", clip_path=cl))
    if boot:
        bx, by = tr(0.52 * L, 0)
        out.append(path(blob(bx + c * 3, by + s_ * 3, 5, 3.4, 8, 0.15, rng, rot=ang), fill="#3a2414", stroke="#140a04", stroke_width="0.6"))
    # anchor strands to the floor at both ends
    an = []
    for u in (-0.5, 0.5):
        x, y = tr(u * L, 0)
        for _ in range(3):
            a = ang + (0 if u > 0 else math.pi) + rng.uniform(-0.9, 0.9)
            l = rng.uniform(8, 18)
            an.append(f"M{f(x)} {f(y)}L{f(x + math.cos(a) * l)} {f(y + math.sin(a) * l)}")
    out.append(silk("".join(an), 0.6, 0.7))
    return g(out)


@asset("u-cocoon", G, "dungeon", [1, 1.5], "Wrapped victim (cocoon)", "Ofiara w kokonie",
       tags=T("cocoon", "victim", "wrapped", "body", "kokon", "ofiara", "ciało"))
def cocoon_one(seed):
    s = Svg(100, 150, seed)
    rng = s.rng
    s.add(path(blob(52, 78, 34, 58, 12, 0.15, rng), fill="#0e0a12", fill_opacity="0.3"))
    s.add(silk_sheet(s, blob(52, 78, 30, 56, 10, 0.2, rng), 0.12))
    s.add(cocoon(s, 50, 74, 112, 26, math.pi / 2 + 0.05, rng, boot=True))
    return s.render()


@asset("u-cocoons", G, "dungeon", [2, 2], "Cocoons", "Kokony", tags=T("cocoon", "victims", "larder", "kokony", "ofiary", "spiżarnia"))
def cocoons(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(silk_sheet(s, blob(100, 104, 88, 80, 14, 0.18, rng), 0.12))
    for cx, cy, L, W, a, boot in sorted([(64, 72, 92, 22, 0.9, True), (130, 70, 70, 18, 2.1, False), (120, 136, 100, 24, -0.3, True),
                                         (58, 148, 48, 13, 1.7, False)], key=lambda c: c[1]):
        s.add(cocoon(s, cx, cy, L, W, a, rng, boot))
    s.add(silk(dangling(100, 100, rng, 6, (20, 50)), 0.6, 0.6))
    return s.render()


@asset("u-egg-sac", G, "dungeon", [1, 1], "Spider egg sac", "Kokon z jajami pająka", tags=T("eggs", "egg", "sac", "nest", "jaja", "gniazdo"))
def egg_sac(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    mat = blob(50, 52, 44, 40, 12, 0.2, rng)
    s.add(silk_sheet(s, mat, 0.22))
    eggs = []
    for _ in range(40):
        a, q = rng.uniform(0, 6.283), 27 * math.sqrt(rng.random())
        x, y, r = 50 + math.cos(a) * q, 50 + math.sin(a) * q * 0.85, rng.uniform(6, 9)
        if all(math.hypot(x - u, y - v) > (r + w) * 0.78 for u, v, w, _ in eggs):
            eggs.append((x, y, r, len(eggs) == 3))
    eg = s.rg([(0, "#ffffff"), (0.45, "#e4e8cc"), (1, "#8a9468")], cx=0.36, cy=0.32, r=0.72)
    for x, y, r, hatched in sorted(eggs, key=lambda e: e[1]):
        s.add(circle(x + r * 0.25, y + r * 0.32, r, fill="#000", fill_opacity="0.35"))
        if hatched:
            s.add(circle(x, y, r, fill="#20180e", stroke="#e8e8d0", stroke_width="1"))
            s.add(path(f"M{f(x - r)} {f(y)}l{f(r * 0.3)} {f(-r * 0.4)}l{f(r * 0.3)} {f(r * 0.3)}l{f(r * 0.4)} {f(-r * 0.5)}l{f(r * 0.4)} {f(r * 0.5)}",
                       fill="none", stroke="#f0f0e0", stroke_width="0.9"))
        else:
            s.add(circle(x, y, r, fill=eg, stroke="#5a6040", stroke_width="0.5"))
            s.add(ellipse(x + r * 0.15, y + r * 0.2, r * 0.35, r * 0.28, fill="#4a5030", fill_opacity="0.25"))
            s.add(ellipse(x - r * 0.35, y - r * 0.4, r * 0.28, r * 0.18, fill="#fff", fill_opacity="0.75"))
    # silk binding over the clutch
    wr = []
    for _ in range(18):
        a = rng.uniform(0, 3.14)
        wr.append(f"M{f(50 - math.cos(a) * 32)} {f(52 - math.sin(a) * 28)}Q{f(50 + rng.uniform(-6, 6))} {f(50 + rng.uniform(-6, 6))} "
                  f"{f(50 + math.cos(a) * 32)} {f(52 + math.sin(a) * 28)}")
    s.add(silk("".join(wr), 0.5, 0.55))
    # freshly hatched spiderlings
    sp = []
    for _ in range(7):
        x, y = rng.uniform(16, 84), rng.uniform(18, 86)
        sp.append(circle_d(x, y, 0.9))
        for k in range(4):
            for sgn in (-1, 1):
                a = sgn * (0.5 + k * 0.5) + (0 if sgn > 0 else math.pi)
                sp.append(f"M{f(x)} {f(y)}l{f(math.cos(a) * 2.2)} {f(math.sin(a) * 2.2)}")
    s.add(path("".join(sp), fill="#120a0a", stroke="#120a0a", stroke_width="0.4"))
    return s.render()
