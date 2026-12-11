"""Castle group (c-): lights (wall torch, standing torch, fire basket, lantern post) and heraldry (tintable banners,
standard, bunting, pavilion tent). Tintable pieces paint their cloth with currentColor."""
import math

from clib import INK, cached
from hlib import embers, glow, iron_bar, iron_curve, rivets
from klib import (CANVAS, G, IRON, IRON_D, IRON_L, ROPE, WOOD, beam, log_end, rope_line, stake_top)
from lib import (P, Svg, blob, circle, circle_d, ellipse, f, f2, flame, g, grain, line, mix, path, rect, rect_d, shade, shadow, smooth,
                 speckle, vary)
from reg import asset

T = ["castle", "zamek"]
GOLD = "#e0b84a"
GOLD_D = "#7a5a12"


def tags(*t):
    return T + list(t)


def torch_head(s, cx, cy, r, rng):
    """Pitch-soaked torch head burning (flame + glow)."""
    return g([circle(cx, cy, r * 1.1, fill="#1a0e08", stroke="#3a2010", stroke_width="0.6"),
              path("".join(f"M{f(cx - r)} {f(cy + k)}h{f(2 * r)}" for k in (-r * 0.4, 0, r * 0.4)), stroke="#5a4020", stroke_width="0.6"),
              flame(cx, cy - r * 0.2, r * 0.95, rng, s),
              embers(s, cx - r * 2.4, cy - r * 3, r * 4.8, r * 4.8, 6, rng, rmax=0.6)])


def tower_charge(cx, cy, k, fill=GOLD, ink=GOLD_D):
    """A simple heraldic tower (castle charge) centred at (cx, cy), unit size k (~1 = 20 units tall)."""
    pts = [(-7, 10), (-7, -3), (-9, -3), (-9, -10), (-6, -10), (-6, -7), (-3, -7), (-3, -10), (3, -10), (3, -7), (6, -7), (6, -10), (9, -10),
           (9, -3), (7, -3), (7, 10)]
    d = P([(cx + x * k, cy + y * k) for x, y in pts])
    door = f"M{f(cx - 2.4 * k)} {f(cy + 10 * k)}v{f(-4.5 * k)}a{f(2.4 * k)} {f(2.4 * k)} 0 0 1 {f(4.8 * k)} 0v{f(4.5 * k)}Z"
    return g([path(d, fill="#000", fill_opacity="0.25", transform=f"translate({f2(0.6 * k)} {f2(0.8 * k)})"),
              path(d, fill=fill, stroke=ink, stroke_width=f2(0.6 * k)),
              path(door, fill=ink),
              rect(cx - 1 * k, cy - 1.5 * k, 2 * k, 3 * k, fill=ink)])


# ------------------------------------------------------------------ lights


@asset("c-torch-wall", G, "dungeon", [0.5, 0.5], "Wall torch (bracket)", "Pochodnia w uchwycie",
       tags=tags("torch", "light", "fire", "pochodnia", "światło", "ogień"))
def torch_wall(seed):
    """Bracket fixed to the top edge, torch angled out into the room."""
    s = Svg(50, 50, seed)
    rng = s.rng
    s.add(glow(s, 27, 30, 25, "#ff9a3a", 0.5, "#ffd36b"))
    s.add(rect(14, 0, 22, 5, rx=1, fill=IRON, stroke=IRON_D, stroke_width="0.7"))
    s.add(rivets([(18, 2.5), (32, 2.5)], r=0.9))
    s.add(iron_curve("M25 4C25 10 22 12 20 16M25 4C25 10 28 12 30 16", w=1.6))
    s.add(circle(25, 18, 4.6, fill="none", stroke=IRON_D, stroke_width="2.4"))
    s.add(circle(25, 18, 4.6, fill="none", stroke=IRON_L, stroke_width="0.6", stroke_opacity="0.6"))
    s.add(beam(s, 25, 10, 26.5, 30, 3.6, rng, base="#6a4628"))
    s.add(torch_head(s, 26.8, 31, 4.6, rng))
    return s.render()


