"""Structures: wall, door, house (basic); bridge, tent, tower, well, fence, castle wall, ruins (extended)."""
import math

from clib import (INK, IRONC, MOSS, STONE, WATER, ashlar, boulder, leaves, lerp, metal_band, pebbles, tuft, water)
from hlib import rivets
from lib import (P, Svg, blob, circle, circle_d, ellipse, f, f2, g, grain, line, mix, path, planks, rect, rect_d, shade, shadow, smooth,
                 speckle, vary)
from reg import asset

WALL_STONE = "#8f8a7e"
MORTAR = "#3e3a33"


def block_rows(s, x, y, w, h, rows, rng, base=WALL_STONE, minw=14, maxw=30, moss=0.0, gap=1.1):
    """Running-bond cut stone filling a box (top view of a wall)."""
    parts = []
    rh = h / rows
    for r in range(rows):
        yy = y + r * rh
        xx = x - rng.uniform(0, maxw * 0.6) if r % 2 else x
        while xx < x + w:
            bw = rng.uniform(minw, maxw)
            x0, x1 = max(x, xx), min(x + w, xx + bw)
            if x1 - x0 > 3:
                parts.append(ashlar(s, x0 + gap / 2, yy + gap / 2, x1 - x0 - gap, rh - gap, rng, base=base, moss=moss))
            xx += bw
    return g(parts)


@asset("wall", "basic", "structures", [2, 0.5], "Stone wall", "Kamienny mur")
def wall(seed):
    s = Svg(200, 50, seed)
    rng = s.rng
    s.add(path(rect_d(0, 2, 200, 46), fill="#000", fill_opacity="0.35", transform="translate(2 3)"))
    s.add(path(rect_d(0, 2, 200, 46, 1), fill=MORTAR, stroke=INK, stroke_width="1.3"))
    s.add(block_rows(s, 1.2, 3.2, 197.6, 43.6, 3, rng, moss=0.12))
    s.add(path(rect_d(0, 2, 200, 46, 1), fill="none", stroke="#fff", stroke_opacity="0.18", stroke_width="1", transform="translate(-0.6 -0.6)"))
    for _ in range(3):
        s.add(tuft(rng.uniform(10, 190), rng.choice([4, 46]), rng.uniform(4, 6), rng, n=8))
    return s.render()


@asset("door", "basic", "structures", [1, 0.3], "Door", "Drzwi")
def door(seed):
    s = Svg(100, 30, seed)
    rng = s.rng
    s.add(path(rect_d(0, 0, 100, 30), fill="#000", fill_opacity="0.35", transform="translate(1.5 2)"))
    # stone jambs
    for x in (0, 86):
        s.add(path(rect_d(x, 0, 14, 30, 1), fill=MORTAR, stroke=INK, stroke_width="1"))
        s.add(ashlar(s, x + 0.8, 0.8, 12.4, 13.6, rng, base=WALL_STONE))
        s.add(ashlar(s, x + 0.8, 15.6, 12.4, 13.6, rng, base=WALL_STONE))
    # threshold + door leaf (thick planks seen edge-on from above)
    s.add(rect(14, 2, 72, 26, fill="#2a2018"))
    s.add(g(planks(s, 14.5, 7, 71, 16, 2, "#7a5232", horizontal=True, joints=False, nails=False), clip_path=s.clip(rect_d(14.5, 7, 71, 16))))
    s.add(path(rect_d(14.5, 7, 71, 16), fill=s.lg([(0, "#fff", 0.15), (0.5, "#fff", 0), (1, "#000", 0.3)], 0, 0, 0, 1)))
    for x in (24, 74):
        s.add(metal_band(x, 6, 4, 18, horizontal=False))
    s.add(path("M80 3h4v24h-4", fill="none", stroke="#15161a", stroke_width="1.2"))  # hinge pin side
    s.add(circle(30, 24.5, 1.6, fill="#c9a23a", stroke="#5a3a06", stroke_width="0.5"))
    s.add(circle(30, 5.5, 1.6, fill="#c9a23a", stroke="#5a3a06", stroke_width="0.5"))
    s.add(path(rect_d(14.5, 7, 71, 16), fill="none", stroke=INK, stroke_width="0.9"))
    return s.render()


