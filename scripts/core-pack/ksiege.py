"""Castle group (c-): siege engines (catapult, trebuchet, ballista, wrecked catapult), ammunition racks and piles,
siege ladder, barricade, boiling-oil cauldron, training dummy and archery target. Engines face the top edge."""
import math

from clib import INK, boulder, cached, pebbles, tuft
from hlib import chain, embers, fire, glow, iron_bar, rivets, spike, spike_side
from klib import (CANVAS, G, IRON, IRON_D, IRON_L, ROPE, WOOD, WOOD_D, WOOD_L, arrow_top, beam, fletch_top, iron_band_rect, log_end,
                  rope_coil, rope_line, round_shot, sack, small_barrel, small_crate, stake_top, stone_pile, wheel_side)
from lib import (P, Svg, blob, circle, circle_d, ellipse, ellipse_d, f, f2, flame, g, grain, line, mix, path, planks, rect, rect_d, shade,
                 shadow, smooth, speckle, vary)
from reg import asset

T = ["castle", "siege", "zamek", "oblężenie"]


def tags(*t):
    return T + list(t)


def bolt_head(cx, cy, r, rng):
    return g([circle(cx + 0.4, cy + 0.5, r, fill="#000", fill_opacity="0.4"),
              circle(cx, cy, r, fill="#6a6c76", stroke=IRON_D, stroke_width="0.4"),
              circle(cx - r * 0.3, cy - r * 0.3, r * 0.35, fill="#fff", fill_opacity="0.4")])


def ratchet(s, cx, cy, r, rng):
    """Iron ratchet wheel of a torsion skein / windlass seen from the side-top."""
    teeth = []
    n = 12
    for i in range(n):
        a = 2 * math.pi * i / n
        teeth += [(cx + math.cos(a) * r, cy + math.sin(a) * r), (cx + math.cos(a + 0.3) * r * 1.22, cy + math.sin(a + 0.3) * r * 1.22)]
    return g([path(P(teeth), fill="#000", fill_opacity="0.4", transform="translate(1.2 1.6)"),
              path(P(teeth), fill=cached(s, "ratchet", lambda: s.rg([(0, "#8d8f9a"), (0.6, IRON), (1, IRON_D)], cx=0.38, cy=0.35, r=0.7)),
                   stroke=IRON_D, stroke_width="0.6"),
              circle(cx, cy, r * 0.45, fill=WOOD_D, stroke=IRON_D, stroke_width="0.6"),
              path(f"M{f(cx - r * 0.3)} {f(cy)}h{f(r * 0.6)}M{f(cx)} {f(cy - r * 0.3)}v{f(r * 0.6)}", stroke="#2a1a0e", stroke_width="1.2")])


def skein(s, x0, x1, y, w, rng):
    """Twisted sinew/rope torsion bundle across the frame."""
    d = f"M{f(x0)} {f(y)}H{f(x1)}"
    parts = [line(x0 + 2, y + 3, x1 + 2, y + 3, stroke="#000", stroke_opacity="0.4", stroke_width=f2(w)),
             line(x0, y, x1, y, stroke=shade(ROPE, -0.45), stroke_width=f2(w + 1.2)),
             line(x0, y, x1, y, stroke=s.lg([(0, shade(ROPE, 0.2)), (0.5, ROPE), (1, shade(ROPE, -0.35))], 0, y - w / 2, 0, y + w / 2, user=True),
                  stroke_width=f2(w))]
    tw = "".join(f"M{f(x)} {f(y - w / 2 + 0.6)}l{f(w * 0.45)} {f(w - 1.2)}" for x in range(int(x0) + 2, int(x1) - 2, 4))
    parts.append(path(tw, stroke=shade(ROPE, -0.4), stroke_width="0.7", stroke_opacity="0.8"))
    return g(parts)


def scorch(s, cx, cy, r, rng, op=0.55):
    return path(blob(cx, cy, r, r * 0.8, 11, 0.35, rng), fill=s.rg([(0, "#0a0604", op), (0.6, "#1a0e08", op * 0.6), (1, "#1a0e08", 0)]))


# ------------------------------------------------------------------ engines


def catapult_frame(s, rng, broken=False):
    parts = []
    for x in (36, 164):
        sd = -1 if x < 100 else 1
        parts.append(wheel_side(s, x + sd * 6, 88, 60, 11, rng, side=sd))
        parts.append(wheel_side(s, x + sd * 6, 236, 60, 11, rng, side=sd))
    return parts


@asset("c-catapult", G, "structures", [2, 3], "Catapult (mangonel)", "Katapulta (mangonela)",
       tags=tags("catapult", "mangonel", "siege engine", "katapulta", "machina oblężnicza"))
