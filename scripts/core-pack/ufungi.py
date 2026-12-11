"""Underdark group (u-), part 1: fungi. The Out of the Abyss species (zurkhwood, trillimac, barrelstalk, bluecap,
nightlight, torchstalk, timmask, tongue of madness, ripplebark, fire lichen, ormu moss) plus glowcaps, puffballs,
a fungus ring, a fungal carpet and a tintable spore cloud."""
import math

from clib import leaves
from lib import P, Svg, blob, blob_pts, circle, circle_d, ellipse, f, f2, flame, g, path, shade, shadow, smooth, speckle, vary
from reg import asset
from ulib import (BARREL, BLUECAP, G, GLOW_AMBER, GLOW_BLUE, GLOW_CYAN, GLOW_GREEN, GLOW_VIOLET, ROCK, TIMMASK, TRILLI, UINK, ZURKH,
                  cap, cave_floor_patch, glowcaps, halo, halo_unit, mycelium, specks, stalk_top, tint_halo)

FUNGI = ["fungus", "mushroom", "underdark", "cave", "grzyb", "grzyby", "podmrok", "jaskinia"]


def T(*extra):
    return FUNGI + list(extra)


def ground(s, cx, cy, rx, ry, rng, op=0.5):
    return path(blob(cx, cy, rx, ry, 12, 0.2, rng), fill="#120e16", fill_opacity=f2(op))


def small_fungi(s, cx, cy, R, rng, n, pals, rmin=2.2, rmax=5.0):
    """Tiny caps scattered around the foot of a big mushroom."""
    out = []
    pts = []
    for _ in range(n):
        a, q = rng.uniform(0, 6.283), R * math.sqrt(rng.uniform(0.15, 1))
        pts.append((cx + math.cos(a) * q, cy + math.sin(a) * q, rng.uniform(rmin, rmax), rng.choice(pals)))
    for x, y, r, pal in sorted(pts, key=lambda p: p[1]):
        out.append(cap(s, x, y, r, rng, pal, rings=0, wrinkles=False, umbo=False, sh=0.6, gills=r > 3, gloss=0.3))
    return g(out)


# ------------------------------------------------------------------ zurkhwood (giant woody mushroom)


def zurkh_cap(s, cx, cy, r, rng, k=1.6):
    parts = [cap(s, cx, cy, r, rng, ZURKH, rings=4, scales=int(r * k), spots=0, sh=1.3, irr=0.06, n=16)]
    # woody grain: fine concentric hairlines + pale spore-grain flecks
    cl = s.clip(circle_d(cx, cy, r * 0.97))
    gd = []
    for k in range(9):
        q = 0.22 + k * 0.085
        pts = blob_pts(cx - r * 0.02, cy - r * 0.02, r * q, r * q, 14, 0.04, rng)
        gd.append(smooth(pts))
    parts.append(path("".join(gd), fill="none", stroke="#1a0e12", stroke_opacity="0.18", stroke_width=f2(r * 0.006), clip_path=cl))
    parts.append(speckle(s, cx - r, cy - r, r * 2, r * 2, int(r * 1.2), ["#d8c0a4", "#2a1a1e", "#a8887a"], rmin=0.3, rmax=r * 0.012, op=0.45,
                         clip=cl))
    return g(parts)


@asset("u-zurkhwood", G, "nature", [3, 3], "Zurkhwood (giant mushroom)", "Zurkhwood (olbrzymi grzyb)",
       tags=T("zurkhwood", "giant", "tree", "olbrzymi", "drzewo"))
