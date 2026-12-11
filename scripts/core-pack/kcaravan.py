"""Castle group (c-): caravans and carts - covered wagon, merchant wagon, hay cart, painted caravan (vardo).
Draught end (shafts / tongue) points to the top edge."""
import math

from clib import INK, cached
from hlib import iron_bar, rivets
from klib import (CANVAS, G, IRON, IRON_D, IRON_L, ROPE, WOOD, WOOD_D, WOOD_L, beam, iron_band_rect, log_end, rope_coil, rope_line, sack,
                  small_barrel, small_crate, wheel_side)
from lib import (P, Svg, blob, circle, circle_d, ellipse, f, f2, flame, g, grain, line, mix, path, planks, rect, rect_d, shade, shadow, smooth,
                 speckle, vary)
from reg import asset

T = ["caravan", "wagon", "travel", "karawana", "wóz", "podróż"]


def tags(*t):
    return T + list(t)


def running_gear(s, rng, front_y, rear_y, x0, x1, fl=54, rl=64, tongue_top=4, singletree=True):
    """Wheels (front smaller), axles, tongue with doubletree."""
    for y, L in ((front_y, fl), (rear_y, rl)):
        s.add(iron_bar(x0 - 6, y, x1 + 6, y, w=4))
        s.add(wheel_side(s, x0 - 7, y, L, 10, rng, side=-1))
        s.add(wheel_side(s, x1 + 7, y, L, 10, rng, side=1))
    cx = (x0 + x1) / 2
    s.add(beam(s, cx, front_y, cx, tongue_top, 7, rng, base="#6a4628"))
    if singletree:
        s.add(beam(s, cx - 34, tongue_top + 16, cx + 34, tongue_top + 16, 5, rng, base="#5e3c22"))
        for x in (cx - 34, cx + 34):
            s.add(beam(s, x - 12, tongue_top + 8, x + 12, tongue_top + 8, 3.4, rng, base="#5e3c22"))
            s.add(line(x, tongue_top + 8, x, tongue_top + 16, stroke=IRON_D, stroke_width="1.6"))
        s.add(circle(cx, tongue_top + 16, 2.4, fill=IRON, stroke=IRON_D, stroke_width="0.6"))


def wagon_bed(s, rng, x, y, w, h, wood="#8a6440", sides=True):
    d = rect_d(x, y, w, h, 2)
    s.add(shadow(d, 7, 9, 0.5))
    s.add(path(d, fill="#2a1a0e", stroke=INK, stroke_width="1.4"))
    s.add(g(planks(s, x + 5, y + 5, w - 10, h - 10, max(4, int(w / 14)), wood, horizontal=False, joints=False, nails=True),
            clip_path=s.clip(rect_d(x + 5, y + 5, w - 10, h - 10))))
    if sides:
        for (bx, by, bw, bh) in ((x, y, w, 5), (x, y + h - 5, w, 5), (x, y, 5, h), (x + w - 5, y, 5, h)):
            s.add(rect(bx, by, bw, bh, fill=shade(wood, -0.12), stroke=shade(wood, -0.55), stroke_width="0.6"))
            s.add(grain(bx + 0.4, by + 0.4, bw - 0.8, bh - 0.8, rng, horizontal=bw > bh, color=shade(wood, -0.4), op=0.45))
        for yy in (y + h * 0.3, y + h * 0.7):
            s.add(iron_band_rect(x - 1, yy, 7, 4, studs=False))
            s.add(iron_band_rect(x + w - 6, yy, 7, 4, studs=False))
    s.add(path(d, fill=cached(s, "bedlight", lambda: s.lg([(0, "#fff", 0.1), (0.5, "#fff", 0), (1, "#000", 0.2)], 0, 0, 1, 1))))


def seat(s, rng, x, y, w):
    s.add(beam(s, x, y, x + w, y, 9, rng, base="#7a5232"))
    s.add(path(rect_d(x + w * 0.25, y - 3.5, w * 0.5, 7, 3), fill="#6a2a1a", stroke="#2a0e06", stroke_width="0.6"))


