"""City Rooftops group (r- ids), part 2: flat roof terraces, desert roof, greenhouse, small fillers and a burnt-out shell.
See rcity.py for the conventions."""
import math

from lib import INK, P, Svg, blob, circle, circle_d, ellipse, f, f2, g, line, mix, path, planks, rect, rect_d, shade, shadow, smooth, speckle, vary
from reg import asset
from rcity import G, L, tags
from rlib import (ADOBE, LEAD, LEAD_D, PLASTER, bargeboard, building_shadow, chimney_brick, chimney_stone, clay_tiles, coping_strip, deck_tiles,
                  finial, finial_gold, gutter, hatch_open, ivy, jar, laundry, moss, parapet_ring, pigeon, pot_plant, pyramid, ridge_tiles, roof_face,
                  shakes, shingle_patch, smoke, soft_line, thatch, thatch_ridge)


@asset("r-flat-terrace", G, "structures", [2, 2], "Flat roof terrace (laundry, plants)", "Płaski taras na dachu (pranie, rośliny)",
       tags=tags("flat roof", "terrace", "rooftop", "laundry", "plants", "southern", "płaski dach", "taras", "pranie", "rośliny", "południe"))
def flat_terrace(seed):
    s = Svg(200, 200, seed)
    parts = L([building_shadow(s, rect_d(6, 6, 188, 188))])
    parts.append(deck_tiles(s, 6, 6, 188, 188, "#b8673c"))
    parts.append(parapet_ring(s, 6, 6, 194, 194, 9, plaster=PLASTER))
    parts.append(hatch_open(s, 26, 34, 20, 24))
    # a rolled rug, water jars, potted lemon tree and herbs along the wall
    parts.append(rect(120, 150, 52, 13, rx=6, fill="#000", fill_opacity="0.3", transform="translate(3 4)"))
    parts.append(rect(120, 150, 52, 13, rx=6, fill="#8e2a22", stroke="#3a0e0a", stroke_width="0.8"))
    parts.append(path("M128 150v13M136 150v13M144 150v13M152 150v13M160 150v13", stroke="#d8a84a", stroke_width="1.2", stroke_opacity="0.7"))
    for jx, jy, r in ((30, 170, 7), (44, 176, 6), (30, 155, 5.5)):
        parts.append(jar(s, jx, jy, r))
    parts.append(pot_plant(s, 168, 36, 15, flowers=["#f2d640", "#f8e070", "#e8c020"]))
    for k, px in enumerate((70, 88, 106, 124)):
        parts.append(pot_plant(s, px, 21, 6.5, flowers=(["#d83a4a", "#f080a0"] if k % 2 else None)))
    # washing line between two poles
    for px, py in ((40, 104), (170, 86)):
        parts.append(circle(px + 2, py + 3, 2.6, fill="#000", fill_opacity="0.35"), circle(px, py, 2.4, fill="#6e4726", stroke=INK, stroke_width="0.7"))
    parts.append(laundry(s, (40, 104), (170, 86), ["#f2ede0", "#5a7ab0", "#d8c078", "#f2ede0", "#a8402e", "#e8e4da"]))
    parts.append(pigeon(s, 100, 9, 4, "#a0a3a8"))
    s.add(g(parts))
    return s.render()