def catapult(seed):
    s = Svg(200, 300, seed)
    rng = s.rng
    for p in catapult_frame(s, rng):
        s.add(p)
    # chassis: two rails + cross beams + diagonal braces
    for x in (48, 152):
        s.add(beam(s, x, 28, x, 286, 15, rng, base="#6e4a2a"))
    for y in (42, 120, 274):
        s.add(beam(s, 40, y, 160, y, 13, rng, base="#7a5232"))
    s.add(beam(s, 56, 128, 92, 196, 7, rng, base="#5e3c22"))
    s.add(beam(s, 144, 128, 108, 196, 7, rng, base="#5e3c22"))
    # stop: two uprights with a padded crossbar near the front
    for x in (66, 134):
        s.add(log_end(s, x, 96, 7, rng, bark="#4e3420", wood="#a8804e"))
    s.add(beam(s, 58, 96, 142, 96, 10, rng, base="#6a4628"))
    s.add(path(rect_d(76, 89, 48, 14, 6), fill="#000", fill_opacity="0.35", transform="translate(1.5 2)"))
    s.add(path(rect_d(76, 89, 48, 14, 6), fill=s.lg([(0, "#c0ab7c"), (1, "#6e6040")], 0, 0, 0, 1), stroke="#3a301a", stroke_width="0.9"))
    s.add(path("M84 91q3 3 0 10M100 90q3 4 0 12M116 91q3 3 0 10", fill="none", stroke="#5a4a2a", stroke_width="0.7", stroke_opacity="0.7"))
    s.add(rope_line("M80 89.5v13M92 89v14M108 89v14M120 89.5v13", w=1.1))
    # torsion skein with ratchets
    s.add(skein(s, 44, 156, 188, 15, rng))
    for x in (40, 160):
        s.add(ratchet(s, x, 188, 11, rng))
    # arm pulled back (cocked), spoon with a stone
    s.add(beam(s, 100, 196, 100, 248, 11, rng, base="#80583a"))
    s.add(iron_band_rect(93.5, 214, 13, 3.5, studs=False))
    s.add(iron_band_rect(93.5, 232, 13, 3.5, studs=False))
    s.add(ellipse(102, 262, 19, 16, fill="#000", fill_opacity="0.4"))
    s.add(ellipse(100, 259, 19, 16, fill=s.rg([(0, "#a07448"), (0.7, "#6e4a2a"), (1, "#3a2414")], cx=0.4, cy=0.38, r=0.65), stroke=INK,
                  stroke_width="1.2"))
    s.add(ellipse(100, 259, 14, 11.5, fill="#3a2414"))
    s.add(round_shot(s, 99, 258, 10, rng))
    # windlass at the rear + rope to the arm, trigger pin
    s.add(beam(s, 58, 284, 142, 284, 9, rng, base="#5e3c22"))
    for x in (60, 140):
        s.add(path(f"M{x} 284l-10 -8M{x} 284l10 8M{x} 284l-10 8M{x} 284l10 -8", stroke="#4a2e18", stroke_width="2.4", stroke_linecap="round"))
    s.add(rope_line("M100 284V272", w=2))
    s.add(rope_coil(s, 100, 284, 6, rng))
    s.add(pebbles(s, 10, 10, 180, 280, 10, rng, base="#7a7266", rmin=0.8, rmax=1.8))
    return s.render()