def zurkhwood(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    s.add(ground(s, 160, 160, 128, 120, rng, 0.35))
    s.add(small_fungi(s, 165, 170, 132, rng, 9, [BLUECAP, TIMMASK, ZURKH]))
    s.add(zurkh_cap(s, 142, 140, 112, rng))
    return s.render()


@asset("u-zurkhwood-young", G, "nature", [2, 2], "Young zurkhwood", "Młody zurkhwood", tags=T("zurkhwood", "young", "młody"))
def zurkhwood_young(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(ground(s, 106, 108, 84, 78, rng, 0.35))
    s.add(small_fungi(s, 110, 112, 86, rng, 6, [BLUECAP, ZURKH]))
    s.add(zurkh_cap(s, 94, 92, 70, rng))
    return s.render()


@asset("u-zurkhwood-grove", G, "nature", [4, 4], "Zurkhwood grove", "Gaj zurkhwoodów", tags=T("zurkhwood", "grove", "forest", "gaj", "las"))
def zurkhwood_grove(seed):
    s = Svg(400, 400, seed)
    rng = s.rng
    s.add(ground(s, 205, 210, 185, 180, rng, 0.4))
    s.add(small_fungi(s, 210, 220, 180, rng, 22, [BLUECAP, TIMMASK, ZURKH, TRILLI]))
    s.add(glowcaps(s, 300, 330, 22, rng, ("#3a1260", "#8a4ad8", "#e0b8ff", "#2a0a40", "#fff"), GLOW_VIOLET, n=6, rmax=6, rmin=2.5))
    for cx, cy, r in sorted([(150, 138, 102), (292, 236, 80), (118, 292, 60), (300, 92, 44), (220, 330, 38)], key=lambda c: c[1]):
        s.add(zurkh_cap(s, cx, cy, r, rng, 1.0))
    return s.render()


# ------------------------------------------------------------------ trillimac, barrelstalk, bluecap


def trilli_cap(s, cx, cy, r, rng):
    parts = [cap(s, cx, cy, r, rng, TRILLI, rings=2, wrinkles=True, sh=1.0, irr=0.08, n=14, gloss=0.2)]
    cl = s.clip(circle_d(cx, cy, r * 0.95))
    # leathery peeling patches (the leather-like cap skin people strip off)
    pe = []
    for _ in range(int(r / 7)):
        a, q = rng.uniform(0, 6.283), r * math.sqrt(rng.uniform(0.05, 0.7))
        x, y = cx + math.cos(a) * q, cy + math.sin(a) * q
        pr = r * rng.uniform(0.08, 0.16)
        pe.append(blob(x, y, pr, pr * rng.uniform(0.5, 0.8), 8, 0.35, rng, rot=rng.uniform(0, 6.3)))
    d = "".join(pe)
    parts.append(g([path(d, fill="#2a3428", fill_opacity="0.45", transform="translate(0.8 1)"),
                    path(d, fill="#c8d4bc", fill_opacity="0.55"),
                    path(d, fill="none", stroke="#3a4a38", stroke_width=f2(r * 0.01), stroke_opacity="0.7")], clip_path=cl))
    return g(parts)


@asset("u-trillimac", G, "nature", [2, 2], "Trillimac", "Trillimak", tags=T("trillimac", "grey", "green", "szary", "zielony"))
def trillimac(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(ground(s, 104, 106, 86, 80, rng, 0.35))
    s.add(small_fungi(s, 110, 110, 88, rng, 5, [TRILLI]))
    s.add(trilli_cap(s, 160, 156, 24, rng))
    s.add(trilli_cap(s, 90, 88, 66, rng))
    return s.render()


@asset("u-barrelstalk", G, "nature", [1, 1], "Barrelstalk", "Beczkotrzon", tags=T("barrelstalk", "barrel", "water", "beczka", "woda"))
def barrelstalk(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    cx, cy, r = 46, 46, 34
    dark, mid, light, gill, spot = BARREL
    s.add(ground(s, 52, 54, 42, 40, rng, 0.35))
    d = smooth(blob_pts(cx, cy, r, r, 18, 0.03, rng))
    s.add(shadow(d, 12, 15, 0.5, soft=4))
    s.add(path(d, fill=s.rg([(0, light), (0.55, mid), (1, dark)], cx=0.36, cy=0.34, r=0.75), stroke=UINK, stroke_width="1.1"))
    # barrel ribs seen from above: alternating lit/shaded wedges
    n = 16
    cl = s.clip(d)
    w = []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 0.5) / n
        lit = -math.cos((a0 + a1) / 2 + math.pi / 4)
        w.append(path(P([(cx, cy), (cx + math.cos(a0) * r * 1.1, cy + math.sin(a0) * r * 1.1), (cx + math.cos(a1) * r * 1.1, cy + math.sin(a1) * r * 1.1)]),
                      fill="#fff" if lit > 0 else "#000", fill_opacity=f2(0.04 + abs(lit) * 0.12)))
    w.append(path("".join(f"M{f(cx + math.cos(2 * math.pi * k / n) * r * 0.3)} {f(cy + math.sin(2 * math.pi * k / n) * r * 0.3)}"
                          f"L{f(cx + math.cos(2 * math.pi * k / n) * r)} {f(cy + math.sin(2 * math.pi * k / n) * r)}" for k in range(n)),
                  stroke=dark, stroke_width="0.6", stroke_opacity="0.7"))
    # bulging hoop rings (the trunk is fat in the middle)
    w.append(circle(cx, cy, r * 0.72, fill="none", stroke=dark, stroke_width="0.7", stroke_opacity="0.4"))
    w.append(circle(cx - 0.4, cy - 0.5, r * 0.72, fill="none", stroke=light, stroke_width="0.5", stroke_opacity="0.4"))
    w.append(speckle(s, cx - r, cy - r, r * 2, r * 2, 60, [spot, dark], rmin=0.25, rmax=0.6, op=0.4))
    s.add(g(w, clip_path=cl))
    # small crown cap on top
    s.add(cap(s, cx - 2, cy - 2, 12, rng, ("#4a3a28", "#8a7050", "#c8b08a", gill, spot), rings=1, sh=0.4, spots=4))
    return s.render()


@asset("u-bluecap", G, "nature", [1, 1], "Bluecaps", "Niebieskołebki", tags=T("bluecap", "blue", "food", "niebieski", "jedzenie"))
def bluecap(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground(s, 50, 54, 40, 36, rng, 0.4))
    s.add(mycelium(50, 54, 40, rng, 10, "#a8b8d8", 0.3))
    for x, y, r in sorted([(42, 40, 15), (63, 52, 12), (40, 66, 10), (66, 74, 7), (24, 54, 7), (58, 28, 6), (78, 40, 5), (30, 80, 5)],
                          key=lambda c: c[1]):
        s.add(cap(s, x, y, r, rng, BLUECAP, rings=1 if r > 8 else 0, spots=int(r * 0.5), sh=0.7, gloss=0.3))
    return s.render()


# ------------------------------------------------------------------ glowing kinds


@asset("u-nightlight", G, "nature", [2, 2], "Nightlight (glowing tubes)", "Nocne światło (świecące rurki)",
       tags=T("nightlight", "glow", "light", "tube", "świecące", "światło", "rurki"))
def nightlight(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(ground(s, 100, 104, 82, 76, rng, 0.45))
    s.add(halo(s, 96, 96, 100, GLOW_BLUE, 0.6))
    tubes = [(84, 80, 22), (124, 98, 18), (76, 124, 16), (114, 136, 13), (130, 64, 12), (52, 92, 11), (150, 128, 9), (94, 156, 8),
             (60, 150, 7)]
    hu = halo_unit(s, GLOW_BLUE, 0.6)
    for x, y, r in tubes:
        s.add(circle(x, y, r * 2.2, fill=hu))
    for x, y, r in sorted(tubes, key=lambda t: t[1]):
        d = smooth(blob_pts(x, y, r, r, 14, 0.05, rng))
        s.add(shadow(d, r * 0.7 + 2, r * 0.9 + 2, 0.5, soft=4))
        s.add(path(d, fill=s.rg([(0, "#e8eef8"), (0.6, "#9aa8c8"), (1, "#4a5478")], cx=0.35, cy=0.32, r=0.75), stroke="#141830",
                   stroke_width=f2(r * 0.06)))
        # frilled lip
        lip = "".join(f"M{f(x + math.cos(a) * r * 0.78)} {f(y + math.sin(a) * r * 0.78)}L{f(x + math.cos(a) * r)} {f(y + math.sin(a) * r)}"
                      for a in [2 * math.pi * k / 18 for k in range(18)])
        s.add(path(lip, stroke="#5a6488", stroke_width=f2(r * 0.04), stroke_opacity="0.7"))
        # glowing throat: brightest deep inside, shifted away from the viewer's light
        s.add(circle(x, y, r * 0.7, fill=s.rg([(0, "#ffffff"), (0.35, "#d8f0ff"), (0.75, "#6ab0ff"), (1, "#24306a")], cx=0.58, cy=0.6, r=0.6),
                     stroke="#1a2050", stroke_width=f2(r * 0.04)))
        s.add(path(f"M{f(x - r * 0.62)} {f(y)}A{f(r * 0.62)} {f(r * 0.62)} 0 0 1 {f(x)} {f(y - r * 0.62)}", stroke="#000", stroke_opacity="0.35",
                   stroke_width=f2(r * 0.12), fill="none"))
    s.add(specks(100, 100, 92, rng, 40, "#e8f6ff", 0.3, 0.9, 0.8))
    return s.render()


@asset("u-glowcaps-violet", G, "nature", [1, 1], "Glowcaps (violet)", "Świetlaki (fioletowe)",
       tags=T("glow", "light", "violet", "purple", "świecące", "fioletowe"))
def glowcaps_violet(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground(s, 50, 54, 40, 36, rng, 0.45))
    s.add(mycelium(50, 52, 38, rng, 12, "#d8b8ff", 0.35))
    s.add(glowcaps(s, 50, 50, 26, rng, ("#3a1260", "#8a4ad8", "#e0b8ff", "#2a0a40", "#fff"), GLOW_VIOLET, n=9, rmax=11, rmin=3.5))
    s.add(specks(50, 50, 42, rng, 18, "#f4e0ff", 0.35, 0.8, 0.8))
    return s.render()


@asset("u-glowcaps-amber", G, "nature", [1, 1], "Glowcaps (amber)", "Świetlaki (bursztynowe)",
       tags=T("glow", "light", "amber", "orange", "świecące", "bursztynowe"))
def glowcaps_amber(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground(s, 50, 54, 40, 36, rng, 0.45))
    s.add(mycelium(50, 52, 38, rng, 12, "#ffd8a0", 0.35))
    s.add(glowcaps(s, 50, 50, 26, rng, ("#6a2a06", "#d8781a", "#ffd890", "#3a1404", "#fff"), GLOW_AMBER, n=9, rmax=11, rmin=3.5))
    s.add(specks(50, 50, 42, rng, 18, "#fff0c8", 0.35, 0.8, 0.8))
    return s.render()


@asset("u-glowcaps-green", G, "nature", [1, 1], "Glowcaps (green)", "Świetlaki (zielone)",
       tags=T("glow", "light", "green", "świecące", "zielone"))
def glowcaps_green(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground(s, 50, 54, 40, 36, rng, 0.45))
    s.add(mycelium(50, 52, 38, rng, 12, "#d8ffb8", 0.35))
    s.add(glowcaps(s, 50, 50, 26, rng, ("#1a4a12", "#4aa83a", "#c8ff98", "#0e2a08", "#fff"), GLOW_GREEN, n=9, rmax=11, rmin=3.5))
    s.add(specks(50, 50, 42, rng, 18, "#e8ffd0", 0.35, 0.8, 0.8))
    return s.render()


@asset("u-torchstalk", G, "nature", [1, 1], "Torchstalks (burning)", "Pochodniaki (płonące)",
       tags=T("torchstalk", "fire", "light", "torch", "ogień", "pochodnia", "światło"))
def torchstalk(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground(s, 50, 54, 40, 36, rng, 0.5))
    s.add(path(blob(50, 52, 34, 30, 11, 0.25, rng), fill="#0e0806", fill_opacity="0.45"))
    s.add(halo(s, 48, 48, 50, ("#fff0b0", "#ff9a3a", "#c84a10"), 0.55))
    stalks = [(40, 40, 10), (64, 50, 8.5), (42, 66, 8), (68, 74, 6), (24, 56, 6)]
    for x, y, r in sorted(stalks, key=lambda t: t[1]):
        s.add(cap(s, x, y, r, rng, ("#1e100a", "#4a2a1a", "#7a4a2a", "#120806", "#c86a2a"), rings=0, wrinkles=False, umbo=False, sh=0.9,
                  gloss=0.15))
        s.add(flame(x - r * 0.1, y - r * 0.3, r * 1.0, rng, s))
    s.add(specks(48, 44, 36, rng, 22, "#ffd36b", 0.25, 0.7, 0.9))
    return s.render()


# ------------------------------------------------------------------ odd fungi


@asset("u-timmask", G, "nature", [1, 1], "Timmask (spotted toadstools)", "Timmask (cętkowane muchomory)",
       tags=T("timmask", "poison", "spotted", "orange", "trujący", "cętki"))
def timmask(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground(s, 50, 54, 40, 36, rng, 0.4))
    for x, y, r in sorted([(44, 42, 16), (68, 60, 11), (36, 70, 9), (70, 30, 7), (22, 44, 6)], key=lambda c: c[1]):
        s.add(cap(s, x, y, r, rng, TIMMASK, rings=1 if r > 9 else 0, spots=int(r * 0.9), sh=0.8, gloss=0.3))
    return s.render()


@asset("u-tongue-of-madness", G, "nature", [1, 1], "Tongue of madness", "Język szaleństwa",
       tags=T("tongue", "madness", "flesh", "weird", "język", "szaleństwo", "mięsisty"))
def tongue_of_madness(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground(s, 50, 54, 40, 34, rng, 0.45))
    tongues = [(46, 50, 0.35, 38, 13), (54, 56, -1.9, 32, 11), (42, 58, 2.4, 30, 10.5), (52, 44, -0.95, 26, 9)]
    for x, y, a, L, w in tongues:
        c, s_ = math.cos(a), math.sin(a)
        nx, ny = -s_, c
        tip = (x + c * L, y + s_ * L)
        pts = [(x + nx * w * 0.6, y + ny * w * 0.6), (x + c * L * 0.5 + nx * w, y + s_ * L * 0.5 + ny * w),
               (x + c * L * 0.9 + nx * w * 0.7, y + s_ * L * 0.9 + ny * w * 0.7), (tip[0] + c * w * 0.3, tip[1] + s_ * w * 0.3),
               (x + c * L * 0.9 - nx * w * 0.7, y + s_ * L * 0.9 - ny * w * 0.7), (x + c * L * 0.5 - nx * w, y + s_ * L * 0.5 - ny * w),
               (x - nx * w * 0.6, y - ny * w * 0.6)]
        d = smooth(pts)
        s.add(shadow(d, 2, 2.6, 0.45))
        s.add(path(d, fill=s.rg([(0, "#f4b0b8"), (0.5, "#c85a6e"), (1, "#7a2034")], cx=0.4, cy=0.35, r=0.7), stroke="#3a0812",
                   stroke_width="0.8"))
        cl = s.clip(d)
        # median groove and papillae
        s.add(path(f"M{f(x + c * L * 0.15)} {f(y + s_ * L * 0.15)}Q{f(x + c * L * 0.5 + nx * 1.5)} {f(y + s_ * L * 0.5 + ny * 1.5)} "
                   f"{f(x + c * L * 0.85)} {f(y + s_ * L * 0.85)}", stroke="#6a1426", stroke_width="1.1", fill="none", stroke_linecap="round"))
        s.add(speckle(s, x - L, y - L, 2 * L, 2 * L, int(L * 3), ["#f8d0d4", "#8a2a3e"], rmin=0.25, rmax=0.55, op=0.6, clip=cl))
        s.add(path(f"M{f(x + c * L * 0.3 + nx * w * 0.5)} {f(y + s_ * L * 0.3 + ny * w * 0.5)}Q{f(x + c * L * 0.6 + nx * w * 0.75)} "
                   f"{f(y + s_ * L * 0.6 + ny * w * 0.75)} {f(x + c * L * 0.85 + nx * w * 0.4)} {f(y + s_ * L * 0.85 + ny * w * 0.4)}",
                   stroke="#fff", stroke_opacity="0.5", stroke_width="1", fill="none", stroke_linecap="round", clip_path=cl))
    # wet sheen drops
    s.add(specks(50, 52, 26, rng, 10, "#ffffff", 0.3, 0.7, 0.7))
    return s.render()


@asset("u-puffballs", G, "nature", [1, 1], "Puffballs", "Purchawki", tags=T("puffball", "spores", "white", "purchawka", "zarodniki"))
def puffballs(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ground(s, 50, 54, 40, 34, rng, 0.4))
    balls = [(40, 44, 15, False), (64, 58, 13, True), (38, 70, 9, False), (66, 32, 8, False), (22, 52, 6, False), (80, 74, 5, False)]
    for x, y, r, burst in sorted(balls, key=lambda b: b[1]):
        d = smooth(blob_pts(x, y, r, r * 0.94, 12, 0.05, rng))
        s.add(shadow(d, r * 0.25 + 1, r * 0.32 + 1.2, 0.45))
        s.add(path(d, fill=s.rg([(0, "#ffffff"), (0.5, "#e4ddcc"), (1, "#9a8e74")], cx=0.36, cy=0.32, r=0.72), stroke="#3a3020",
                   stroke_width="0.7"))
        cl = s.clip(d)
        # cracked rind (polygon net)
        cr = []
        for _ in range(int(r * 1.2)):
            a, q = rng.uniform(0, 6.283), r * math.sqrt(rng.random()) * 0.9
            px, py = x + math.cos(a) * q, y + math.sin(a) * q
            b = rng.uniform(0, 6.283)
            L = r * rng.uniform(0.12, 0.25)
            cr.append(f"M{f(px)} {f(py)}l{f(math.cos(b) * L)} {f(math.sin(b) * L)}l{f(math.cos(b + 1.2) * L * 0.6)} {f(math.sin(b + 1.2) * L * 0.6)}")
        s.add(path("".join(cr), stroke="#8a7a5a", stroke_width="0.35", fill="none", stroke_opacity="0.7", clip_path=cl))
        if burst:
            hd = blob(x + 1, y - 1, r * 0.38, r * 0.3, 9, 0.4, rng)
            s.add(path(hd, fill="#3a2a14", stroke="#e8e0cc", stroke_width="0.8"))
            s.add(circle(x + 1, y - 1, r * 1.6, fill=s.rg([(0, "#8a6a3a", 0.5), (0.6, "#6a5030", 0.2), (1, "#6a5030", 0)])))
            s.add(specks(x + 3, y - 6, r * 1.2, rng, 30, "#a88a58", 0.3, 0.7, 0.8))
    return s.render()


# ------------------------------------------------------------------ ground cover (terrain layer)


@asset("u-ripplebark", G, "terrain", [2, 1], "Ripplebark (shelf fungus)", "Falokora (huba)",
       tags=T("ripplebark", "shelf", "flesh", "food", "huba", "mięso"))
def ripplebark(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    s.add(ground(s, 100, 54, 92, 40, rng, 0.35))
    fans = [(40, 30, 0.9, 34), (88, 26, 1.5, 30), (134, 32, 1.7, 36), (168, 50, 2.4, 22), (62, 66, 1.1, 30), (112, 70, 2.0, 32),
            (28, 70, 0.4, 18)]
    pal = ["#8a4a4a", "#a86a5e", "#7a3a44", "#9a5a3e"]
    for x, y, a, R in sorted(fans, key=lambda t: t[1]):
        # a ruffled half-disc fan opening along angle a
        pts = [(x, y)]
        m = 14
        for k in range(m + 1):
            b = a - 1.35 + 2.7 * k / m
            rr = R * (1 + 0.08 * math.sin(k * 2.1) + rng.uniform(-0.05, 0.05))
            pts.append((x + math.cos(b) * rr, y + math.sin(b) * rr * 0.75))
        d = smooth(pts, t=0.8)
        col = rng.choice(pal)
        s.add(shadow(d, 2, 2.6, 0.5))
        s.add(path(d, fill=s.rg([(0, shade(col, -0.15)), (0.6, col), (1, shade(col, 0.18))], cx=x, cy=y, r=R, user=True), stroke="#2a0e10",
                   stroke_width="0.8"))
        cl = s.clip(d)
        rip = []
        for k in range(1, 6):
            q = k / 6
            rp = []
            for j in range(m + 1):
                b = a - 1.3 + 2.6 * j / m
                rr = R * q * (1 + 0.06 * math.sin(j * 2.7 + k))
                rp.append((x + math.cos(b) * rr, y + math.sin(b) * rr * 0.75))
            rip.append(smooth(rp, close=False))
        s.add(path("".join(rip), fill="none", stroke="#3a1418", stroke_width="0.7", stroke_opacity="0.55", clip_path=cl))
        s.add(path("".join(rip), fill="none", stroke="#f0c0b0", stroke_width="0.45", stroke_opacity="0.35", transform="translate(-0.6 -0.6)",
                   clip_path=cl))
        s.add(speckle(s, x - R, y - R, 2 * R, 2 * R, int(R * 2), ["#e8b0a0", "#4a1a1e", "#c8a07a"], rmin=0.3, rmax=0.8, op=0.5, clip=cl))
    return s.render()


@asset("u-fire-lichen", G, "terrain", [2, 2], "Fire lichen", "Porost ognisty", tags=T("lichen", "fire", "warm", "orange", "porost", "ogień"))
def fire_lichen(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(halo(s, 100, 100, 100, ("#ffd8a0", "#ff7a2a", "#a02a0a"), 0.3))
    ros = []
    for _ in range(26):
        a, q = rng.uniform(0, 6.283), 80 * math.sqrt(rng.random())
        ros.append((100 + math.cos(a) * q, 100 + math.sin(a) * q * 0.9, rng.uniform(5, 15)))
    for x, y, r in ros:
        d = blob(x, y, r, r * rng.uniform(0.75, 1), 11, 0.3, rng, rot=rng.uniform(0, 6.3))
        s.add(path(d, fill="#2a0e06", fill_opacity="0.4", transform="translate(0.8 1)"))
        s.add(path(d, fill=s.rg([(0, "#ffe6b0"), (0.45, "#f08a3a"), (0.85, "#c0401a"), (1, "#7a1e0a")], cx=0.45, cy=0.42, r=0.6)))
        # lobed crust rings
        for q in (0.75, 0.5):
            s.add(path(blob(x, y, r * q, r * q * 0.9, 9, 0.3, rng, rot=rng.uniform(0, 6.3)), fill="none", stroke="#8a2a0a", stroke_width="0.5",
                       stroke_opacity="0.7", stroke_dasharray="1.2 0.8"))
        s.add(circle(x - r * 0.1, y - r * 0.1, r * 0.18, fill="#fff4d8", fill_opacity="0.8"))
    s.add(specks(100, 100, 90, rng, 70, "#ffb060", 0.3, 0.9, 0.7))
    s.add(specks(100, 100, 85, rng, 25, "#fff0c0", 0.3, 0.6, 0.9))
    return s.render()


@asset("u-ormu-moss", G, "terrain", [2, 2], "Ormu (glowing moss)", "Ormu (świecący mech)",
       tags=T("ormu", "moss", "glow", "green", "light", "mech", "świecący", "zielony"))
def ormu_moss(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(halo(s, 100, 100, 104, GLOW_GREEN, 0.45))
    patches = []
    for _ in range(8):
        a, q = rng.uniform(0, 6.283), 50 * math.sqrt(rng.random())
        patches.append((100 + math.cos(a) * q, 100 + math.sin(a) * q, rng.uniform(16, 32)))
    patches.sort(key=lambda p: -p[2])
    for x, y, r in patches:
        d = blob(x, y, r, r * rng.uniform(0.65, 0.9), 12, 0.3, rng, rot=rng.uniform(0, 6.3))
        s.add(path(d, fill="#061006", fill_opacity="0.5", transform="translate(1.2 1.6)"))
        s.add(path(d, fill=s.rg([(0, "#7ae04a"), (0.55, "#2e7a22"), (1, "#14361a")], cx=0.42, cy=0.4, r=0.62)))
    # cushion texture: thousands of tiny moss heads in three greens, fuzzy rim of loose tufts
    by = {"#1e4a16": [], "#3e8a2a": [], "#6ad040": [], "#b8ff7a": []}
    keys = list(by)
    for x, y, r in patches:
        for _ in range(int(r * r * 0.32)):
            a, q = rng.uniform(0, 6.283), math.sqrt(rng.random())
            px, py = x + math.cos(a) * r * q * 1.02, y + math.sin(a) * r * q * 0.8
            k = keys[min(3, int((1 - q) * 3.2 + rng.uniform(-0.6, 0.9)))]
            by[k].append(circle_d(px, py, rng.uniform(0.45, 1.25)))
    for c, ds in by.items():
        s.add(path("".join(ds), fill=c, fill_opacity="0.85"))
    s.add(specks(100, 100, 70, rng, 70, "#eaffc8", 0.3, 0.75, 0.95))
    s.add(specks(100, 100, 98, rng, 35, "#d8ffb0", 0.3, 0.8, 0.7))
    return s.render()


@asset("u-fungus-ring", G, "terrain", [3, 3], "Fungus ring", "Grzybowy krąg",
       tags=T("ring", "circle", "glow", "fey", "ritual", "krąg", "rytuał", "świecące"))
def fungus_ring(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    s.add(circle(150, 150, 140, fill=s.rg([(0, "#000", 0), (0.62, "#000", 0), (0.78, "#7a4ad8", 0.22), (0.9, "#4a2a90", 0.08), (1, "#000", 0)])))
    for k in range(40):
        a = 2 * math.pi * k / 40
        s.add(mycelium(150 + math.cos(a) * 108, 150 + math.sin(a) * 108, 34, rng, 2, "#e0d0ff", 0.3, 0.45))
    hu = halo_unit(s, GLOW_VIOLET, 0.5)
    items = []
    for k in range(26):
        a = 2 * math.pi * k / 26 + rng.uniform(-0.06, 0.06)
        R = 108 + rng.uniform(-8, 8)
        items.append((150 + math.cos(a) * R, 150 + math.sin(a) * R, rng.uniform(5, 11)))
    for x, y, r in items:
        s.add(circle(x, y, r * 2.4, fill=hu))
    pal = ("#3a1260", "#8a4ad8", "#e0b8ff", "#2a0a40", "#fff")
    for x, y, r in sorted(items, key=lambda c: c[1]):
        s.add(cap(s, x, y, r, rng, pal, rings=1 if r > 8 else 0, wrinkles=r > 8, sh=0.7, gloss=0.35))
        s.add(specks(x, y, r * 0.7, rng, 4, "#ffffff", 0.3, 0.6))
    s.add(specks(150, 150, 130, rng, 60, "#f0e0ff", 0.3, 0.9, 0.7))
    return s.render()


@asset("u-fungal-patch", G, "terrain", [3, 2], "Fungal carpet", "Grzybowy kobierzec",
       tags=T("carpet", "patch", "ground", "mycelium", "kobierzec", "grzybnia"))
def fungal_patch(seed):
    s = Svg(300, 200, seed)
    rng = s.rng
    d = blob(150, 100, 136, 86, 16, 0.16, rng)
    s.add(path(d, fill="#1a1420", fill_opacity="0.55"))
    s.add(path(blob(150, 100, 120, 74, 14, 0.2, rng), fill="#2a2230", fill_opacity="0.6"))
    s.add(mycelium(150, 100, 120, rng, 45, "#e0d8c8", 0.22, 0.45))
    pals = [BLUECAP, TIMMASK, TRILLI, ZURKH, ("#3a1260", "#8a4ad8", "#e0b8ff", "#2a0a40", "#fff")]
    pts = []
    for _ in range(26):
        a, q = rng.uniform(0, 6.283), math.sqrt(rng.random())
        pts.append((150 + math.cos(a) * 118 * q, 100 + math.sin(a) * 72 * q, rng.uniform(4, 11), rng.choice(pals)))
    for cx, cy, R in [(96, 80, 14), (206, 120, 12)]:
        s.add(glowcaps(s, cx, cy, R, rng, ("#0a3a4a", "#2aa8c0", "#c8f8ff", "#06202a", "#fff"), GLOW_CYAN, n=6, rmax=6, rmin=2.5))
    for x, y, r, pal in sorted(pts, key=lambda p: p[1]):
        s.add(cap(s, x, y, r, rng, pal, rings=0, wrinkles=r > 6, umbo=r > 5, sh=0.6, spots=3 if pal is TIMMASK else 0, gills=r > 4, gloss=0.3))
    return s.render()


@asset("u-spore-cloud", G, "dungeon", [2, 2], "Spore cloud", "Chmura zarodników", layer="tokens", defaultTint="#c8d24a",
       tags=T("spores", "cloud", "poison", "gas", "zarodniki", "chmura", "trucizna", "gaz"))
def spore_cloud(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(tint_halo(100, 100, 96, steps=7, op=0.06))
    puffs = []
    for _ in range(14):
        a, q = rng.uniform(0, 6.283), 52 * math.sqrt(rng.random())
        puffs.append(blob(100 + math.cos(a) * q, 100 + math.sin(a) * q, rng.uniform(22, 36), rng.uniform(18, 30), 10, 0.25, rng,
                          rot=rng.uniform(0, 6.3)))
    s.add(path("".join(puffs[:7]), fill="currentColor", fill_opacity="0.16"))
    s.add(path("".join(puffs[7:]), fill="currentColor", fill_opacity="0.14", transform="translate(-3 -3)"))
    s.add(path("".join(puffs[::3]), fill="#fff", fill_opacity="0.08", transform="translate(-6 -7)"))
    # swirls
    sw = []
    for _ in range(9):
        x, y, r = rng.uniform(50, 150), rng.uniform(50, 150), rng.uniform(8, 18)
        a = rng.uniform(0, 6.283)
        sw.append(f"M{f(x + math.cos(a) * r)} {f(y + math.sin(a) * r)}A{f(r)} {f(r)} 0 0 1 {f(x + math.cos(a + 2.2) * r)} {f(y + math.sin(a + 2.2) * r)}")
    s.add(path("".join(sw), fill="none", stroke="currentColor", stroke_opacity="0.55", stroke_width="1.2", stroke_linecap="round"))
    s.add(path("".join(sw), fill="none", stroke="#fff", stroke_opacity="0.25", stroke_width="0.6", stroke_linecap="round", transform="translate(-0.8 -0.8)"))
    s.add(specks(100, 100, 82, rng, 90, "currentColor", 0.4, 1.1, 0.9))
    s.add(specks(100, 100, 70, rng, 40, "#ffffff", 0.3, 0.7, 0.6))
    return s.render()