@asset("c-torch-standing", G, "dungeon", [0.5, 0.5], "Standing torch", "Pochodnia na stojaku",
       tags=tags("torch", "light", "fire", "tripod", "pochodnia", "światło", "stojak"))
def torch_standing(seed):
    s = Svg(50, 50, seed)
    rng = s.rng
    s.add(glow(s, 25, 25, 25, "#ff9a3a", 0.5, "#ffd36b"))
    for a in (math.pi * 0.5, math.pi * 1.17, math.pi * 1.83):
        x, y = 25 + math.cos(a) * 20, 25 + math.sin(a) * 20
        s.add(iron_bar(25, 25, x, y, w=2.2))
        s.add(circle(x, y, 1.8, fill=IRON, stroke=IRON_D, stroke_width="0.5"))
    s.add(circle(25.6, 26, 8.5, fill="#000", fill_opacity="0.4"))
    s.add(circle(25, 25, 8, fill=s.rg([(0, "#8d8f9a"), (0.6, IRON), (1, IRON_D)], cx=0.36, cy=0.33, r=0.7), stroke=IRON_D, stroke_width="0.7"))
    s.add(path("".join(f"M{f(25 + math.cos(a) * 6)} {f(25 + math.sin(a) * 6)}L{f(25 + math.cos(a) * 9.5)} {f(25 + math.sin(a) * 9.5)}"
                       for a in [k * math.pi / 4 for k in range(8)]), stroke=IRON_D, stroke_width="1.4", stroke_linecap="round"))
    s.add(torch_head(s, 25, 25, 5.4, rng))
    return s.render()


@asset("c-fire-basket", G, "dungeon", [1, 1], "Fire basket (cresset)", "Kosz ogniowy na słupie",
       tags=tags("fire", "light", "brazier", "cresset", "ogień", "światło", "kosz"))
