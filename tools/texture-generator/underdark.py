"""Underdark ground textures (group `underdark`): cave stone, fungal floor, webbed stone, glowing water.
Seamless 200x200 tiles, 1 tile = 1 grid cell at texture scale 1. Same toolkit and rules as hell.py."""
import math

from lib import S, PNoise, Tex, blotches, grain, inset, jitter_ring, pebble, periodic_voronoi, random_walk, ring, shade, std_defs


def _rock_slabs(t, base, n=7, op=0.55, cracks=0.7):
    """Broken cave rock: irregular low-relief slabs, partial dark joints, wandering fractures."""
    rng = t.rng
    t.lin([(0, "#d8d0e4", 0.22), (0.5, "#d8d0e4", 0.0), (0.7, "#000", 0.0), (1, "#0e0a14", 0.4)], 0, 0, 1, 1, gid="udTL")
    noise = PNoise(rng, 7, 3)
    _, cells = periodic_voronoi(n, rng, relax=0)
    for c in cells:
        pc = inset(c, 0.6, 1)
        if pc.is_empty:
            continue
        pts = jitter_ring(ring(pc), rng, 7, 1.8)
        col = shade(base, 0.08 * noise(c.centroid.x, c.centroid.y) + rng.uniform(-0.05, 0.05))
        t.poly(pts, smooth=False, fill=col, opacity=op)
        t.poly(pts, smooth=False, fill="url(#udTL)")
    for c in cells:
        pts = jitter_ring(ring(c), rng, 5, 1.5)
        n_ = len(pts)
        i = 0
        while i < n_:
            L = rng.randint(3, 9)
            seg = [pts[(i + k) % n_] for k in range(L + 1)]
            if rng.random() < cracks:
                t.line([(x - 0.7, y - 0.7) for x, y in seg], smooth=False, stroke="#a8a0b8", stroke_width=0.5, opacity=0.25)
                t.line(seg, smooth=False, stroke="#0e0a12", stroke_width=rng.uniform(0.9, 1.4), opacity=0.85, stroke_linejoin="round",
                       stroke_linecap="round")
            i += L + rng.randint(0, 2)
    for _ in range(14):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        w = random_walk((x, y), rng, rng.randint(4, 8), rng.uniform(4, 8), rng.uniform(0, 6.28), 0.55)
        t.line(w, smooth=False, stroke="#120e16", stroke_width=0.6, opacity=0.7, stroke_linecap="round")


def cave_stone():
    t = Tex(401)
    std_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#3e3a48"/>')
    _rock_slabs(t, "#4c4658")
    t.rad([(0, "#1e1a26", 0.5), (0.6, "#1e1a26", 0.2), (1, "#1e1a26", 0)], gid="udDark")
    t.rad([(0, "#9a92aa", 0.35), (0.6, "#9a92aa", 0.12), (1, "#9a92aa", 0)], gid="udPale")
    for _ in range(14):
        x, y, r = rng.uniform(0, S), rng.uniform(0, S), rng.uniform(24, 56)
        t.ellipse(x, y, r, r * rng.uniform(0.5, 0.9), rng.uniform(0, 180), fill="url(#udDark)", opacity=round(rng.uniform(0.5, 0.9), 2))
    for _ in range(10):
        x, y, r = rng.uniform(0, S), rng.uniform(0, S), rng.uniform(16, 36)
        t.ellipse(x, y, r, r * rng.uniform(0.5, 0.9), rng.uniform(0, 180), fill="url(#udPale)", opacity=round(rng.uniform(0.5, 0.9), 2))
    for _ in range(16):
        pebble(t, rng.uniform(0, S), rng.uniform(0, S), rng.uniform(0.9, 2.4), rng.choice(["#5e586a", "#7a7488", "#3e3a48"]))
    grain(t, 260, ["#1e1a24", "#9a94a8", "#4e4858"], 0.25, 0.75, (0.25, 0.5))
    return t