@asset("c-trebuchet", G, "structures", [3, 4], "Trebuchet", "Trebusz", tags=tags("trebuchet", "siege engine", "counterweight", "trebusz", "przeciwwaga"))
def trebuchet(seed):
    """Counterweight trebuchet, cocked: weight box raised in front of the axle, long arm hauled down to the rear with the sling
    laid in the trough."""
    s = Svg(300, 400, seed)
    rng = s.rng
    # base frame: two long sills, cross sills, outriggers
    for x in (72, 228):
        s.add(beam(s, x, 12, x, 392, 18, rng, base="#6a4628"))
    for y in (26, 204, 378):
        s.add(beam(s, 40, y, 260, y, 16, rng, base="#76502e"))
    for x0, x1 in ((72, 22), (228, 278)):
        s.add(beam(s, x0, 204, x1, 204, 14, rng, base="#6a4628"))
        s.add(beam(s, x0, 150, x1, 204, 8, rng, base="#5e3c22"))
        s.add(beam(s, x0, 258, x1, 204, 8, rng, base="#5e3c22"))
    # trough for the sling
    s.add(rect(128, 214, 44, 160, fill="#3a2414", stroke=INK, stroke_width="1"))
    s.add(g(planks(s, 131, 216, 38, 156, 3, "#7a5636", horizontal=False, joints=False, nails=False), clip_path=s.clip(rect_d(131, 216, 38, 156))))
    s.add(rect(131, 216, 38, 156, fill=s.lg([(0, "#000", 0.35), (0.3, "#000", 0), (1, "#000", 0.3)], 0, 0, 1, 0)))
    # A-frame struts seen from above (pairs converging on the axle) + the axle
    for x in (72, 228):
        s.add(beam(s, x, 124, x, 200, 14, rng, base="#5a3a20"))
        s.add(beam(s, x, 284, x, 208, 14, rng, base="#5a3a20"))
        s.add(path(rect_d(x - 11, 192, 22, 24, 2), fill="#000", fill_opacity="0.4", transform="translate(3 4)"))
        s.add(path(rect_d(x - 11, 192, 22, 24, 2), fill="#7a5232", stroke=INK, stroke_width="1"))
        s.add(iron_band_rect(x - 11, 196, 22, 3.5, studs=False))
        s.add(iron_band_rect(x - 11, 208, 22, 3.5, studs=False))
    s.add(iron_bar(60, 204, 240, 204, w=6))
    # long arm (to the rear) + short arm (to the front)
    s.add(beam(s, 150, 138, 150, 360, 16, rng, base="#8a5e38"))
    for y in (180, 228, 270, 312):
        s.add(iron_band_rect(141.5, y, 17, 4, studs=False))
    # counterweight box hanging from the short arm, full of stones
    bx0, by0, bw, bh = 104, 70, 92, 72
    s.add(path(rect_d(bx0, by0, bw, bh, 2), fill="#000", fill_opacity="0.45", transform="translate(6 8)"))
    s.add(path(rect_d(bx0, by0, bw, bh, 2), fill="#3a2414", stroke=INK, stroke_width="1.4"))
    for _ in range(16):
        s.add(boulder(s, bx0 + rng.uniform(14, bw - 14), by0 + rng.uniform(14, bh - 14), rng.uniform(7, 12), rng.uniform(6, 10), rng,
                      base="#8a8479", n=7, cracks=0, sh=False))
    for (x, y, w, h) in ((bx0, by0, bw, 8), (bx0, by0 + bh - 8, bw, 8), (bx0, by0, 8, bh), (bx0 + bw - 8, by0, 8, bh)):
        s.add(rect(x, y, w, h, fill="#6e4a2a", stroke=INK, stroke_width="0.6"))
        s.add(grain(x + 0.5, y + 0.5, w - 1, h - 1, rng, horizontal=w > h, color="#3a2210", op=0.45))
    for x in (bx0, bx0 + bw - 8):
        s.add(iron_band_rect(x, by0 + 8, 8, bh - 16, studs=True))
    s.add(iron_bar(150, 138, 150, by0 + 4, w=4))
    s.add(iron_bar(bx0 + 10, by0 + 4, bx0 + bw - 10, by0 + 4, w=3.4))
    # sling: two ropes from the arm tip to a leather pouch with the shot
    s.add(rope_line("M150 360C138 366 136 376 142 384M150 360C162 366 164 376 158 384", w=1.5))
    s.add(ellipse(150, 384, 14, 10, fill="#000", fill_opacity="0.4", transform="translate(2 2)"))
    s.add(ellipse(150, 384, 14, 10, fill=s.rg([(0, "#9a6a40"), (1, "#4a2e14")], cx=0.4, cy=0.38, r=0.65), stroke=INK, stroke_width="0.9"))
    s.add(round_shot(s, 150, 383, 9, rng))
    # windlass drums + hauling ropes
    for x in (98, 202):
        s.add(beam(s, x, 330, x, 392, 14, rng, base="#5e3c22"))
        s.add(path(f"M{x} 352l-14 0M{x} 352l14 0M{x} 352l0 -14M{x} 352l0 14", stroke="#4a2e18", stroke_width="3", stroke_linecap="round",
                   transform=f"rotate(30 {x} 352)"))
    s.add(rope_line("M104 350Q130 352 146 358M196 350Q170 352 154 358", w=1.6))
    s.add(stone_pile(s, 34, 330, rng, n=7, r=7))
    s.add(stone_pile(s, 34, 60, rng, n=4, r=7))
    return s.render()


