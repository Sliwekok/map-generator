"""Castle group (c-): chainable curtain walls, corner, breach, palisade, wall stairs, gates, gatehouse,
drawbridge and towers. See klib.py for the wall grid contract."""
import math

from clib import INK, MOSS, ashlar, boulder, cached, leaves, lerp, pebbles, tuft
from hlib import chain, iron_bar, rivets, spike
from klib import (CANVAS, crenel, outline_circle, outline_rect, outline_d, ring_parapet, ring_floor, spiral_stair, hatch, brazier_small, stone_pile, inset, G, IRON, IRON_D, IRON_L, PAL_DARK, PAL_GREY, PAL_OLD, PAL_SAND, PARADOS, PARAPET, ROPE, WALK, WOOD, WOOD_D,
                  WOOD_L, beam, bond, cobbles, end_face, flagstones, flame_glow, iron_band_rect, ivy, log_end, merlon, moss_tufts, rhythm,
                  rope_line, round_shot, small_barrel, small_crate, stake_top, vbond, wall_section)
from lib import (P, Svg, blob, circle, circle_d, ellipse, f, f2, flame, g, grain, line, mix, path, planks, rect, rect_d, shade, shadow,
                 smooth, speckle, vary)
from reg import asset

T = ["castle", "zamek"]


def tags(*t):
    return T + list(t)


# ------------------------------------------------------------------ curtain walls


@asset("c-wall-stone", G, "structures", [3, 1], "Curtain wall", "Mur obronny", tags=tags("wall", "battlements", "mur", "blanki"))
def wall_stone(seed):
    s = Svg(300, 100, seed)
    s.add(wall_section(s, 0, 300, s.rng, PAL_GREY))
    # drain holes through the parados (repeat every piece, kept subtle)
    for x in (75, 225):
        s.add(rect(x - 2.5, PARADOS[1] - 1, 5, 3, fill="#141210", fill_opacity="0.8"))
    return s.render()


@asset("c-wall-weathered", G, "structures", [3, 1], "Old curtain wall (mossy)", "Stary mur (omszały)",
       tags=tags("wall", "old", "moss", "ivy", "mur", "stary", "mech", "bluszcz"))
def wall_old(seed):
    s = Svg(300, 100, seed)
    rng = s.rng
    s.add(wall_section(s, 0, 300, rng, PAL_OLD))
    # moss creeping along the joints, grass in the walk, ivy over the outer face, a broken merlon
    s.add(moss_tufts(s, [(rng.uniform(12, 288), rng.choice([17, 40, 66])) for _ in range(9)], rng, size=4.2))
    for x0, x1 in ((30, 120), (180, 270)):
        s.add(ivy(s, x0, 96, x1, 93, rng, leaves_n=34, droop=5))
    s.add(path(blob(160, 84, 13, 9, 9, 0.35, rng), fill="#4e5046", stroke="#2b2d26", stroke_width="0.6"))
    s.add(pebbles(s, 148, 74, 26, 20, 9, rng, base="#7d7f71", rmin=1, rmax=2.6))
    s.add(path("M96 20l4 9 -3 8 5 10 -2 9", fill="none", stroke="#1e1f1a", stroke_width="0.8", stroke_opacity="0.8"))
    s.add(path(blob(232, 46, 10, 5, 8, 0.4, rng), fill="#3a4e5a", fill_opacity="0.55"))   # puddle
    s.add(path(blob(232, 45.4, 8, 3.4, 8, 0.4, rng), fill="#9fc0cc", fill_opacity="0.25"))
    return s.render()


@asset("c-wall-sandstone", G, "structures", [3, 1], "Sandstone wall", "Mur z piaskowca",
       tags=tags("wall", "desert", "sandstone", "mur", "pustynia", "piaskowiec"))
def wall_sand(seed):
    s = Svg(300, 100, seed)
    rng = s.rng
    s.add(wall_section(s, 0, 300, rng, PAL_SAND))
    # drifted sand in the corners of the walk, sun-bleached streaks
    for x in (40, 150, 262):
        d = blob(x, 62, rng.uniform(14, 22), 5, 9, 0.35, rng)
        s.add(path(d, fill="#e8d2a2", fill_opacity="0.6"))
    s.add(path(blob(90, 19, 18, 3.5, 9, 0.3, rng), fill="#e8d2a2", fill_opacity="0.5"))
    s.add(path("".join(f"M{f(x)} {f(rng.uniform(18, 30))}l{f(rng.uniform(-2, 2))} {f(rng.uniform(8, 20))}" for x in range(20, 300, 37)),
               stroke="#7a5a36", stroke_width="0.5", stroke_opacity="0.5"))
    return s.render()