def fungal_floor():
    t = Tex(402)
    std_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#2e2832"/>')
    blotches(t, 30, ["#3a3240", "#241e28", "#40362e"], 14, 34, (0.25, 0.5))
    # mycelium: pale branching threads crossing the tile (wrap-around via t.line)
    for _ in range(46):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        a = rng.uniform(0, 6.28)
        w = random_walk((x, y), rng, rng.randint(6, 12), rng.uniform(4, 8), a, 0.45)
        t.line(w, smooth=True, stroke="#d8d0c0", stroke_width=round(rng.uniform(0.35, 0.6), 2), opacity=round(rng.uniform(0.18, 0.35), 2),
               stroke_linecap="round")
        if rng.random() < 0.6:
            b = random_walk(w[len(w) // 2], rng, rng.randint(3, 5), rng.uniform(3, 6), a + rng.choice([-1, 1]) * 0.9, 0.5)
            t.line(b, smooth=True, stroke="#d8d0c0", stroke_width=0.35, opacity=0.25, stroke_linecap="round")
    # leaf-mould crumbs and spore dust
    grain(t, 340, ["#120e14", "#5a4e48", "#7a6a5a", "#3a3036"], 0.3, 1.0, (0.35, 0.7))
    # tiny button caps here and there
    for _ in range(18):
        x, y, r = rng.uniform(0, S), rng.uniform(0, S), rng.uniform(1.0, 2.2)
        col = rng.choice(["#b8a48a", "#8a6a7a", "#6a8aa8", "#c88a4a"])
        t.circle(x + r * 0.3, y + r * 0.4, r, fill="#000", opacity=0.4)
        t.circle(x, y, r, fill=col)
        t.circle(x - r * 0.3, y - r * 0.3, r * 0.35, fill="#fff", opacity=0.35)
    # faint bioluminescent specks (a few, so the grid repeat stays invisible)
    for _ in range(26):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        col = rng.choice(["#9af6ff", "#c8ff9a", "#e0b8ff"])
        t.circle(x, y, rng.uniform(1.6, 2.6), fill=col, opacity=0.12)
        t.circle(x, y, rng.uniform(0.4, 0.7), fill=col, opacity=0.85)
    return t


def webbed_stone():
    t = Tex(403)
    std_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#4a4554"/>')
    _rock_slabs(t, "#585266", n=6, op=0.5, cracks=0.55)
    grain(t, 200, ["#1e1a24", "#9a94a8", "#4e4858"], 0.25, 0.7, (0.2, 0.45))
    # dust-grey film of old silk
    blotches(t, 10, ["#d8dce4"], 16, 34, (0.05, 0.1))
    # loose strands: long gentle curves plus short tangles, thin and pale
    for _ in range(16):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        a = rng.uniform(0, 6.28)
        L = rng.uniform(30, 70)
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
        mx, my = (x + ex) / 2 + rng.uniform(-10, 10), (y + ey) / 2 + rng.uniform(-10, 10)
        t.line([(x + 1.2, y + 1.6), (mx + 1.2, my + 1.6), (ex + 1.2, ey + 1.6)], stroke="#0e0a12", stroke_width=0.6, opacity=0.25)
        t.line([(x, y), (mx, my), (ex, ey)], stroke="#eef0f4", stroke_width=0.55, opacity=0.5)
    for _ in range(40):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        w = random_walk((x, y), rng, 4, rng.uniform(3, 6), rng.uniform(0, 6.28), 0.9)
        t.line(w, stroke="#eef0f4", stroke_width=0.4, opacity=0.4)
    for _ in range(8):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        t.circle(x, y, rng.uniform(1.2, 2.4), fill="#f4f4f0", opacity=0.55)
    return t


def glow_water():
    t = Tex(404)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#0c3240"/>')
    blotches(t, 30, ["#082430", "#0a2a38"], 14, 32, (0.3, 0.55))
    blotches(t, 22, ["#14566a", "#1a6a7a"], 14, 34, (0.08, 0.16))
    # slow current lines
    for _ in range(26):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        L = rng.uniform(14, 34)
        t.line([(x, y), (x + L / 2, y - rng.uniform(1, 3)), (x + L, y)], stroke="#9af6ff", stroke_width=0.8, opacity=0.25, stroke_linecap="round")
    # drifting bioluminescent plankton: soft halo + bright core
    for _ in range(70):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        r = rng.uniform(0.35, 0.9)
        t.circle(x, y, r * 3.2, fill="#5ae6f0", opacity=0.12)
        t.circle(x, y, r, fill="#d8fbff", opacity=round(rng.uniform(0.6, 0.95), 2))
    for _ in range(12):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        L = rng.uniform(8, 18)
        t.line([(x, y), (x + L / 2, y - 2), (x + L, y)], stroke="#e8ffff", stroke_width=1.1, opacity=0.2, stroke_linecap="round")
    return t


UNDERDARK = {
    "u-cave-stone": cave_stone,
    "u-fungal-floor": fungal_floor,
    "u-webbed-stone": webbed_stone,
    "u-glow-water": glow_water,
}
