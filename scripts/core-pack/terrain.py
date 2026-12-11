"""Terrain items: rock, pond, campfire (basic); lava pool, river bend, crater, cliff edge (extended)."""
import math

from clib import (INK, MOSS, MUD, STONE, WATER, boulder, blades_d, ground_patch, leaves, lerp, pebbles, tuft, water)
from hlib import embers, glow, lava_skin
from lib import P, Svg, blob, blob_pts, circle, circle_d, ellipse, f, f2, flame, g, line, mix, path, rect, shade, shadow, smooth, vary
from reg import asset


def box_clip(s, w, h):
    return s.clip(f"M0 0H{w}V{h}H0Z")


@asset("rock", "basic", "terrain", [1, 1], "Rock", "Skała")
def rock(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(blob(52, 56, 40, 32, 10, 0.2, rng), fill="#2c271f", fill_opacity="0.18"))
    s.add(boulder(s, 48, 47, 36, 29, rng, moss=0.7, cracks=2, n=10))
    s.add(pebbles(s, 14, 62, 72, 26, 5, rng, rmin=1.5, rmax=3.5))
    s.add(tuft(80, 74, 9, rng, n=12))
    return s.render()


def lily(s, cx, cy, r, rng, flower=False):
    a = rng.uniform(0, 6.3)
    notch = 0.35
    d = (f"M{f(cx)} {f(cy)}L{f(cx + math.cos(a) * r)} {f(cy + math.sin(a) * r)}"
         f"A{f(r)} {f(r)} 0 1 1 {f(cx + math.cos(a + notch) * r)} {f(cy + math.sin(a + notch) * r)}Z")
    parts = [path(d, fill="#000", fill_opacity="0.3", transform="translate(0.8 1)"),
             path(d, fill=s.rg([(0, "#8fc25a"), (0.7, "#4f8a2e"), (1, "#2f5a1a")], cx=0.38, cy=0.35, r=0.7), stroke="#1d3a10",
                  stroke_width="0.5")]
    veins = "".join(f"M{f(cx)} {f(cy)}l{f(math.cos(a + notch / 2 + k) * r * 0.85)} {f(math.sin(a + notch / 2 + k) * r * 0.85)}"
                    for k in (1.2, 2.2, 3.1, 4.0, 5.0))
    parts.append(path(veins, stroke="#2f5a1a", stroke_width="0.3", stroke_opacity="0.6"))
    if flower:
        pet = "".join(path_petal(cx + r * 0.1, cy - r * 0.1, r * 0.55, 2 * math.pi * k / 8) for k in range(8))
        parts.append(path(pet, fill="#fbe8f0", stroke="#c97a9a", stroke_width="0.3"))
        parts.append(circle(cx + r * 0.1, cy - r * 0.1, r * 0.16, fill="#ffd84a"))
    return g(parts)


def path_petal(cx, cy, L, a):
    c, s_ = math.cos(a), math.sin(a)
    tx, ty = cx + c * L, cy + s_ * L
    w = L * 0.35
    mx, my = cx + c * L * 0.5, cy + s_ * L * 0.5
    return f"M{f(cx)} {f(cy)}Q{f(mx - s_ * w)} {f(my + c * w)} {f(tx)} {f(ty)}Q{f(mx + s_ * w)} {f(my - c * w)} {f(cx)} {f(cy)}Z"