@asset("c-wall-corner", G, "structures", [1, 1], "Wall corner", "Narożnik muru", tags=tags("wall", "corner", "mur", "narożnik"))
def wall_corner(seed):
    """Joins a wall arriving from the left (outer side down) with one arriving from the top (outer side right)."""
    s = Svg(100, 100, seed)
    rng = s.rng
    pal = PAL_GREY
    py0, py1 = PARAPET
    s.add(rect(0, 0, 100, 100, fill=pal["mortar"]))
    # walk: an L of flags, shadow from the inner parapet stub
    s.add(flagstones(s, 0, WALK[0], py0, WALK[1] - WALK[0], 3, rng, pal["walk"], pal["mortar"], minw=14, maxw=30))
    s.add(flagstones(s, WALK[0], 0, WALK[1] - WALK[0], WALK[0], 1, rng, pal["walk"], pal["mortar"], minw=14, maxw=26))
    s.add(rect(0, WALK[0], py0, py0 - WALK[0], fill="#000", fill_opacity="0.14"))
    s.add(rect(WALK[0], 0, py0 - WALK[0], WALK[0], fill="#000", fill_opacity="0.14"))
    s.add(path(f"M0 {WALK[0]}H{WALK[0]}V0H{WALK[0] + 7}V{WALK[0] + 7}H0Z", fill="#000", fill_opacity="0.3"))
    s.add(bond(s, 0, 2, 15, 13, 1, rng, pal["cap"], minw=15, maxw=15))
    s.add(rect(2, 0, 13, 2, fill=pal["cap"]))
    s.add(path("M0 2.6H2.6V0", fill="none", stroke="#fff", stroke_opacity="0.3", stroke_width="0.8"))
    # outer parapet: bottom band (left wall) and right band (top wall), rhythm continued from both open ends
    for a_, b_, kind in rhythm(0, py0):
        if kind == "c":
            s.add(crenel(s, a_, py0, b_ - a_, py1 - py0, rng, pal))
            s.add(crenel(s, py0, a_, py1 - py0, b_ - a_, rng, pal, vertical=True))
        else:
            s.add(merlon(s, a_, py0, b_ - a_, py1 - py0, rng, pal))
            s.add(path(P([(b_, py0 + 2), (b_ + 5, py0 + 6), (b_ + 5, py1), (b_, py1)]), fill="#000", fill_opacity="0.32"))
            s.add(merlon(s, py0, a_, py1 - py0, b_ - a_, rng, pal, vertical=True))
            s.add(path(P([(py0 + 2, b_), (py0 + 6, b_ + 5), (py1, b_ + 5), (py1, b_)]), fill="#000", fill_opacity="0.32"))
    # corner merlon: one heavy block with a diagonal loophole
    s.add(merlon(s, py0, py0, py1 - py0, py1 - py0, rng, pal, slit=False))
    s.add(path(f"M{py0 + 1} {py0 + 1}l8 2.5 -2.5 -8Z", fill="#1a1713", fill_opacity="0.8"))
    s.add(path(f"M{py0 + 7} {py0 + 7}L{py1 - 3} {py1 - 3}", stroke="#0b0a08", stroke_width="1.8"))
    s.add(path(f"M0 {py0 - 0.4}H{py0 - 0.4}V0", fill="none", stroke="#000", stroke_opacity="0.5", stroke_width="1"))
    s.add(path(f"M0 {py0 + 0.6}H{py0 + 0.6}V0", fill="none", stroke="#fff", stroke_opacity="0.22", stroke_width="0.8"))
    s.add(speckle(s, 0, 0, 100, 100, 50, [shade(pal["walk"], -0.3), shade(pal["walk"], 0.2), "#2a2520"], rmin=0.2, rmax=0.7, op=0.4))
    s.add(path("M0 0.7H0.7V0", fill="none", stroke=INK, stroke_width="1.4"))
    s.add(path("M0 99.3H99.3V0", fill="none", stroke=INK, stroke_width="1.4"))
    return s.render()


@asset("c-wall-breach", G, "structures", [3, 1], "Breached wall", "Wyłom w murze",
       tags=tags("wall", "ruin", "breach", "rubble", "siege", "mur", "wyłom", "gruz", "oblężenie"))