def shingles(s, x, y, w, h, rng, base, row=8.0, sw=(7, 13), flip=False, moss=0.0):
    """Wood shingle rows on one roof slope; rows run horizontally, the exposed edge faces down-slope."""
    tones = [shade(base, k) for k in (-0.08, -0.03, 0.0, 0.04, 0.08)]
    by = {t: [] for t in tones}
    edges, gaps = [], []
    n = int(math.ceil(h / row))
    for r in range(n):
        yy = y + r * row
        rh = min(row, y + h - yy)
        xx = x - rng.uniform(0, sw[1])
        while xx < x + w:
            bw = rng.uniform(*sw)
            x0, x1 = max(x, xx), min(x + w, xx + bw)
            if x1 - x0 > 1:
                t = rng.choice(tones)
                by[t].append(f"M{f(x0)} {f(yy)}h{f(x1 - x0)}v{f(rh)}h{f(-(x1 - x0))}Z")
                gaps.append(f"M{f(x0)} {f(yy + 0.6)}v{f(rh - 1)}")
            xx += bw
        ey = yy if flip else yy + rh
        edges.append(f"M{f(x)} {f(ey)}h{f(w)}")
    parts = [path("".join(v), fill=t) for t, v in by.items() if v]
    parts.append(path("".join(gaps), stroke="#1a120a", stroke_width="0.6", stroke_opacity="0.65"))
    parts.append(path("".join(edges), stroke="#1a120a", stroke_width="1.3", stroke_opacity="0.55"))
    parts.append(path("".join(edges), stroke="#fff", stroke_width="0.5", stroke_opacity="0.15", transform="translate(0 -1)" if not flip else
                      "translate(0 1)"))
    if moss:
        mo = "".join(blob(rng.uniform(x, x + w), rng.uniform(y, y + h), rng.uniform(6, 14), rng.uniform(4, 8), 7, 0.4, rng) for _ in range(int(moss)))
        parts.append(path(mo, fill=MOSS[1], fill_opacity="0.45"))
    return g(parts)


def chimney(s, cx, cy, w, h, rng, smoke=True):
    parts = [path(rect_d(cx - w / 2, cy - h / 2, w, h, 1), fill="#000", fill_opacity="0.45", transform="translate(4 5)"),
             path(rect_d(cx - w / 2, cy - h / 2, w, h, 1), fill=MORTAR, stroke=INK, stroke_width="1.1"),
             block_rows(s, cx - w / 2 + 0.8, cy - h / 2 + 0.8, w - 1.6, h - 1.6, 3, rng, base="#8a7a6a", minw=6, maxw=10, gap=0.8),
             path(rect_d(cx - w / 2 + 4, cy - h / 2 + 4, w - 8, h - 8, 1), fill="#0e0a08"),
             path(rect_d(cx - w / 2 + 4, cy - h / 2 + 4, w - 8, h - 8, 1), fill="none", stroke="#000", stroke_width="1.6", stroke_opacity="0.6")]
    if smoke:
        sm = []
        for k in range(4):
            sm.append(circle(cx + 6 + k * 7, cy - 3 - k * 5, 5 + k * 2.2, fill="#e8e6e2", fill_opacity=f2(0.4 - k * 0.08)))
        parts.append(g(sm))
    return g(parts)