@asset("c-wagon-covered", G, "structures", [2, 3], "Covered wagon", "Kryty wóz", tags=tags("covered", "canvas", "kryty", "plandeka"))
def wagon_covered(seed):
    s = Svg(200, 300, seed)
    rng = s.rng
    running_gear(s, rng, 104, 244, 48, 152)
    wagon_bed(s, rng, 44, 62, 112, 224)
    seat(s, rng, 52, 74, 96)
    # canvas tilt over hoops: cylinder shading across x, hoop ribs, sag between ribs
    cx0, cx1, cy0, cy1 = 38, 162, 86, 272
    cover = (f"M{cx0 + 8} {cy0}Q100 {cy0 - 12} {cx1 - 8} {cy0}L{cx1} {cy0 + 10}V{cy1 - 10}L{cx1 - 8} {cy1}Q100 {cy1 + 8} {cx0 + 8} {cy1}"
             f"L{cx0} {cy1 - 10}V{cy0 + 10}Z")
    s.add(path(cover, fill="#000", fill_opacity="0.4", transform="translate(8 10)"))
    s.add(path(cover, fill=CANVAS, stroke="#5a4a30", stroke_width="1.4"))
    s.add(path(cover, fill=s.lg([(0, "#000", 0.32), (0.12, "#000", 0.08), (0.32, "#fff", 0.22), (0.55, "#fff", 0.05), (0.8, "#000", 0.14),
                                 (1, "#000", 0.4)], cx0, 0, cx1, 0, user=True)))
    for y in (cy0 + 22, cy0 + 62, cy0 + 102, cy0 + 142, cy1 - 18):
        s.add(path(f"M{cx0 + 1} {y}Q100 {y - 7} {cx1 - 1} {y}", fill="none", stroke="#8a7650", stroke_width="3.2", stroke_opacity="0.6"))
        s.add(path(f"M{cx0 + 1} {y - 1.4}Q100 {y - 8.4} {cx1 - 1} {y - 1.4}", fill="none", stroke="#fff", stroke_width="1", stroke_opacity="0.4"))
    for y in (cy0 + 42, cy0 + 82, cy0 + 122, cy0 + 162):
        s.add(path(f"M{cx0 + 4} {y}Q100 {y + 2} {cx1 - 4} {y}", fill="none", stroke="#6a5a3a", stroke_width="0.7", stroke_opacity="0.45"))
    # patches, rope lashings along the sides, puckered rear opening
    s.add(rect(112, 150, 18, 14, fill="#c8b48a", stroke="#6a5a3a", stroke_width="0.6", stroke_dasharray="1.4 1", transform="rotate(4 121 157)"))
    s.add(rect(60, 216, 14, 12, fill="#b8a47a", stroke="#6a5a3a", stroke_width="0.6", stroke_dasharray="1.4 1", transform="rotate(-6 67 222)"))
    for y in range(cy0 + 14, cy1 - 8, 20):
        s.add(rope_line(f"M{cx0 - 1} {y}l3 6M{cx1 + 1} {y}l-3 6", w=1))
    s.add(path(f"M74 {cy1 - 2}Q100 {cy1 + 14} 126 {cy1 - 2}Q100 {cy1 + 4} 74 {cy1 - 2}Z", fill="#1a120a"))
    s.add(path("".join(f"M{f(76 + k * 5)} {cy1 - 1}l{f((100 - 76 - k * 5) * 0.12)} 4" for k in range(10)), stroke="#8a7650", stroke_width="0.8"))
    # bucket hung at the rear + lantern at the front hoop
    s.add(small_barrel(s, 100, 290, 8, rng, wood="#6a4a2a"))
    s.add(circle(100, 80, 5, fill=s.rg([(0, "#fffbe0"), (0.6, "#ffc04a"), (1, "#a0601a")], cx=0.45, cy=0.45, r=0.6), stroke=IRON_D, stroke_width="1"))
    return s.render()


@asset("c-wagon-merchant", G, "structures", [2, 3], "Merchant wagon (loaded)", "Wóz kupiecki (załadowany)",
       tags=tags("merchant", "cargo", "trade", "kupiec", "ładunek", "handel"))