def wall_breach(seed):
    s = Svg(300, 100, seed)
    rng = s.rng
    pal = PAL_GREY
    # jagged break line on each side of the gap
    left = [(118, -1), (112, 14), (121, 30), (108, 48), (116, 66), (104, 84), (110, 101)]
    right = [(186, -1), (194, 12), (184, 30), (198, 46), (190, 64), (204, 82), (196, 101)]
    keep_l = P([(-1, -1)] + left + [(-1, 101)])
    keep_r = P([(301, -1)] + right + [(301, 101)])
    # rubble floor in the gap
    gap = P(left + right[::-1])
    s.add(path(gap, fill="#5a5247"))
    s.add(speckle(s, 100, 0, 110, 100, 120, ["#3a342c", "#7a7266", "#8f877a"], rmin=0.4, rmax=1.4, op=0.7, clip=s.clip(gap)))
    s.add(g(wall_section(s, 0, 300, rng, pal), clip_path=s.clip(keep_l + keep_r)))
    # broken faces
    for pts in (left, right):
        s.add(path(P(pts, close=False), fill="none", stroke="#000", stroke_opacity="0.55", stroke_width="3"))
        s.add(path(P(pts, close=False), fill="none", stroke=INK, stroke_width="1.2"))
    # tumbled blocks and boulders spilling outward (bottom) and inward
    for _ in range(9):
        x, y = rng.uniform(112, 196), rng.uniform(8, 94)
        s.add(boulder(s, x, y, rng.uniform(5, 10), rng.uniform(4, 8), rng, base="#8a8579", n=6, irr=0.15, cracks=0))
    for _ in range(5):
        x, y = rng.uniform(120, 185), rng.uniform(20, 85)
        w, h = rng.uniform(12, 20), rng.uniform(8, 12)
        a = rng.uniform(-40, 40)
        s.add(g([path(rect_d(-w / 2, -h / 2, w, h, 1), fill="#000", fill_opacity="0.4", transform="translate(1.5 2)"),
                 ashlar(s, -w / 2, -h / 2, w, h, rng, base=pal["cap"], chip=1)], transform=f"translate({f(x)} {f(y)}) rotate({f(a)})"))
    s.add(pebbles(s, 104, 4, 100, 92, 40, rng, base="#8f8a7e", rmin=0.8, rmax=2.4))
    s.add(path("M128 70l10 -4 9 6M160 28l12 3", stroke="#2a2520", stroke_width="0.7", stroke_opacity="0.6"))
    return s.render()


@asset("c-palisade", G, "structures", [3, 0.5], "Wooden palisade", "Palisada", tags=tags("wall", "wood", "stakes", "fort", "palisada", "drewno", "pale"))
def palisade(seed):
    """Sharpened logs on a line (chainable, centre line y = 25); a lashed rail on the inner side."""
    s = Svg(300, 50, seed)
    rng = s.rng
    n = 20
    pts = [((i + 0.5) * 300 / n + rng.uniform(-0.5, 0.5), 27 + rng.uniform(-1.6, 1.6)) for i in range(n)]
    s.add(beam(s, -2, 12.5, 302, 12.5, 5.5, rng, base="#6e4a2c", cap_ends=False))
    s.add(rope_line("".join(f"M{f(x - 7.5)} 27Q{f(x)} 23 {f(x + 7.5)} 27" for x, _ in pts), w=1.1))
    for x, _ in pts[::2]:
        s.add(rope_line(f"M{f(x - 2)} 10.5q2 3 4 0M{f(x - 2)} 14q2 -3 4 0", w=0.9))
    for x, y in pts:
        s.add(stake_top(s, x, y, 7.3 + rng.uniform(-0.5, 0.5), rng))
    return s.render()


@asset("c-wall-stairs", G, "structures", [1, 2], "Wall stairs", "Schody na mur", tags=tags("stairs", "steps", "schody", "stopnie"))
def wall_stairs(seed):
    """Stone flight rising toward the top edge (place it against the inner face of a wall)."""
    s = Svg(100, 200, seed)
    rng = s.rng
    pal = PAL_GREY
    body = rect_d(10, 0, 80, 198, 1)
    s.add(shadow(body, 4, 4, 0.5))
    s.add(path(body, fill=pal["mortar"], stroke=INK, stroke_width="1.3"))
    n = 11
    for i in range(n):
        y = 4 + i * 17.6
        t = i / (n - 1)
        base = shade(pal["cap"], 0.06 - t * 0.16)
        s.add(ashlar(s, 16, y, 68, 16.6, rng, base=base, chip=0.3))
        s.add(rect(16, y + 13.6, 68, 3, fill="#000", fill_opacity=f2(0.22 + t * 0.1)))    # riser shadow
        s.add(line(16, y + 0.6, 84, y + 0.6, stroke="#fff", stroke_opacity="0.35", stroke_width="0.8"))
        # worn hollow in the middle of each tread
        s.add(ellipse(50 + rng.uniform(-4, 4), y + 8, 14, 3.4, fill="#000", fill_opacity="0.07"))
    s.add(vbond(s, 10, 0, 6, 198, 1, rng, pal["stone"], minh=20, maxh=34))
    s.add(vbond(s, 84, 0, 6, 198, 1, rng, pal["stone"], minh=20, maxh=34))
    s.add(path(body, fill="none", stroke=INK, stroke_width="1.3"))
    s.add(path(rect_d(10, 0, 80, 198), fill=s.lg([(0, "#fff", 0.1), (1, "#000", 0.25)], 0, 0, 0, 1)))
    return s.render()


# ------------------------------------------------------------------ gates (2 x 1, same cross-section as the walls)