@asset("c-ballista", G, "structures", [2, 2], "Ballista", "Balista", tags=tags("ballista", "bolt", "siege engine", "balista", "bełt"))
def ballista(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    # pedestal: crossed timbers + turntable
    s.add(beam(s, 24, 176, 176, 176, 14, rng, base="#5e3c22"))
    s.add(beam(s, 100, 120, 100, 194, 14, rng, base="#5e3c22"))
    s.add(circle(104, 152, 30, fill="#000", fill_opacity="0.4"))
    s.add(circle(100, 148, 30, fill=s.rg([(0, "#8a6440"), (1, "#4a2e18")], cx=0.4, cy=0.38, r=0.65), stroke=INK, stroke_width="1.2"))
    s.add(circle(100, 148, 30, fill="none", stroke=IRON, stroke_width="3"))
    s.add(rivets([(100 + math.cos(a) * 30, 148 + math.sin(a) * 30) for a in [k * math.pi / 5 for k in range(10)]], r=1.2))
    # bow arms + string (drawn back to the trigger)
    for sx in (-1, 1):
        d = f"M{f(100 + sx * 30)} 56C{f(100 + sx * 52)} 58 {f(100 + sx * 76)} 70 {f(100 + sx * 86)} 92"
        s.add(path(d, fill="none", stroke="#000", stroke_opacity="0.4", stroke_width="8", transform="translate(3 4)", stroke_linecap="round"))
        s.add(path(d, fill="none", stroke=INK, stroke_width="8", stroke_linecap="round"))
        s.add(path(d, fill="none", stroke="#8a5e38", stroke_width="6", stroke_linecap="round"))
        s.add(path(d, fill="none", stroke="#c89a68", stroke_width="1.4", stroke_opacity="0.6", transform="translate(-0.8 -0.8)"))
        s.add(path(f"M{f(100 + sx * 86)} 92L100 150", stroke="#e8dcc0", stroke_width="1.2"))
        s.add(circle(100 + sx * 86, 92, 2.6, fill=IRON, stroke=IRON_D, stroke_width="0.6"))
    # stock with groove and bolt
    s.add(beam(s, 100, 34, 100, 172, 16, rng, base="#7a5232"))
    s.add(rect(97.5, 36, 5, 130, fill="#2a1a0e"))
    s.add(arrow_top(100, 162, 100, 26, fletch="#e8e0cc", shaft="#9a7040", head="#4a4c56", w=2.6))
    # spring frame with two torsion bundles
    s.add(path(rect_d(52, 46, 96, 22, 2), fill="#000", fill_opacity="0.4", transform="translate(3 4)"))
    s.add(path(rect_d(52, 46, 96, 22, 2), fill="#6a4628", stroke=INK, stroke_width="1.2"))
    s.add(grain(53, 47, 94, 20, rng, color="#3a2210", op=0.45))
    for x in (68, 132):
        s.add(circle(x, 57, 10, fill=shade(ROPE, -0.45)))
        s.add(path("".join(circle_d(x, 57, r) for r in (9, 7, 5, 3)), fill="none", stroke=ROPE, stroke_width="1.4"))
        s.add(circle(x, 57, 10, fill="none", stroke=IRON, stroke_width="2.2"))
        s.add(path(f"M{x - 10} 57h20M{x} 47v20", stroke=IRON_D, stroke_width="1.4"))
    s.add(iron_band_rect(52, 46, 96, 3.5))
    s.add(iron_band_rect(52, 64.5, 96, 3.5))
    # trigger claw and winch at the rear
    s.add(rect(92, 146, 16, 10, rx=2, fill=IRON, stroke=IRON_D, stroke_width="0.8"))
    s.add(beam(s, 76, 168, 124, 168, 7, rng, base="#5e3c22"))
    for x in (76, 124):
        s.add(ratchet(s, x, 168, 6.5, rng))
    s.add(g([arrow_top(150 + k * 7, 190, 150 + k * 7, 110, w=2.2, fletch="#e8e0cc", shaft="#9a7040") for k in range(3)]))
    return s.render()


@asset("c-catapult-wrecked", G, "structures", [2, 3], "Wrecked catapult", "Zniszczona katapulta",
       tags=tags("catapult", "wreck", "broken", "burnt", "katapulta", "wrak", "zniszczona", "spalona"))
def catapult_wrecked(seed):
    s = Svg(200, 300, seed)
    rng = s.rng
    s.add(scorch(s, 100, 160, 92, rng, 0.6))
    s.add(scorch(s, 70, 230, 50, rng, 0.4))
    # one wheel still on, one lying flat, rails snapped
    s.add(wheel_side(s, 30, 92, 60, 11, rng, side=-1))
    s.add(g([circle(0, 0, 30, fill="#000", fill_opacity="0.4", transform="translate(3 4)"),
             circle(0, 0, 30, fill="none", stroke=INK, stroke_width="9"),
             circle(0, 0, 30, fill="none", stroke="#5a3c22", stroke_width="7"),
             circle(0, 0, 30, fill="none", stroke=IRON, stroke_width="2"),
             path("".join(f"M0 0L{f(math.cos(a) * 26)} {f(math.sin(a) * 26)}" for a in [k * math.pi / 4 for k in range(8) if k != 3]),
                  stroke="#4a2e18", stroke_width="4"),
             circle(0, 0, 7, fill=IRON, stroke=IRON_D, stroke_width="1")], transform="translate(160 246)"))
    s.add(beam(s, 48, 30, 48, 170, 15, rng, base="#3a2a1e"))
    s.add(beam(s, 54, 180, 70, 282, 15, rng, base="#2e2018"))
    s.add(beam(s, 152, 28, 150, 210, 15, rng, base="#5a4030"))
    s.add(beam(s, 40, 42, 160, 42, 13, rng, base="#4a3426"))
    s.add(beam(s, 60, 120, 128, 104, 12, rng, base="#3a2a1e"))
    # split arm + crushed spoon, broken skein trailing
    s.add(beam(s, 100, 140, 116, 210, 11, rng, base="#4a3020"))
    s.add(beam(s, 122, 222, 96, 266, 10, rng, base="#3a2618"))
    s.add(path("M112 212l4 6 4 -5 3 7", fill="none", stroke="#e0c090", stroke_width="1.2"))
    s.add(rope_line("M44 190C70 196 84 186 100 194S130 204 158 190", w=3.5, col="#8a7a5a"))
    s.add(path(blob(92, 272, 14, 10, 9, 0.35, rng), fill="#2a1a10", stroke=INK, stroke_width="1"))
    # scattered planks, charcoal, embers, the stone that never flew
    for _ in range(6):
        x, y = rng.uniform(20, 180), rng.uniform(20, 290)
        a = rng.uniform(0, 6.3)
        L = rng.uniform(14, 30)
        s.add(beam(s, x, y, x + math.cos(a) * L, y + math.sin(a) * L, rng.uniform(4, 6), rng, base=rng.choice(["#3a2a1e", "#5a4030", "#2a1e16"])))
    s.add(round_shot(s, 140, 120, 10, rng))
    s.add(pebbles(s, 30, 120, 140, 160, 30, rng, base="#2a2420", rmin=0.8, rmax=2.2))
    s.add(embers(s, 60, 120, 90, 120, 18, rng, rmax=1.1))
    s.add(fire(s, 86, 244, 7, rng))
    return s.render()


# ------------------------------------------------------------------ racks & ammunition


@asset("c-rack-weapons", G, "furniture", [2, 1], "Spear & polearm rack", "Stojak na włócznie",
       tags=tags("rack", "weapons", "spears", "halberd", "armory", "stojak", "broń", "włócznie", "halabarda", "zbrojownia"))
def rack_weapons(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    # A-frame trestles at each end + ridge pole
    for x in (14, 186):
        s.add(beam(s, x, 14, x, 86, 6, rng, base="#5e3c22"))
        s.add(log_end(s, x, 50, 5, rng))
    s.add(beam(s, 10, 50, 190, 50, 6, rng, base="#6e4a2c"))
    # weapons leaning on both sides, heads poking over the ridge
    xs = [26 + k * 15 for k in range(11)]
    for i, x in enumerate(xs):
        side = 1 if i % 2 == 0 else -1
        bx, by = x + rng.uniform(-2, 2), 50 + side * 40
        hx, hy = x + rng.uniform(-3, 3), 50 - side * 16
        kind = rng.choice(["spear", "spear", "halberd", "pike"])
        s.add(line(bx + 1, by + 1.5, hx + 1, hy + 1.5, stroke="#000", stroke_opacity="0.35", stroke_width="2.4"))
        s.add(line(bx, by, hx, hy, stroke="#2a1a0e", stroke_width="2.6"))
        s.add(line(bx, by, hx, hy, stroke=vary("#9a7044", rng, l=0.06), stroke_width="1.8"))
        ux, uy = (hx - bx), (hy - by)
        L = math.hypot(ux, uy)
        ux, uy = ux / L, uy / L
        tip = (hx + ux * 12, hy + uy * 12)
        nx, ny = -uy, ux
        steel = s.lg([(0, "#e0e4ec"), (0.5, "#9aa0ac"), (1, "#4a4e58")], 0, 0, 1, 1) if i == 0 else cached(s, "steel", lambda: s.lg([(0, "#e0e4ec"), (0.5, "#9aa0ac"), (1, "#4a4e58")], 0, 0, 1, 1))
        if kind == "halberd":
            s.add(path(P([(hx - nx * 1.2, hy - ny * 1.2), (hx + nx * 9 + ux * 2, hy + ny * 9 + uy * 2), (hx + nx * 10 + ux * 9, hy + ny * 10 + uy * 9),
                          (hx + nx * 1.2 + ux * 8, hy + ny * 1.2 + uy * 8)]), fill=steel, stroke="#2a2c34", stroke_width="0.5"))
            s.add(path(P([(hx - nx * 1, hy - ny * 1 + 0), (hx - nx * 5 + ux * 4, hy - ny * 5 + uy * 4), (hx - nx * 1 + ux * 6, hy - ny * 1 + uy * 6)]),
                       fill=steel, stroke="#2a2c34", stroke_width="0.5"))
        s.add(path(P([(hx + nx * 2.4, hy + ny * 2.4), tip, (hx - nx * 2.4, hy - ny * 2.4)]), fill=steel, stroke="#2a2c34", stroke_width="0.5"))
        if kind == "spear" and rng.random() < 0.5:
            s.add(path(f"M{f(hx)} {f(hy)}l{f(-ux * 4 + nx * 3)} {f(-uy * 4 + ny * 3)}", stroke="#a8282a", stroke_width="1.6"))
    # two shields resting at the ends
    for cx, col in ((10, "#7a1c1c"), (190, "#1c3a7a")):
        s.add(ellipse(cx + 2, 78, 9, 13, fill="#000", fill_opacity="0.4"))
        s.add(ellipse(cx, 75, 9, 13, fill=col, stroke=INK, stroke_width="1"))
        s.add(ellipse(cx, 75, 7, 11, fill="none", stroke="#c8a040", stroke_width="1.2"))
        s.add(circle(cx, 75, 2.6, fill="#c8c8d0", stroke="#3a3a40", stroke_width="0.5"))
    return s.render()


@asset("c-rack-bows", G, "furniture", [2, 1], "Bow & quiver rack", "Stojak na łuki i kołczany",
       tags=tags("rack", "bows", "arrows", "quiver", "archer", "stojak", "łuki", "strzały", "kołczan", "łucznik"))
def rack_bows(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    for y in (24, 76):
        s.add(beam(s, 6, y, 194, y, 7, rng, base="#6e4a2c"))
    for x in (12, 100, 188):
        s.add(log_end(s, x, 24, 5, rng))
        s.add(log_end(s, x, 76, 5, rng))
    # longbows lying across the rails
    for i, x in enumerate((30, 52, 74)):
        d = f"M{x} 10Q{x - 10} 50 {x} 90"
        s.add(path(d, fill="none", stroke="#000", stroke_opacity="0.35", stroke_width="3.4", transform="translate(1.5 2)"))
        s.add(path(d, fill="none", stroke="#3a220e", stroke_width="3.6", stroke_linecap="round"))
        s.add(path(d, fill="none", stroke=vary("#a8784a", rng, l=0.05), stroke_width="2.4", stroke_linecap="round"))
        s.add(line(x, 10, x, 90, stroke="#e8e0cc", stroke_width="0.6"))
        s.add(rect(x - 6.5, 46, 4, 8, fill="#5a2e18"))
    # quivers (fletching up), a loose bundle of arrows tied with twine
    for cx, cy in ((112, 50), (132, 46), (152, 52)):
        s.add(circle(cx + 2, cy + 2.5, 8.5, fill="#000", fill_opacity="0.4"))
        s.add(circle(cx, cy, 8.5, fill=s.rg([(0, "#8a5a32"), (1, "#3e2412")], cx=0.4, cy=0.38, r=0.65), stroke=INK, stroke_width="0.9"))
        s.add(circle(cx, cy, 6.4, fill="#1a100a"))
        for _ in range(7):
            a, r = rng.uniform(0, 6.3), rng.uniform(0, 4)
            s.add(fletch_top(s, cx + math.cos(a) * r, cy + math.sin(a) * r, 2.8, rng, col=rng.choice(["#e8e2d2", "#e8e2d2", "#b83a2a", "#3a3a3a"])))
    for k in range(6):
        y = 34 + k * 2.4
        s.add(arrow_top(168, y + 20, 194, y - 8 + rng.uniform(-1, 1), w=0.9))
    s.add(rope_line("M178 42q2 6 4 12", w=1))
    return s.render()


@asset("c-rack-bolts", G, "furniture", [2, 1], "Ballista bolt cradle", "Kozioł z bełtami do balisty",
       tags=tags("ammo", "ammunition", "bolts", "ballista", "rack", "amunicja", "bełty", "balista", "stojak"))
def rack_bolts(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    for x in (34, 100, 166):
        s.add(beam(s, x, 12, x, 88, 9, rng, base="#5e3c22"))
        s.add(path(f"M{x - 6} 18v64M{x + 6} 18v64", stroke="#3a2210", stroke_width="1.2"))
    ys = [22 + k * 8 for k in range(8)]
    for y in ys:
        off = rng.uniform(-4, 4)
        s.add(arrow_top(14 + off, y, 190 + off, y, fletch="#d8ccb0", shaft="#8a6438", head="#4a4c56", w=3.0))
    s.add(rope_line("M100 16V86", w=1.6))
    s.add(rope_line("M34 16V86M166 16V86", w=1.2))
    s.add(arrow_top(30, 94, 120, 88, fletch="#d8ccb0", shaft="#8a6438", w=3))
    return s.render()


@asset("c-arrow-barrel", G, "furniture", [1, 1], "Barrel of arrows", "Beczka strzał",
       tags=tags("ammo", "ammunition", "arrows", "barrel", "amunicja", "strzały", "beczka"))
def arrow_barrel(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(small_barrel(s, 50, 50, 38, rng, lid=False))
    s.add(circle(50, 50, 29, fill="#120a06"))
    pts = []
    for _ in range(60):
        a, r = rng.uniform(0, 6.3), 25 * math.sqrt(rng.random())
        pts.append((50 + math.cos(a) * r, 50 + math.sin(a) * r))
    pts.sort(key=lambda p: p[1])
    for x, y in pts:
        s.add(fletch_top(s, x, y, 4.6, rng, col=rng.choice(["#ece6d6", "#ece6d6", "#d8c8a8", "#b83a2a"])))
    s.add(arrow_top(8, 94, 50, 82, w=1.2))
    s.add(arrow_top(92, 90, 62, 96, w=1.2))
    return s.render()


@asset("c-ammo-stones", G, "furniture", [1, 1], "Catapult shot", "Pociski do katapulty",
       tags=tags("ammo", "ammunition", "stones", "catapult", "amunicja", "kamienie", "pociski"))
def ammo_stones(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(rect_d(8, 8, 84, 84, 2), fill="#000", fill_opacity="0.35", transform="translate(3 4)"))
    for (x0, y0, x1, y1) in ((10, 12, 90, 12), (10, 88, 90, 88), (12, 10, 12, 90), (88, 10, 88, 90)):
        s.add(beam(s, x0, y0, x1, y1, 7, rng, base="#6a4628", sh=False))
    s.add(rect(16, 16, 68, 68, fill="#4a4036"))
    rows = [(26, 27), (50, 27), (74, 27), (26, 51), (50, 51), (74, 51), (26, 75), (50, 75), (74, 75)]
    for x, y in rows:
        s.add(round_shot(s, x, y, 11, rng))
    for x, y in ((38, 39), (62, 39), (38, 63), (62, 63)):
        s.add(round_shot(s, x, y, 11, rng))
    s.add(round_shot(s, 50, 51, 11, rng))
    return s.render()


@asset("c-ammo-firepots", G, "furniture", [1, 1], "Crate of fire pots", "Skrzynia garnków ogniowych",
       tags=tags("ammo", "ammunition", "fire", "pots", "oil", "amunicja", "ogień", "garnki", "olej"))
def firepots(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(small_crate(s, 8, 8, 84, 84, rng, wood="#9a7044"))
    s.add(rect(16, 16, 68, 68, fill="#2a1a0e"))
    for _ in range(40):
        x, y = rng.uniform(17, 83), rng.uniform(17, 83)
        a = rng.uniform(0, 6.3)
        s.add(line(x, y, x + math.cos(a) * 7, y + math.sin(a) * 7, stroke=rng.choice(["#c8a858", "#a88a40", "#e0c878"]), stroke_width="0.8"))
    for cx, cy in ((32, 32), (64, 30), (30, 64), (66, 66), (48, 48)):
        r = 12
        s.add(circle(cx + 2, cy + 2.5, r, fill="#000", fill_opacity="0.45"))
        s.add(circle(cx, cy, r, fill=s.rg([(0, "#d0885a"), (0.6, "#a0532a"), (1, "#5a2a12")], cx=0.38, cy=0.35, r=0.7), stroke="#3a1a0a",
                     stroke_width="0.8"))
        s.add(circle(cx, cy, r * 0.42, fill="#1a0e08", stroke="#6a3418", stroke_width="1"))
        s.add(path(blob(cx + 1, cy - 1, 4.5, 3, 7, 0.4, rng), fill="#d8ccb0", stroke="#6a5a40", stroke_width="0.4"))
        s.add(path(f"M{cx + 3} {cy - 2}q5 -2 7 -7", fill="none", stroke="#d8ccb0", stroke_width="1.6", stroke_linecap="round"))
    return s.render()


# ------------------------------------------------------------------ misc siege & yard


@asset("c-siege-ladder", G, "structures", [1, 3], "Siege ladder", "Drabina oblężnicza",
       tags=tags("ladder", "siege", "assault", "drabina", "szturm"))
def siege_ladder(seed):
    s = Svg(100, 300, seed)
    rng = s.rng
    for y in range(26, 290, 22):
        s.add(beam(s, 22, y, 78, y, 6, rng, base="#8a6440"))
    for x in (24, 76):
        s.add(beam(s, x, 6, x, 296, 11, rng, base="#6e4a2c"))
    for y in range(26, 290, 22):
        for x in (24, 76):
            s.add(rope_line(f"M{x - 5} {y - 3}l10 6M{x - 5} {y + 3}l10 -6", w=0.9))
    # iron hooks at the top end
    for x in (24, 76):
        s.add(path(f"M{x} 8V0", stroke=IRON_D, stroke_width="5"))
        s.add(spike_side(x, 6, 10, 6, -math.pi / 2, base="#4a4c56"))
    return s.render()


@asset("c-barricade", G, "structures", [2, 1], "Spiked barricade", "Kozioł hiszpański",
       tags=tags("barricade", "stakes", "cheval de frise", "obstacle", "barykada", "zasieki", "przeszkoda"))
def barricade(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    s.add(beam(s, 6, 50, 194, 50, 13, rng, base="#5e3c22"))
    for i, x in enumerate(range(20, 190, 26)):
        a = 0.9 if i % 2 else -0.9
        for sgn in (1, -1):
            ang = a * sgn
            x0, y0 = x - math.sin(ang) * 40, 50 - math.cos(ang) * 40
            x1, y1 = x + math.sin(ang) * 40, 50 + math.cos(ang) * 40
            s.add(beam(s, x0, y0, x1, y1, 5.5, rng, base="#8a6440"))
            for (tx, ty, ex, ey) in ((x0, y0, x1, y1), (x1, y1, x0, y0)):
                ux, uy = (tx - ex) / 80, (ty - ey) / 80
                s.add(path(P([(tx - uy * 2.8, ty + ux * 2.8), (tx + ux * 8, ty + uy * 8), (tx + uy * 2.8, ty - ux * 2.8)]), fill="#c8a070",
                           stroke=INK, stroke_width="0.6"))
        s.add(rope_line(f"M{x - 4} 46l8 8M{x + 4} 46l-8 8", w=1.1))
    return s.render()


@asset("c-oil-cauldron", G, "dungeon", [1, 1], "Boiling oil cauldron", "Kocioł z wrzącym olejem",
       tags=tags("oil", "cauldron", "fire", "defense", "olej", "kocioł", "smoła", "obrona"))
def oil_cauldron(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(glow(s, 50, 54, 48, "#ff8a2a", 0.35, "#ffd36b"))
    # fire under it (logs poking out), tripod legs
    for a in (0.5, 2.6, 4.4):
        s.add(beam(s, 50 + math.cos(a) * 10, 54 + math.sin(a) * 10, 50 + math.cos(a) * 44, 54 + math.sin(a) * 44, 6, rng, base="#4a2e18"))
    for a in (0.4, 2.5, 4.3):
        s.add(fire(s, 50 + math.cos(a) * 36, 54 + math.sin(a) * 36, 5, rng))
    for a in (1.4, 3.5, 5.6):
        s.add(iron_bar(50, 50, 50 + math.cos(a) * 46, 50 + math.sin(a) * 46, w=3))
    s.add(circle(54, 55, 30, fill="#000", fill_opacity="0.5"))
    s.add(circle(50, 50, 30, fill=s.rg([(0, "#6a6c76"), (0.55, IRON), (1, "#0e0e12")], cx=0.36, cy=0.33, r=0.72), stroke=IRON_D, stroke_width="1.4"))
    s.add(circle(50, 50, 25, fill=s.rg([(0, "#3a2a10"), (0.7, "#1a1206"), (1, "#0a0602")], cx=0.45, cy=0.42, r=0.6)))
    for _ in range(9):
        x, y = 50 + rng.uniform(-16, 16), 50 + rng.uniform(-16, 16)
        r = rng.uniform(1.4, 3.6)
        s.add(circle(x, y, r, fill="none", stroke="#8a6a2a", stroke_width="0.6", stroke_opacity="0.8"))
        s.add(circle(x - r * 0.3, y - r * 0.3, r * 0.3, fill="#e8c878", fill_opacity="0.6"))
    s.add(path("M28 32a26 26 0 0 1 22 -8", fill="none", stroke="#fff", stroke_opacity="0.35", stroke_width="1.4"))
    for a in (0.3, 3.44):
        x, y = 50 + math.cos(a) * 30, 50 + math.sin(a) * 30
        s.add(circle(x, y, 4, fill="none", stroke=IRON_D, stroke_width="2.2"))
    s.add(beam(s, 58, 46, 96, 20, 3.4, rng, base="#6a4628"))
    s.add(circle(58, 46, 5, fill="#2a2420", stroke=IRON_D, stroke_width="0.8"))
    s.add(embers(s, 6, 10, 88, 88, 14, rng, rmax=0.9))
    return s.render()


@asset("c-training-dummy", G, "furniture", [1, 1], "Training dummy", "Manekin treningowy",
       tags=tags("training", "dummy", "yard", "trening", "manekin", "dziedziniec"))
def training_dummy(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    for _ in range(50):
        x, y = rng.uniform(10, 90), rng.uniform(10, 90)
        a = rng.uniform(0, 6.3)
        s.add(line(x, y, x + math.cos(a) * 6, y + math.sin(a) * 6, stroke=rng.choice(["#c8a858", "#a88a40", "#e0c878"]), stroke_width="0.8",
                   stroke_opacity="0.8"))
    s.add(beam(s, 14, 52, 86, 52, 7, rng, base="#6e4a2c"))
    s.add(sack(s, 50, 54, 22, 15, rng, ang=0.0, col="#b8a274"))
    s.add(rope_line("M32 48q2 6 0 12M68 48q-2 6 0 12M50 40v28", w=1.2))
    s.add(circle(52, 40, 11, fill="#000", fill_opacity="0.4"))
    s.add(circle(50, 37, 11, fill=s.rg([(0, "#d0d4dc"), (0.5, "#8a8e98"), (1, "#3a3c44")], cx=0.38, cy=0.35, r=0.7), stroke=IRON_D, stroke_width="1"))
    s.add(path("M39 39h22", stroke="#2a2c34", stroke_width="1.2"))
    s.add(path("M50 26v22", stroke="#6a6e78", stroke_width="1"))
    # wooden practice sword stuck in the straw, a dented shield on the ground
    s.add(beam(s, 72, 60, 94, 86, 3.6, rng, base="#9a7044"))
    s.add(beam(s, 70, 66, 78, 56, 2.6, rng, base="#5e3c22"))
    s.add(ellipse(22, 80, 13, 11, fill="#000", fill_opacity="0.4", transform="translate(2 2)"))
    s.add(ellipse(22, 80, 13, 11, fill="#7a5a32", stroke=INK, stroke_width="0.9"))
    s.add(path("M10 80h24M22 69v22", stroke="#4a3018", stroke_width="1"))
    s.add(circle(22, 80, 3, fill="#8a8e98", stroke=IRON_D, stroke_width="0.5"))
    return s.render()


@asset("c-archery-target", G, "furniture", [1, 1], "Archery target", "Tarcza łucznicza",
       tags=tags("archery", "target", "training", "yard", "łucznictwo", "tarcza", "trening"))
def archery_target(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(beam(s, 18, 88, 82, 88, 6, rng, base="#5e3c22"))
    s.add(circle(53, 50, 38, fill="#000", fill_opacity="0.45"))
    s.add(circle(50, 47, 38, fill="#c8a858", stroke="#5a4418", stroke_width="1.4"))
    s.add(path("".join(circle_d(50, 47, r) for r in (35, 31, 27, 23)), fill="none", stroke="#8a7030", stroke_width="0.7", stroke_opacity="0.7"))
    for r, col in ((30, "#e8e2d2"), (23, "#2a2a2a"), (16, "#2a5aa8"), (9.5, "#c23a2a"), (4, "#f0c040")):
        s.add(circle(50, 47, r, fill=col, stroke="#000", stroke_opacity="0.3", stroke_width="0.5"))
    for _ in range(140):
        a, r = rng.uniform(0, 6.3), rng.uniform(31, 38)
        x, y = 50 + math.cos(a) * r, 47 + math.sin(a) * r
        s.add(line(x, y, x + math.cos(a + 1.4) * 3, y + math.sin(a + 1.4) * 3, stroke="#6a5420", stroke_width="0.4"))
    s.add(circle(50, 47, 38, fill=s.rg([(0, "#fff", 0.12), (0.6, "#000", 0), (1, "#000", 0.3)], cx=0.42, cy=0.4, r=0.6)))
    for (x, y) in ((47, 44), (58, 52), (40, 58), (62, 36)):
        s.add(fletch_top(s, x, y, 4.2, rng, col=rng.choice(["#ece6d6", "#b83a2a"])))
    return s.render()
