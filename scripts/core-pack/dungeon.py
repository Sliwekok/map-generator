"""Dungeon items: chest, pillar, stairs (basic); altar, bones, portal, sarcophagus, spike trap, trapdoor (extended)."""
import math

from clib import (GOLD, INK, IRONC, MOSS, STONE, ashlar, boulder, gold_grad, leaves, lerp, metal_band, pebbles, wood_grad)
from hlib import bone, chain, glow, rivet, rivets, skull, spike
from lib import (P, Svg, blob, circle, circle_d, ellipse, f, f2, flame, g, line, mix, path, planks, rect, rect_d, shade, shadow, smooth,
                 speckle, vary)
from reg import asset

STONE_W = "#9b958a"   # worked stone (altars, lids)


def iron_handle(cx, cy, w, h, horizontal=True):
    if horizontal:
        d = f"M{f(cx - w / 2)} {f(cy)}c0 {f(h)} {f(w)} {f(h)} {f(w)} 0"
    else:
        d = f"M{f(cx)} {f(cy - w / 2)}c{f(h)} 0 {f(h)} {f(w)} 0 {f(w)}"
    return g([path(d, fill="none", stroke="#000", stroke_opacity="0.4", stroke_width="2.6", transform="translate(0.8 1)"),
              path(d, fill="none", stroke="#15161a", stroke_width="2.6"),
              path(d, fill="none", stroke="#8a8c96", stroke_width="1.3")])


@asset("chest", "basic", "dungeon", [1, 0.7], "Chest", "Skrzynia")
def chest(seed):
    s = Svg(100, 70, seed)
    rng = s.rng
    x, y, w, h = 9, 8, 82, 54
    body = rect_d(x, y, w, h, 3)
    s.add(shadow(body, 3, 4, 0.5, soft=3))
    s.add(iron_handle(x - 1, y + h / 2, 14, -5, horizontal=False))
    s.add(iron_handle(x + w + 1, y + h / 2, 14, 5, horizontal=False))
    s.add(path(body, fill="#2a1a0e", stroke=INK, stroke_width="1.4"))
    # lid planks
    s.add(g(planks(s, x + 2, y + 2, w - 4, h - 4, 4, "#8a5a30", horizontal=True, nails=False, joints=False), clip_path=s.clip(rect_d(x + 2, y + 2, w - 4, h - 4, 2))))
    # domed lid shading (curved top: lit in the upper half)
    s.add(path(rect_d(x + 2, y + 2, w - 4, h - 4, 2), fill=s.lg([(0, "#fff", 0.18), (0.4, "#fff", 0.0), (0.7, "#000", 0.08), (1, "#000", 0.35)], 0, 0, 0, 1)))
    # iron frame
    s.add(path(rect_d(x, y, w, h, 3), fill="none", stroke=IRONC, stroke_width="3.4"))
    s.add(path(rect_d(x, y, w, h, 3), fill="none", stroke="#9a9ca6", stroke_width="0.8", stroke_opacity="0.6", transform="translate(-0.5 -0.5)"))
    for bx in (x + 18, x + w - 24):
        s.add(metal_band(bx, y, 6, h, horizontal=False))
    # corner caps
    for cx_, cy_ in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):
        d = P([(cx_, cy_), (cx_ + (8 if cx_ == x else -8), cy_), (cx_, cy_ + (8 if cy_ == y else -8))])
        s.add(path(d, fill="#5a5c66", stroke="#15161a", stroke_width="0.6"))
    s.add(rivets([(x + 3, y + 3), (x + w - 3, y + 3), (x + 3, y + h - 3), (x + w - 3, y + h - 3)], r=1.2))
    # lock plate + hasp
    lx, ly = x + w / 2, y + h - 8
    s.add(path(rect_d(lx - 8, ly - 9, 16, 15, 2), fill="#000", fill_opacity="0.4", transform="translate(1 1.2)"))
    s.add(path(rect_d(lx - 8, ly - 9, 16, 15, 2), fill=gold_grad(s), stroke="#5a3a06", stroke_width="0.8"))
    s.add(path(f"M{f(lx)} {f(ly - 4)}a2 2 0 1 1 0.01 0Zl-1.3 5h2.6Z", fill="#2a1a06"))
    s.add(rect(lx - 3, ly - 16, 6, 8, rx=1, fill="#6e7080", stroke="#15161a", stroke_width="0.6"))
    return s.render()