def fire_basket(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(glow(s, 50, 50, 50, "#ff8a2a", 0.45, "#ffd36b"))
    s.add(circle(56, 57, 28, fill="#000", fill_opacity="0.4"))
    s.add(circle(50, 50, 26, fill="#1a0e08"))
    # burning logs criss-crossed in the cage
    for a in (0.3, 1.2, 2.3, 3.0, 4.1, 5.2):
        x0, y0 = 50 + math.cos(a) * 22, 50 + math.sin(a) * 22
        x1, y1 = 50 + math.cos(a + 2.6) * 18, 50 + math.sin(a + 2.6) * 18
        s.add(beam(s, x0, y0, x1, y1, 6, rng, base="#3a2010", sh=False))
        s.add(line(x0, y0, x1, y1, stroke="#ff7a1a", stroke_width="1", stroke_opacity="0.7", stroke_dasharray="3 4"))
    s.add(flame(50, 48, 17, rng, s))
    s.add(flame(40, 56, 8, rng, s))
    s.add(flame(60, 42, 7, rng, s))
    # iron strap cage: rim + ribs + bottom ring
    for k in range(10):
        a = k * math.pi / 5
        s.add(iron_bar(50 + math.cos(a) * 12, 50 + math.sin(a) * 12, 50 + math.cos(a) * 28, 50 + math.sin(a) * 28, w=1.8))
    s.add(circle(50, 50, 28, fill="none", stroke=IRON_D, stroke_width="4.6"))
    s.add(circle(50, 50, 28, fill="none", stroke=IRON, stroke_width="3"))
    s.add(path("M24 44a27 27 0 0 1 18 -20", fill="none", stroke=IRON_L, stroke_width="0.9", stroke_opacity="0.6"))
    s.add(rivets([(50 + math.cos(k * math.pi / 5) * 28, 50 + math.sin(k * math.pi / 5) * 28) for k in range(10)], r=1.3))
    s.add(embers(s, 8, 4, 84, 84, 22, rng, rmax=1.0))
    return s.render()


@asset("c-lantern-post", G, "dungeon", [0.5, 0.5], "Lantern post", "Latarnia na słupie",
       tags=tags("lantern", "light", "lamp", "post", "latarnia", "światło", "lampa"))
def lantern_post(seed):
    s = Svg(50, 50, seed)
    rng = s.rng
    s.add(glow(s, 31, 31, 19, "#ffc46a", 0.5, "#fff0c0"))
    s.add(log_end(s, 16, 16, 7, rng, bark="#3a2614", wood="#7a5636"))
    s.add(iron_curve("M18 18C24 18 28 22 30 27", w=1.8))
    sq = rect_d(24.5, 25, 13, 13, 1.6)
    s.add(path(sq, fill="#000", fill_opacity="0.4", transform="translate(1.6 2)"))
    s.add(path(sq, fill=s.rg([(0, "#fffbe0"), (0.5, "#ffd36b"), (1, "#c07a1a")], cx=0.45, cy=0.45, r=0.6), stroke=IRON_D, stroke_width="1.4"))
    s.add(path("M31 25v13M24.5 31.5h13", stroke=IRON_D, stroke_width="1"))
    s.add(path(rect_d(27.5, 28, 7, 7, 1), fill=IRON, stroke=IRON_D, stroke_width="0.6"))
    s.add(circle(31, 31.5, 1.6, fill=IRON_L))
    return s.render()


# ------------------------------------------------------------------ heraldry (tintable)


@asset("c-banner-pole", G, "structures", [1, 1], "Banner on a pole", "Sztandar na maszcie",
       tags=tags("banner", "flag", "heraldry", "sztandar", "flaga", "chorągiew", "heraldyka"), defaultTint="#9a1c1c")
def banner_pole(seed):
    """Seen from above: the pole top with a swallow-tailed flag streaming in the wind (its shadow falls far below)."""
    s = Svg(100, 100, seed)
    flag = ("M22 30C34 24 46 32 58 26S78 22 92 28L80 40L94 52C80 47 68 52 56 50S36 48 22 52Z")
    s.add(path(flag, fill="#000", fill_opacity="0.3", transform="translate(6 14)"))
    s.add(path(flag, fill="currentColor", stroke="#1a0a06", stroke_width="1"))
    s.add(path(flag, fill=s.lg([(0, "#fff", 0.2), (0.2, "#000", 0.15), (0.38, "#fff", 0.12), (0.58, "#000", 0.22), (0.78, "#fff", 0.1),
                                (1, "#000", 0.25)], 22, 0, 94, 0, user=True)))
    s.add(path("M24 34C36 28 46 36 58 30S78 26 88 32M24 48C36 44 46 52 56 46S72 48 86 48", fill="none", stroke=GOLD, stroke_width="1.4",
               stroke_opacity="0.9"))
    s.add(tower_charge(46, 40, 0.75))
    s.add(circle(22, 41, 4.6, fill="#000", fill_opacity="0.4", transform="translate(1.4 2)"))
    s.add(circle(22, 41, 4.6, fill=s.rg([(0, "#fff1b8"), (0.5, GOLD), (1, GOLD_D)], cx=0.38, cy=0.35, r=0.7), stroke=INK, stroke_width="0.8"))
    s.add(path("M21 26V56", stroke="#2a1a0e", stroke_width="2.4", stroke_linecap="round"))
    s.add(path("M21 26V56", stroke="#a07848", stroke_width="1.4", stroke_linecap="round"))
    s.add(circle(22, 41, 2.6, fill=GOLD, stroke=GOLD_D, stroke_width="0.5"))
    return s.render()


@asset("c-banner-hanging", G, "structures", [1, 2], "Hanging banner", "Wiszący proporzec",
       tags=tags("banner", "heraldry", "tapestry", "proporzec", "chorągiew", "heraldyka", "gobelin"), defaultTint="#1f3f86")
def banner_hanging(seed):
    """A long heraldic banner on a crossbar rod (hang it over a wall or a hall pillar)."""
    s = Svg(100, 200, seed)
    rng = s.rng
    cloth = "M20 14H80V160L50 192L20 160Z"
    s.add(path(cloth, fill="#000", fill_opacity="0.35", transform="translate(3 4)"))
    s.add(path(cloth, fill="currentColor", stroke="#140a06", stroke_width="1.2"))
    s.add(path(cloth, fill=s.lg([(0, "#000", 0.3), (0.12, "#fff", 0.14), (0.3, "#000", 0.16), (0.5, "#fff", 0.1), (0.7, "#000", 0.18),
                                 (0.88, "#fff", 0.12), (1, "#000", 0.32)], 20, 0, 80, 0, user=True)))
    s.add(path(cloth, fill=s.lg([(0, "#000", 0.25), (0.2, "#000", 0), (1, "#000", 0.2)], 0, 14, 0, 192, user=True)))
    s.add(path("M25 18H75V158L50 185L25 158Z", fill="none", stroke=GOLD, stroke_width="2"))
    s.add(path("M25 18H75V158L50 185L25 158Z", fill="none", stroke=GOLD_D, stroke_width="0.5", transform="translate(0.8 0.8)"))
    # chevron + charge + small stars
    s.add(path("M25 122L50 102L75 122V132L50 112L25 132Z", fill=GOLD, stroke=GOLD_D, stroke_width="0.6"))
    s.add(tower_charge(50, 66, 1.45))
    for x, y in ((50, 148), (36, 36), (64, 36)):
        st = P([(x + math.cos(-math.pi / 2 + k * math.pi / 5) * (4 if k % 2 == 0 else 1.7),
                 y + math.sin(-math.pi / 2 + k * math.pi / 5) * (4 if k % 2 == 0 else 1.7)) for k in range(10)])
        s.add(path(st, fill=GOLD, stroke=GOLD_D, stroke_width="0.4"))
    # fringe + tassel at the point
    s.add(path("".join(f"M{f(20 + k * 3)} {f(160 + k * 3.2)}l0.6 3" for k in range(10)) + "".join(f"M{f(80 - k * 3)} {f(160 + k * 3.2)}l-0.6 3" for k in range(10)),
               stroke=GOLD, stroke_width="1"))
    s.add(path("M50 192l-3 6h6Z", fill=GOLD, stroke=GOLD_D, stroke_width="0.5"))
    # crossbar rod with finials and hanging cord
    s.add(path("M30 12L50 2L70 12", fill="none", stroke="#c8a858", stroke_width="1.2"))
    s.add(rect(12, 9, 76, 6, rx=3, fill=s.lg([(0, "#c89a68"), (1, "#5a3a20")], 0, 0, 0, 1), stroke=INK, stroke_width="0.8"))
    for x in (10, 90):
        s.add(circle(x, 12, 4, fill=s.rg([(0, "#fff1b8"), (0.5, GOLD), (1, GOLD_D)], cx=0.38, cy=0.35, r=0.7), stroke=INK, stroke_width="0.7"))
    return s.render()


@asset("c-banner-standard", G, "structures", [1, 1], "War standard", "Proporzec bojowy",
       tags=tags("banner", "standard", "flag", "army", "heraldry", "sztandar", "proporzec", "wojsko", "heraldyka"),
       defaultTint="#2f6a2a")
def banner_standard(seed):
    """Crossbar standard with a square, tasselled flag and a gilt finial."""
    s = Svg(100, 100, seed)
    flag = "M24 22H76V70C68 76 60 72 50 80C40 72 32 76 24 70Z"
    s.add(path(flag, fill="#000", fill_opacity="0.3", transform="translate(6 10)"))
    s.add(path(flag, fill="currentColor", stroke="#140a06", stroke_width="1"))
    s.add(path(flag, fill=s.lg([(0, "#000", 0.28), (0.18, "#fff", 0.14), (0.4, "#000", 0.14), (0.6, "#fff", 0.1), (0.82, "#000", 0.16),
                                (1, "#000", 0.3)], 24, 0, 76, 0, user=True)))
    # quartered field: two quarters in gold-ish overlay
    s.add(path("M50 22H76V48H50Z M24 48H50V76C44 74 36 73 30 72L24 70Z", fill=GOLD, fill_opacity="0.75"))
    s.add(path("M50 22V78M24 48H76", stroke="#140a06", stroke_width="0.6", stroke_opacity="0.6"))
    s.add(tower_charge(37, 35, 0.6))
    s.add(tower_charge(63, 61, 0.6, fill="currentColor", ink="#140a06"))
    s.add(path(flag, fill="none", stroke=GOLD, stroke_width="1.4"))
    for x in (24, 37, 50, 63, 76):
        y = 70 if x in (24, 76) else (74 if x in (37, 63) else 80)
        s.add(path(f"M{x} {y}v7", stroke=GOLD_D, stroke_width="1"))
        s.add(path(f"M{x - 1.6} {y + 6}h3.2l-0.6 4h-2Z", fill=GOLD, stroke=GOLD_D, stroke_width="0.4"))
    s.add(rect(16, 18, 68, 5, rx=2.5, fill=s.lg([(0, "#c89a68"), (1, "#5a3a20")], 0, 0, 0, 1), stroke=INK, stroke_width="0.8"))
    s.add(circle(50, 20, 5, fill="#000", fill_opacity="0.4", transform="translate(1.5 2)"))
    s.add(circle(50, 20, 5, fill=s.rg([(0, "#fff1b8"), (0.5, GOLD), (1, GOLD_D)], cx=0.38, cy=0.35, r=0.7), stroke=INK, stroke_width="0.8"))
    s.add(path("M50 14l3 6 -3 6 -3 -6Z", fill="#d8dce4", stroke="#3a3c44", stroke_width="0.6"))
    return s.render()


@asset("c-bunting", G, "structures", [3, 0.5], "Pennant bunting", "Girlanda proporczyków",
       tags=tags("bunting", "pennants", "festival", "tournament", "girlanda", "proporczyki", "festyn", "turniej"),
       defaultTint="#b01e1e")
def bunting(seed):
    s = Svg(300, 50, seed)
    rng = s.rng
    rope = "M0 10Q75 26 150 12T300 10"

    def ry(x):
        # approximate the rope curve (two quadratic halves)
        if x <= 150:
            t = x / 150
            return (1 - t) ** 2 * 10 + 2 * (1 - t) * t * 26 + t * t * 12
        t = (x - 150) / 150
        return (1 - t) ** 2 * 12 + 2 * (1 - t) * t * (-2) + t * t * 10

    s.add(path(rope, fill="none", stroke="#000", stroke_opacity="0.25", stroke_width="1.2", transform="translate(4 8)"))
    tri_a, tri_b, shades = [], [], []
    for i, x in enumerate(range(8, 300, 16)):
        y0 = ry(x - 6)
        y1 = ry(x + 6)
        tip = (x + rng.uniform(-1.5, 1.5), (y0 + y1) / 2 + 18 + rng.uniform(-2, 2))
        d = P([(x - 6, y0), (x + 6, y1), tip])
        (tri_a if i % 2 == 0 else tri_b).append(d)
        shades.append(P([(x, (y0 + y1) / 2), (x + 6, y1), tip]))
    s.add(path("".join(tri_a + tri_b), fill="#000", fill_opacity="0.25", transform="translate(4 8)"))
    s.add(path("".join(tri_a), fill="currentColor", stroke="#1a0a06", stroke_width="0.6", stroke_linejoin="round"))
    s.add(path("".join(tri_b), fill="#efe4c8", stroke="#5a4a30", stroke_width="0.6", stroke_linejoin="round"))
    s.add(path("".join(shades), fill="#000", fill_opacity="0.18"))
    s.add(rope_line(rope, w=1.2))
    return s.render()


@asset("c-pavilion", G, "structures", [3, 3], "Striped pavilion tent", "Pasiasty namiot rycerski",
       tags=tags("tent", "pavilion", "tournament", "camp", "namiot", "pawilon", "turniej", "obóz"), defaultTint="#a01c1c")
def pavilion(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    cx = cy = 150
    R = 104
    # guy ropes + stakes
    for k in range(12):
        a = k * math.pi / 6 + math.pi / 12
        x0, y0 = cx + math.cos(a) * (R + 10), cy + math.sin(a) * (R + 10)
        x1, y1 = cx + math.cos(a) * 140, cy + math.sin(a) * 140
        s.add(line(x0 + 2, y0 + 3, x1 + 2, y1 + 3, stroke="#000", stroke_opacity="0.25", stroke_width="1"))
        s.add(line(x0, y0, x1, y1, stroke="#c8b488", stroke_width="0.9"))
        s.add(stake_top(s, x1, y1, 3.2, rng))
    s.add(circle(cx + 12, cy + 15, R + 10, fill="#000", fill_opacity="0.35"))
    # scalloped valance (alternating cloth / cream) under the roof edge
    n = 24
    val_a, val_b = [], []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        d = (f"M{f(cx + math.cos(a0) * R)} {f(cy + math.sin(a0) * R)}L{f(cx + math.cos(a1) * R)} {f(cy + math.sin(a1) * R)}"
             f"Q{f(cx + math.cos(am) * (R + 20))} {f(cy + math.sin(am) * (R + 20))} {f(cx + math.cos(a0) * R)} {f(cy + math.sin(a0) * R)}Z")
        (val_a if i % 2 == 0 else val_b).append(d)
    s.add(path("".join(val_a), fill="currentColor", stroke="#1a0a06", stroke_width="0.8"))
    s.add(path("".join(val_b), fill="#efe4c8", stroke="#5a4a30", stroke_width="0.8"))
    s.add(path("".join(val_a + val_b), fill=s.rg([(0.8, "#000", 0.0), (1, "#000", 0.3)], cx=0.5, cy=0.5, r=0.5)))
    # conical roof: 16 alternating panels, lit top-left
    m = 16
    for i in range(m):
        a0, a1 = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m
        am = (a0 + a1) / 2
        lit = -(math.cos(am) + math.sin(am)) * 0.7071
        d = (f"M{cx} {cy}L{f(cx + math.cos(a0) * R)} {f(cy + math.sin(a0) * R)}A{R} {R} 0 0 1 {f(cx + math.cos(a1) * R)} {f(cy + math.sin(a1) * R)}Z")
        s.add(path(d, fill="currentColor" if i % 2 == 0 else "#efe4c8"))
        s.add(path(d, fill="#fff" if lit > 0 else "#000", fill_opacity=f2(abs(lit) * 0.22)))
        s.add(path(f"M{cx} {cy}L{f(cx + math.cos(a0) * R)} {f(cy + math.sin(a0) * R)}", stroke="#1a0a06", stroke_width="0.7", stroke_opacity="0.6"))
    s.add(circle(cx, cy, R, fill=s.rg([(0, "#fff", 0.1), (0.6, "#000", 0), (1, "#000", 0.2)], cx=0.42, cy=0.42, r=0.6)))
    s.add(circle(cx, cy, R, fill="none", stroke=GOLD, stroke_width="2.4"))
    s.add(circle(cx, cy, R, fill="none", stroke="#1a0a06", stroke_width="0.8"))
    # finial pennant
    s.add(path(f"M{cx} {cy}c10 -8 22 -4 34 -12l-6 12 8 8c-12 0 -22 -4 -36 -4Z", fill="#000", fill_opacity="0.3", transform="translate(5 7)"))
    s.add(path(f"M{cx} {cy}c10 -8 22 -4 34 -12l-6 12 8 8c-12 0 -22 -4 -36 -4Z", fill="currentColor", stroke="#1a0a06", stroke_width="0.8"))
    s.add(circle(cx, cy, 6, fill=s.rg([(0, "#fff1b8"), (0.5, GOLD), (1, GOLD_D)], cx=0.38, cy=0.35, r=0.7), stroke=INK, stroke_width="0.8"))
    return s.render()
