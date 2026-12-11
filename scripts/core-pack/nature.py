"""Nature items of the basic + extended packs (trees, bushes, grass, pine, dead tree, mushrooms, log, boulders, cactus)."""
import math

from clib import (BARK, INK, LEAF, LEAF_INK, MOSS, PINE, STONE, boulder, blades_d, canopy, conifer, leaves, lerp, tuft)
from lib import P, Svg, blob, circle, circle_d, ellipse, f, f2, g, line, path, rect, shade, shadow, smooth, vary
from reg import asset


def branch_path(x0, y0, a, L, w, rng, depth, out, twig=0.0):
    """Recursive branch skeleton (top-down) -> list of (d, width)."""
    pts = [(x0, y0)]
    x, y = x0, y0
    seg = 4
    for i in range(seg):
        a += rng.uniform(-0.28, 0.28)
        x += math.cos(a) * L / seg
        y += math.sin(a) * L / seg
        pts.append((x, y))
    out.append((smooth(pts, close=False), w))
    if depth > 0:
        n = 2 if depth > 1 else rng.choice([2, 3])
        for k in range(n):
            na = a + rng.uniform(0.35, 0.8) * (1 if k % 2 == 0 else -1)
            branch_path(x, y, na, L * rng.uniform(0.55, 0.72), w * 0.62, rng, depth - 1, out)
        # a side branch from the middle of this one
        mx, my = pts[2]
        if rng.random() < 0.7:
            branch_path(mx, my, a + rng.choice([-1, 1]) * rng.uniform(0.6, 1.1), L * 0.5, w * 0.55, rng, depth - 1, out)


def draw_branches(skel, bark=BARK, ink=INK, sh=(3, 4)):
    parts = []
    shd = g([path(d, stroke="#000", stroke_width=f2(w), fill="none") for d, w in skel], stroke_linecap="round", stroke_linejoin="round",
            opacity="0.35", transform=f"translate({sh[0]} {sh[1]})")
    parts.append(shd)
    parts.append(g([path(d, stroke=ink, stroke_width=f2(w + 1.4), fill="none") for d, w in skel], stroke_linecap="round", stroke_linejoin="round"))
    parts.append(g([path(d, stroke=bark, stroke_width=f2(w), fill="none") for d, w in skel], stroke_linecap="round", stroke_linejoin="round"))
    parts.append(g([path(d, stroke=shade(bark, 0.22), stroke_width=f2(max(0.4, w * 0.3)), fill="none") for d, w in skel if w > 1.2],
                   stroke_linecap="round", stroke_linejoin="round", transform="translate(-0.5 -0.5)", opacity="0.8"))
    parts.append(g([path(d, stroke=shade(bark, -0.25), stroke_width=f2(max(0.3, w * 0.15)), fill="none") for d, w in skel if w > 3],
                   stroke_linecap="round", transform="translate(0.6 0.6)", opacity="0.6"))
    return g(parts)