@asset("pillar", "basic", "dungeon", [1, 1], "Pillar", "Kolumna")
def pillar(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    # square plinth of cut stone
    s.add(shadow(rect_d(8, 8, 84, 84, 3), 4, 5, 0.45))
    s.add(path(rect_d(8, 8, 84, 84, 3), fill="#3a3732", stroke=INK, stroke_width="1.3"))
    for (x, y, w, h) in ((10, 10, 40, 40), (50, 10, 40, 40), (10, 50, 40, 40), (50, 50, 40, 40)):
        s.add(ashlar(s, x + 0.6, y + 0.6, w - 1.2, h - 1.2, rng, base=STONE_W, chip=0.6))
    # base torus, shaft and capital: concentric rings shaded like cylinders
    cx = cy = 50
    s.add(circle(cx + 3, cy + 4, 36, fill="#000", fill_opacity="0.4"))
    for r, base in ((36, "#8f897d"), (31, "#a49e92"), (27, "#7f7a70"), (24, "#b3ad9f")):
        s.add(circle(cx, cy, r, fill=s.rg([(0, shade(base, 0.18)), (0.6, base), (1, shade(base, -0.2))], cx=0.36, cy=0.34, r=0.72),
                     stroke=shade(base, -0.45), stroke_width="0.9"))
    # fluting visible at the edge of the shaft
    fl = "".join(f"M{f(cx + math.cos(a) * 24)} {f(cy + math.sin(a) * 24)}L{f(cx + math.cos(a) * 27)} {f(cy + math.sin(a) * 27)}"
                 for a in [2 * math.pi * k / 20 for k in range(20)])
    s.add(path(fl, stroke="#4a463e", stroke_width="1"))
    # top: weathered with a crack and moss
    s.add(path(f"M{cx - 14} {cy - 6}l7 3 3 -5 6 8 4 -2", fill="none", stroke="#3a3630", stroke_width="0.9", stroke_linejoin="round"))
    s.add(path(blob(cx + 10, cy + 12, 9, 6, 7, 0.4, rng), fill=MOSS[1], fill_opacity="0.75"))
    s.add(leaves(cx + 10, cy + 12, 8, rng, 26, [MOSS[2], MOSS[0]], L=(0.8, 1.5)))
    s.add(circle(cx, cy, 24, fill="none", stroke="#fff", stroke_opacity="0.25", stroke_width="1.2", transform="translate(-0.8 -0.8)"))
    s.add(pebbles(s, 62, 70, 26, 18, 4, rng, rmin=1.2, rmax=2.4))
    return s.render()


@asset("stairs", "basic", "dungeon", [1, 1], "Stairs", "Schody")
def stairs(seed):
    """Stone stairs going down toward the bottom of the cell (each step darker)."""
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(rect_d(4, 2, 92, 96, 2), fill="#141210"))
    n = 7
    sh = 92 / n
    for i in range(n):
        y = 4 + i * sh
        dark = i / (n - 1)
        base = mix("#a29c90", "#3a3732", dark * 0.85)
        x0, x1 = 16 + i * 0.8, 84 - i * 0.8
        # tread (top face) + riser shadow under the nose
        s.add(rect(x0, y, x1 - x0, sh - 1.5, fill=base))
        s.add(speckle(s, x0, y, x1 - x0, sh - 1.5, 30, [shade(base, -0.15), shade(base, 0.12)], rmin=0.3, rmax=0.7, op=0.6))
        s.add(rect(x0, y + sh - 3, x1 - x0, 1.5, fill="#000", fill_opacity="0.45"))
        s.add(line(x0, y + 0.6, x1, y + 0.6, stroke="#fff", stroke_opacity=f2(0.35 * (1 - dark)), stroke_width="0.9"))
        # worn middle
        s.add(ellipse(50, y + sh * 0.45, 13, sh * 0.25, fill="#000", fill_opacity="0.08"))
        if rng.random() < 0.5:
            cx = rng.uniform(x0 + 4, x1 - 4)
            s.add(path(f"M{f(cx)} {f(y + 1)}l{f(rng.uniform(-2, 2))} {f(sh * 0.5)}", stroke=shade(base, -0.4), stroke_width="0.5"))
    # side walls (cut blocks)
    for side in (0, 1):
        x = 4 if side == 0 else 84
        for k in range(5):
            s.add(ashlar(s, x + 0.5, 2 + k * 19.2 + 0.5, 11, 18.2, rng, base=STONE_W))
    # darkness pooling at the bottom
    s.add(rect(4, 40, 92, 58, fill=s.lg([(0, "#000", 0), (1, "#000", 0.55)], 0, 0, 0, 1)))
    s.add(path(rect_d(4, 2, 92, 96, 2), fill="none", stroke=INK, stroke_width="1.4"))
    # direction hint: worn arrow carved in the top step
    s.add(path("M50 9l-5 -0.5M50 9l5 -0.5M50 9v-4", fill="none", stroke="#fff", stroke_opacity="0.0"))
    return s.render()