@asset("house", "basic", "structures", [3, 2.5], "House", "Dom")
def house(seed):
    """Gabled cottage roof: wood shingles, ridge cap, stone chimney, a dormer and some moss."""
    s = Svg(300, 250, seed)
    rng = s.rng
    x0, y0, x1, y1 = 10, 12, 290, 238
    ry = (y0 + y1) / 2
    roof = rect_d(x0, y0, x1 - x0, y1 - y0, 2)
    s.add(shadow(roof, 6, 8, 0.5, soft=4))
    s.add(path(roof, fill="#2a1d12", stroke=INK, stroke_width="1.6"))
    base = "#8f6c4a"
    s.add(g(shingles(s, x0 + 2, y0 + 2, x1 - x0 - 4, ry - y0 - 2, rng, shade(base, 0.08), flip=True, moss=4), clip_path=s.clip(rect_d(x0 + 2, y0 + 2, x1 - x0 - 4, ry - y0 - 2))))
    s.add(g(shingles(s, x0 + 2, ry, x1 - x0 - 4, y1 - ry - 2, rng, shade(base, -0.06), moss=3), clip_path=s.clip(rect_d(x0 + 2, ry, x1 - x0 - 4, y1 - ry - 2))))
    # slope light: north slope lit toward the ridge, south slope darker
    s.add(rect(x0 + 2, y0 + 2, x1 - x0 - 4, ry - y0 - 2, fill=s.lg([(0, "#000", 0.12), (1, "#fff", 0.12)], 0, 0, 0, 1)))
    s.add(rect(x0 + 2, ry, x1 - x0 - 4, y1 - ry - 2, fill=s.lg([(0, "#000", 0.18), (1, "#000", 0.04)], 0, 0, 0, 1)))
    # gable ends: barge boards
    for x in (x0 + 2, x1 - 6):
        s.add(rect(x, y0 + 2, 4, y1 - y0 - 4, fill="#5a3e26", stroke="#1a120a", stroke_width="0.6"))
    # ridge cap
    s.add(rect(x0, ry - 4, x1 - x0, 8, fill="#000", fill_opacity="0.35", transform="translate(1 2)"))
    s.add(rect(x0, ry - 4, x1 - x0, 8, rx=2, fill=s.lg([(0, "#9a7452"), (0.5, "#6e4e32"), (1, "#3e2a1a")], 0, 0, 0, 1), stroke=INK,
               stroke_width="0.9"))
    s.add(path("".join(f"M{f(x)} {ry - 4}v8" for x in range(x0 + 14, x1, 16)), stroke="#2a1a0e", stroke_width="0.6"))
    # dormer on the south slope
    dx, dy = 200, 168
    dd = P([(dx - 22, dy + 32), (dx - 22, dy), (dx, dy - 14), (dx + 22, dy), (dx + 22, dy + 32)])
    s.add(path(dd, fill="#000", fill_opacity="0.4", transform="translate(3 4)"))
    s.add(path(P([(dx - 22, dy + 32), (dx - 22, dy), (dx, dy - 14), (dx, dy + 32)]), fill="#8a6644", stroke=INK, stroke_width="0.9"))
    s.add(path(P([(dx, dy - 14), (dx + 22, dy), (dx + 22, dy + 32), (dx, dy + 32)]), fill="#5a3e28", stroke=INK, stroke_width="0.9"))
    s.add(path(f"M{dx} {dy - 14}V{dy + 32}", stroke="#c49a6a", stroke_width="1.2"))
    s.add(rect(dx - 12, dy + 32, 24, 4, fill="#cfe4ea", stroke=INK, stroke_width="0.6"))
    # chimney
    s.add(chimney(s, 84, 70, 24, 22, rng))
    # a few broken / missing shingles
    for _ in range(4):
        x, y = rng.uniform(x0 + 20, x1 - 20), rng.choice([rng.uniform(y0 + 10, ry - 12), rng.uniform(ry + 10, y1 - 12)])
        s.add(rect(x, y, rng.uniform(6, 10), 6, fill="#1a120a", fill_opacity="0.7"))
    s.add(path(roof, fill="none", stroke=INK, stroke_width="1.6"))
    return s.render()