J0, J1 = 35, 165     # passage between the jambs


def gate_base(s, rng, pal=PAL_GREY, ruts=True):
    s.add(wall_section(s, 0, J0, rng, pal, finish_right=True))
    s.add(wall_section(s, J1, 200, rng, pal, finish_left=True))
    floor = rect_d(J0, 0, J1 - J0, 100)
    s.add(cobbles(s, J0, 0, J1 - J0, 100, rng, size=7.5))
    if ruts:
        for x in (J0 + 32, J1 - 32):
            s.add(rect(x - 4, 0, 8, 100, fill="#1e1a14", fill_opacity="0.25"))
    # passage shading: jambs throw shadow onto the floor (light from top-left -> right side of left jamb)
    s.add(rect(J0, 0, 9, 100, fill="#000", fill_opacity="0.35"))
    s.add(rect(J1 - 3, 0, 3, 100, fill="#000", fill_opacity="0.15"))
    # outer threshold
    s.add(ashlar(s, J0 + 0.6, 88, J1 - J0 - 1.2, 11, rng, base=pal["cap"], chip=0.2))
    s.add(rect(J0, 88, 9, 11, fill="#000", fill_opacity="0.3"))
    # door rebates in the jambs
    for x in (J0 - 4, J1):
        s.add(rect(x, 72, 4, 14, fill="#151310"))
    return floor


def door_leaf(s, x0, y0, x1, y1, rng, w=11.0):
    """Top edge of a heavy door leaf (oak, iron-capped, studded) lying from p0 (hinge) to p1."""
    L = math.hypot(x1 - x0, y1 - y0)
    a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    tf = f"translate({f(x0)} {f(y0)}) rotate({f(a)})"
    body = [rect(0, -w / 2, L, w, fill="#6a4426", stroke=INK, stroke_width="1"),
            path("".join(f"M{f(x)} {f(-w / 2)}v{f(w)}" for x in [L * k / 6 for k in range(1, 6)]), stroke="#2a180a", stroke_width="0.7"),
            grain(0.5, -w / 2 + 0.5, L - 1, w * 0.45, rng, color="#3a220e", op=0.4),
            rect(0, -w / 2, L, 2.6, fill=IRON, stroke=IRON_D, stroke_width="0.4"),
            line(0, -w / 2 + 0.6, L, -w / 2 + 0.6, stroke=IRON_L, stroke_opacity="0.6", stroke_width="0.5"),
            rect(0, w / 2 - 2.4, L, 2.4, fill=IRON, stroke=IRON_D, stroke_width="0.4"),
            path("".join(circle_d(x, 0, 0.9) for x in [L * (k + 0.5) / 9 for k in range(9)]), fill="#a8aab4", stroke=IRON_D, stroke_width="0.3"),
            circle(1.5, 0, 3.2, fill=IRON, stroke=IRON_D, stroke_width="0.8"),       # pintle
            circle(1.2, -0.3, 1.1, fill=IRON_L, fill_opacity="0.6")]
    return g([path(rect_d(0, -w / 2, L, w), fill="#000", fill_opacity="0.42", transform=f"translate({f(x0 + 2.5)} {f(y0 + 3.5)}) rotate({f(a)})"),
              g(body, transform=tf)])


@asset("c-gate-closed", G, "structures", [2, 1], "Castle gate (closed)", "Brama zamkowa (zamknięta)",
       tags=tags("gate", "door", "entrance", "brama", "wrota", "wejście"))