def candle(s, cx, cy, r, rng, lit=True):
    out = [circle(cx + 0.8, cy + 1, r, fill="#000", fill_opacity="0.35"),
           circle(cx, cy, r, fill=s.rg([(0, "#fffbe8"), (0.7, "#efe2c0"), (1, "#bfae86")], cx=0.4, cy=0.38, r=0.65), stroke="#8a7a56",
                  stroke_width="0.4"),
           path(blob(cx + r * 0.6, cy + r * 0.5, r * 0.5, r * 0.3, 6, 0.3, rng), fill="#f4ead0")]
    if lit:
        out.insert(0, glow(s, cx, cy, r * 6, "#ffb347", 0.35, "#ffe39a"))
        out.append(flame(cx, cy - 0.3, r * 0.45, rng, s))
    return g(out)


@asset("p-altar", "extended", "dungeon", [2, 1], "Altar", "Ołtarz")
def altar(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    x, y, w, h = 8, 10, 184, 80
    body = rect_d(x, y, w, h, 3)
    s.add(shadow(body, 4, 5, 0.5))
    s.add(path(body, fill=s.lg([(0, "#bdb6a8"), (1, "#7d776c")], 0, 0, 1, 1), stroke=INK, stroke_width="1.4"))
    # carved border (inset frame + running knot pattern)
    s.add(path(rect_d(x + 6, y + 6, w - 12, h - 12, 2), fill="none", stroke="#5a554c", stroke_width="1.2"))
    s.add(path(rect_d(x + 6, y + 6, w - 12, h - 12, 2), fill="none", stroke="#e6dfd0", stroke_width="0.7", stroke_opacity="0.6",
               transform="translate(-0.7 -0.7)"))
    knots = "".join(f"M{f(x + 12 + k * 9)} {f(y + 3)}l3 2.5 -3 2.5M{f(x + 12 + k * 9)} {f(y + h - 3)}l3 -2.5 -3 -2.5" for k in range(19))
    s.add(path(knots, fill="none", stroke="#5a554c", stroke_width="0.8"))
    s.add(speckle(s, x, y, w, h, 220, ["#6a655a", "#d4ccbc", "#8a8478"], rmin=0.3, rmax=0.9, op=0.5, clip=s.clip(body)))
    # cloth runner across the middle (red velvet, gold trim, fringe)
    rx0, rx1 = x + 30, x + w - 30
    run = f"M{rx0} {y - 3}H{rx1}V{y + h + 3}H{rx0}Z"
    s.add(path(run, fill="#000", fill_opacity="0.3", transform="translate(1.5 2)"))
    s.add(path(run, fill=s.lg([(0, "#b0242a"), (0.5, "#8a1a20"), (1, "#5a0e14")], 0, 0, 1, 1)))
    s.add(path(f"M{rx0 + 4} {y - 3}V{y + h + 3}M{rx1 - 4} {y - 3}V{y + h + 3}", stroke=GOLD, stroke_width="2"))
    fr = "".join(f"M{f(rx0 + 2 + k * 3)} {y + h + 3}v3M{f(rx0 + 2 + k * 3)} {y - 3}v-3" for k in range(int((rx1 - rx0 - 2) / 3)))
    s.add(path(fr, stroke="#d9a531", stroke_width="0.9"))
    folds = "".join(f"M{f(rng.uniform(rx0 + 8, rx1 - 8))} {y}v{h}" for _ in range(6))
    s.add(path(folds, stroke="#3a060a", stroke_opacity="0.35", stroke_width="1.4"))
    # sigil embroidered in gold
    s.add(circle(100, 50, 14, fill="none", stroke=GOLD, stroke_width="1.2"))
    s.add(path(P([(100 + math.cos(-math.pi / 2 + k * 4 * math.pi / 5) * 12, 50 + math.sin(-math.pi / 2 + k * 4 * math.pi / 5) * 12)
                  for k in range(5)]), fill="none", stroke=GOLD, stroke_width="0.9"))
    # offerings: silver bowl, open book, skull, candles
    s.add(circle(100, 50, 8, fill="#000", fill_opacity="0.35", transform="translate(1 1.3)"))
    s.add(circle(100, 50, 8, fill=s.rg([(0, "#f0f0f4"), (0.6, "#9a9caa"), (1, "#4a4c58")], cx=0.38, cy=0.35, r=0.7), stroke="#2a2a30",
                 stroke_width="0.6"))
    s.add(circle(100, 50, 5.5, fill=s.rg([(0, "#c02030"), (1, "#4a0610")], cx=0.45, cy=0.42, r=0.6)))
    s.add(g([rect(58, 36, 13, 18, fill="#e9dfc4", stroke="#6a5a3a", stroke_width="0.5"),
             rect(71, 36, 13, 18, fill="#f3ebd4", stroke="#6a5a3a", stroke_width="0.5"),
             path("M60 40h9M60 43h9M60 46h7M73 40h9M73 43h9M73 46h8M73 49h6", stroke="#5a4a30", stroke_width="0.5", stroke_opacity="0.7")],
            transform="rotate(-8 71 45)"))
    s.add(skull(s, 138, 48, 7, ang=12))
    for cx_, cy_ in ((24, 24), (24, 76), (176, 24), (176, 76), (40, 22), (160, 78)):
        s.add(candle(s, cx_, cy_, 3.3 if (cx_ in (24, 176)) else 2.6, rng))
    return s.render()


@asset("p-bones", "extended", "dungeon", [1, 1], "Bones", "Kości")
def bones(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(blob(50, 54, 36, 30, 10, 0.25, rng), fill="#3a2a18", fill_opacity="0.25"))
    s.add(speckle(s, 18, 24, 64, 60, 40, ["#2a1a0c", "#5a4a32"], rmin=0.4, rmax=1.2, op=0.4))
    # ribcage
    cx, cy = 56, 58
    for k in range(5):
        yy = cy - 10 + k * 5
        for sgn in (-1, 1):
            d = f"M{f(cx)} {f(yy)}q{f(sgn * 12)} {f(-2)} {f(sgn * 14)} {f(7 - k * 0.5)}"
            s.add(path(d, fill="none", stroke="#000", stroke_opacity="0.35", stroke_width="2.6", transform="translate(0.8 1)"))
            s.add(path(d, fill="none", stroke="#6e624a", stroke_width="2.6", stroke_linecap="round"))
            s.add(path(d, fill="none", stroke="#e6dcc2", stroke_width="1.6", stroke_linecap="round"))
    spine = "".join(circle_d(cx, cy - 14 + k * 4.2, 1.7) for k in range(9))
    s.add(path(spine, fill="#e6dcc2", stroke="#6e624a", stroke_width="0.6"))
    for args in ((32, 72, 30, 3.4, 22), (70, 30, 26, 3, -35), (26, 44, 22, 2.8, 80), (78, 80, 18, 2.4, 10)):
        s.add(bone(*args))
    s.add(skull(s, 34, 30, 10, ang=-25))
    s.add(pebbles(s, 14, 16, 72, 72, 5, rng, base="#7a7266", rmin=1, rmax=2))
    return s.render()


@asset("p-portal", "extended", "dungeon", [2, 2], "Portal", "Portal", defaultTint="#8e44ad")
def portal(seed):
    """Rune-ringed magic portal; the vortex is tintable (currentColor)."""
    s = Svg(200, 200, seed)
    rng = s.rng
    cx = cy = 100
    s.add(circle(cx, cy, 96, fill=s.rg([(0, "currentColor", 0.5), (0.6, "currentColor", 0.18), (1, "currentColor", 0)], cx=0.5, cy=0.5, r=0.5)))
    # dais of curved stone segments
    s.add(circle(cx + 4, cy + 5, 82, fill="#000", fill_opacity="0.4"))
    s.add(circle(cx, cy, 82, fill="#3a3732", stroke=INK, stroke_width="1.4"))
    n = 16
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n + 0.01, 2 * math.pi * (i + 1) / n - 0.01
        r0, r1 = 62, 80
        d = (f"M{f(cx + math.cos(a0) * r0)} {f(cy + math.sin(a0) * r0)}L{f(cx + math.cos(a0) * r1)} {f(cy + math.sin(a0) * r1)}"
             f"A{r1} {r1} 0 0 1 {f(cx + math.cos(a1) * r1)} {f(cy + math.sin(a1) * r1)}L{f(cx + math.cos(a1) * r0)} {f(cy + math.sin(a1) * r0)}"
             f"A{r0} {r0} 0 0 0 {f(cx + math.cos(a0) * r0)} {f(cy + math.sin(a0) * r0)}Z")
        base = vary(STONE_W, rng, l=0.06)
        am = (a0 + a1) / 2
        lit = -(math.cos(am) + math.sin(am)) * 0.7
        s.add(path(d, fill=base))
        s.add(path(d, fill="#fff" if lit > 0 else "#000", fill_opacity=f2(abs(lit) * 0.18)))
        # glowing rune on each segment
        rx, ry = cx + math.cos(am) * 71, cy + math.sin(am) * 71
        rune = rng.choice(["M-3 -3L3 3M-3 3L0 0", "M0 -4V4M-3 -1L3 -1", "M-3 -3h6l-6 6h6", "M-3 3L0 -4L3 3M-2 0h4", "M0 -4l3 4 -3 4 -3 -4Z"])
        s.add(path(rune, fill="none", stroke="currentColor", stroke_width="1.4", stroke_linecap="round", stroke_linejoin="round",
                   transform=f"translate({f(rx)} {f(ry)}) rotate({f(math.degrees(am) + 90)})"))
        s.add(path(rune, fill="none", stroke="#fff", stroke_width="0.5", stroke_opacity="0.8", stroke_linecap="round",
                   transform=f"translate({f(rx)} {f(ry)}) rotate({f(math.degrees(am) + 90)})"))
    s.add(circle(cx, cy, 80, fill="none", stroke="#d8d0c0", stroke_width="1", stroke_opacity="0.4", transform="translate(-0.8 -0.8)"))
    # vortex
    s.add(circle(cx, cy, 61, fill="#0a0612"))
    s.add(circle(cx, cy, 60, fill=s.rg([(0, "#ffffff"), (0.12, "currentColor"), (0.6, "currentColor", 0.55), (1, "#05030a", 0.9)], cx=0.5, cy=0.5,
                                       r=0.5)))
    arms = []
    for k in range(7):
        a0 = 2 * math.pi * k / 7
        pts = []
        for j in range(26):
            t = j / 25
            a = a0 + t * 4.2
            rr = 4 + t * 54
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        arms.append(smooth(pts, close=False))
    s.add(path("".join(arms), fill="none", stroke="#000", stroke_opacity="0.35", stroke_width="5", stroke_linecap="round"))
    s.add(path("".join(arms), fill="none", stroke="currentColor", stroke_width="3", stroke_linecap="round"))
    s.add(path("".join(arms), fill="none", stroke="#fff", stroke_opacity="0.55", stroke_width="0.9", stroke_linecap="round"))
    sp = "".join(circle_d(cx + math.cos(a) * rr, cy + math.sin(a) * rr, rng.uniform(0.4, 1.2))
                 for a, rr in ((rng.uniform(0, 6.3), rng.uniform(10, 58)) for _ in range(40)))
    s.add(path(sp, fill="#fff", fill_opacity="0.85"))
    s.add(circle(cx, cy, 6, fill="#fff"))
    # four standing stones
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        s.add(boulder(s, cx + math.cos(a) * 88, cy + math.sin(a) * 88, 9, 8, rng, base="#77726a", cracks=0, n=7))
        s.add(circle(cx + math.cos(a) * 88 - 1, cy + math.sin(a) * 88 - 1, 2, fill="currentColor"))
    return s.render()


@asset("p-sarcophagus", "extended", "dungeon", [1, 2], "Sarcophagus", "Sarkofag")
def sarcophagus(seed):
    s = Svg(100, 200, seed)
    rng = s.rng
    outline = P([(26, 8), (74, 8), (88, 46), (82, 192), (18, 192), (12, 46)])
    s.add(shadow(outline, 4, 6, 0.5))
    s.add(path(outline, fill=s.lg([(0, "#b8b1a2"), (1, "#6e695e")], 0, 0, 1, 1), stroke=INK, stroke_width="1.5", stroke_linejoin="round"))
    inner = P([(30, 14), (70, 14), (82, 47), (76, 186), (24, 186), (18, 47)])
    s.add(path(inner, fill="none", stroke="#5a554c", stroke_width="1.2"))
    s.add(path(inner, fill="none", stroke="#e8e1d2", stroke_width="0.6", stroke_opacity="0.6", transform="translate(-0.7 -0.7)"))
    s.add(speckle(s, 10, 6, 80, 188, 260, ["#5a554c", "#d8d0c0", "#8a8478"], rmin=0.3, rmax=0.9, op=0.45, clip=s.clip(outline)))
    # carved effigy: knight with folded hands on a sword
    fig = []
    stone = "#a8a194"
    lit = lambda d: g([path(d, fill="#000", fill_opacity="0.35", transform="translate(1 1.3)"),
                      path(d, fill=s.lg([(0, shade(stone, 0.12)), (1, shade(stone, -0.12))], 0, 0, 1, 1), stroke="#4a463e", stroke_width="0.7")])
    fig.append(lit(blob(50, 52, 24, 14, 10, 0.1, rng)))                              # shoulders/cloak
    fig.append(lit(P([(34, 60), (66, 60), (62, 170), (38, 170)])))                  # body
    fig.append(lit(smooth([(41, 22), (50, 17), (59, 22), (60, 36), (50, 44), (40, 36)])))   # helmed head
    fig.append(path("M44 31h12M50 24v14", stroke="#4a463e", stroke_width="0.9"))       # visor slits
    fig.append(path("M38 168l-3 10h12l1 -10M62 168l3 10h-12l-1 -10", fill=shade(stone, -0.05), stroke="#4a463e", stroke_width="0.6"))
    # sword
    fig.append(path("M50 70V160", stroke="#4a463e", stroke_width="5", stroke_linecap="round"))
    fig.append(path("M50 70V160", stroke="#c4bdae", stroke_width="3"))
    fig.append(path("M50 74V156", stroke="#fff", stroke_opacity="0.4", stroke_width="0.8", transform="translate(-0.6 0)"))
    fig.append(path("M38 70H62", stroke="#4a463e", stroke_width="4.6", stroke_linecap="round"))
    fig.append(path("M38 70H62", stroke="#b8b1a2", stroke_width="2.8", stroke_linecap="round"))
    fig.append(lit(blob(50, 78, 9, 6, 8, 0.1, rng)))                                 # hands
    fig.append(path("M44 78h12M45 76h10M45 80h10", stroke="#4a463e", stroke_width="0.4"))
    fig.append(circle(50, 62, 3.4, fill="#7a2a2a", stroke="#3a1010", stroke_width="0.5"))  # pommel gem
    # chainmail ripple on the body
    ch = "".join(f"M{f(37 + k * 3)} {f(y)}q1.5 1.5 3 0" for y in range(92, 168, 5) for k in range(int((25 - (y - 92) * 0.05) / 3)))
    fig.append(path(ch, fill="none", stroke="#5a554c", stroke_width="0.35", stroke_opacity="0.7"))
    s.add(g(fig))
    # cracks, moss and a cobweb in the corner
    s.add(path("M20 120l6 4 -2 7 7 5M76 30l-5 6 3 5", fill="none", stroke="#3a3630", stroke_width="0.8"))
    s.add(path(blob(72, 176, 9, 6, 7, 0.4, rng), fill=MOSS[1], fill_opacity="0.75"))
    s.add(leaves(72, 176, 8, rng, 22, [MOSS[2], MOSS[0]], L=(0.8, 1.4)))
    web = "".join(f"M18 46L{f(18 + math.cos(a) * 22)} {f(46 + math.sin(a) * 22)}" for a in (-1.25, -0.9, -0.55, -0.2, 0.15))
    web += "".join(f"M{f(18 + math.cos(-1.25) * r)} {f(46 + math.sin(-1.25) * r)}" + "".join(
        f"L{f(18 + math.cos(a) * r)} {f(46 + math.sin(a) * r)}" for a in (-0.9, -0.55, -0.2, 0.15)) for r in (7, 13, 19))
    s.add(path(web, fill="none", stroke="#f4f4f4", stroke_width="0.35", stroke_opacity="0.7"))
    return s.render()


@asset("p-spikes", "extended", "dungeon", [1, 1], "Spike trap", "Pułapka z kolcami")
def spikes(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(rect_d(6, 6, 88, 88, 2), fill="#000", fill_opacity="0.45", transform="translate(2 2)"))
    s.add(path(rect_d(6, 6, 88, 88, 2), fill="#3a3c44", stroke="#111216", stroke_width="1.4"))
    s.add(path(rect_d(11, 11, 78, 78, 1), fill="#1a1b20"))
    s.add(path(rect_d(11, 11, 78, 78, 1), fill="none", stroke="#000", stroke_width="2", stroke_opacity="0.6", transform="translate(0.8 0.8)"))
    s.add(rivets([(8.5, 8.5), (91.5, 8.5), (8.5, 91.5), (91.5, 91.5), (50, 8.5), (50, 91.5), (8.5, 50), (91.5, 50)], r=1.2))
    # grate of holes + spikes
    for i in range(4):
        for j in range(4):
            x, y = 20 + i * 20, 20 + j * 20
            s.add(circle(x, y, 6, fill="#08080a"))
            s.add(spike(x - 0.5, y - 0.5, 5.2, base="#7a7c86", tip="#e6e8f0"))
    # rust + dried blood
    s.add(path(blob(64, 66, 14, 9, 8, 0.45, rng), fill="#5a0d0d", fill_opacity="0.55"))
    s.add(speckle(s, 50, 52, 30, 30, 20, ["#6a0f0f", "#3a0606"], rmin=0.4, rmax=1.4, op=0.7))
    s.add(speckle(s, 8, 8, 84, 84, 40, ["#7a3b1e", "#5a2a14"], rmin=0.4, rmax=1.2, op=0.45))
    return s.render()


@asset("p-trapdoor", "extended", "dungeon", [1, 1], "Trapdoor", "Klapa")
def trapdoor(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(rect_d(8, 8, 84, 84, 2), fill="#000", fill_opacity="0.45", transform="translate(2 2.5)"))
    # stone frame
    s.add(path(rect_d(8, 8, 84, 84, 2), fill="#57534b", stroke=INK, stroke_width="1.3"))
    for (x, y, w, h) in ((9, 9, 82, 8), (9, 83, 82, 8), (9, 17, 8, 66), (83, 17, 8, 66)):
        s.add(ashlar(s, x + 0.4, y + 0.4, w - 0.8, h - 0.8, rng, base="#8a857a", r=0.8, chip=0.2))
    # door: vertical planks
    s.add(path(rect_d(18, 18, 64, 64, 1), fill="#1a120a"))
    s.add(g(planks(s, 18.5, 18.5, 63, 63, 5, "#7a5232", horizontal=False, joints=False, nails=True), clip_path=s.clip(rect_d(18.5, 18.5, 63, 63))))
    s.add(path(rect_d(18, 18, 64, 64, 1), fill=s.lg([(0, "#fff", 0.1), (0.5, "#fff", 0), (1, "#000", 0.3)], 0, 0, 1, 1)))
    # iron straps with hinges toward the top edge
    for y in (27, 67):
        s.add(metal_band(18, y, 64, 5.5))
        s.add(path(f"M18 {y - 1}h-5v{7.5}h5", fill="#3a3c44", stroke="#15161a", stroke_width="0.6"))
    # ring pull
    s.add(circle(50.8, 51.2, 7, fill="none", stroke="#000", stroke_opacity="0.4", stroke_width="2.4"))
    s.add(circle(50, 50, 7, fill="none", stroke="#15161a", stroke_width="2.8"))
    s.add(circle(50, 50, 7, fill="none", stroke="#8a8c96", stroke_width="1.4"))
    s.add(rivet(50, 43, 2.2))
    s.add(path(rect_d(18, 18, 64, 64, 1), fill="none", stroke=INK, stroke_width="1.2"))
    return s.render()
