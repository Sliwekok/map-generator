"""Underdark group (u-), part 4: the cave itself and its people - stalagmites, a floor-to-ceiling column, rimstone
pools, cave rocks, a chasm, a fissure, a rope bridge, a bioluminescent pool, a chainable glowing stream (straight
and bend), a tintable faerzress patch, a drow spider shrine, a spider statue and a tintable faerie-fire lantern.

Stream grid contract (same as the paths and mine tracks): straight 1x2 runs top to bottom on x=50; the bend 2x2
enters the top at x=50 and leaves the right edge at y=150 (radius 150 around the top-right corner). The water is
50 units wide and the wet-stone bank 66 units wide where a piece meets the box edge; all wobble fades out there."""
import math

from clib import boulder, pebbles
from hlib import bone, fire, skull
from lib import P, Svg, blob, blob_pts, circle, circle_d, ellipse, f, f2, g, line, path, rect, rect_d, shade, shadow, smooth, speckle, vary
from reg import asset
from terrain import box_clip
from ulib import (AMETHYST, AQUA, G, GLOW_CYAN, GLOW_VIOLET, ROCK, ROCK_D, ROCK_L, UINK, cap, crystal_cluster, env, gem_top, glowcaps, halo,
                  specks, spider, tint_halo)

CAVE = ["cave", "underdark", "rock", "jaskinia", "podmrok", "skała"]


def T(*extra):
    return CAVE + list(extra)


# ------------------------------------------------------------------ stalagmites & columns


def stalagmite(s, cx, cy, r, rng, base=ROCK, h=None, wet=True):
    """A dripstone cone from above: tapering cast shadow, stepped rings rising to a pale wet tip, drip ridges."""
    h = h if h is not None else r * 2.2
    pts = blob_pts(cx, cy, r, r * 0.95, 11, 0.16, rng, rot=rng.uniform(0, 6.3))
    d = smooth(pts)
    tipx, tipy = cx - r * 0.12, cy - r * 0.16
    out = []
    # cone shadow: the base disc swept toward the bottom-right, narrowing to the tip's shadow
    sx, sy = cx + h * 0.55, cy + h * 0.72
    ang = math.atan2(sy - cy, sx - cx)
    p1 = (cx + math.cos(ang + math.pi / 2) * r * 0.9, cy + math.sin(ang + math.pi / 2) * r * 0.9)
    p2 = (cx + math.cos(ang - math.pi / 2) * r * 0.9, cy + math.sin(ang - math.pi / 2) * r * 0.9)
    out.append(g([path(P([p1, (sx, sy), p2])), path(d)], fill="#000", opacity="0.35"))
    out.append(path(d, fill=s.rg([(0, shade(base, 0.1)), (1, shade(base, -0.22))], cx=0.4, cy=0.38, r=0.7), stroke=UINK,
                    stroke_width=f2(max(0.6, r * 0.05))))
    cl = s.clip(d)
    det = []
    # soft stepped tiers rising to the tip (filled, no outlines) + a few short drip channels on the outer tier
    for k, q in enumerate((0.72, 0.46, 0.24)):
        rp = [(tipx + (x - tipx) * q + rng.uniform(-0.5, 0.5) * r * 0.05, tipy + (y - tipy) * q + rng.uniform(-0.5, 0.5) * r * 0.05) for x, y in pts]
        det.append(path(smooth(rp), fill=shade(base, 0.06 + k * 0.08), fill_opacity="0.75"))
        det.append(path(smooth(rp), fill="none", stroke="#000", stroke_opacity="0.16", stroke_width=f2(max(0.4, r * 0.05)),
                        transform=f"translate({f2(r * 0.03)} {f2(r * 0.04)})"))
    rid = []
    for _ in range(int(6 + r * 0.3)):
        a = rng.uniform(0, 6.283)
        q0, q1 = rng.uniform(0.62, 0.78), rng.uniform(0.9, 1.02)
        rid.append(f"M{f(tipx + math.cos(a) * r * q0)} {f(tipy + math.sin(a) * r * q0)}L{f(cx + math.cos(a) * r * q1)} {f(cy + math.sin(a) * r * q1)}")
    det.append(path("".join(rid), fill="none", stroke=shade(base, -0.3), stroke_width=f2(max(0.4, r * 0.04)), stroke_opacity="0.45",
                    stroke_linecap="round"))
    det.append(speckle(s, cx - r, cy - r, 2 * r, 2 * r, int(r * 2), [shade(base, 0.3), shade(base, -0.3)], rmin=0.2, rmax=max(0.3, r * 0.03), op=0.5))
    out.append(g(det, clip_path=cl))
    out.append(circle(tipx, tipy, r * 0.13, fill=shade(base, 0.35)))
    if wet:
        out.append(circle(tipx - r * 0.05, tipy - r * 0.05, r * 0.06, fill="#fff", fill_opacity="0.85"))
        out.append(path(f"M{f(cx - r * 0.7)} {f(cy - r * 0.1)}A{f(r * 0.7)} {f(r * 0.7)} 0 0 1 {f(cx - r * 0.1)} {f(cy - r * 0.7)}", stroke="#fff",
                        stroke_opacity="0.3", stroke_width=f2(max(0.4, r * 0.05)), fill="none", stroke_linecap="round"))
    return g(out)