def gate_closed(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    gate_base(s, rng)
    mid = (J0 + J1) / 2
    s.add(door_leaf(s, J0, 79, mid - 0.4, 79, rng))
    s.add(door_leaf(s, J1, 79, mid + 0.4, 79, rng))
    # drop bar on the inside in iron brackets, sockets in both jambs
    s.add(beam(s, J0 - 6, 69, J1 + 6, 69, 6.5, rng, base="#5e3c22"))
    for x in (J0 + 16, mid - 10, mid + 10, J1 - 16):
        s.add(path(f"M{f(x - 3)} 72.5V65.2H{f(x + 3)}V72.5", fill="none", stroke=IRON_D, stroke_width="2.4"))
        s.add(path(f"M{f(x - 3)} 72.5V65.2H{f(x + 3)}V72.5", fill="none", stroke=IRON_L, stroke_width="0.6", stroke_opacity="0.6"))
    s.add(line(mid, 73.5, mid, 84.5, stroke="#120a04", stroke_width="1.2"))
    return s.render()


@asset("c-gate-open", G, "structures", [2, 1], "Castle gate (open)", "Brama zamkowa (otwarta)",
       tags=tags("gate", "door", "entrance", "open", "brama", "wrota", "otwarta"))
def gate_open(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    gate_base(s, rng)
    s.add(door_leaf(s, J0 + 1, 79, J0 + 6, 16, rng))
    s.add(door_leaf(s, J1 - 1, 79, J1 - 6, 16, rng))
    # the bar leaning against the right jamb, straw and hoof-churned mud on the floor
    s.add(beam(s, J1 - 22, 8, J1 - 30, 66, 6, rng, base="#5e3c22"))
    for _ in range(14):
        x, y = rng.uniform(J0 + 22, J1 - 40), rng.uniform(10, 84)
        a = rng.uniform(0, 6.3)
        s.add(line(x, y, x + math.cos(a) * 6, y + math.sin(a) * 6, stroke="#d8b860", stroke_width="0.6", stroke_opacity="0.8"))
    s.add(path(blob((J0 + J1) / 2, 50, 16, 9, 9, 0.35, rng), fill="#3a2c1c", fill_opacity="0.4"))
    return s.render()


@asset("c-gate-portcullis", G, "structures", [2, 1], "Gate with portcullis", "Brama z kratą",
       tags=tags("gate", "portcullis", "bars", "brama", "krata", "brona"))
def gate_portcullis(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    gate_base(s, rng)
    s.add(door_leaf(s, J0 + 1, 76, J0 + 6, 14, rng))
    s.add(door_leaf(s, J1 - 1, 76, J1 - 6, 14, rng))
    # grooves + lowered grid: crossbars and the row of iron-shod points
    for x in (J0 - 6, J1):
        s.add(rect(x, 89, 6, 7, fill="#0d0c0a"))
    s.add(rect(J0, 89.5, J1 - J0, 6, fill="#0d0c0a", fill_opacity="0.6"))
    s.add(iron_bar(J0 - 4, 92.5, J1 + 4, 92.5, w=3.2))
    for x in range(int(J0) + 7, int(J1) - 2, 11):
        s.add(spike(x, 92.5, 3.6, base="#4a4c56", tip=IRON_L))
    s.add(chain([(J0 + 4, 89), (J0 + 4, 60), (J0 - 3, 40)], link=3.2, w=1))
    s.add(chain([(J1 - 4, 89), (J1 - 4, 60), (J1 + 3, 40)], link=3.2, w=1))
    return s.render()


# ------------------------------------------------------------------ gatehouse (4 x 3) and drawbridge


@asset("c-gatehouse", G, "structures", [4, 3], "Gatehouse", "Wieża bramna",
       tags=tags("gate", "gatehouse", "towers", "portcullis", "brama", "wieża bramna", "barbakan"))
def gatehouse(seed):
    """Two D-shaped towers with open, crenellated tops either side of the gate passage. Walls join the middle row
    (y 100-200) on both sides; outer side at the bottom."""
    s = Svg(400, 300, seed)
    rng = s.rng
    pal = PAL_GREY
    # passage (inner + outer approaches)
    s.add(cobbles(s, 130, 0, 140, 100, rng, size=10))
    s.add(cobbles(s, 130, 200, 140, 100, rng, size=10))
    s.add(rect(130, 0, 140, 300, fill=s.lg([(0, "#000", 0.25), (0.3, "#000", 0), (0.7, "#000", 0), (1, "#000", 0.25)], 0, 0, 1, 0)))
    for x in (172, 228):
        s.add(rect(x - 4, 0, 8, 300, fill="#1e1a14", fill_opacity="0.22"))
    # walk over the passage: wall section with three murder holes
    s.add(g(wall_section(s, 130, 270, rng, pal), transform="translate(0 100)"))
    for x in (165, 200, 235):
        s.add(rect(x - 6, 130, 12, 12, fill="#0d0c0a", stroke=INK, stroke_width="0.8"))
        s.add(path(f"M{x - 6} 134h12M{x - 6} 138h12M{x - 2} 130v12M{x + 2} 130v12", stroke=IRON, stroke_width="0.9"))
    # portcullis just outside the walk, open leaves inside
    s.add(rect(130, 201, 140, 7, fill="#0d0c0a", fill_opacity="0.6"))
    s.add(iron_bar(128, 204.5, 272, 204.5, w=3.2))
    for x in range(137, 266, 11):
        s.add(spike(x, 204.5, 3.6, base="#4a4c56", tip=IRON_L))
    s.add(door_leaf(s, 141, 96, 146, 40, rng))
    s.add(door_leaf(s, 259, 96, 254, 40, rng))
    # towers
    for x0 in (2, 268):
        x1 = x0 + 130
        out = outline_d(x0, 14, x1, 222)
        body = P(out)
        s.add(shadow(body, 7, 9, 0.5))
        s.add(path(body, fill=pal["mortar"]))
        inner = inset(out, 19)
        fl = s.clip(P(inner))
        s.add(g(flagstones(s, x0 + 17, 31, 96, 250, 6, rng, pal["walk"], pal["mortar"], minw=28, maxw=44), clip_path=fl))
        s.add(path(P(inner), fill="#000", fill_opacity="0.12"))
        par, _ = ring_parapet(s, out, 19, rng, pal, period=38, floor_shadow=fl)
        s.add(par)
        cx = (x0 + x1) / 2
        s.add(hatch(s, cx - 13 + (14 if x0 < 100 else -14), 40, 26, 22, rng))
    # tower-top kit: brazier (left), shot pile + crate (right)
    s.add(brazier_small(s, 64, 200, 10, rng))
    s.add(stone_pile(s, 322, 196, rng, n=7, r=6.5))
    s.add(small_crate(s, 300, 108, 26, 22, rng))
    s.add(small_barrel(s, 350, 120, 11, rng))
    return s.render()


@asset("c-drawbridge", G, "structures", [2, 3], "Drawbridge (lowered)", "Most zwodzony (opuszczony)",
       tags=tags("bridge", "drawbridge", "moat", "most", "most zwodzony", "fosa"))
def drawbridge(seed):
    """Lowered drawbridge: hinge end at the top (butt it against a gate), chains running back to the gate."""
    s = Svg(200, 300, seed)
    rng = s.rng
    deck = rect_d(22, 4, 156, 292, 2)
    s.add(shadow(deck, 6, 8, 0.55))
    s.add(path(deck, fill="#2a1a0e", stroke=INK, stroke_width="1.4"))
    s.add(g(planks(s, 32, 5, 136, 290, 13, "#7a5434", horizontal=True, joints=False, nails=True), clip_path=s.clip(rect_d(32, 5, 136, 290))))
    for x in (22, 168):
        s.add(beam(s, x + 5, 4, x + 5, 296, 10, rng, base="#5e3c22", sh=False))
    for y in (40, 150, 260):
        s.add(iron_band_rect(22, y, 156, 5))
    # hoof-worn centre, mud from the approach end
    s.add(rect(70, 5, 60, 290, fill=s.lg([(0, "#000", 0), (0.5, "#000", 0.12), (1, "#000", 0)], 0, 0, 1, 0)))
    s.add(path(blob(100, 284, 60, 10, 10, 0.3, rng), fill="#4a3824", fill_opacity="0.5", clip_path=s.clip(deck)))
    # hinge barrel at the top, iron lifting rings + chains at the far end
    s.add(rect(18, 0, 164, 8, rx=3, fill=s.lg([(0, IRON_L), (0.5, IRON), (1, IRON_D)], 0, 0, 0, 1), stroke=IRON_D, stroke_width="0.8"))
    for x in (27, 173):
        s.add(circle(x, 282, 4.5, fill="none", stroke=IRON_D, stroke_width="2.6"))
        s.add(chain([(x, 278), (x + (3 if x < 100 else -3), 150), (x, 6)], link=4.2, w=1.4))
    s.add(path(deck, fill=s.lg([(0, "#fff", 0.1), (0.5, "#fff", 0), (1, "#000", 0.2)], 0, 0, 1, 1)))
    return s.render()


# ------------------------------------------------------------------ towers


def tower_floor_round(s, rng, cx, cy, r, pal, band=21):
    out = outline_circle(cx, cy, r)
    s.add(circle(cx + 9, cy + 11, r, fill="#000", fill_opacity="0.25"))
    s.add(circle(cx + 6, cy + 7, r, fill="#000", fill_opacity="0.3"))
    s.add(circle(cx, cy, r, fill=pal["mortar"]))
    inner_r = r - band
    s.add(ring_floor(s, cx, cy, inner_r, rng, pal["walk"], pal["mortar"]))
    par, _ = ring_parapet(s, out, band, rng, pal, period=38, floor_shadow=s.clip(circle_d(cx, cy, inner_r)))
    return par


@asset("c-tower-round", G, "structures", [3, 3], "Round tower (open top)", "Okrągła baszta (otwarta)",
       tags=tags("tower", "battlements", "stairs", "wieża", "baszta", "blanki"))
def tower_round(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    pal = PAL_GREY
    par = tower_floor_round(s, rng, 150, 150, 140, pal)
    s.add(spiral_stair(s, 186, 112, 30, rng, pal["walk"], pal["mortar"]))
    s.add(par)
    s.add(stone_pile(s, 92, 196, rng, n=7, r=7))
    s.add(small_crate(s, 70, 96, 28, 24, rng))
    s.add(g([small_barrel(s, 0, 0, 12, rng)], transform="translate(196 206)"))
    s.add(speckle(s, 30, 30, 240, 240, 140, ["#5a564e", "#b0aa9c", "#3a362f"], rmin=0.2, rmax=0.7, op=0.4, clip=s.clip(circle_d(150, 150, 122))))
    return s.render()


def tile_cone(s, cx, cy, R, rng, base, rows=12, scallop=True, ink="#2a1810"):
    """Conical roof of overlapping scalloped tiles (rows shaded around the cone, lit top-left)."""
    parts = [circle(cx, cy, R, fill=shade(base, -0.3), stroke=INK, stroke_width="1.4")]
    for k in range(rows, 0, -1):
        r = R * k / rows
        r0 = r - R / rows
        cnt = max(7, int(2 * math.pi * r / 11))
        for i in range(cnt):
            a0 = 2 * math.pi * (i + (k % 2) * 0.5) / cnt
            a1 = a0 + 2 * math.pi / cnt
            am = (a0 + a1) / 2
            lit = -(math.cos(am) + math.sin(am)) * 0.7071
            col = shade(base, lit * 0.13 + rng.uniform(-0.035, 0.035) - (1 - k / rows) * 0.05)
            # tile = sector whose outer edge bulges (scallop)
            ox0, oy0 = cx + math.cos(a0) * r, cy + math.sin(a0) * r
            ox1, oy1 = cx + math.cos(a1) * r, cy + math.sin(a1) * r
            bx, by = cx + math.cos(am) * (r + (R / rows) * 0.45), cy + math.sin(am) * (r + (R / rows) * 0.45)
            d = (f"M{f(cx + math.cos(a0) * r0)} {f(cy + math.sin(a0) * r0)}L{f(ox0)} {f(oy0)}"
                 + (f"Q{f(bx)} {f(by)} {f(ox1)} {f(oy1)}" if scallop else f"A{f(r)} {f(r)} 0 0 1 {f(ox1)} {f(oy1)}")
                 + f"L{f(cx + math.cos(a1) * r0)} {f(cy + math.sin(a1) * r0)}Z")
            parts.append(path(d, fill=col, stroke=ink, stroke_width="0.5"))
            parts.append(path(f"M{f(ox0)} {f(oy0)}Q{f(bx)} {f(by)} {f(ox1)} {f(oy1)}" if scallop else "", fill="none", stroke="#fff",
                              stroke_opacity=f2(0.1 + max(0, lit) * 0.15), stroke_width="0.5", transform=f"translate({f2(-math.cos(am) * 0.8)} {f2(-math.sin(am) * 0.8)})"))
    parts.append(circle(cx, cy, R, fill=s.rg([(0, "#fff", 0.12), (0.5, "#000", 0), (1, "#000", 0.3)], cx=0.42, cy=0.42, r=0.6)))
    return g(parts)


@asset("c-tower-roofed", G, "structures", [3, 3], "Round tower (tiled roof)", "Okrągła baszta (dach)",
       tags=tags("tower", "roof", "wieża", "baszta", "dach", "hełm"))
def tower_roofed(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    pal = PAL_GREY
    cx = cy = 150
    par = tower_floor_round(s, rng, cx, cy, 140, pal, band=19)
    s.add(par)
    Rr = 112
    s.add(circle(cx + 7, cy + 9, Rr, fill="#000", fill_opacity="0.5"))
    s.add(tile_cone(s, cx, cy, Rr, rng, "#9a4a2a"))
    # hip ribs, dormer-like lucarne, finial and pennant
    for a in [k * math.pi / 4 + math.pi / 8 for k in range(8)]:
        s.add(path(f"M{cx} {cy}L{f(cx + math.cos(a) * Rr)} {f(cy + math.sin(a) * Rr)}", stroke="#3a2010", stroke_width="3.2"))
        s.add(path(f"M{cx} {cy}L{f(cx + math.cos(a) * Rr)} {f(cy + math.sin(a) * Rr)}", stroke="#c8744a", stroke_width="1", stroke_opacity="0.7",
                   transform="translate(-0.6 -0.6)"))
    s.add(path(f"M{cx} {cy}l46 -12 -9 13 11 12Z", fill="#000", fill_opacity="0.35", transform="translate(4 5)"))
    s.add(path(f"M{cx} {cy}c12 -6 28 -6 46 -12l-9 13 11 12c-18 -2 -32 -2 -48 -2Z", fill=s.lg([(0, "#3a5aa8"), (1, "#1a2a5a")], 0, 0, 1, 1),
               stroke="#0a1230", stroke_width="0.8"))
    s.add(path(f"M{cx + 10} {cy - 4}c8 -2 16 -4 24 -7", fill="none", stroke="#e8c45a", stroke_width="1.4"))
    s.add(circle(cx, cy, 7, fill=s.rg([(0, "#fff1b8"), (0.5, "#d9a531"), (1, "#6a4a0a")], cx=0.38, cy=0.35, r=0.7), stroke=INK, stroke_width="0.9"))
    return s.render()


@asset("c-tower-square", G, "structures", [3, 3], "Square tower with turrets", "Kwadratowa wieża z wieżyczkami",
       tags=tags("tower", "keep", "turrets", "wieża", "donżon", "wieżyczki"))
def tower_square(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    pal = PAL_DARK
    out = outline_rect(14, 14, 286, 286)
    s.add(shadow(rect_d(14, 14, 272, 272), 8, 10, 0.5))
    s.add(rect(14, 14, 272, 272, fill=pal["mortar"]))
    inner = inset(out, 20)
    fl = s.clip(P(inner))
    s.add(g(planks(s, 34, 34, 232, 232, 16, "#6e4e32", horizontal=False, joints=True, nails=True), clip_path=fl))
    s.add(path(P(inner), fill=s.lg([(0, "#fff", 0.08), (1, "#000", 0.25)], 0, 0, 1, 1)))
    par, _ = ring_parapet(s, out, 20, rng, pal, period=40, floor_shadow=fl)
    s.add(par)
    # chimney stack + trapdoor + rain spout pools
    s.add(hatch(s, 170, 180, 34, 28, rng))
    cx0, cy0 = 92, 92
    s.add(path(rect_d(cx0 - 16, cy0 - 12, 32, 24, 1), fill="#000", fill_opacity="0.45", transform="translate(6 7)"))
    s.add(bond(s, cx0 - 16, cy0 - 12, 32, 24, 2, rng, "#8a6a5a", minw=10, maxw=16, mortar="#2a2420"))
    s.add(rect(cx0 - 9, cy0 - 6, 18, 12, fill="#120e0c", stroke="#3a302a", stroke_width="1"))
    s.add(ellipse(cx0 + 2, cy0, 6, 3, fill="#5a524c", fill_opacity="0.5"))
    s.add(path(rect_d(cx0 - 16, cy0 - 12, 32, 24, 1), fill="none", stroke=INK, stroke_width="1"))
    # corner bartizans with conical caps
    for bx, by in ((22, 22), (278, 22), (22, 278), (278, 278)):
        s.add(circle(bx + 5, by + 6, 30, fill="#000", fill_opacity="0.45"))
        s.add(tile_cone(s, bx, by, 30, rng, "#4a5260", rows=6, scallop=True, ink="#1a1e26"))
        s.add(circle(bx, by, 30, fill="none", stroke=INK, stroke_width="1.4"))
        s.add(circle(bx, by, 3.4, fill="#c8a040", stroke=INK, stroke_width="0.6"))
    s.add(small_crate(s, 196, 70, 30, 24, rng))
    s.add(small_crate(s, 220, 90, 24, 22, rng, wood="#9a7044"))
    s.add(stone_pile(s, 90, 210, rng, n=7, r=6.5))
    return s.render()


@asset("c-tower-wood", G, "structures", [2, 2], "Wooden watchtower", "Drewniana strażnica",
       tags=tags("tower", "watchtower", "wood", "lookout", "wieża", "strażnica", "drewno"))
def tower_wood(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    deck = rect_d(16, 16, 168, 168, 2)
    s.add(shadow(deck, 10, 12, 0.5))
    s.add(path(deck, fill="#2a1a0e", stroke=INK, stroke_width="1.4"))
    s.add(g(planks(s, 18, 18, 164, 164, 12, "#8a6440", horizontal=True, joints=False, nails=True), clip_path=s.clip(rect_d(18, 18, 164, 164))))
    s.add(path(rect_d(18, 18, 164, 164), fill=s.lg([(0, "#fff", 0.1), (1, "#000", 0.22)], 0, 0, 1, 1)))
    # ladder hatch (open) in one corner
    s.add(hatch(s, 132, 132, 30, 30, rng, open_=True))
    # signal brazier + bell + spear stack
    s.add(brazier_small(s, 74, 82, 13, rng))
    s.add(circle(140, 66, 11, fill="#000", fill_opacity="0.4", transform="translate(2 3)"))
    s.add(circle(140, 66, 11, fill=s.rg([(0, "#f0d080"), (0.5, "#b88a2a"), (1, "#5a3e0a")], cx=0.38, cy=0.35, r=0.7), stroke="#3a2a08",
                 stroke_width="1"))
    s.add(circle(140, 66, 3, fill="#3a2a08"))
    s.add(beam(s, 120, 66, 160, 66, 4, rng, base="#5e3c22"))
    # railing: rails between corner posts, balusters
    for (x0, y0, x1, y1) in ((24, 22, 176, 22), (24, 178, 176, 178), (22, 24, 22, 176), (178, 24, 178, 176)):
        s.add(beam(s, x0, y0, x1, y1, 5, rng, base="#6a4628"))
    for k in range(1, 6):
        t = 22 + 156 * k / 6
        for (x, y) in ((t, 22), (t, 178), (22, t), (178, t)):
            s.add(log_end(s, x, y, 2.8, rng))
    for x, y in ((22, 22), (178, 22), (22, 178), (178, 178)):
        s.add(log_end(s, x, y, 8.5, rng))
    return s.render()