@asset("tree", "basic", "nature", [2, 2], "Tree", "Drzewo")
def tree(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    # a few branches peek out under the crown
    sk = []
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
        branch_path(100, 100, a, 62, 5, rng, 1, sk)
    s.add(draw_branches(sk))
    s.add(canopy(s, 97, 97, 80, rng, lobes=13))
    return s.render()


@asset("bush", "basic", "nature", [1, 1], "Bush", "Krzak")
def bush(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    pal = ("#1f3d16", "#356625", "#5c9536", "#9cc65a")
    s.add(canopy(s, 48, 48, 41, rng, pal=pal, lobes=9, detail=1.4, flowers="#e8d9f0"))
    return s.render()


@asset("grass-tuft", "basic", "nature", [1, 1], "Grass tuft", "Kępa trawy")
def grass_tuft(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ellipse(52, 56, 34, 26, fill="#000", fill_opacity="0.12"))
    for (x, y, sz, n) in ((28, 66, 30, 50), (72, 68, 32, 50), (62, 30, 28, 40), (30, 32, 26, 36), (50, 50, 44, 100)):
        s.add(tuft(x, y, sz, rng, n=n))
    # a few seed heads and little flowers
    heads = []
    for _ in range(7):
        a = rng.uniform(0, 6.3)
        r = rng.uniform(14, 34)
        heads.append(circle_d(50 + math.cos(a) * r, 52 + math.sin(a) * r, rng.uniform(1.1, 1.8)))
    s.add(path("".join(heads), fill="#e9d98a", stroke="#7a6a2a", stroke_width="0.35"))
    fl = []
    for _ in range(4):
        x, y = rng.uniform(25, 75), rng.uniform(28, 75)
        for k in range(5):
            a = 2 * math.pi * k / 5
            fl.append(circle_d(x + math.cos(a) * 1.4, y + math.sin(a) * 1.4, 1.0))
    s.add(path("".join(fl), fill="#f3f0ff", stroke="#8c86a8", stroke_width="0.25"))
    return s.render()


@asset("p-pine", "extended", "nature", [2, 2], "Pine tree", "Sosna")
def pine(seed):
    s = Svg(200, 200, seed)
    s.add(conifer(s, 96, 96, 84, s.rng))
    return s.render()


@asset("p-deadtree", "extended", "nature", [2, 2], "Dead tree", "Martwe drzewo")
def deadtree(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    bark = "#5a4636"
    sk = []
    for k in range(6):
        a = 2 * math.pi * k / 6 + rng.uniform(-0.35, 0.35)
        branch_path(100, 100, a, rng.uniform(44, 58), 7.5, rng, 2, sk)
    # root flare
    roots = []
    for k in range(7):
        a = 2 * math.pi * k / 7 + rng.uniform(-0.2, 0.2)
        branch_path(100, 100, a, rng.uniform(14, 22), 9, rng, 0, roots)
    s.add(draw_branches(roots + sk, bark=bark, sh=(5, 7)))
    # trunk top: broken stump with rings
    s.add(circle(100, 100, 13, fill="#2a1d12", stroke=INK, stroke_width="1.4"))
    s.add(circle(100, 100, 10.5, fill=s.rg([(0, "#b3926a"), (1, "#7a5c3c")], cx=0.4, cy=0.38, r=0.7)))
    s.add(path("".join(circle_d(100 + rng.uniform(-0.6, 0.6), 100 + rng.uniform(-0.6, 0.6), r) for r in (3, 5.5, 8)),
               fill="none", stroke="#5a4028", stroke_width="0.5", stroke_opacity="0.7"))
    s.add(path("M100 100l7 -6M100 100l-4 8", stroke="#2a1d12", stroke_width="0.9", stroke_linecap="round"))
    # dead leaves and a crow-sized hole
    s.add(leaves(100, 100, 80, rng, 40, ["#6b4a28", "#8a6232", "#4a3520"], L=(2.5, 4.5)))
    return s.render()


@asset("p-mushrooms", "extended", "nature", [1, 1], "Mushrooms", "Grzyby")
def mushrooms(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    # mossy ground patch
    gd = blob(50, 54, 40, 34, 11, 0.18, rng)
    s.add(path(gd, fill="#3d4f22", fill_opacity="0.55"))
    s.add(leaves(50, 54, 36, rng, 90, ["#5d7a2e", "#3f5a1e", "#7f9a3a"], L=(1.2, 2.6)))
    caps = [(38, 40, 15, "#b8321f"), (64, 50, 12, "#c23c22"), (44, 68, 10, "#a92c1c"), (70, 72, 7, "#c94a2a"), (26, 62, 6, "#b8321f"),
            (58, 28, 6, "#c23c22")]
    for x, y, r, col in sorted(caps, key=lambda c: c[1]):
        s.add(ellipse(x + r * 0.25, y + r * 0.35, r * 1.05, r * 0.95, fill="#000", fill_opacity="0.35"))
        s.add(circle(x, y, r, fill=s.rg([(0, shade(col, 0.25)), (0.6, col), (1, shade(col, -0.25))], cx=0.36, cy=0.32, r=0.75),
                     stroke="#3a0d06", stroke_width="0.9"))
        dots = []
        for _ in range(int(r * 0.7)):
            a, rr = rng.uniform(0, 6.3), r * math.sqrt(rng.uniform(0.05, 0.7))
            dots.append(circle_d(x + math.cos(a) * rr, y + math.sin(a) * rr, rng.uniform(0.5, 1.2) * r / 10))
        s.add(path("".join(dots), fill="#fbf2df", stroke="#c9b79a", stroke_width="0.2"))
        s.add(ellipse(x - r * 0.35, y - r * 0.4, r * 0.35, r * 0.2, fill="#fff", fill_opacity="0.35"))
    return s.render()


@asset("p-log", "extended", "nature", [2, 0.6], "Fallen log", "Kłoda")
def log(seed):
    s = Svg(200, 60, seed)
    rng = s.rng
    x0, x1, cy, r = 14, 178, 30, 19
    body = f"M{x0} {cy - r}C{x0 + 50} {cy - r - 2} {x1 - 50} {cy - r + 1} {x1} {cy - r + 1}L{x1} {cy + r - 1}C{x1 - 50} {cy + r} {x0 + 50} {cy + r + 1} {x0} {cy + r}Z"
    s.add(shadow(body, 4, 6, 0.45, soft=3))
    s.add(path(body, fill=s.lg([(0, "#8a6a4a"), (0.35, "#6e5036"), (0.75, "#4e3826"), (1, "#30221a")], 0, 0, 0, 1), stroke=INK, stroke_width="1.3"))
    # bark ridges along the log
    rid = []
    for i in range(16):
        y = cy - r + 3 + i * (2 * r - 6) / 15 + rng.uniform(-0.6, 0.6)
        xa = x0 + rng.uniform(4, 40)
        xb = x1 - rng.uniform(4, 40)
        pts = [(xa + (xb - xa) * t / 6, y + rng.uniform(-0.8, 0.8)) for t in range(7)]
        rid.append(smooth(pts, close=False))
    s.add(path("".join(rid), fill="none", stroke="#2a1d14", stroke_width="0.8", stroke_opacity="0.6", stroke_linecap="round"))
    s.add(path("".join(rid[:5]), fill="none", stroke="#c2a27a", stroke_width="0.5", stroke_opacity="0.4", transform="translate(0 -0.8)"))
    # broken branch stubs
    for bx, side in ((70, -1), (128, 1)):
        by = cy + side * (r - 2)
        d = f"M{bx - 3} {by}L{bx - 1} {by + side * 11}L{bx + 4} {by + side * 10}L{bx + 4} {by}Z"
        s.add(path(d, fill="#5a4230", stroke=INK, stroke_width="0.9"))
    # moss on top
    ms = "".join(blob(rng.uniform(40, 150), cy - r * 0.45 + rng.uniform(-3, 3), rng.uniform(6, 12), rng.uniform(2.5, 4), 7, 0.35, rng)
                 for _ in range(4))
    s.add(path(ms, fill=MOSS[1], fill_opacity="0.9"))
    s.add(leaves(95, cy - r * 0.5, 55, rng, 60, [MOSS[2], MOSS[0], "#a4c05a"], L=(0.8, 1.6)))
    # cut end with rings
    s.add(ellipse(x1, cy, 7, r - 1, fill="#c4a174", stroke=INK, stroke_width="1.2"))
    s.add(path("".join(ellipse_ring(x1, cy, 7 * k, (r - 1) * k) for k in (0.3, 0.55, 0.8)), fill="none", stroke="#7a5a36", stroke_width="0.45"))
    s.add(ellipse(x0, cy, 5, r, fill="#3a2a1c", stroke=INK, stroke_width="1.2"))
    s.add(path(f"M{x1} {cy}l3 -6M{x1} {cy}l-2 9", stroke="#5a3e22", stroke_width="0.6"))
    return s.render()


def ellipse_ring(cx, cy, rx, ry):
    return f"M{f(cx - rx)} {f(cy)}a{f2(rx)} {f2(ry)} 0 1 0 {f2(2 * rx)} 0a{f2(rx)} {f2(ry)} 0 1 0 {f2(-2 * rx)} 0Z"


@asset("p-boulders", "extended", "nature", [2, 2], "Boulders", "Głazy", layer="terrain")
def boulders(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    # ground contact grit
    s.add(path(blob(100, 108, 86, 74, 12, 0.2, rng), fill="#3b352c", fill_opacity="0.25"))
    for x, y, rx, ry, m in sorted([(78, 78, 50, 42, 0.9), (138, 118, 40, 34, 0.6), (72, 146, 30, 24, 0.5), (150, 58, 22, 18, 0.3),
                                   (114, 168, 16, 13, 0)], key=lambda b: b[1]):
        s.add(boulder(s, x, y, rx, ry, rng, base=vary(STONE, rng, l=0.04), moss=m, cracks=2))
    # small stones and grass at the base
    from clib import pebbles
    s.add(pebbles(s, 20, 30, 160, 150, 12, rng))
    for _ in range(5):
        s.add(tuft(rng.uniform(30, 170), rng.uniform(40, 180), rng.uniform(7, 11), rng, n=10))
    return s.render()


@asset("p-cactus", "extended", "nature", [1, 1], "Cactus", "Kaktus")
def cactus(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    # sand mound
    s.add(path(blob(50, 54, 40, 34, 10, 0.12, rng), fill="#c9a56a", fill_opacity="0.45"))
    col = ("#1f4a2a", "#2f6b3a", "#4f9a54", "#9ad27a")

    def barrel(cx, cy, r, ribs):
        out = [circle(cx + r * 0.2, cy + r * 0.28, r * 1.02, fill="#000", fill_opacity="0.38")]
        pts = []
        for i in range(ribs * 2):
            a = math.pi * i / ribs
            rr = r * (1 if i % 2 == 0 else 0.9)
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        d = smooth(pts)
        out.append(path(d, fill=s.rg([(0, col[3]), (0.35, col[2]), (0.8, col[1]), (1, col[0])], cx=0.38, cy=0.34, r=0.72),
                        stroke="#0f2414", stroke_width="1"))
        rib = "".join(f"M{f(cx)} {f(cy)}L{f(cx + math.cos(math.pi * (2 * i + 1) / ribs) * r * 0.9)} "
                      f"{f(cy + math.sin(math.pi * (2 * i + 1) / ribs) * r * 0.9)}" for i in range(ribs))
        out.append(path(rib, stroke="#173a20", stroke_width="0.8", stroke_opacity="0.7"))
        sp = []
        for i in range(ribs):
            a = 2 * math.pi * i / ribs
            for k in (0.45, 0.75, 0.98):
                x, y = cx + math.cos(a) * r * k, cy + math.sin(a) * r * k
                for j in range(3):
                    b = rng.uniform(0, 6.3)
                    sp.append(f"M{f(x)} {f(y)}l{f(math.cos(b) * 2.2)} {f(math.sin(b) * 2.2)}")
        out.append(path("".join(sp), stroke="#f4ecd0", stroke_width="0.35"))
        return out

    s.add(*barrel(56, 58, 22, 10))
    s.add(*barrel(30, 38, 13, 8))
    s.add(*barrel(72, 30, 10, 8))
    # flowers on top
    for cx, cy, r in ((56, 58, 5), (30, 38, 3.5)):
        pet = "".join(blob(cx + math.cos(a) * r * 0.7, cy + math.sin(a) * r * 0.7, r * 0.6, r * 0.35, 6, 0.1, rng, rot=a)
                      for a in [2 * math.pi * k / 6 for k in range(6)])
        s.add(path(pet, fill="#ff6fa8", stroke="#8a1f4a", stroke_width="0.4"))
        s.add(circle(cx, cy, r * 0.35, fill="#ffe36a"))
    return s.render()