@asset("u-stalagmite", G, "nature", [1, 1], "Stalagmite", "Stalagmit", tags=T("stalagmite", "dripstone", "spike", "stalagmit", "naciek"))
def stalagmite_one(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(blob(52, 54, 34, 30, 10, 0.2, rng), fill="#120e16", fill_opacity="0.35"))
    s.add(stalagmite(s, 44, 44, 28, rng, h=46))
    s.add(stalagmite(s, 72, 70, 10, rng, h=18))
    s.add(pebbles(s, 26, 62, 40, 24, 5, rng, base=ROCK))
    return s.render()


@asset("u-stalagmites", G, "nature", [2, 2], "Stalagmite cluster", "Skupisko stalagmitów", tags=T("stalagmites", "cluster", "stalagmity", "skupisko"))
def stalagmites(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(path(blob(104, 106, 84, 76, 13, 0.2, rng), fill="#120e16", fill_opacity="0.35"))
    for x, y, r in sorted([(80, 72, 34), (136, 100, 26), (70, 136, 22), (124, 150, 15), (158, 56, 13), (40, 96, 12), (100, 176, 9),
                           (166, 150, 8), (40, 154, 7)], key=lambda c: c[1]):
        s.add(stalagmite(s, x, y, r, rng, h=r * 1.6))
    s.add(pebbles(s, 30, 40, 140, 140, 18, rng, base=ROCK))
    return s.render()


@asset("u-cave-column", G, "nature", [2, 2], "Cave column", "Kolumna naciekowa", tags=T("column", "pillar", "flowstone", "kolumna", "filar"))
def cave_column(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    cx, cy = 96, 96
    # flowstone skirt spreading on the floor
    skirt = smooth(blob_pts(cx + 4, cy + 4, 88, 84, 18, 0.12, rng))
    s.add(path(skirt, fill="#000", fill_opacity="0.3", transform="translate(4 5)"))
    s.add(path(skirt, fill=s.rg([(0, "#a49aa8"), (0.7, "#6e6676"), (1, "#4a4452")], cx=0.45, cy=0.42, r=0.62), stroke=UINK, stroke_width="1.1"))
    sk = []
    for k in range(3):
        q = 0.9 - k * 0.07
        sk.append(smooth(blob_pts(cx + 3, cy + 3, 88 * q, 84 * q, 18, 0.1, rng)))
    s.add(path("".join(sk), fill="none", stroke="#d8d0dc", stroke_opacity="0.35", stroke_width="1.4"))
    s.add(path("".join(sk), fill="none", stroke="#2a2430", stroke_opacity="0.35", stroke_width="0.8", transform="translate(1 1.4)"))
    # the column: fluted drum rising out of the frame (tall, so a long shadow)
    pts = []
    n = 26
    for k in range(n):
        a = 2 * math.pi * k / n
        rr = 56 * (1 + (0.07 if k % 2 else -0.04) + rng.uniform(-0.03, 0.03))
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d = smooth(pts, t=0.7)
    s.add(shadow(d, 26, 32, 0.55, soft=5))
    s.add(path(d, fill=s.rg([(0, "#c8c0cc"), (0.4, "#8a8294"), (0.85, "#4e4858"), (1, "#36303e")], cx=0.38, cy=0.36, r=0.72), stroke=UINK,
               stroke_width="1.4"))
    cl = s.clip(d)
    fl = []
    for k in range(0, n, 2):
        x, y = pts[k]
        q0 = rng.uniform(0.55, 0.75)
        fl.append(f"M{f(cx + (x - cx) * q0)} {f(cy + (y - cy) * q0)}Q{f(cx + (x - cx) * 0.85 + rng.uniform(-2, 2))} {f(cy + (y - cy) * 0.85)} {f(x)} {f(y)}")
    fld = "".join(fl)
    s.add(g([path(fld, fill="none", stroke="#2a2430", stroke_width="2.2", stroke_opacity="0.4"),
             path(fld, fill="none", stroke="#f0e8f4", stroke_width="1", stroke_opacity="0.35", transform="translate(-1.4 -1.4)"),
             speckle(s, 40, 40, 112, 112, 160, ["#2a2430", "#e8e0ec", "#6a6276"], rmin=0.3, rmax=1.1, op=0.5)], clip_path=cl))
    # where it meets the ceiling: a darker ring and a wet highlight
    # broken-rock texture on the top where the column vanishes into the ceiling
    tp = []
    for _ in range(14):
        x, y = cx + rng.uniform(-34, 30), cy + rng.uniform(-34, 30)
        tp.append(P(blob_pts(x, y, rng.uniform(4, 9), rng.uniform(3, 7), 6, 0.3, rng, rot=rng.uniform(0, 6.3))))
    s.add(g([path("".join(tp), fill="#000", fill_opacity="0.18", transform="translate(1.2 1.6)"),
             path("".join(tp), fill="#d8d0dc", fill_opacity="0.18")], clip_path=cl))
    s.add(path(f"M{f(cx - 48)} {f(cy - 6)}A50 50 0 0 1 {f(cx - 6)} {f(cy - 48)}", stroke="#fff", stroke_opacity="0.35", stroke_width="3",
               fill="none", stroke_linecap="round"))
    return s.render()


@asset("u-cave-rocks", G, "nature", [2, 2], "Cave rocks", "Skały jaskiniowe", tags=T("rocks", "boulders", "rubble", "głazy", "skały", "kamienie"))
def cave_rocks(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    for x, y, rx, ry in sorted([(70, 70, 40, 32), (132, 96, 32, 26), (78, 136, 26, 20), (148, 152, 18, 14), (150, 44, 14, 12), (34, 116, 12, 10)],
                               key=lambda c: c[1]):
        s.add(boulder(s, x, y, rx, ry, rng, base=vary(ROCK, rng, l=0.05), n=9, irr=0.26, cracks=2, ink=UINK))
    s.add(pebbles(s, 24, 24, 152, 152, 26, rng, base=ROCK))
    return s.render()


@asset("u-rimstone-pools", G, "terrain", [3, 2], "Rimstone pools", "Misy martwicowe", tags=T("rimstone", "gours", "terraces", "water", "pools", "woda", "tarasy"))
def rimstone(seed):
    s = Svg(300, 200, seed)
    rng = s.rng
    pools = [(84, 60, 64, 40), (172, 92, 58, 36), (110, 132, 54, 32), (226, 140, 46, 30), (232, 52, 34, 24)]
    for x, y, rx, ry in pools:
        rim = blob(x, y, rx, ry, 14, 0.14, rng)
        s.add(path(rim, fill="#000", fill_opacity="0.35", transform="translate(2.5 3.4)"))
        s.add(path(rim, fill=s.lg([(0, "#efe4d0"), (1, "#a8987e")], 0, 0, 1, 1), stroke="#4a3e2e", stroke_width="0.9"))
        # scalloped rim lip
        lips = []
        for k in range(22):
            a = 2 * math.pi * k / 22
            lips.append(circle_d(x + math.cos(a) * rx * 0.93, y + math.sin(a) * ry * 0.93, rng.uniform(2, 3.6)))
        s.add(path("".join(lips), fill="#f4ecdc", fill_opacity="0.7"))
        wd = blob(x - 1, y - 1, rx * 0.8, ry * 0.76, 14, 0.12, rng)
        s.add(path(wd, fill=s.rg([(0, "#9ae8e4"), (0.5, "#3aa0a8"), (1, "#16505a")], cx=0.45, cy=0.42, r=0.65)))
        s.add(path(wd, fill="none", stroke="#d8fff8", stroke_opacity="0.45", stroke_width="1"))
        s.add(path(wd, fill="none", stroke="#0a2a30", stroke_opacity="0.35", stroke_width="3", clip_path=s.clip(wd)))
        s.add(ellipse(x - rx * 0.3, y - ry * 0.3, rx * 0.25, ry * 0.12, fill="#fff", fill_opacity="0.35"))
    # overflow trickles between the terraces
    tr = "".join(f"M{f(a[0] + a[2] * 0.6)} {f(a[1] + a[3] * 0.6)}Q{f((a[0] + b[0]) / 2 + 8)} {f((a[1] + b[1]) / 2)} {f(b[0] - b[2] * 0.4)} {f(b[1] - b[3] * 0.5)}"
                 for a, b in ((pools[0], pools[1]), (pools[1], pools[3]), (pools[0], pools[2])))
    s.add(path(tr, fill="none", stroke="#7ad0d0", stroke_width="2.2", stroke_opacity="0.6", stroke_linecap="round"))
    s.add(specks(150, 100, 120, rng, 20, "#ffffff", 0.3, 0.7, 0.5))
    return s.render()


# ------------------------------------------------------------------ chasm, fissure, bridge


def pit(s, d_pts, rng, depth_steps=5, x0=0, y0=0, x1=100, y1=100):
    """A drop into darkness: rough lip, stepped rock walls (lit on the bottom-right, which faces the light), black void
    with a faint violet glow far below."""
    cx = sum(p[0] for p in d_pts) / len(d_pts)
    cy = sum(p[1] for p in d_pts) / len(d_pts)
    out = []
    lip = smooth(d_pts)
    # crumbly lip shadow outside
    out.append(path(lip, fill="none", stroke="#000", stroke_opacity="0.35", stroke_width="7", transform="translate(-1.5 -1.5)"))
    out.append(path(lip, fill="#3e3846", stroke=UINK, stroke_width="1.4"))
    cl = s.clip(lip)
    walls = []
    for k in range(1, depth_steps + 1):
        q = 1 - k / (depth_steps + 1.4)
        ox, oy = -k * 2.2, -k * 2.8               # the far walls show more on the bottom-right
        pts = [(cx + (x - cx) * q + ox + rng.uniform(-1.6, 1.6), cy + (y - cy) * q + oy + rng.uniform(-1.6, 1.6)) for x, y in d_pts]
        col = shade("#3e3846", -0.05 * k)
        walls.append(path(smooth(pts), fill=col, stroke="#120e16", stroke_width="0.8"))
        # strata ledge highlight on the lit side
        walls.append(path(smooth(pts), fill="none", stroke="#8a8296", stroke_opacity=f2(0.35 - k * 0.04), stroke_width="1",
                          transform="translate(1 1.3)"))
    out.append(g(walls, clip_path=cl))
    void = [(cx + (x - cx) * 0.22 - depth_steps * 2.4, cy + (y - cy) * 0.22 - depth_steps * 3) for x, y in d_pts]
    vd = smooth(void)
    out.append(path(vd, fill="#000", clip_path=cl))
    vx, vy = cx - depth_steps * 2.4, cy - depth_steps * 3
    rr = max(abs(x - cx) for x, _ in d_pts) * 0.5
    out.append(g([circle(vx, vy, rr, fill=s.rg([(0, "#6a2ac0", 0.35), (0.5, "#3a1270", 0.15), (1, "#000", 0)], cx=vx, cy=vy, r=rr, user=True)),
                  specks(vx, vy, rr * 0.8, rng, 12, "#c89aff", 0.3, 0.8, 0.7)], clip_path=cl))
    # cracks running away from the lip and loose stones on it
    cr = []
    for i in range(0, len(d_pts), 2):
        x, y = d_pts[i]
        a = math.atan2(y - cy, x - cx) + rng.uniform(-0.4, 0.4)
        L = rng.uniform(8, 20)
        cr.append(f"M{f(x)} {f(y)}l{f(math.cos(a) * L * 0.5)} {f(math.sin(a) * L * 0.5)}l{f(math.cos(a + 0.5) * L * 0.5)} {f(math.sin(a + 0.5) * L * 0.5)}")
    out.append(path("".join(cr), stroke="#120e16", stroke_width="1", fill="none", stroke_opacity="0.75", stroke_linecap="round"))
    return g(out)


@asset("u-chasm", G, "terrain", [4, 3], "Chasm", "Przepaść", tags=T("chasm", "pit", "abyss", "drop", "przepaść", "otchłań", "rozpadlina"))
def chasm(seed):
    s = Svg(400, 300, seed)
    rng = s.rng
    pts = blob_pts(200, 150, 170, 118, 22, 0.16, rng, rot=0.2)
    s.add(path(smooth([(x + (x - 200) * 0.06, y + (y - 150) * 0.08) for x, y in pts]), fill="#120e16", fill_opacity="0.4"))
    s.add(pit(s, pts, rng, 6))
    s.add(pebbles(s, 30, 20, 340, 260, 0, rng))
    lip = []
    for i in range(0, len(pts)):
        if rng.random() < 0.55:
            x, y = pts[i]
            a = math.atan2(y - 150, x - 200)
            lip.append((x + math.cos(a) * rng.uniform(4, 10), y + math.sin(a) * rng.uniform(4, 10)))
    for x, y in lip:
        s.add(boulder(s, x, y, rng.uniform(4, 9), rng.uniform(3, 7), rng, base=ROCK, n=7, cracks=0, ink=UINK))
    return s.render()


@asset("u-fissure", G, "terrain", [3, 1], "Fissure", "Szczelina", tags=T("fissure", "crack", "rift", "szczelina", "pęknięcie"))
def fissure(seed):
    s = Svg(300, 100, seed)
    rng = s.rng
    top, bot = [], []
    for k in range(13):
        x = 10 + k * 23.3
        w = (4 + 13 * math.sin(math.pi * k / 12)) * rng.uniform(0.8, 1.15)
        yc = 50 + 10 * math.sin(k * 0.9) * math.sin(math.pi * k / 12)
        top.append((x + rng.uniform(-3, 3), yc - w))
        bot.append((x + rng.uniform(-3, 3), yc + w))
    pts = top + list(reversed(bot))
    s.add(pit(s, pts, rng, 3))
    return s.render()


@asset("u-rope-bridge", G, "structures", [1, 4], "Rope bridge", "Most linowy", tags=T("bridge", "rope", "planks", "chasm", "most", "lina", "deski"))
def rope_bridge(seed):
    s = Svg(100, 400, seed)
    rng = s.rng
    planks = []
    y = 32
    while y < 368:
        planks.append(y)
        y += 11.5
    # shadow cast far below onto the chasm (the bridge hangs high above it)
    s.add(g([rect(24, 30, 52, 340)], fill="#000", opacity="0.3", transform="translate(10 14)"))
    # under-ropes carrying the planks
    for x in (30, 70):
        s.add(path(f"M{x} 22Q{x + 1} 200 {x} 378", fill="none", stroke="#3a2a18", stroke_width="2.4"))
    for i, y in enumerate(planks):
        if i in (9, 10) or (i == 19):
            if i == 10:
                # a snapped plank dangling at an angle
                s.add(path(P([(30, y - 2), (52, y + 4), (51, y + 12), (29, y + 6)]), fill="#5a4028", stroke=UINK, stroke_width="0.6", opacity="0.85"))
            continue
        sk = rng.uniform(-2.2, 2.2)
        x0, x1 = 24 + rng.uniform(-2, 1), 76 + rng.uniform(-1, 2)
        d = P([(x0, y + sk * 0.3), (x1, y - sk * 0.3), (x1, y + 8.5 - sk * 0.3), (x0, y + 8.5 + sk * 0.3)])
        col = vary("#8a6440", rng, l=0.07)
        s.add(path(d, fill="#000", fill_opacity="0.35", transform="translate(1.2 1.6)"))
        s.add(path(d, fill=col, stroke=UINK, stroke_width="0.6"))
        s.add(path(f"M{f(x0 + 2)} {f(y + 3)}H{f(x1 - 3)}M{f(x0 + 4)} {f(y + 6)}H{f(x1 - 6)}", stroke=shade(col, -0.25), stroke_width="0.4",
                   stroke_opacity="0.7"))
        s.add(path(f"M{f(x0)} {f(y + 0.5)}H{f(x1)}", stroke="#fff", stroke_opacity="0.18", stroke_width="0.7"))
        # rope lashings at both ends
        for x in (30, 70):
            s.add(path(f"M{x - 2.5} {f(y + 1)}L{x + 2.5} {f(y + 7.5)}M{x + 2.5} {f(y + 1)}L{x - 2.5} {f(y + 7.5)}", stroke="#c8a868", stroke_width="0.9"))
    # hand ropes and hangers
    for x, bow in ((18, -3), (82, 3)):
        d = f"M{x} 22Q{x + bow} 200 {x} 378"
        s.add(path(d, fill="none", stroke="#000", stroke_opacity="0.35", stroke_width="2.6", transform="translate(3 4)"))
        s.add(path(d, fill="none", stroke="#6a4e2a", stroke_width="2.6"))
        s.add(path(d, fill="none", stroke="#d8b878", stroke_width="0.9", stroke_dasharray="2 1.5"))
    hg = "".join(f"M{18 + (-3 if False else 0)} {f(y + 4)}L28 {f(y + 4)}M72 {f(y + 4)}L82 {f(y + 4)}" for y in planks[::3])
    s.add(path(hg, stroke="#a88a54", stroke_width="0.9"))
    # anchor posts on both rims
    for y in (14, 386):
        for x in (18, 82):
            s.add(circle(x + 2, y + 3, 7, fill="#000", fill_opacity="0.4"))
            s.add(circle(x, y, 7, fill="#4e3420", stroke=UINK, stroke_width="0.9"))
            s.add(circle(x, y, 5, fill="#b08a5a"))
            s.add(path(circle_d(x, y, 2.2) + circle_d(x, y, 3.6), fill="none", stroke="#6a4a2a", stroke_width="0.4"))
        s.add(path(f"M18 {y}Q50 {y + (5 if y < 200 else -5)} 82 {y}", stroke="#6a4e2a", stroke_width="2", fill="none"))
    return s.render()


# ------------------------------------------------------------------ water


@asset("u-glow-pool", G, "terrain", [3, 2], "Bioluminescent pool", "Świecąca sadzawka",
       tags=T("pool", "water", "glow", "algae", "lake", "sadzawka", "woda", "świecąca", "glony"))
def glow_pool(seed):
    s = Svg(300, 200, seed)
    rng = s.rng
    s.add(halo(s, 150, 100, 150, GLOW_CYAN, 0.4))
    shore = blob(150, 100, 132, 86, 18, 0.14, rng)
    water = blob(150, 100, 116, 72, 18, 0.14, rng)
    s.add(path(shore, fill="#1e1a24", stroke=UINK, stroke_width="1"))
    s.add(speckle(s, 16, 12, 270, 176, 240, ["#3a3442", "#0e0a12", "#6a6276"], rmin=0.4, rmax=1.6, op=0.7, clip=s.clip(shore)))
    s.add(path(water, fill=s.rg([(0, "#0a2a3a"), (0.6, "#0a4a5a"), (1, "#1a8a9a")], cx=0.5, cy=0.5, r=0.55)))
    wcl = s.clip(water)
    # glowing algae drifting in swirls
    sw = []
    for _ in range(11):
        x, y = rng.uniform(60, 240), rng.uniform(50, 150)
        a = rng.uniform(0, 6.283)
        pts = [(x, y)]
        for _ in range(6):
            a += rng.uniform(0.15, 0.5)
            x, y = x + math.cos(a) * 10, y + math.sin(a) * 7
            pts.append((x, y))
        sw.append(smooth(pts, close=False))
    swd = "".join(sw)
    s.add(g([path(swd, fill="none", stroke="#5ae6f0", stroke_opacity="0.18", stroke_width="9", stroke_linecap="round"),
             path(swd, fill="none", stroke="#9af6ff", stroke_opacity="0.4", stroke_width="1", stroke_linecap="round"),
             specks(150, 100, 110, rng, 120, "#9af6ff", 0.3, 1.0, 0.85)], clip_path=wcl))
    s.add(path(water, fill="none", stroke="#5ae6f0", stroke_width="2.4", stroke_opacity="0.5"))
    s.add(path(water, fill="none", stroke="#000", stroke_width="4", stroke_opacity="0.35", clip_path=wcl))
    # glowing caps and pale crystals on the shore
    for cx, cy in ((44, 70), (250, 132), (182, 26), (96, 176)):
        s.add(glowcaps(s, cx, cy, 12, rng, ("#0a3a4a", "#2aa8c0", "#c8f8ff", "#06202a", "#fff"), GLOW_CYAN, n=5, rmax=6, rmin=2.5))
    s.add(crystal_cluster(s, 262, 64, 16, rng, AQUA, n=5, glow=False))
    return s.render()


def stream_body(s, rng, cl, water_pts, bank_pts, flows, edges):
    """edges = the two open bank lines of the water (stroked for depth; the cut ends are never stroked, so pieces join)."""
    wcl = s.clip(P(water_pts))
    out = [path(P(bank_pts), fill="#2a2630"),
           speckle(s, 0, 0, 200, 200, 260, ["#4a4452", "#141018", "#6a6476"], rmin=0.5, rmax=1.6, op=0.85, clip=s.clip(P(bank_pts))),
           path(P(water_pts), fill="#0c3644"),
           path(edges, fill="none", stroke="#1a6a7a", stroke_width="7", stroke_opacity="0.6", clip_path=wcl),
           path(edges, fill="none", stroke="#9af6ff", stroke_width="0.8", stroke_opacity="0.45"),
           path(flows, fill="none", stroke="#5ae6f0", stroke_opacity="0.14", stroke_width="5", stroke_linecap="round"),
           path(flows, fill="none", stroke="#c8fbff", stroke_opacity="0.4", stroke_width="0.7", stroke_linecap="round")]
    return g(out, clip_path=cl)


def ribbon(center, normal, hw, rng, n, wob_c=4.0, wob_w=5.0):
    """Left/right edge points of a band following center(t) with half-width hw; wobble fades at both ends."""
    ph1, ph2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
    L, R = [], []
    for i in range(n + 1):
        t = i / n
        e = env(t, 0.18)
        cx, cy = center(t)
        nx, ny = normal(t)
        o = e * wob_c * math.sin(t * 9 + ph1)
        w = hw + e * wob_w * math.sin(t * 13 + ph2)
        L.append((cx + nx * (o - w), cy + ny * (o - w)))
        R.append((cx + nx * (o + w), cy + ny * (o + w)))
    return L, R, ph1, ph2


def stream_piece(s, rng, center, normal, n, length):
    cl = box_clip(s, s.w, s.h)
    state = rng.getstate()
    Lw, Rw, _, _ = ribbon(center, normal, 25, rng, n)
    rng.setstate(state)
    Lb, Rb, _, _ = ribbon(center, normal, 33, rng, n, wob_w=9)
    water = Lw + list(reversed(Rw))
    bank = Lb + list(reversed(Rb))
    fl = []
    for _ in range(int(length / 16)):
        t = rng.uniform(0.08, 0.92)
        o = rng.uniform(-16, 16)
        cx, cy = center(t)
        nx, ny = normal(t)
        t2 = min(0.97, t + rng.uniform(0.07, 0.14) * 200 / length)
        cx2, cy2 = center(t2)
        nx2, ny2 = normal(t2)
        fl.append(f"M{f(cx + nx * o)} {f(cy + ny * o)}L{f(cx2 + nx2 * (o + rng.uniform(-2, 2)))} {f(cy2 + ny2 * (o + rng.uniform(-2, 2)))}")
    s.add(stream_body(s, rng, cl, water, bank, "".join(fl), P(Lw, close=False) + P(Rw, close=False)))
    # glowing motes in the water and wet pebbles on the banks (kept 11+ units from the box edges)
    gl = []
    for _ in range(int(length / 4)):
        t = rng.uniform(0.06, 0.94)
        o = rng.uniform(-20, 20)
        cx, cy = center(t)
        nx, ny = normal(t)
        gl.append(circle_d(cx + nx * o, cy + ny * o, rng.uniform(0.4, 1.1)))
    s.add(path("".join(gl), fill="#9af6ff", fill_opacity="0.85"))
    for _ in range(int(length / 14)):
        t = rng.uniform(0.0, 1.0)
        side = rng.choice([-1, 1])
        cx, cy = center(t)
        nx, ny = normal(t)
        px, py = cx + nx * side * rng.uniform(27, 33), cy + ny * side * rng.uniform(27, 33)
        if 11 < px < s.w - 11 and 11 < py < s.h - 11:
            s.add(pebbles(s, px - 2, py - 2, 4, 4, 1, rng, base="#4a4452", rmin=1.4, rmax=3))


@asset("u-stream", G, "terrain", [1, 2], "Glowing stream", "Świecący strumień", tags=T("stream", "river", "water", "glow", "strumień", "rzeka", "woda"))
def stream(seed):
    s = Svg(100, 200, seed)
    rng = s.rng
    stream_piece(s, rng, lambda t: (50, -2 + 204 * t), lambda t: (1, 0), 40, 200)
    return s.render()


@asset("u-stream-bend", G, "terrain", [2, 2], "Glowing stream bend", "Zakręt świecącego strumienia",
       tags=T("stream", "river", "water", "bend", "strumień", "rzeka", "zakręt"))
def stream_bend(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    R = 150

    def center(t):
        a = math.pi - t * math.pi / 2
        # extend 2 units past each edge so the clip leaves no gap
        r = R
        x, y = 200 + math.cos(a) * r, math.sin(a) * r
        if t == 0:
            y -= 2
        if t == 1:
            x += 2
        return x, y

    def normal(t):
        a = math.pi - t * math.pi / 2
        return (math.cos(a), math.sin(a))

    stream_piece(s, rng, center, normal, 50, 236)
    return s.render()


# ------------------------------------------------------------------ magic & drow


@asset("u-faerzress", G, "terrain", [3, 3], "Faerzress (magic radiation)", "Faerzress (magiczne promieniowanie)", defaultTint="#c46aff",
       tags=T("faerzress", "magic", "glow", "radiation", "drow", "arcane", "magia", "poświata", "promieniowanie"))
def faerzress(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    s.add(tint_halo(150, 150, 146, steps=8, op=0.05))
    # luminous veins through the rock
    vs = []
    for _ in range(9):
        x, y = 150 + rng.uniform(-40, 40), 150 + rng.uniform(-40, 40)
        a = rng.uniform(0, 6.283)
        pts = [(x, y)]
        for _ in range(rng.randint(6, 11)):
            a += rng.uniform(-0.6, 0.6)
            step = rng.uniform(8, 16)
            x, y = x + math.cos(a) * step, y + math.sin(a) * step
            if math.hypot(x - 150, y - 150) > 130:
                break
            pts.append((x, y))
        vs.append(P(pts, close=False))
    vd = "".join(vs)
    s.add(path(vd, fill="none", stroke="currentColor", stroke_opacity="0.15", stroke_width="14", stroke_linecap="round", stroke_linejoin="round"))
    s.add(path(vd, fill="none", stroke="currentColor", stroke_opacity="0.4", stroke_width="5", stroke_linecap="round", stroke_linejoin="round"))
    s.add(path(vd, fill="none", stroke="currentColor", stroke_width="1.8", stroke_linecap="round", stroke_linejoin="round"))
    s.add(path(vd, fill="none", stroke="#ffffff", stroke_opacity="0.8", stroke_width="0.6", stroke_linecap="round", stroke_linejoin="round"))
    # drifting motes / orbs
    for _ in range(12):
        a, q = rng.uniform(0, 6.283), 120 * math.sqrt(rng.random())
        x, y = 150 + math.cos(a) * q, 150 + math.sin(a) * q
        r = rng.uniform(3, 7)
        s.add(tint_halo(x, y, r * 3, steps=4, op=0.12))
        s.add(circle(x, y, r * 0.4, fill="#fff", fill_opacity="0.85"))
    s.add(specks(150, 150, 135, rng, 120, "currentColor", 0.35, 1.2, 0.9))
    s.add(specks(150, 150, 120, rng, 50, "#ffffff", 0.3, 0.7, 0.75))
    return s.render()


def octagon(cx, cy, r, rot=math.pi / 8):
    return [(cx + math.cos(rot + k * math.pi / 4) * r, cy + math.sin(rot + k * math.pi / 4) * r) for k in range(8)]


def violet_brazier(s, cx, cy, r, rng):
    out = [halo(s, cx, cy, r * 5, GLOW_VIOLET, 0.55),
           circle(cx + r * 0.3, cy + r * 0.4, r * 1.15, fill="#000", fill_opacity="0.45")]
    out.append(circle(cx, cy, r * 1.15, fill=s.rg([(0, "#6a6a78"), (1, "#1a1a22")], cx=0.35, cy=0.32, r=0.75), stroke="#060608", stroke_width="0.8"))
    out.append(circle(cx, cy, r * 0.85, fill="#14101a"))
    out.append(fire(s, cx, cy - r * 0.1, r * 0.6, rng, hot=False))
    return g(out)


@asset("u-spider-shrine", G, "structures", [3, 3], "Spider-goddess shrine", "Kapliczka bogini pająków",
       tags=T("shrine", "altar", "drow", "lolth", "spider", "temple", "kapliczka", "ołtarz", "pająk", "świątynia"))
def spider_shrine(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    cx, cy = 150, 146
    outer = octagon(cx, cy, 140)
    mid = octagon(cx, cy, 124)
    top = octagon(cx, cy, 106)
    s.add(shadow(P(outer), 6, 8, 0.55, soft=4))
    # two steps of black stone, each with lit / shaded faces
    for poly, base in ((outer, "#2a2630"), (mid, "#1e1a24")):
        s.add(path(P(poly), fill=base, stroke="#060408", stroke_width="1.2"))
        inner = [(cx + (x - cx) * 0.88, cy + (y - cy) * 0.88) for x, y in poly]
        for k in range(8):
            a, b = poly[k], poly[(k + 1) % 8]
            ia, ib = inner[k], inner[(k + 1) % 8]
            mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
            lit = -(mx + my) / (math.hypot(mx, my) or 1) * 0.7071
            s.add(path(P([a, b, ib, ia]), fill="#fff" if lit > 0 else "#000", fill_opacity=f2(0.04 + abs(lit) * 0.14)))
    s.add(path(P(top), fill=s.rg([(0, "#3a3446"), (0.7, "#16121c"), (1, "#0c0a10")], cx=0.42, cy=0.4, r=0.7), stroke="#060408", stroke_width="1.2"))
    # engraved web on the top, glowing faintly violet
    wd = []
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        wd.append(f"M{f(cx)} {f(cy)}L{f(cx + math.cos(a) * 100)} {f(cy + math.sin(a) * 100)}")
    for q in (0.3, 0.48, 0.66, 0.84):
        ring_ = octagon(cx, cy, 104 * q)
        wd.append("".join(f"M{f(ring_[k][0])} {f(ring_[k][1])}Q{f(cx + (ring_[k][0] + ring_[(k + 1) % 8][0] - 2 * cx) * 0.42)} "
                          f"{f(cy + (ring_[k][1] + ring_[(k + 1) % 8][1] - 2 * cy) * 0.42)} {f(ring_[(k + 1) % 8][0])} {f(ring_[(k + 1) % 8][1])}"
                          for k in range(8)))
    w = "".join(wd)
    s.add(path(w, fill="none", stroke="#c46aff", stroke_opacity="0.25", stroke_width="3.2"))
    s.add(path(w, fill="none", stroke="#060408", stroke_width="1.3"))
    s.add(path(w, fill="none", stroke="#d8a8ff", stroke_opacity="0.7", stroke_width="0.5", transform="translate(0.6 0.7)"))
    # the spider idol in the centre: polished obsidian, amethyst eyes
    s.add(spider(s, cx, cy + 6, 62, rng, body=("#0a080c", "#26202e", "#6a5a7e"), leg="#1a1620", ink="#000", eyes="#c46aff", hairs=False,
                 mark="#8a2ac0", sh=(4, 5), gloss=0.5))
    # faerie-fire braziers on four corners of the top
    for k in (0, 2, 4, 6):
        x, y = octagon(cx, cy, 116)[k]
        s.add(violet_brazier(s, x, y, 8, rng))
    # offerings on the front step: gems, a skull, black candles
    s.add(skull(s, 108, 262, 7, 10))
    s.add(gem_top(s, 196, 262, 4, col="#9a5ae0"))
    s.add(gem_top(s, 184, 270, 3, col="#d8304e"))
    for x, y in ((128, 270), (172, 270), (150, 276)):
        s.add(circle(x + 1, y + 1.4, 3, fill="#000", fill_opacity="0.5"))
        s.add(circle(x, y, 3, fill="#1a1620", stroke="#000", stroke_width="0.5"))
        s.add(halo(s, x, y, 9, GLOW_VIOLET, 0.7))
        s.add(circle(x, y, 1.1, fill="#f4e0ff"))
    s.add(path(P(outer), fill="none", stroke="#fff", stroke_opacity="0.12", stroke_width="1", transform="translate(-1 -1)"))
    return s.render()


@asset("u-spider-statue", G, "structures", [2, 2], "Spider statue", "Posąg pająka", tags=T("statue", "spider", "drow", "lolth", "posąg", "pająk"))
def spider_statue(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    x0, y0, w = 34, 34, 132
    s.add(shadow(rect_d(x0, y0, w, w, 4), 6, 8, 0.55))
    s.add(path(rect_d(x0, y0, w, w, 4), fill=s.lg([(0, "#5a5466"), (1, "#26222c")], 0, 0, 1, 1), stroke="#060408", stroke_width="1.2"))
    s.add(path(rect_d(x0 + 8, y0 + 8, w - 16, w - 16, 3), fill="#2e2a36", stroke="#0c0a10", stroke_width="0.8"))
    s.add(path(rect_d(x0 + 8, y0 + 8, w - 16, w - 16, 3), fill="none", stroke="#b0a8c0", stroke_opacity="0.25", stroke_width="0.8",
               transform="translate(-0.8 -0.8)"))
    # carved runes around the plinth band
    rn = []
    for k in range(28):
        t = k / 28
        side = int(t * 4)
        u = (t * 4) % 1
        x, y = [(x0 + 4 + u * (w - 8), y0 + 4), (x0 + w - 4, y0 + 4 + u * (w - 8)), (x0 + w - 4 - u * (w - 8), y0 + w - 4),
                (x0 + 4, y0 + w - 4 - u * (w - 8))][side]
        rn.append(f"M{f(x - 1.4)} {f(y - 1.4)}l2.8 2.8M{f(x + 1.4)} {f(y - 1.4)}l-2.8 2.8")
    s.add(path("".join(rn), stroke="#c46aff", stroke_opacity="0.55", stroke_width="0.5"))
    s.add(spider(s, 100, 104, 80, rng, body=("#060408", "#1e1a26", "#5a4e6a"), leg="#14101a", ink="#000", eyes="#ff2a4a", hairs=False,
                 sh=(5, 6), gloss=0.55, spread=0.95))
    return s.render()


@asset("u-faerie-lamp", G, "dungeon", [1, 1], "Faerie-fire lantern", "Latarnia z ogniem faerie", defaultTint="#c46aff",
       tags=T("lantern", "lamp", "light", "drow", "faerie", "fire", "latarnia", "lampa", "światło"))
def faerie_lamp(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(tint_halo(50, 50, 50, steps=7, op=0.08))
    s.add(circle(60, 63, 22, fill="#000", fill_opacity="0.45"))
    # iron housing (eight ribs), glass glowing with faerie fire, web-like filigree, cap ring and hanging chain
    s.add(circle(50, 50, 22, fill=s.rg([(0, "#6a6a78"), (1, "#141418")], cx=0.35, cy=0.32, r=0.75), stroke="#040406", stroke_width="1.1"))
    s.add(circle(50, 50, 17, fill="currentColor"))
    s.add(circle(50, 50, 17, fill=s.rg([(0, "#ffffff", 0.95), (0.35, "#ffffff", 0.4), (1, "#000000", 0.3)], cx=0.46, cy=0.46, r=0.6)))
    cage = "".join(f"M{f(50 + math.cos(a) * 4)} {f(50 + math.sin(a) * 4)}L{f(50 + math.cos(a) * 22)} {f(50 + math.sin(a) * 22)}"
                   for a in [math.pi / 8 + k * math.pi / 4 for k in range(8)])
    for q in (8, 12.5, 17):
        cage += "".join(f"M{f(50 + math.cos(a) * q)} {f(50 + math.sin(a) * q)}Q{f(50 + math.cos(a + math.pi / 8) * q * 0.86)} "
                        f"{f(50 + math.sin(a + math.pi / 8) * q * 0.86)} {f(50 + math.cos(a + math.pi / 4) * q)} {f(50 + math.sin(a + math.pi / 4) * q)}"
                        for a in [math.pi / 8 + k * math.pi / 4 for k in range(8)])
    s.add(path(cage, fill="none", stroke="#0c0a10", stroke_width="1.5", stroke_linecap="round"))
    s.add(path(cage, fill="none", stroke="#9a9aac", stroke_width="0.45", stroke_opacity="0.6", transform="translate(-0.5 -0.5)"))
    s.add(circle(50, 50, 4, fill="#1a1620", stroke="#000", stroke_width="0.6"))
    s.add(circle(48.8, 48.8, 1.2, fill="#fff", fill_opacity="0.4"))
    s.add(path("M50 28Q58 18 70 20", fill="none", stroke="#2a2a34", stroke_width="1.8", stroke_dasharray="2.4 1.2"))
    s.add(specks(50, 50, 46, rng, 16, "currentColor", 0.3, 0.9, 0.9))
    return s.render()