@asset("p-bridge", "extended", "structures", [3, 1.2], "Bridge", "Most")
def bridge(seed):
    s = Svg(300, 120, seed)
    rng = s.rng
    deck = rect_d(4, 22, 292, 76, 1)
    s.add(path(deck, fill="#000", fill_opacity="0.45", transform="translate(4 7)"))
    s.add(path(deck, fill="#1e140c"))
    # deck planks across the bridge, a little uneven
    x = 6
    while x < 294:
        w = rng.uniform(9, 12)
        off = rng.uniform(-1.5, 1.5)
        col = vary("#8a6240", rng, l=0.07)
        s.add(rect(x, 24 + off, w - 1.2, 72, rx=0.8, fill=col))
        s.add(grain(x + 0.6, 25 + off, w - 2.4, 70, rng, horizontal=False, color=shade(col, -0.25), op=0.35))
        s.add(rect(x, 24 + off, w - 1.2, 72, rx=0.8, fill=s.lg([(0, "#fff", 0.12), (1, "#000", 0.2)], 0, 0, 1, 0)))
        for yy in (30, 90):
            s.add(circle(x + (w - 1.2) / 2, yy + off, 0.8, fill="#1a1612"))
        if rng.random() < 0.08:
            s.add(rect(x + 1, 50 + off, w - 3, 10, fill="#1a120a", fill_opacity="0.8"))
        x += w
    # side beams with posts and a rope rail
    for y in (16, 98):
        s.add(rect(0, y, 300, 8, rx=1.5, fill=s.lg([(0, "#9a7250"), (1, "#4e3420")], 0, 0, 0, 1), stroke=INK, stroke_width="1"))
        s.add(grain(2, y + 1, 296, 6, rng, horizontal=True, color="#2e1e12", op=0.4))
    posts = [8, 78, 150, 222, 292]
    for y in (20, 102):
        for px in posts:
            s.add(rect(px - 5 + 2, y - 5 + 3, 10, 10, fill="#000", fill_opacity="0.45"))
            s.add(rect(px - 5, y - 5, 10, 10, rx=1, fill="#6e4e32", stroke=INK, stroke_width="0.9"))
            s.add(path("".join(circle_d(px, y, r) for r in (1.5, 3, 4.2)), fill="none", stroke="#3a2618", stroke_width="0.4"))
        rope = "".join(f"M{posts[i]} {y}Q{(posts[i] + posts[i + 1]) / 2} {y + 4} {posts[i + 1]} {y}" for i in range(len(posts) - 1))
        s.add(path(rope, fill="none", stroke="#000", stroke_opacity="0.35", stroke_width="3", transform="translate(1 2)"))
        s.add(path(rope, fill="none", stroke="#8a7048", stroke_width="2.6"))
        s.add(path(rope, fill="none", stroke="#d8c08a", stroke_width="1.2", stroke_dasharray="2 2"))
    return s.render()