def whitewash_dome(s, cx, cy, R, col="#efe8d8"):
    rng = s.rng
    d = circle_d(cx, cy, R)
    parts = [shadow(d, R * 0.14, R * 0.18, 0.5, soft=4),
             circle(cx, cy, R, fill=s.rg([(0, "#fffdf6"), (0.5, col), (0.88, shade(col, -0.12)), (1, shade(col, -0.26))], cx=0.38, cy=0.36, r=0.7)),
             circle(cx, cy, R, fill="none", stroke=shade(col, -0.5), stroke_width="1.3")]
    cracks = []
    for _ in range(5):
        a = rng.uniform(0, 6.283)
        r0 = R * rng.uniform(0.4, 0.9)
        pts = [(cx + math.cos(a) * r0, cy + math.sin(a) * r0)]
        for _ in range(3):
            a += rng.uniform(-0.15, 0.15)
            r0 = min(R - 1, r0 + rng.uniform(3, 7))
            pts.append((cx + math.cos(a) * r0, cy + math.sin(a) * r0))
        cracks.append(P(pts, close=False))
    parts.append(path("".join(cracks), fill="none", stroke="#8a7a5a", stroke_width="0.6", stroke_opacity="0.7"))
    parts.append(path(blob(cx + R * 0.35, cy + R * 0.42, R * 0.3, R * 0.16, 8, 0.4, rng), fill="#b89a6a", fill_opacity="0.25"))
    parts.append(circle(cx, cy, R * 0.1, fill=s.rg([(0, "#7ac0d8"), (1, "#1f5a78")], cx=0.35, cy=0.35), stroke="#163a4a", stroke_width="0.8"))
    parts.append(finial_gold(s, cx, cy, R * 0.05 + 1.5))
    return g(parts)


def mud_deck(s, x, y, w, h, base=ADOBE):
    rng = s.rng
    parts = [rect(x, y, w, h, fill=s.lg([(0, shade(base, 0.06)), (1, shade(base, -0.06))], 0, 0, 1, 1))]
    blot = "".join(blob(rng.uniform(x, x + w), rng.uniform(y, y + h), rng.uniform(8, 22), rng.uniform(5, 14), 8, 0.35, rng) for _ in range(int(w * h / 1600)))
    parts.append(path(blot, fill=shade(base, 0.08), fill_opacity="0.35"))
    blot = "".join(blob(rng.uniform(x, x + w), rng.uniform(y, y + h), rng.uniform(6, 16), rng.uniform(4, 10), 8, 0.35, rng) for _ in range(int(w * h / 2200)))
    parts.append(path(blot, fill=shade(base, -0.12), fill_opacity="0.25"))
    cracks = []
    for _ in range(int(w * h / 2500)):
        px, py = rng.uniform(x, x + w), rng.uniform(y, y + h)
        pts = [(px, py)]
        a = rng.uniform(0, 6.283)
        for _ in range(4):
            a += rng.uniform(-0.8, 0.8)
            px += math.cos(a) * rng.uniform(3, 7)
            py += math.sin(a) * rng.uniform(3, 7)
            pts.append((px, py))
        cracks.append(P(pts, close=False))
    parts.append(path("".join(cracks), fill="none", stroke=shade(base, -0.35), stroke_width="0.6", stroke_opacity="0.6"))
    parts.append(speckle(s, x, y, w, h, int(w * h / 110), [shade(base, -0.25), shade(base, 0.2)], 0.3, 0.9, 0.5))
    # protruding roof beams (vigas) along the drainage edge
    return g(parts, clip_path=s.clip(rect_d(x, y, w, h)))


@asset("r-flat-desert", G, "structures", [3, 3], "Desert house roof (dome, wind tower)", "Dach domu pustynnego (kopuła, wieża wiatrowa)",
       tags=tags("desert", "flat roof", "adobe", "dome", "wind tower", "awning", "calimshan", "pustynia", "płaski dach", "glina", "kopuła", "markiza"))