def reeds(cx, cy, size, rng, n=9):
    parts = [path(blades_d(cx, cy, size, rng, n * 2), fill="#4d6b2a"),
             path(blades_d(cx - 1, cy - 1, size * 0.8, rng, n), fill="#8aa84a")]
    heads = []
    for _ in range(max(2, n // 3)):
        a = rng.uniform(0, 6.3)
        rr = size * rng.uniform(0.3, 0.6)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        heads.append(f"M{f(x)} {f(y)}l{f(math.cos(a) * size * 0.22)} {f(math.sin(a) * size * 0.22)}")
    parts.append(path("".join(heads), stroke="#5a3a1e", stroke_width=f2(size * 0.09), stroke_linecap="round"))
    parts.append(path("".join(heads), stroke="#8a5a30", stroke_width=f2(size * 0.04), stroke_linecap="round", transform="translate(-0.3 -0.3)"))
    return g(parts)


@asset("pond", "basic", "terrain", [2, 2], "Pond", "Staw")
def pond(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    pts = blob_pts(100, 100, 84, 74, 15, 0.1, rng)
    outer = smooth(pts)
    inner_pts = [(100 + (x - 100) * 0.86, 100 + (y - 100) * 0.86) for x, y in pts]
    inner = smooth(inner_pts)
    # muddy bank, darker where wet
    s.add(path(outer, fill="#000", fill_opacity="0.15", transform="translate(2 3)"))
    s.add(ground_patch(s, outer, rng, 14, 24, 186, 176, base=MUD, n=160))
    s.add(path(inner, fill="none", stroke="#2c2014", stroke_width="7", stroke_opacity="0.55"))
    s.add(water(s, inner, 26, 34, 174, 166, rng, ripples=9, sparkle=14))
    # lily pads
    for _ in range(6):
        a, rr = rng.uniform(0, 6.3), rng.uniform(25, 52)
        s.add(lily(s, 100 + math.cos(a) * rr, 100 + math.sin(a) * rr * 0.85, rng.uniform(5, 8), rng, flower=rng.random() < 0.4))
    # stones and reeds on the bank
    for i in range(6):
        k = rng.randrange(len(pts))
        x, y = pts[k]
        x, y = lerp(100, x, 0.95), lerp(100, y, 0.95)
        s.add(boulder(s, x, y, rng.uniform(5, 9), rng.uniform(4, 7), rng, moss=0.4 if rng.random() < 0.5 else 0, cracks=0))
    for k in (2, 6, 11):
        x, y = pts[k]
        s.add(reeds(lerp(100, x, 0.9), lerp(100, y, 0.9), 16, rng))
    for k in range(0, len(pts), 2):
        x, y = pts[k]
        s.add(tuft(lerp(100, x, 1.02), lerp(100, y, 1.02), rng.uniform(7, 11), rng, n=12))
    return s.render()


@asset("campfire", "basic", "markers", [1, 1], "Campfire", "Ognisko", layer="objects")
def campfire(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(glow(s, 50, 50, 50, "#ff8a2a", 0.32, "#ffd36b"))
    # scorched ground + ash bed
    s.add(path(blob(50, 52, 34, 32, 10, 0.15, rng), fill="#2a2118", fill_opacity="0.55"))
    s.add(circle(50, 50, 22, fill=s.rg([(0, "#3a2a20"), (0.7, "#5a524a"), (1, "#7a746a")], cx=0.5, cy=0.5, r=0.5)))
    # stone ring
    n = 10
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.15, 0.15)) / n
        x, y = 50 + math.cos(a) * 28, 50 + math.sin(a) * 28
        s.add(boulder(s, x, y, rng.uniform(6.5, 8.5), rng.uniform(5.5, 7), rng, base=vary("#8a857a", rng, l=0.05), cracks=0, top=0.5))
    # logs (charred ends)
    for a in (0.5, 2.6, 4.6):
        c, s_ = math.cos(a), math.sin(a)
        x0, y0 = 50 + c * 22, 50 + s_ * 22
        x1, y1 = 50 - c * 6, 50 - s_ * 6
        s.add(line(x0 + 1, y0 + 1.5, x1 + 1, y1 + 1.5, stroke="#000", stroke_opacity="0.4", stroke_width="7", stroke_linecap="round"))
        s.add(line(x0, y0, x1, y1, stroke=INK, stroke_width="7.4", stroke_linecap="round"))
        s.add(line(x0, y0, x1, y1, stroke=s.lg([(0, "#6b4a30"), (0.6, "#3a2618"), (1, "#140c08")], x0, y0, x1, y1, user=True), stroke_width="6",
                   stroke_linecap="round"))
        s.add(line(x0 - s_ * 1.2, y0 + c * 1.2 - 1, lerp(x0, x1, 0.6) - s_ * 1.2, lerp(y0, y1, 0.6) + c * 1.2 - 1, stroke="#a07a52",
                   stroke_width="0.8", stroke_opacity="0.6"))
        s.add(circle(x0, y0, 3, fill="#b89068", stroke="#3a2618", stroke_width="0.6"))
    s.add(embers(s, 34, 34, 32, 32, 26, rng, rmax=1.1))
    s.add(flame(50, 50, 10, rng, s))
    return s.render()


@asset("p-lava", "extended", "terrain", [2, 2], "Lava pool", "Jezioro lawy")
def lava(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    pts = blob_pts(100, 100, 82, 74, 13, 0.16, rng)
    outer = smooth(pts)
    inner = smooth([(100 + (x - 100) * 0.8, 100 + (y - 100) * 0.8) for x, y in pts])
    s.add(glow(s, 100, 100, 100, "#ff6a12", 0.35, "#ffb03a"))
    s.add(path(outer, fill="#000", fill_opacity="0.3", transform="translate(3 4)"))
    s.add(path(outer, fill=s.rg([(0, "#3a1a10"), (0.8, "#2a1712"), (1, "#1a120e")], cx=0.5, cy=0.5, r=0.5), stroke="#0e0906", stroke_width="1.5"))
    # basalt rim chunks
    for i in range(0, len(pts)):
        x, y = pts[i]
        s.add(boulder(s, lerp(100, x, 0.9), lerp(100, y, 0.9), rng.uniform(7, 12), rng.uniform(5, 9), rng, base=vary("#3a3330", rng, l=0.04),
                      cracks=0, sh=False))
    s.add(path(inner, fill="none", stroke="#ff7a12", stroke_width="6", stroke_opacity="0.5"))
    s.add(lava_skin(s, inner, rng, 34, 40, 166, 160, crust_n=16))
    s.add(path(inner, fill="none", stroke="#1a0c08", stroke_width="1.6"))
    s.add(embers(s, 30, 30, 140, 140, 30, rng))
    return s.render()


@asset("p-river", "extended", "terrain", [3, 3], "River bend", "Zakole rzeki")
def river(seed):
    """Quarter bend: enters at the left edge (centre y=75) and leaves at the bottom edge (centre x=225),
    half-width 42 at both ends so pieces can be chained (rotate for other directions)."""
    s = Svg(300, 300, seed)
    rng = s.rng
    R, hw = 225, 42
    N = 24
    wob = [math.sin(math.pi * i / N) * rng.uniform(-5, 5) for i in range(N + 1)]
    wob = [(wob[i - 1] + wob[i] + wob[min(N, i + 1)]) / 3 if 0 < i < N else 0 for i in range(N + 1)]

    def arc(rad, extra=0.0, sign=1):
        out = []
        for i in range(N + 1):
            t = i / N
            a = -math.pi / 2 + t * math.pi / 2   # from straight up (left edge) to straight right (bottom edge)
            rr = rad + wob[i] * sign + extra * math.sin(math.pi * t)
            out.append((0 + math.cos(a) * rr, 300 + math.sin(a) * rr))
        return out

    outer = arc(R + hw, 4, 1)
    inner = arc(R - hw, -3, 1)
    # extend straight past the box so the ends are clean when clipped
    outer = [(outer[0][0] - 8, outer[0][1])] + outer + [(outer[-1][0], outer[-1][1] + 8)]
    inner = [(inner[0][0] - 8, inner[0][1])] + inner + [(inner[-1][0], inner[-1][1] + 8)]
    wat = smooth(outer, close=False)[:-0 or None] + "L" + smooth(inner[::-1], close=False)[1:] + "Z"
    bank_o = arc(R + hw + 16, 6)
    bank_i = arc(R - hw - 16, -6)
    bank_o = [(bank_o[0][0] - 8, bank_o[0][1])] + bank_o + [(bank_o[-1][0], bank_o[-1][1] + 8)]
    bank_i = [(bank_i[0][0] - 8, bank_i[0][1])] + bank_i + [(bank_i[-1][0], bank_i[-1][1] + 8)]
    bank = smooth(bank_o, close=False) + "L" + smooth(bank_i[::-1], close=False)[1:] + "Z"
    parts = []
    parts.append(path(bank, fill=s.lg([(0, "#6e5a3a"), (1, "#4f3f28")], 0, 0, 1, 1)))
    parts.append(speckle_bank(s, bank, rng))
    parts.append(path(wat, fill="#2a2014", fill_opacity="0.6", transform="translate(1.5 2)"))
    parts.append(water(s, wat, 0, 30, 270, 300, rng, ripples=0, sparkle=0, shore=False))
    # flow lines following the bend
    fl = []
    for _ in range(26):
        rr = R + rng.uniform(-hw * 0.75, hw * 0.75)
        a0 = rng.uniform(-math.pi / 2, -0.15)
        L = rng.uniform(0.08, 0.2)
        x0, y0 = math.cos(a0) * rr, 300 + math.sin(a0) * rr
        x1, y1 = math.cos(a0 + L) * rr, 300 + math.sin(a0 + L) * rr
        fl.append(f"M{f(x0)} {f(y0)}A{f(rr)} {f(rr)} 0 0 1 {f(x1)} {f(y1)}")
    parts.append(path("".join(fl), fill="none", stroke="#cfeeea", stroke_width="1", stroke_opacity="0.4", stroke_linecap="round"))
    # shallows along both banks + foam
    edge_o, edge_i = smooth(outer, close=False), smooth(inner, close=False)
    for e in (edge_o, edge_i):
        parts.append(path(e, fill="none", stroke="#5fa3a3", stroke_width="9", stroke_opacity="0.45"))
        parts.append(path(e, fill="none", stroke="#e6f6f2", stroke_width="1.6", stroke_opacity="0.55", stroke_dasharray="7 5 2 6"))
    # stones, reeds and grass on the banks
    for i in range(3, N - 2, 2):
        side = rng.choice([0, 1])
        x, y = (bank_o if side else bank_i)[i + 1]
        x2, y2 = (outer if side else inner)[i + 1]
        bx, by = lerp(x2, x, 0.45), lerp(y2, y, 0.45)
        if rng.random() < 0.55:
            parts.append(boulder(s, bx, by, rng.uniform(4, 7), rng.uniform(3.5, 6), rng, moss=0.4, cracks=0))
        else:
            parts.append(reeds(bx, by, rng.uniform(10, 14), rng, n=7))
    for i in range(0, N + 1, 2):
        for src in (bank_o, bank_i):
            x, y = src[i + 1]
            parts.append(tuft(x, y, rng.uniform(8, 12), rng, n=12))
    s.add(g(parts, clip_path=box_clip(s, 300, 300)))
    return s.render()


def speckle_bank(s, d, rng):
    from lib import speckle
    return speckle(s, 0, 0, 300, 300, 500, ["#3a2e1c", "#8a7650", "#5a4a30"], rmin=0.4, rmax=1.4, op=0.6, clip=s.clip(d))


@asset("p-crater", "extended", "terrain", [2, 2], "Crater", "Krater")
def crater(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    pts = blob_pts(100, 100, 56, 51, 14, 0.12, rng)
    rim = smooth([(100 + (x - 100) * 1.22, 100 + (y - 100) * 1.22) for x, y in pts])
    bowl = smooth(pts)
    floor = smooth([(100 + (x - 100) * 0.5 + 4, 100 + (y - 100) * 0.5 + 4) for x, y in pts])
    # ejecta + scorched ground
    s.add(path(blob(100, 100, 84, 80, 18, 0.12, rng), fill="#2a2218", fill_opacity="0.35"))
    s.add(path(rim, fill="#000", fill_opacity="0.25", transform="translate(3 4)"))
    s.add(path(rim, fill=s.rg([(0, "#8a7656"), (0.75, "#6e5a3e"), (1, "#57472f")], cx=0.42, cy=0.4, r=0.6), stroke=INK, stroke_width="1.2"))
    # lit outer rim on the top-left
    s.add(path(rim, fill="none", stroke="#d8c59a", stroke_width="3", stroke_opacity="0.35", transform="translate(-1.5 -1.5)"))
    # bowl: inner wall in shadow on the top-left, lit on the bottom-right
    s.add(path(bowl, fill=s.lg([(0, "#1f170f"), (0.45, "#3e3020"), (1, "#a68e66")], 0, 0, 1, 1), stroke="#1a120a", stroke_width="1"))
    s.add(path(floor, fill=s.rg([(0, "#5a4a34"), (1, "#3a2e20")], cx=0.5, cy=0.5, r=0.6)))
    cl = s.clip(bowl)
    # terraces / slump lines and cracks
    lines = []
    for k in (0.68, 0.82):
        lines.append(smooth([(100 + (x - 100) * k + 2, 100 + (y - 100) * k + 2) for x, y in pts]))
    s.add(g([path("".join(lines), fill="none", stroke="#1a120a", stroke_width="0.8", stroke_opacity="0.5")], clip_path=cl))
    cr = []
    for i in range(9):
        a = 2 * math.pi * i / 9 + rng.uniform(-0.2, 0.2)
        x, y = 100 + math.cos(a) * 60, 100 + math.sin(a) * 55
        seg = [(x, y)]
        for _ in range(3):
            a += rng.uniform(-0.5, 0.5)
            x += math.cos(a) * 7.5
            y += math.sin(a) * 7.5
            seg.append((x, y))
        cr.append(P(seg, close=False))
    s.add(path("".join(cr), fill="none", stroke="#1a120a", stroke_width="1", stroke_opacity="0.7", stroke_linecap="round"))
    # debris on the rim and outside
    s.add(pebbles(s, 22, 22, 156, 156, 22, rng, base="#7a6a52", rmin=1.4, rmax=3.6))
    for _ in range(5):
        a = rng.uniform(0, 6.3)
        rr = rng.uniform(66, 74)
        s.add(boulder(s, 100 + math.cos(a) * rr, 100 + math.sin(a) * rr, rng.uniform(5, 8), rng.uniform(4, 6.5), rng, base="#7d6e58", cracks=0))
    s.add(embers(s, 70, 70, 60, 60, 10, rng, rmax=0.8))
    return s.render()


@asset("p-cliff", "extended", "terrain", [3, 1], "Cliff edge", "Krawędź klifu")
def cliff(seed):
    """Top ground in the upper part, a jagged edge, then the rock face falling away (toward the bottom of the cell)."""
    s = Svg(300, 100, seed)
    rng = s.rng
    parts = []
    # cliff edge line
    edge = [(-5, 42)]
    x = -5
    while x < 305:
        x += rng.uniform(10, 22)
        edge.append((x, 42 + rng.uniform(-9, 7)))
    top_d = P([(-5, -5), (305, -5)] + edge[::-1])
    # face: columns from the edge down to the bottom, each lit on the left
    cols = []
    for i in range(len(edge) - 1):
        (xa, ya), (xb, yb) = edge[i], edge[i + 1]
        bot = 100 + rng.uniform(-4, 6)
        xm = (xa + xb) / 2 + rng.uniform(-3, 3)
        cols.append((xa, ya, xb, yb, xm, bot))
    face_d = P(edge + [(305, 105), (-5, 105)])
    parts.append(path(face_d, fill=s.lg([(0, "#7a7366"), (0.5, "#4e4a42"), (1, "#24221e")], 0, 0, 0, 1)))
    for xa, ya, xb, yb, xm, bot in cols:
        d = P([(xa, ya), (xb, yb), (xm + (xb - xa) * 0.25, bot), (xm - (xb - xa) * 0.35, bot)])
        parts.append(path(d, fill="#fff", fill_opacity=f2(rng.uniform(0.02, 0.1))))
        parts.append(path(P([(xa, ya), (xm, (ya + bot) / 2 + rng.uniform(-6, 6)), (xm - (xb - xa) * 0.35, bot)], close=False), fill="none",
                          stroke="#15130f", stroke_width="1", stroke_opacity="0.55"))
    # strata lines
    st = []
    for k in range(3):
        y0 = 58 + k * 13
        pts = [(x_, y0 + rng.uniform(-3, 3)) for x_ in range(-5, 310, 15)]
        st.append(smooth(pts, close=False))
    parts.append(path("".join(st), fill="none", stroke="#15130f", stroke_width="0.8", stroke_opacity="0.35"))
    parts.append(path("".join(st), fill="none", stroke="#b8b0a0", stroke_width="0.6", stroke_opacity="0.25", transform="translate(0 1.2)"))
    # fog / depth at the bottom
    parts.append(rect(-5, 70, 310, 35, fill=s.lg([(0, "#0a0a0a", 0), (1, "#0a0a0a", 0.55)], 0, 0, 0, 1)))
    # top ground: grassy, with a lit lip
    parts.append(path(top_d, fill=s.lg([(0, "#6f7f46"), (1, "#5b6a38")], 0, 0, 0, 1)))
    from lib import speckle
    parts.append(speckle(s, 0, 0, 300, 50, 260, ["#3e4a22", "#8a9a58", "#4f5a2e"], rmin=0.4, rmax=1.3, op=0.6, clip=s.clip(top_d)))
    lip = P(edge, close=False)
    parts.append(path(lip, fill="none", stroke="#9a9282", stroke_width="7", stroke_linejoin="round"))
    parts.append(path(lip, fill="none", stroke="#c9c0ac", stroke_width="2.5", stroke_linejoin="round", transform="translate(0 -2)"))
    parts.append(path(lip, fill="none", stroke=INK, stroke_width="1.2", stroke_linejoin="round", transform="translate(0 3.5)"))
    for i in range(0, len(edge), 2):
        x_, y_ = edge[i]
        parts.append(tuft(x_ + rng.uniform(-4, 4), y_ - rng.uniform(6, 14), rng.uniform(6, 9), rng, n=10))
    for _ in range(4):
        parts.append(boulder(s, rng.uniform(20, 280), rng.uniform(10, 28), rng.uniform(5, 9), rng.uniform(4, 7), rng, moss=0.3, cracks=0))
    parts.append(pebbles(s, 0, 50, 300, 40, 8, rng, base="#6e685c"))
    s.add(g(parts, clip_path=box_clip(s, 300, 100)))
    return s.render()