@asset("p-tent", "extended", "structures", [2, 2], "Tent", "Namiot")
def tent(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    c = (100, 96)
    A, B, C, D = (28, 30), (172, 30), (172, 166), (28, 166)
    # guy ropes + stakes
    for (sx, sy), (tx, ty) in ((A, (8, 10)), (B, (192, 10)), (C, (192, 190)), (D, (8, 190)), ((100, 30), (100, 6)), ((100, 166), (100, 194))):
        s.add(line(sx, sy, tx, ty, stroke="#000", stroke_opacity="0.3", stroke_width="1.2", transform="translate(1 1.5)"))
        s.add(line(sx, sy, tx, ty, stroke="#c9b48a", stroke_width="0.9"))
        s.add(circle(tx, ty, 2, fill="#5a3e26", stroke=INK, stroke_width="0.5"))
    body = P([A, B, C, D])
    s.add(shadow(body, 8, 10, 0.45, soft=4))
    canvas = "#cbb68c"
    faces = [(A, B, 0.14), (B, C, -0.08), (C, D, -0.2), (D, A, 0.05)]
    for p, q, l in faces:
        s.add(path(P([p, q, c]), fill=s.lg([(0, shade(canvas, l - 0.06)), (1, shade(canvas, l + 0.05))], p[0], p[1], c[0], c[1], user=True),
                   stroke="#5a4628", stroke_width="1"))
        # seams parallel to the eave
        sm = []
        for k in (0.33, 0.66):
            sm.append(f"M{f(lerp(p[0], c[0], k))} {f(lerp(p[1], c[1], k))}L{f(lerp(q[0], c[0], k))} {f(lerp(q[1], c[1], k))}")
        s.add(path("".join(sm), stroke="#6a5532", stroke_width="0.7", stroke_dasharray="3 2"))
        # sag wrinkles
        wr = "".join(f"M{f(lerp(p[0], q[0], t))} {f(lerp(p[1], q[1], t))}L{f(lerp(lerp(p[0], q[0], t), c[0], 0.5))} {f(lerp(lerp(p[1], q[1], t), c[1], 0.5))}"
                     for t in (0.25, 0.5, 0.75))
        s.add(path(wr, stroke="#000", stroke_opacity="0.1", stroke_width="1.5"))
    # ridge seams to the corners
    s.add(path("".join(f"M{c[0]} {c[1]}L{p[0]} {p[1]}" for p in (A, B, C, D)), stroke="#4a3a20", stroke_width="1.6"))
    # door flap open on the south face
    flap = P([(84, 166), (116, 166), (100, 122)])
    s.add(path(flap, fill="#1e160c"))
    s.add(path(P([(116, 166), (100, 122), (124, 170)]), fill=shade(canvas, -0.1), stroke="#5a4628", stroke_width="0.8"))
    # pole top + pennant
    s.add(circle(c[0], c[1], 4, fill="#6e4e32", stroke=INK, stroke_width="0.8"))
    s.add(path(f"M{c[0]} {c[1]}l18 -6 -18 -6Z", fill="#9a2a2a", stroke="#3a0a0a", stroke_width="0.6", transform="translate(0 0)"))
    s.add(path(body, fill="none", stroke="#3a2e18", stroke_width="1.6"))
    return s.render()


@asset("p-tower", "extended", "structures", [3, 3], "Tower", "Wieża")
def tower(seed):
    """Round stone tower: crenellated parapet ring around a conical slate roof with a finial and flag."""
    s = Svg(300, 300, seed)
    rng = s.rng
    cx = cy = 150
    R = 132
    s.add(circle(cx + 9, cy + 12, R, fill="#000", fill_opacity="0.4"))
    s.add(circle(cx, cy, R, fill=MORTAR, stroke=INK, stroke_width="1.8"))
    # parapet stones (ring of blocks) + merlons
    n = 28
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n + 0.012, 2 * math.pi * (i + 1) / n - 0.012
        r0, r1 = R - 22, R - 1.5
        d = (f"M{f(cx + math.cos(a0) * r0)} {f(cy + math.sin(a0) * r0)}L{f(cx + math.cos(a0) * r1)} {f(cy + math.sin(a0) * r1)}"
             f"A{r1} {r1} 0 0 1 {f(cx + math.cos(a1) * r1)} {f(cy + math.sin(a1) * r1)}L{f(cx + math.cos(a1) * r0)} {f(cy + math.sin(a1) * r0)}"
             f"A{r0} {r0} 0 0 0 {f(cx + math.cos(a0) * r0)} {f(cy + math.sin(a0) * r0)}Z")
        base = vary(WALL_STONE, rng, l=0.06)
        am = (a0 + a1) / 2
        lit = -(math.cos(am) + math.sin(am)) * 0.7
        merlon = i % 2 == 0
        s.add(path(d, fill=shade(base, 0.06 if merlon else -0.12)))
        s.add(path(d, fill="#fff" if lit > 0 else "#000", fill_opacity=f2(abs(lit) * (0.2 if merlon else 0.12))))
        if merlon:
            s.add(path(d, fill="none", stroke="#000", stroke_opacity="0.45", stroke_width="1.6", transform=f"translate({f2(math.cos(am) * -1)} {f2(math.sin(am) * -1)})"))
    s.add(circle(cx, cy, R - 22, fill="#4e4a42", stroke=INK, stroke_width="1.2"))
    # walkway planks between parapet and roof
    s.add(circle(cx, cy, R - 23, fill=s.rg([(0.75, "#6e5034"), (1, "#4a3420")], cx=0.5, cy=0.5, r=0.5)))
    rad = "".join(f"M{f(cx + math.cos(a) * 86)} {f(cy + math.sin(a) * 86)}L{f(cx + math.cos(a) * (R - 23))} {f(cy + math.sin(a) * (R - 23))}"
                  for a in [2 * math.pi * k / 48 for k in range(48)])
    s.add(path(rad, stroke="#2a1a0e", stroke_width="0.7", stroke_opacity="0.7"))
    # conical roof: slate rings, shaded around the cone (lit top-left)
    Rr = 90
    s.add(circle(cx + 5, cy + 6, Rr, fill="#000", fill_opacity="0.45"))
    s.add(circle(cx, cy, Rr, fill="#3e4652", stroke=INK, stroke_width="1.4"))
    rows = 11
    for k in range(rows, 0, -1):
        r = Rr * k / rows
        cnt = max(8, int(2 * math.pi * r / 10))
        for i in range(cnt):
            a0 = 2 * math.pi * (i + (k % 2) * 0.5) / cnt
            a1 = a0 + 2 * math.pi / cnt
            r0 = r - Rr / rows
            d = (f"M{f(cx + math.cos(a0) * r0)} {f(cy + math.sin(a0) * r0)}L{f(cx + math.cos(a0) * r)} {f(cy + math.sin(a0) * r)}"
                 f"A{f(r)} {f(r)} 0 0 1 {f(cx + math.cos(a1) * r)} {f(cy + math.sin(a1) * r)}L{f(cx + math.cos(a1) * r0)} {f(cy + math.sin(a1) * r0)}Z")
            am = (a0 + a1) / 2
            lit = -(math.cos(am) + math.sin(am)) * 0.7071
            col = shade(mix("#4a5462", "#6e7a88", (lit + 1) / 2), rng.uniform(-0.04, 0.04))
            s.add(path(d, fill=col, stroke="#1c2028", stroke_width="0.5"))
    s.add(circle(cx, cy, Rr, fill=s.rg([(0, "#fff", 0.0), (0.7, "#000", 0.0), (1, "#000", 0.25)], cx=0.5, cy=0.5, r=0.5)))
    # ribs + finial + flag
    s.add(path("".join(f"M{cx} {cy}L{f(cx + math.cos(a) * Rr)} {f(cy + math.sin(a) * Rr)}" for a in [k * math.pi / 4 for k in range(8)]),
               stroke="#2a2e36", stroke_width="2.2"))
    s.add(path("".join(f"M{cx} {cy}L{f(cx + math.cos(a) * Rr)} {f(cy + math.sin(a) * Rr)}" for a in [k * math.pi / 4 for k in range(8)]),
               stroke="#8a94a2", stroke_width="0.7", transform="translate(-0.6 -0.6)"))
    s.add(path(f"M{cx} {cy}l34 -10 -6 10 8 10Z", fill="#000", fill_opacity="0.35", transform="translate(3 4)"))
    s.add(path(f"M{cx} {cy}l34 -10 -6 10 8 10Z", fill=s.lg([(0, "#c43a2a"), (1, "#7a1a12")], 0, 0, 1, 1), stroke="#3a0a06", stroke_width="0.8"))
    s.add(circle(cx, cy, 6, fill=s.rg([(0, "#fff1b8"), (0.5, "#d9a531"), (1, "#6a4a0a")], cx=0.38, cy=0.35, r=0.7), stroke=INK, stroke_width="0.8"))
    return s.render()


@asset("p-well", "extended", "structures", [1, 1], "Well", "Studnia")
def well(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    cx = cy = 50
    s.add(circle(cx + 3, cy + 4, 40, fill="#000", fill_opacity="0.4"))
    s.add(circle(cx, cy, 40, fill=MORTAR, stroke=INK, stroke_width="1.3"))
    n = 12
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n + 0.02, 2 * math.pi * (i + 1) / n - 0.02
        r0, r1 = 27, 39
        d = (f"M{f(cx + math.cos(a0) * r0)} {f(cy + math.sin(a0) * r0)}L{f(cx + math.cos(a0) * r1)} {f(cy + math.sin(a0) * r1)}"
             f"A{r1} {r1} 0 0 1 {f(cx + math.cos(a1) * r1)} {f(cy + math.sin(a1) * r1)}L{f(cx + math.cos(a1) * r0)} {f(cy + math.sin(a1) * r0)}"
             f"A{r0} {r0} 0 0 0 {f(cx + math.cos(a0) * r0)} {f(cy + math.sin(a0) * r0)}Z")
        am = (a0 + a1) / 2
        lit = -(math.cos(am) + math.sin(am)) * 0.7
        s.add(path(d, fill=vary(WALL_STONE, rng, l=0.06)))
        s.add(path(d, fill="#fff" if lit > 0 else "#000", fill_opacity=f2(abs(lit) * 0.22)))
    # shaft: dark, water glint deep down
    s.add(circle(cx, cy, 27, fill="#0a0806"))
    s.add(circle(cx, cy, 20, fill=s.rg([(0, "#2f6b7a"), (0.6, "#173a46"), (1, "#060a0c")], cx=0.55, cy=0.58, r=0.55)))
    s.add(ellipse(cx + 4, cy + 5, 5, 1.6, fill="#bfe6ea", fill_opacity="0.5"))
    s.add(circle(cx, cy, 27, fill="none", stroke="#000", stroke_width="3", stroke_opacity="0.6", transform="translate(1.2 1.6)"))
    # crossbeam with crank and rope
    s.add(rect(6, 46, 88, 8, fill="#000", fill_opacity="0.4", transform="translate(2.5 3.5)"))
    s.add(rect(6, 46, 88, 8, rx=1.5, fill=s.lg([(0, "#a07a52"), (1, "#5a3a22")], 0, 0, 0, 1), stroke=INK, stroke_width="0.9"))
    s.add(grain(7, 47, 86, 6, rng, horizontal=True, color="#3a2614", op=0.45))
    s.add(rect(36, 44, 28, 12, rx=5, fill="#c9b07a", stroke="#5a4628", stroke_width="0.8"))
    s.add(path("".join(f"M{x} 44.5v11" for x in range(38, 63, 3)), stroke="#7a6438", stroke_width="0.6"))
    s.add(path("M94 50h4v-9h4", fill="none", stroke="#15161a", stroke_width="2.4", stroke_linejoin="round"))
    s.add(path("M94 50h4v-9h4", fill="none", stroke="#8a8c96", stroke_width="1", stroke_linejoin="round"))
    # bucket on the rim
    s.add(circle(78, 78, 8, fill="#000", fill_opacity="0.4", transform="translate(1.5 2)"))
    s.add(circle(78, 78, 8, fill="#7a5232", stroke=INK, stroke_width="0.9"))
    s.add(circle(78, 78, 6, fill=s.rg([(0, "#3f8c99"), (1, "#173a46")], cx=0.45, cy=0.45, r=0.6), stroke=IRONC, stroke_width="1.2"))
    s.add(path("M71 78a7 7 0 0 1 14 0", fill="none", stroke="#15161a", stroke_width="0.9"))
    return s.render()


@asset("p-fence", "extended", "structures", [2, 0.3], "Fence", "Płot")
def fence(seed):
    s = Svg(200, 30, seed)
    rng = s.rng
    for y in (9, 21):
        s.add(rect(0, y - 2.4, 200, 4.8, fill="#000", fill_opacity="0.4", transform="translate(1.5 2.5)"))
        col = vary("#8a6644", rng, l=0.04)
        s.add(rect(0, y - 2.4, 200, 4.8, rx=1, fill=s.lg([(0, shade(col, 0.12)), (1, shade(col, -0.15))], 0, 0, 0, 1), stroke=INK, stroke_width="0.7"))
        s.add(grain(1, y - 1.8, 198, 3.6, rng, horizontal=True, color="#3a2614", op=0.45))
    for px in (6, 66, 134, 194):
        s.add(rect(px - 5 + 2, 15 - 5 + 3, 10, 10, fill="#000", fill_opacity="0.45"))
        s.add(rect(px - 5, 10, 10, 10, rx=1.2, fill="#6e4e32", stroke=INK, stroke_width="0.8"))
        s.add(path("".join(circle_d(px, 15, r) for r in (1.3, 2.6, 3.8)), fill="none", stroke="#3a2618", stroke_width="0.4"))
        s.add(path(f"M{px - 4} 10.6h8", stroke="#fff", stroke_opacity="0.25", stroke_width="0.6"))
    # nails
    s.add(path("".join(circle_d(px + dx, y, 0.6) for px in (6, 66, 134, 194) for dx in (-6.5, 6.5) for y in (9, 21)), fill="#1a1612"))
    return s.render()


@asset("p-castle-wall", "extended", "structures", [3, 0.9], "Castle wall", "Mur zamkowy")
def castle_wall(seed):
    """Thick wall seen from above: inner parapet (top), flagstone wall-walk, crenellated outer parapet (bottom)."""
    s = Svg(300, 90, seed)
    rng = s.rng
    s.add(path(rect_d(0, 2, 300, 86), fill="#000", fill_opacity="0.4", transform="translate(3 4)"))
    s.add(path(rect_d(0, 2, 300, 86, 1), fill=MORTAR, stroke=INK, stroke_width="1.5"))
    # inner parapet
    s.add(block_rows(s, 1, 3, 298, 12, 1, rng, minw=18, maxw=30))
    # wall-walk flagstones
    s.add(rect(1, 16, 298, 44, fill="#5a554c"))
    s.add(block_rows(s, 1, 16, 298, 44, 3, rng, base="#8a8478", minw=16, maxw=34, gap=1.3, moss=0.1))
    s.add(rect(1, 16, 298, 44, fill=s.lg([(0, "#000", 0.25), (0.2, "#000", 0), (0.8, "#000", 0), (1, "#000", 0.3)], 0, 0, 0, 1)))
    # outer parapet with merlons and crenels
    s.add(rect(1, 60, 298, 27, fill="#3a3630"))
    x = 1
    k = 0
    while x < 299:
        w = 22 if k % 2 == 0 else 14
        w = min(w, 299 - x)
        if k % 2 == 0:
            s.add(path(rect_d(x, 60, w, 27), fill="#000", fill_opacity="0.4", transform="translate(1.5 -2)"))
            s.add(block_rows(s, x, 60, w, 27, 2, rng, minw=w / 2, maxw=w, gap=1.0))
            s.add(path(f"M{f(x)} 60.6h{f(w)}", stroke="#fff", stroke_opacity="0.3", stroke_width="1"))
        else:
            s.add(ashlar(s, x + 0.5, 74, w - 1, 12.5, rng, base="#77726a"))
            s.add(rect(x, 60, w, 14, fill="#1c1a16"))
        x += w
        k += 1
    s.add(path(rect_d(0, 2, 300, 86, 1), fill="none", stroke=INK, stroke_width="1.5"))
    return s.render()


@asset("p-ruins", "extended", "structures", [3, 3], "Ruins", "Ruiny")
def ruins(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    # remnant floor tiles
    floor = P([(34, 34), (266, 34), (266, 266), (34, 266)])
    s.add(path(floor, fill="#4e4a40", fill_opacity="0.35"))
    for i in range(10):
        for j in range(10):
            if rng.random() < 0.38:
                x, y = 38 + i * 22.6, 38 + j * 22.6
                s.add(ashlar(s, x, y, 21, 21, rng, base="#8c877a", chip=0.6, moss=0.25))
    # wall stubs with gaps (thick walls of cut blocks, broken ends)
    W = 16
    walls = [(20, 20, 140, W), (196, 20, 84, W), (20, 20, W, 96), (20, 168, W, 112), (264, 20, W, 64), (264, 132, W, 148), (20, 264, 70, W),
             (150, 264, 130, W)]
    for x, y, w, h in walls:
        d = rect_d(x, y, w, h)
        s.add(path(d, fill="#000", fill_opacity="0.45", transform="translate(4 5)"))
        s.add(path(d, fill=MORTAR, stroke=INK, stroke_width="1.2"))
        horiz = w > h
        if horiz:
            s.add(block_rows(s, x + 0.8, y + 0.8, w - 1.6, h - 1.6, 2, rng, minw=12, maxw=22, moss=0.2))
        else:
            # vertical runs: rotate the bond by drawing columns
            yy = y + 0.8
            while yy < y + h - 1:
                bh = rng.uniform(12, 22)
                y1 = min(y + h - 0.8, yy + bh)
                s.add(ashlar(s, x + 1.3, yy + 0.5, w / 2 - 1.8, y1 - yy - 1, rng, moss=0.2))
                s.add(ashlar(s, x + w / 2 + 0.5, yy + 0.5 + 3, w / 2 - 1.8, max(2, y1 - yy - 4), rng, moss=0.2))
                yy = y1
    # rubble spilling from broken ends + fallen column
    for (x, y) in ((168, 28), (28, 140), (120, 272), (272, 108)):
        for _ in range(3):
            s.add(boulder(s, x + rng.uniform(-14, 14), y + rng.uniform(-14, 14), rng.uniform(4, 8), rng.uniform(3.5, 6.5), rng,
                          base="#8a8478", cracks=0, moss=0.3))
    col = rect_d(110, 150, 90, 24, 10)
    s.add(g([path(col, fill="#000", fill_opacity="0.45", transform="translate(3 5)"),
             path(col, fill=s.lg([(0, "#d4cfc2"), (0.45, "#a29d90"), (1, "#5e5a52")], 0, 0, 0, 1), stroke=INK, stroke_width="1.1"),
             path("".join(f"M{x} 151v22" for x in range(118, 200, 8)), stroke="#5a564c", stroke_width="0.7", stroke_opacity="0.6"),
             ellipse(200, 162, 6, 12, fill="#bdb7a8", stroke=INK, stroke_width="1"),
             ellipse(200, 162, 3, 7, fill="none", stroke="#6a665c", stroke_width="0.6")], transform="rotate(-24 155 162)"))
    # vegetation reclaiming it
    for _ in range(12):
        s.add(tuft(rng.uniform(40, 260), rng.uniform(40, 260), rng.uniform(7, 12), rng, n=12))
    s.add(pebbles(s, 30, 30, 240, 240, 24, rng, base="#7a7468"))
    from clib import canopy
    s.add(canopy(s, 228, 232, 30, rng, lobes=8))
    return s.render()