def wagon_merchant(seed):
    s = Svg(200, 300, seed)
    rng = s.rng
    running_gear(s, rng, 106, 246, 50, 150)
    wagon_bed(s, rng, 46, 60, 108, 228, wood="#9a7044")
    seat(s, rng, 54, 72, 92)
    # cargo: crates, barrels, sacks, rope coil, a half-pulled tarp
    s.add(small_crate(s, 56, 90, 40, 34, rng))
    s.add(small_crate(s, 100, 92, 44, 30, rng, wood="#9a7044"))
    for cx, cy in ((72, 146), (72, 176), (128, 150)):
        s.add(small_barrel(s, cx, cy, 14, rng))
    for (cx, cy, a) in ((118, 182, 0.4), (126, 204, -0.3), (76, 210, 0.2), (94, 232, 1.3)):
        s.add(sack(s, cx, cy, 15, 10, rng, ang=a, col=rng.choice(["#c8b48a", "#b8a074", "#d4c49a"])))
    tarp = "M54 238Q74 226 100 236T146 230L148 280L52 282Z"
    s.add(path(tarp, fill="#000", fill_opacity="0.35", transform="translate(3 4)"))
    s.add(path(tarp, fill="#5a6a3a", stroke="#2a3218", stroke_width="1"))
    s.add(path(tarp, fill=s.lg([(0, "#fff", 0.12), (0.3, "#000", 0.15), (0.6, "#fff", 0.08), (1, "#000", 0.2)], 0, 0, 1, 0)))
    s.add(path("M60 250q20 6 40 0t40 4M58 266q22 6 44 0t42 2", fill="none", stroke="#2a3218", stroke_width="0.8", stroke_opacity="0.6"))
    s.add(rope_coil(s, 132, 262, 10, rng))
    s.add(rope_line("M46 140C80 150 120 150 154 140M46 200C80 210 120 210 154 200", w=1.4))
    return s.render()