def flat_desert(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    parts = L([building_shadow(s, rect_d(8, 8, 284, 284))])
    parts.append(mud_deck(s, 8, 8, 284, 284))
    # drainage spouts poking out of the south and east parapets
    for (sx, sy, w, h) in ((80, 290, 6, 14), (210, 290, 6, 14), (290, 120, 14, 6)):
        parts.append(rect(sx, sy, w, h, fill="#000", fill_opacity="0.35", transform="translate(3 4)"),
                     rect(sx, sy, w, h, rx=1, fill="#8a6a42", stroke="#3a2a14", stroke_width="0.7"))
    parts.append(parapet_ring(s, 8, 8, 292, 292, 11, plaster="#d6b07a"))
    parts.append(whitewash_dome(s, 196, 110, 58))
    # wind catcher: square tower with louvred vents on four sides
    wx, wy, ww = 40, 40, 46
    parts.append(shadow(rect_d(wx, wy, ww, ww), 10, 13, 0.5, soft=4))
    parts.append(rect(wx, wy, ww, ww, rx=2, fill=s.lg([(0, "#e0bf8a"), (1, "#a8834e")], 0, 0, 1, 1), stroke="#4a3418", stroke_width="1.2"))
    parts.append(rect(wx + 7, wy + 7, ww - 14, ww - 14, fill="#3a2a16"))
    slats = "".join(f"M{wx + 7} {wy + 7 + k * 4}H{wx + ww - 7}" for k in range(1, 8))
    parts.append(path(slats, stroke="#a0804e", stroke_width="1.6"))
    for (vx, vy, vw, vh) in ((wx + 10, wy - 3, ww - 20, 3), (wx + 10, wy + ww, ww - 20, 3), (wx - 3, wy + 10, 3, ww - 20), (wx + ww, wy + 10, 3, ww - 20)):
        parts.append(rect(vx, vy, vw, vh, fill="#1a120a"))
    # striped awning over cushions and a low table
    ax, ay, aw, ah = 40, 178, 130, 84
    parts.append(rect(ax + 10, ay + 8, aw - 20, ah - 16, fill="#7a2a2a"))
    parts.append(rect(ax + 16, ay + 14, aw - 32, ah - 28, fill="#c8963a", fill_opacity="0.55"))
    parts.append(path(P([(ax, ay), (ax + aw, ay), (ax + aw + 4, ay + ah), (ax - 4, ay + ah)]), fill="#000", fill_opacity="0.35",
                      transform="translate(8 11)"))
    stripes = []
    for k in range(10):
        x0 = ax + aw * k / 10
        if k % 2 == 0:
            stripes.append(P([(x0, ay), (x0 + aw / 10, ay), (x0 + aw / 10 + (4 if k > 4 else -4) * (k - 4.5) / 4.5, ay + ah),
                              (x0 + (4 if k > 4 else -4) * (k - 4.5) / 4.5, ay + ah)]))
    aw_d = P([(ax, ay), (ax + aw, ay), (ax + aw + 4, ay + ah), (ax - 4, ay + ah)])
    parts.append(path(aw_d, fill="#f0e6d0"))
    parts.append(path("".join(stripes), fill="#2f6a8a"))
    parts.append(path(aw_d, fill=s.lg([(0, "#fff", 0.2), (0.5, "#000", 0.0), (1, "#000", 0.3)], 0, 0, 0, 1)))
    parts.append(path(aw_d, fill="none", stroke="#3a2a14", stroke_width="1.1"))
    scallops = "".join(f"M{f(ax - 4 + (aw + 8) * k / 13)} {ay + ah}q{f((aw + 8) / 26)} 5 {f((aw + 8) / 13)} 0" for k in range(13))
    parts.append(path(scallops, fill="#2f6a8a", stroke="#1a3a4a", stroke_width="0.6"))
    for px, py in ((ax - 4, ay + ah), (ax + aw + 4, ay + ah)):
        parts.append(circle(px, py, 2.6, fill="#4a3018", stroke=INK, stroke_width="0.7"))
    # date-drying mat, water jars, hatch
    parts.append(rect(214, 210, 56, 40, rx=2, fill="#000", fill_opacity="0.3", transform="translate(3 4)"))
    parts.append(rect(214, 210, 56, 40, rx=2, fill="#c8a86a", stroke="#6a5028", stroke_width="0.8"))
    weave = "".join(f"M{214 + k * 4} 210v40" for k in range(1, 14))
    parts.append(path(weave, stroke="#8a6a3a", stroke_width="0.5", stroke_opacity="0.6"))
    dates = "".join(circle_d(rng.uniform(218, 266), rng.uniform(214, 246), rng.uniform(1.4, 2)) for _ in range(70))
    parts.append(path(dates, fill="#5a2410", stroke="#2a0e04", stroke_width="0.3"))
    parts.append(path(dates, fill="#c06a3a", fill_opacity="0.4", transform="translate(-0.4 -0.4) scale(1)"))
    for jx, jy, r in ((254, 40, 9), (270, 52, 7.5), (250, 60, 7)):
        parts.append(jar(s, jx, jy, r, col="#c08048"))
    parts.append(hatch_open(s, 120, 30, 22, 26))
    parts.append(pigeon(s, 200, 52, 30, "#a0a3a8"))
    s.add(g(parts))
    return s.render()


@asset("r-greenhouse", G, "structures", [2, 3], "Alchemist's greenhouse (glass roof)", "Oranżeria alchemika (szklany dach)",
       tags=tags("greenhouse", "glass", "alchemist", "herbalist", "garden", "magic", "oranżeria", "szklarnia", "szkło", "alchemik", "zielarz", "magia"))
def greenhouse(seed):
    s = Svg(200, 300, seed)
    rng = s.rng
    x0, y0, x1, y1, RX = 12, 12, 188, 288, 100
    parts = L([building_shadow(s, rect_d(x0, y0, x1 - x0, y1 - y0))])
    from clib import canopy, LEAF
    inside = [rect(x0, y0, x1 - x0, y1 - y0, fill="#4a3a26")]
    inside.append(speckle(s, x0, y0, x1 - x0, y1 - y0, 200, ["#2a1e12", "#6a5436"], 0.4, 1.2, 0.6))
    # planting beds along both sides, a path in the middle
    inside.append(rect(RX - 12, y0, 24, y1 - y0, fill="#8a7a62"))
    inside.append(speckle(s, RX - 12, y0, 24, y1 - y0, 120, ["#5a4e3e", "#b0a28a"], 0.4, 1.2, 0.6))
    pal_glow = [("#1c3a2a", "#2f6a4a", "#4fa07a", "#a8f0c8"), ("#2a1a3a", "#4a2a6a", "#8a4ab0", "#e0b0ff")]
    for (cx, cy, r, pal) in ((44, 50, 26, LEAF), (150, 64, 24, pal_glow[0]), (48, 132, 22, pal_glow[1]), (152, 150, 27, LEAF),
                             (46, 214, 25, LEAF), (152, 236, 23, pal_glow[0]), (100, 266, 14, pal_glow[1])):
        inside.append(canopy(s, cx, cy, r, rng, pal=pal, lobes=9, sh=True))
    glow = []
    for _ in range(26):
        gx, gy = rng.uniform(x0 + 10, x1 - 10), rng.uniform(y0 + 10, y1 - 10)
        c = rng.choice(["#9af0ff", "#ff9af0", "#f8f080"])
        glow.append(circle(gx, gy, 3.6, fill=c, fill_opacity="0.25"))
        glow.append(circle(gx, gy, 1.3, fill=c))
    inside.append(g(glow))
    parts.append(g(inside, clip_path=s.clip(rect_d(x0, y0, x1 - x0, y1 - y0))))
    # glass panes in an iron frame: west plane lit, east plane darker, a few broken panes
    cols_w, rows_n = 4, 9
    panes_lit, panes_dk, broken, refl = [], [], [], []
    for side, (ax, bx) in enumerate(((x0, RX), (RX, x1))):
        pw = (bx - ax) / cols_w
        ph = (y1 - y0) / rows_n
        for i in range(cols_w):
            for j in range(rows_n):
                d = rect_d(ax + i * pw + 1.2, y0 + j * ph + 1.2, pw - 2.4, ph - 2.4)
                if rng.random() < 0.05:
                    bxp, byp = ax + i * pw + pw / 2, y0 + j * ph + ph / 2
                    for _ in range(3):
                        ex, ey = ax + i * pw + rng.uniform(2, pw - 2), y0 + j * ph + rng.uniform(2, ph - 2)
                        broken.append(f"M{f(ex)} {f(ey)}l{f(rng.uniform(-5, 5))} {f(rng.uniform(-5, 5))}l{f(rng.uniform(-3, 3))} {f(rng.uniform(2, 5))}z")
                    continue
                (panes_lit if side == 0 else panes_dk).append(d)
                if rng.random() < 0.5:
                    px, py = ax + i * pw + 3, y0 + j * ph + 3
                    refl.append(f"M{f(px)} {f(py + ph * 0.5)}l{f(pw * 0.5)} {f(-ph * 0.5)}h{f(pw * 0.2)}l{f(-pw * 0.7)} {f(ph * 0.7)}z")
    parts.append(path("".join(panes_lit), fill="#cfe8ec", fill_opacity="0.32"))
    parts.append(path("".join(panes_dk), fill="#8ab0bc", fill_opacity="0.42"))
    parts.append(path("".join(broken), fill="#e8f6f8", fill_opacity="0.5", stroke="#fff", stroke_opacity="0.7", stroke_width="0.4"))
    parts.append(path("".join(refl), fill="#fff", fill_opacity="0.22"))
    frame = "".join(f"M{f(x0 + (RX - x0) * i / cols_w)} {y0}V{y1}M{f(RX + (x1 - RX) * i / cols_w)} {y0}V{y1}" for i in range(cols_w + 1))
    frame += "".join(f"M{x0} {f(y0 + (y1 - y0) * j / rows_n)}H{x1}" for j in range(rows_n + 1))
    parts.append(path(frame, stroke="#000", stroke_opacity="0.3", stroke_width="2.4", transform="translate(1.5 2)"))
    parts.append(path(frame, stroke="#26302c", stroke_width="2.4"))
    parts.append(path(frame, stroke="#6a8078", stroke_width="0.7", stroke_opacity="0.7", transform="translate(-0.5 -0.5)"))
    parts.append(line(RX, y0 - 3, RX, y1 + 3, stroke="#1c2420", stroke_width="5"), line(RX, y0 - 3, RX, y1 + 3, stroke="#5a6e66", stroke_width="1.6"))
    for yy in (y0 - 3, y1 + 3):
        parts.append(finial_gold(s, RX, yy, 3.6))
    parts.append(path(rect_d(x0, y0, x1 - x0, y1 - y0), fill="none", stroke="#1c2420", stroke_width="3"))
    s.add(g(parts))
    return s.render()


@asset("r-lean-to", G, "structures", [1, 2], "Lean-to shed roof", "Dach przybudówki",
       tags=tags("lean-to", "shed", "outbuilding", "shingle", "przybudówka", "szopa", "komórka", "gont"))
def lean_to(seed):
    s = Svg(100, 200, seed)
    parts = L([shadow(rect_d(0, 8, 92, 184), 8, 10, 0.45, soft=4)])
    parts.append(roof_face(s, [(0, 8), (92, 8), (92, 192), (0, 192)], "E", (92, 8), shakes("#7f6a52"), light=-0.12))
    parts.append(shingle_patch(s, 30, 120, 34, 30, "#7f6a52", vertical=True))
    parts.append(bargeboard((0, 8), (92, 8), 3.5), bargeboard((0, 192), (92, 192), 3.5))
    parts.append(line(92, 8, 92, 192, stroke="#1f140a", stroke_width="2"))
    parts.append(moss(s, [(50, 20), (88, 20), (88, 180), (50, 180)], 3))
    parts.append(coping_strip(s, 0, 2, 7, 196))
    parts.append(pigeon(s, 60, 60, 100, "#a0a3a8"))
    s.add(g(parts))
    return s.render()


@asset("r-cottage-hip", G, "structures", [2, 2], "Small thatched cottage (hipped)", "Mała chata (strzecha czterospadowa)",
       tags=tags("cottage", "hut", "thatch", "village", "poor", "chata", "chałupa", "strzecha", "wieś", "biedota"))
def cottage_hip(seed):
    s = Svg(200, 200, seed)
    parts = L([building_shadow(s, rect_d(10, 32, 180, 136))])
    parts.append(pyramid(s, 100, 100, 90, 68, thatch("#b98f4c"), kind="thatch", base="#ad8742"))
    parts.append(moss(s, [(20, 110), (180, 110), (180, 164), (20, 164)], 4))
    parts.append(chimney_stone(s, 150, 70, 26, 26, flues=1), smoke(s, 158, 62, 4, 24))
    parts.append(ivy(s, [(12, 150), (20, 166), (44, 170)], 26, 6))
    s.add(g(parts))
    return s.render()


def rubble(s, cx, cy, rng, n=8, r=7.0, base="#8d877c", spread=1.6):
    """Loose heap of broken blocks: angular chunks with a shadow, a lit top-left facet and a dark edge."""
    pts = []
    for k in range(n):
        a = rng.uniform(0, 6.283)
        d = r * spread * math.sqrt(rng.random())
        rr = r * rng.uniform(0.45, 1.0) * (1.15 - d / (r * spread) * 0.5)
        pts.append((cx + math.cos(a) * d, cy + math.sin(a) * d * 0.8, rr))
    pts.sort(key=lambda p: p[1])
    parts = []
    for x, y, rr in pts:
        k = rng.randint(5, 7)
        rot = rng.uniform(0, 6.283)
        poly = [(x + math.cos(rot + i * 6.283 / k) * rr * rng.uniform(0.7, 1.15), y + math.sin(rot + i * 6.283 / k) * rr * rng.uniform(0.6, 1.0))
                for i in range(k)]
        d = P(poly)
        col = vary(base, rng, l=0.07)
        facet = P([(x - rr * 0.15, y - rr * 0.15)] + [p for p in poly if p[0] + p[1] < x + y])
        parts.append(path(d, fill="#000", fill_opacity="0.45", transform=f"translate({f2(rr * 0.25)} {f2(rr * 0.32)})"))
        parts.append(path(d, fill=col, stroke="#1e1a14", stroke_width="0.6"))
        parts.append(path(facet, fill="#fff", fill_opacity="0.18"))
    return g(parts)


@asset("r-burnt-shell", G, "structures", [3, 3], "Burnt-out house (roofless shell)", "Spalony dom (mury bez dachu)",
       tags=tags("ruin", "burnt", "fire", "roofless", "shell", "abandoned", "ruina", "spalony", "pożar", "bez dachu", "zgliszcza", "opuszczony"))
def burnt_shell(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    from klib import beam, stone_pile, bond
    o0, o1, t = 10, 290, 14
    parts = L([building_shadow(s, rect_d(o0, o0, o1 - o0, o1 - o0))])
    # charred floor boards, ash drifts, soot gradient
    inside = [planks(s, o0 + t, o0 + t, o1 - o0 - 2 * t, o1 - o0 - 2 * t, 14, "#4a3424", horizontal=True, knots=False, nails=False)]
    inside.append(rect(o0, o0, o1 - o0, o1 - o0, fill=s.rg([(0, "#1a1008", 0.55), (0.6, "#1a1008", 0.3), (1, "#000", 0.5)], cx=0.45, cy=0.45, r=0.7)))
    ash = "".join(blob(rng.uniform(40, 260), rng.uniform(40, 260), rng.uniform(10, 30), rng.uniform(6, 18), 9, 0.4, rng) for _ in range(14))
    inside.append(path(ash, fill="#8a8680", fill_opacity="0.35"))
    inside.append(speckle(s, o0, o0, o1 - o0, o1 - o0, 260, ["#0a0806", "#a8a49c", "#2a2018", "#6a5a4a"], 0.4, 1.6, 0.7))
    # fallen, charred roof timbers and slipped tiles
    for (ax, ay, bx, by, w) in ((40, 60, 230, 120, 11), (60, 210, 250, 170, 9), (120, 40, 150, 260, 12), (200, 60, 260, 240, 8), (30, 140, 110, 250, 7)):
        inside.append(beam(s, ax, ay, bx, by, w, rng, base="#2e2016", grain_op=0.6))
        chars = "".join(f"M{f(ax + (bx - ax) * k / 9)} {f(ay + (by - ay) * k / 9 - w * 0.3)}l{f(rng.uniform(-2, 2))} {f(w * 0.6)}" for k in range(1, 9))
        inside.append(path(chars, stroke="#0a0604", stroke_width="1", stroke_opacity="0.8"))
    tiles = []
    for _ in range(60):
        x, y = rng.uniform(30, 270), rng.uniform(30, 270)
        tiles.append(f'<path d="{rect_d(-4, -4.5, 8, 9, 1)}" transform="translate({f(x)} {f(y)}) rotate({rng.uniform(0, 180):.0f})" '
                     f'fill="{vary("#8a4a30", rng, l=0.1)}" stroke="#2a0c04" stroke-width="0.4"/>')
    inside.append(g(tiles))
    for (px, py) in ((70, 90), (230, 220), (160, 200)):
        inside.append(rubble(s, px, py, rng, n=10, r=8, base="#7a746a"))
    embers = "".join(circle_d(rng.uniform(60, 240), rng.uniform(60, 240), rng.uniform(0.8, 1.8)) for _ in range(30))
    inside.append(path(embers, fill="#ff8a2a", fill_opacity="0.8"))
    inside.append(path(embers, fill="#ffd36b", fill_opacity="0.6", transform="translate(-0.3 -0.3)"))
    parts.append(g(inside, clip_path=s.clip(rect_d(o0, o0, o1 - o0, o1 - o0))))
    # wall tops: rough stone, a doorway gap in the south wall, broken top on the east, a stub of the inner wall
    pal = "#8d877c"
    walls = [(o0, o0, o1 - o0, t, False), (o0, o0 + t, t, o1 - o0 - 2 * t, True), (o1 - t, o0 + t, t, 120, True), (o1 - t, o0 + t + 170, t, o1 - o0 - 2 * t - 170, True),
             (o0, o1 - t, 110, t, False), (o0 + 150, o1 - t, o1 - o0 - 150, t, False), (150, o0 + t, 10, 90, True)]
    wd = "".join(rect_d(x, y, w, h) for x, y, w, h, _ in walls)
    parts.append(path(wd, fill="#000", fill_opacity="0.45", transform="translate(4 5)"))
    parts.append(path(wd, fill="#000", fill_opacity="0.25", transform="translate(8 10)"))
    for x, y, w, h, vert in walls:
        from klib import vbond
        parts.append(vbond(s, x, y, w, h, 2, rng, pal, minh=8, maxh=16, gap=0.9) if vert else bond(s, x, y, w, h, 2, rng, pal, minw=8, maxw=16, gap=0.9))
    parts.append(path(wd, fill="#1a1008", fill_opacity="0.25"))
    parts.append(path(wd, fill="none", stroke="#1a140e", stroke_width="1.2"))
    soot = "".join(blob(rng.uniform(o0, o1), rng.choice([o0 + 7, o1 - 7]), rng.uniform(8, 20), rng.uniform(4, 8), 8, 0.4, rng) for _ in range(8))
    parts.append(g(path(soot, fill="#0a0604", fill_opacity="0.45"), clip_path=s.clip(wd)))
    # fallen blocks at the broken east wall and in the doorway
    parts.append(rubble(s, o1 - 8, o0 + t + 145, rng, n=9, r=8, base=pal), rubble(s, 130, o1 - 8, rng, n=5, r=6, base=pal))
    parts.append(moss(s, [(o0, o0), (o1, o0), (o1, o0 + t), (o0, o0 + t)], 3))
    s.add(g(parts))
    return s.render()