@asset("c-cart-hay", G, "structures", [2, 2], "Hay cart", "Wóz z sianem", tags=tags("cart", "hay", "farm", "wózek", "siano", "gospodarstwo"))
def cart_hay(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    # two shafts for a single horse, one big axle
    for x in (66, 134):
        s.add(beam(s, x, 150, x + (-6 if x < 100 else 6), 4, 6, rng, base="#6a4628"))
    s.add(beam(s, 60, 20, 140, 20, 4.4, rng, base="#5e3c22"))
    s.add(iron_bar(42, 118, 158, 118, w=4))
    s.add(wheel_side(s, 40, 118, 84, 12, rng, side=-1))
    s.add(wheel_side(s, 160, 118, 84, 12, rng, side=1))
    wagon_bed(s, rng, 52, 52, 96, 136, wood="#8a6440")
    # hay heaped high: soft mound + straw strokes, spilling over the sides
    mound = blob(100, 118, 58, 72, 16, 0.12, rng)
    s.add(path(mound, fill="#000", fill_opacity="0.35", transform="translate(9 11)"))
    s.add(path(mound, fill=s.rg([(0, "#f0d888"), (0.6, "#c8a450"), (1, "#8a6a2a")], cx=0.4, cy=0.38, r=0.65), stroke="#6a5020", stroke_width="1"))
    cols = ["#f4e09a", "#d8b860", "#b8943e", "#8a6a2a", "#fff0b8"]
    by = {c: [] for c in cols}
    for _ in range(420):
        a, r = rng.uniform(0, 6.3), math.sqrt(rng.random())
        x, y = 100 + math.cos(a) * 60 * r, 118 + math.sin(a) * 74 * r
        b = rng.uniform(0, 6.3)
        L = rng.uniform(4, 9)
        by[rng.choice(cols)].append(f"M{f(x)} {f(y)}q{f(math.cos(b) * L * 0.5 + 1)} {f(math.sin(b) * L * 0.5)} {f(math.cos(b) * L)} {f(math.sin(b) * L)}")
    for c, ds in by.items():
        s.add(path("".join(ds), fill="none", stroke=c, stroke_width="0.8", stroke_linecap="round", clip_path=None))
    s.add(path(mound, fill=s.rg([(0, "#fff", 0.15), (0.6, "#000", 0), (1, "#000", 0.25)], cx=0.4, cy=0.38, r=0.65)))
    # pitchfork stuck in the top
    s.add(beam(s, 104, 112, 160, 186, 3.2, rng, base="#9a7044"))
    s.add(path("M100 106l2 8M104 104l1 9M108 105l0 9", stroke="#5a5c66", stroke_width="1.4", stroke_linecap="round"))
    return s.render()


@asset("c-caravan-vardo", G, "structures", [2, 3], "Painted caravan", "Malowany wóz cygański",
       tags=tags("vardo", "living wagon", "traveller", "fortune teller", "wóz mieszkalny", "wędrowcy", "wróżka"))
def caravan_vardo(seed):
    s = Svg(200, 300, seed)
    rng = s.rng
    # shafts (single horse) + wheels outside the body
    for x in (78, 122):
        s.add(beam(s, x, 70, x + (-4 if x < 100 else 4), 2, 5.5, rng, base="#7a2a1a"))
    s.add(iron_bar(36, 112, 164, 112, w=4))
    s.add(iron_bar(32, 250, 168, 250, w=4))
    for y, L in ((112, 52), (250, 70)):
        s.add(wheel_side(s, 34, y, L, 11, rng, side=-1))
        s.add(wheel_side(s, 166, y, L, 11, rng, side=1))
    # front porch with steps, door
    s.add(path(rect_d(58, 52, 84, 34, 2), fill="#000", fill_opacity="0.4", transform="translate(4 5)"))
    s.add(g(planks(s, 58, 52, 84, 34, 4, "#9a6a3a", horizontal=True, joints=False, nails=False), clip_path=s.clip(rect_d(58, 52, 84, 34, 2))))
    s.add(path(rect_d(58, 52, 84, 34, 2), fill="none", stroke=INK, stroke_width="1.1"))
    for k, y in enumerate((36, 44)):
        s.add(beam(s, 82 + k * 2, y, 118 - k * 2, y, 6, rng, base="#8a5a30"))
    # barrel-top roof (curved: shading across x), painted ribs, gilded edge
    body = rect_d(44, 80, 112, 200, 10)
    s.add(path(body, fill="#000", fill_opacity="0.45", transform="translate(9 11)"))
    s.add(path(rect_d(48, 82, 104, 196, 6), fill="#2a4a32", stroke=INK, stroke_width="1.2"))
    s.add(path(body, fill="#2f5a3a", stroke=INK, stroke_width="1.5"))
    s.add(path(body, fill=s.lg([(0, "#000", 0.4), (0.15, "#000", 0.08), (0.35, "#fff", 0.2), (0.6, "#fff", 0.04), (0.85, "#000", 0.18),
                                (1, "#000", 0.45)], 44, 0, 156, 0, user=True)))
    for y in range(96, 270, 22):
        s.add(path(f"M46 {y}Q100 {y - 6} 154 {y}", fill="none", stroke="#b02a1a", stroke_width="3.2"))
        s.add(path(f"M46 {y - 1.5}Q100 {y - 7.5} 154 {y - 1.5}", fill="none", stroke="#e0b84a", stroke_width="0.9"))
    s.add(path(body, fill="none", stroke="#e0b84a", stroke_width="2.4"))
    s.add(path(rect_d(47, 83, 106, 194, 8), fill="none", stroke="#7a1a10", stroke_width="1.2"))
    # roof decoration: painted sun + scrolls on the ridge line
    s.add(circle(100, 180, 13, fill="#e0b84a", stroke="#7a5a12", stroke_width="0.8"))
    s.add(path("".join(f"M{f(100 + math.cos(a) * 15)} {f(180 + math.sin(a) * 15)}L{f(100 + math.cos(a) * 21)} {f(180 + math.sin(a) * 21)}"
                       for a in [k * math.pi / 6 for k in range(12)]), stroke="#e0b84a", stroke_width="2", stroke_linecap="round"))
    s.add(circle(100, 180, 7, fill="#b02a1a"))
    # stovepipe chimney with a wisp of smoke, skylight
    s.add(circle(126, 118, 7, fill="#000", fill_opacity="0.4", transform="translate(4 5)"))
    s.add(circle(126, 118, 7, fill=s.rg([(0, "#8a8c96"), (1, "#2a2a30")], cx=0.38, cy=0.35, r=0.7), stroke=IRON_D, stroke_width="1"))
    s.add(circle(126, 118, 4.4, fill="#0a0806"))
    s.add(path("M128 114c6 -6 2 -12 10 -18s4 -12 12 -16", fill="none", stroke="#d8d4cc", stroke_width="6", stroke_opacity="0.35",
               stroke_linecap="round"))
    s.add(path(rect_d(72, 220, 22, 16, 2), fill="#9ac8d8", stroke="#7a5a12", stroke_width="1.4"))
    s.add(path("M83 220v16M72 228h22", stroke="#7a5a12", stroke_width="0.9"))
    # rear: water barrel and a hanging pot
    s.add(small_barrel(s, 74, 288, 9, rng))
    s.add(circle(124, 288, 7, fill="#2a2a2e", stroke=IRON_D, stroke_width="0.8"))
    return s.render()
