"""Underdark group (u-), part 2: crystals and gems - crystal clusters in five colours plus a tintable one, a large
cluster, a faerzress spire, geode, shards, a crystal vein, a crystal-lined pool; tintable cut and rough gems, a gem
pile, a gem chest, a mithral ore vein, a mine cart and chainable mine-cart track (straight, bend, buffer end).

Mine-track grid contract (same as the woodland paths): straight 1x2 runs top to bottom on x=50; the bend 2x2 enters
the top edge at x=50 and leaves the right edge at y=150 (radius 150 around the top-right corner); the end 1x1 enters
the top at x=50. Rails 18 units either side of the centre line, sleepers every 25 units starting 12.5 from an edge."""
import math

from clib import coin_pile, wood_grad
from lib import P, Svg, blob, blob_pts, circle, circle_d, ellipse, f, f2, g, line, path, rect, rect_d, shade, shadow, smooth, speckle, vary
from reg import asset
from terrain import box_clip
from ulib import (AMBER, AMETHYST, AQUA, EMERALD, FAERZ, G, ROCK, RUBY, UINK, crystal_cluster, gem_top, halo, prism, specks, tint_halo)
from wstones import stone

CRY = ["crystal", "gem", "underdark", "cave", "glow", "kryształ", "klejnot", "podmrok", "jaskinia"]


def T(*extra):
    return CRY + list(extra)


def rock_base(s, cx, cy, rx, ry, rng):
    return stone(s, cx, cy, rx, ry, rng, "slate", cracks=1, n=10)


def hex_tip(s, cx, cy, r, pal, rng, rot=None, tint=False):
    """A big upright crystal seen end-on: six pyramid facets meeting at the apex, lit ones toward the top-left."""
    ik, dk, mid, lt, gl = pal if pal else ("#0c0a10", "#000", "#888", "#fff", "#fff")
    rot = rng.uniform(0, 1.05) if rot is None else rot
    pts = [(cx + math.cos(rot + k * math.pi / 3) * r, cy + math.sin(rot + k * math.pi / 3) * r) for k in range(6)]
    apex = (cx - r * 0.08, cy - r * 0.1)
    out = [path(P(pts), fill="#000", fill_opacity="0.4", transform=f"translate({f2(r * 0.5)} {f2(r * 0.65)})")]
    if tint:
        out.append(path(P(pts), fill="currentColor"))
    for k in range(6):
        a, b = pts[k], pts[(k + 1) % 6]
        mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
        lit = -(mx + my) / (math.hypot(mx, my) or 1) * 0.7071
        if tint:
            out.append(path(P([a, b, apex]), fill="#fff" if lit > 0 else "#000", fill_opacity=f2(abs(lit) * 0.45 + 0.05)))
        else:
            col = lt if lit > 0.45 else (mid if lit > -0.2 else dk)
            out.append(path(P([a, b, apex]), fill=col))
    out.append(path(P(pts), fill="none", stroke=ik, stroke_width=f2(max(0.5, r * 0.05)), stroke_linejoin="round"))
    out.append(path("".join(f"M{f(apex[0])} {f(apex[1])}L{f(x)} {f(y)}" for x, y in pts), stroke="#fff", stroke_opacity="0.45",
                    stroke_width=f2(max(0.3, r * 0.025))))
    out.append(circle(apex[0], apex[1], r * 0.12, fill="#fff", fill_opacity="0.85"))
    return g(out)


def cluster_item(pal, en, pl, aid, extra):
    @asset(aid, G, "nature", [1, 1], en, pl, tags=T(*extra))
    def draw(seed):
        s = Svg(100, 100, seed)
        rng = s.rng
        s.add(path(blob(52, 56, 40, 34, 12, 0.2, rng), fill="#120e16", fill_opacity="0.4"))
        s.add(crystal_cluster(s, 47, 50, 36, rng, pal, n=9, base_rock=rock_base(s, 52, 58, 28, 22, rng)))
        s.add(specks(48, 50, 40, rng, 16, pal[3], 0.3, 0.8, 0.85))
        return s.render()
    return draw


cluster_item(AMETHYST, "Crystals (amethyst)", "Kryształy (ametyst)", "u-crystals-amethyst", ["amethyst", "violet", "purple", "ametyst", "fioletowy"])
cluster_item(AQUA, "Crystals (aquamarine)", "Kryształy (akwamaryn)", "u-crystals-aqua", ["aquamarine", "blue", "cyan", "akwamaryn", "niebieski"])
cluster_item(EMERALD, "Crystals (emerald)", "Kryształy (szmaragd)", "u-crystals-emerald", ["emerald", "green", "szmaragd", "zielony"])
cluster_item(AMBER, "Crystals (amber)", "Kryształy (bursztyn)", "u-crystals-amber", ["amber", "orange", "topaz", "bursztyn", "pomarańczowy"])
cluster_item(RUBY, "Crystals (ruby)", "Kryształy (rubin)", "u-crystals-ruby", ["ruby", "red", "rubin", "czerwony"])


@asset("u-crystals-tinted", G, "nature", [1, 1], "Crystals (any colour)", "Kryształy (dowolny kolor)", defaultTint="#4ae0c8",
       tags=T("tint", "colour", "color", "kolor"))
def crystals_tinted(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(blob(52, 56, 40, 34, 12, 0.2, rng), fill="#120e16", fill_opacity="0.4"))
    s.add(crystal_cluster(s, 47, 50, 36, rng, None, n=9, tint=True, base_rock=rock_base(s, 52, 58, 28, 22, rng)))
    s.add(specks(48, 50, 40, rng, 16, "currentColor", 0.3, 0.8, 0.9))
    s.add(specks(48, 50, 34, rng, 10, "#ffffff", 0.3, 0.6, 0.8))
    return s.render()


@asset("u-crystal-cluster", G, "nature", [2, 2], "Large crystal cluster", "Duże skupisko kryształów",
       tags=T("large", "amethyst", "violet", "duże", "ametyst"))
def crystal_cluster_large(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(halo(s, 100, 100, 104, (AMETHYST[3], AMETHYST[4], AMETHYST[1]), 0.55))
    s.add(path(blob(104, 108, 80, 70, 14, 0.2, rng), fill="#120e16", fill_opacity="0.45"))
    s.add(rock_base(s, 108, 112, 62, 50, rng))
    s.add(rock_base(s, 60, 140, 26, 20, rng))
    for cx, cy, R, n in [(70, 70, 34, 7), (140, 80, 30, 6), (64, 136, 24, 5), (136, 142, 28, 6)]:
        s.add(crystal_cluster(s, cx, cy, R, rng, AMETHYST, n=n, glow=False))
    s.add(crystal_cluster(s, 100, 104, 52, rng, AMETHYST, n=9, glow=False, Lr=(0.6, 1.0)))
    s.add(specks(100, 100, 96, rng, 40, "#f0e0ff", 0.3, 0.9, 0.85))
    return s.render()


@asset("u-crystal-spire", G, "nature", [2, 2], "Faerzress crystal spire", "Iglica kryształu faerzress",
       tags=T("spire", "faerzress", "pink", "magic", "large", "iglica", "magia", "różowy"))
def crystal_spire(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(halo(s, 96, 96, 104, (FAERZ[3], FAERZ[4], FAERZ[1]), 0.6))
    s.add(path(blob(104, 108, 70, 62, 14, 0.2, rng), fill="#120e16", fill_opacity="0.45"))
    s.add(rock_base(s, 106, 110, 56, 46, rng))
    sats = []
    for k in range(9):
        a = 2 * math.pi * k / 9 + rng.uniform(-0.2, 0.2)
        sats.append((96 + math.cos(a) * 30, 96 + math.sin(a) * 30, a, rng.uniform(34, 56), rng.uniform(6, 9)))
    sats.sort(key=lambda c: -(math.cos(c[2]) + math.sin(c[2])))
    for bx, by, a, L, w in sats:
        s.add(prism(s, bx, by, a, L, w, FAERZ))
    s.add(hex_tip(s, 96, 94, 34, FAERZ, rng))
    s.add(hex_tip(s, 134, 120, 14, FAERZ, rng))
    s.add(hex_tip(s, 64, 122, 11, FAERZ, rng))
    s.add(specks(96, 96, 92, rng, 50, "#ffe0fa", 0.3, 0.9, 0.85))
    return s.render()


@asset("u-geode", G, "terrain", [2, 2], "Open geode", "Otwarta geoda", tags=T("geode", "agate", "amethyst", "geoda", "agat"))
def geode(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(halo(s, 100, 100, 100, (AMETHYST[3], AMETHYST[4], AMETHYST[1]), 0.35))
    outer = smooth(blob_pts(100, 100, 82, 74, 14, 0.14, rng, rot=0.3), t=0.6)
    s.add(shadow(outer, 6, 8, 0.5, soft=3))
    s.add(path(outer, fill=s.lg([(0, "#8a8296"), (1, "#3a3442")], 0, 0, 1, 1), stroke=UINK, stroke_width="1.4"))
    cl = s.clip(outer)
    s.add(speckle(s, 18, 26, 164, 148, 220, ["#2a2430", "#b8b0c4", "#6a6276"], rmin=0.3, rmax=1.4, op=0.6, clip=cl))
    # agate bands stepping inward
    bands = ["#a89ab8", "#6a5a88", "#c8b8dc", "#5a3a8a", "#9a7ac8", "#3e2468"]
    for i, col in enumerate(bands):
        q = 0.86 - i * 0.07
        s.add(path(smooth(blob_pts(102, 101, 82 * q, 74 * q, 14, 0.06, rng, rot=0.3)), fill=col))
    cav = smooth(blob_pts(103, 102, 38, 32, 12, 0.12, rng, rot=0.3))
    s.add(path(cav, fill="#1a0a2a"))
    ccl = s.clip(cav)
    # inward-pointing crystal teeth lining the cavity
    teeth = []
    for k in range(46):
        a = 2 * math.pi * k / 46 + rng.uniform(-0.03, 0.03)
        rr = rng.uniform(0.75, 1.05)
        bx, by = 103 + math.cos(a) * 40 * rr, 102 + math.sin(a) * 34 * rr
        teeth.append((bx, by, a + math.pi + rng.uniform(-0.3, 0.3), rng.uniform(10, 18), rng.uniform(2.2, 3.6)))
    teeth.sort(key=lambda c: -(math.cos(c[2]) + math.sin(c[2])))
    s.add(g([prism(s, bx, by, a, L, w, AMETHYST, glow_line=False) for bx, by, a, L, w in teeth], clip_path=ccl))
    s.add(path(cav, fill="none", stroke="#2a0a4a", stroke_width="1.2"))
    s.add(specks(103, 102, 30, rng, 16, "#ffffff", 0.3, 0.7, 0.9))
    s.add(path(outer, fill="none", stroke="#fff", stroke_opacity="0.2", stroke_width="1.2", transform="translate(-1 -1)"))
    return s.render()


@asset("u-crystal-shards", G, "terrain", [1, 1], "Crystal shards", "Odłamki kryształów", tags=T("shards", "broken", "odłamki", "potłuczone"))
def crystal_shards(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    pals = [AMETHYST, AMETHYST, AQUA, FAERZ]
    for _ in range(16):
        x, y = rng.uniform(14, 86), rng.uniform(14, 86)
        pal = rng.choice(pals)
        s.add(prism(s, x, y, rng.uniform(0, 6.283), rng.uniform(6, 15), rng.uniform(1.6, 3), pal, glow_line=False))
    s.add(specks(50, 50, 44, rng, 50, "#e8d8ff", 0.25, 0.6, 0.8))
    return s.render()


@asset("u-crystal-vein", G, "terrain", [3, 1], "Crystal vein", "Żyła kryształów", tags=T("vein", "seam", "crack", "żyła", "szczelina"))
def crystal_vein(seed):
    s = Svg(300, 100, seed)
    rng = s.rng
    # the fissure
    pts = [(8, 54)]
    for k in range(1, 12):
        pts.append((8 + k * 26, 50 + rng.uniform(-14, 14)))
    top = [(x, y - rng.uniform(3, 7)) for x, y in pts]
    bot = [(x, y + rng.uniform(3, 7)) for x, y in reversed(pts)]
    crack = smooth(top + bot)
    s.add(halo(s, 150, 50, 150, (AQUA[3], AQUA[4], AQUA[1]), 0.35))
    s.add(path(crack, fill="#4ae0ff", fill_opacity="0.25", stroke="#4ae0ff", stroke_opacity="0.25", stroke_width="10"))
    s.add(path(crack, fill="#06141a", stroke=UINK, stroke_width="1"))
    s.add(path(smooth(pts, close=False), fill="none", stroke="#c4f6ff", stroke_width="1.4", stroke_opacity="0.9"))
    cr = []
    for x, y in pts[1:-1]:
        for _ in range(rng.randint(2, 4)):
            side = rng.choice([-1, 1])
            cr.append((x + rng.uniform(-8, 8), y + side * rng.uniform(1, 4), -math.pi / 2 * side + rng.uniform(-0.6, 0.6) + (0 if side > 0 else 0),
                       rng.uniform(10, 26), rng.uniform(2.6, 5)))
    cr.sort(key=lambda c: -(math.cos(c[2]) + math.sin(c[2])))
    for bx, by, a, L, w in cr:
        s.add(prism(s, bx, by, a, L, w, AQUA))
    s.add(specks(150, 50, 120, rng, 40, "#d8faff", 0.3, 0.8, 0.85))
    return s.render()


@asset("u-crystal-pool", G, "terrain", [3, 2], "Crystal pool", "Kryształowa sadzawka",
       tags=T("pool", "water", "glow", "sadzawka", "woda", "świecąca"))
def crystal_pool(seed):
    s = Svg(300, 200, seed)
    rng = s.rng
    rim = blob(150, 100, 128, 82, 16, 0.12, rng)
    pool = blob(148, 98, 104, 62, 16, 0.12, rng)
    s.add(halo(s, 150, 100, 150, (AQUA[3], AQUA[4], AQUA[1]), 0.45))
    s.add(path(rim, fill="#1a1620", fill_opacity="0.6", transform="translate(3 4)"))
    s.add(path(rim, fill=s.rg([(0, "#6a6476"), (1, "#2e2a36")], cx=0.45, cy=0.4, r=0.65), stroke=UINK, stroke_width="1.2"))
    s.add(speckle(s, 20, 16, 260, 168, 260, ["#1e1a24", "#9a94a6"], rmin=0.3, rmax=1.2, op=0.5, clip=s.clip(rim)))
    s.add(path(pool, fill=s.rg([(0, "#d8fbff"), (0.25, "#5ae6f0"), (0.6, "#1a8aa8"), (1, "#0a3a52")], cx=0.48, cy=0.5, r=0.6)))
    cl = s.clip(pool)
    rip = []
    for _ in range(12):
        x, y = rng.uniform(70, 230), rng.uniform(55, 145)
        L = rng.uniform(6, 14)
        rip.append(f"M{f(x - L)} {f(y)}q{f(L * 0.5)} {f(-L * 0.3)} {f(L)} 0t{f(L)} 0")
    s.add(path("".join(rip), fill="none", stroke="#e8ffff", stroke_opacity="0.5", stroke_width="0.8", clip_path=cl))
    s.add(path(pool, fill="none", stroke="#0a2030", stroke_width="5", stroke_opacity="0.45", clip_path=cl))
    s.add(path(pool, fill="none", stroke="#9af6ff", stroke_width="1", stroke_opacity="0.6"))
    # submerged crystals (faint) and crystals growing on the rim
    s.add(g([prism(s, rng.uniform(100, 200), rng.uniform(80, 120), rng.uniform(0, 6.3), rng.uniform(10, 18), 3, AQUA, glow_line=False)
             for _ in range(6)], opacity="0.35", clip_path=cl))
    cr = []
    for k in range(22):
        a = 2 * math.pi * k / 22 + rng.uniform(-0.1, 0.1)
        if rng.random() < 0.3:
            continue
        bx, by = 150 + math.cos(a) * 116, 100 + math.sin(a) * 72
        for _ in range(rng.randint(1, 3)):
            cr.append((bx + rng.uniform(-6, 6), by + rng.uniform(-4, 4), a + math.pi + rng.uniform(-1.2, 1.2) if rng.random() < 0.3 else a + rng.uniform(-0.6, 0.6),
                       rng.uniform(12, 24), rng.uniform(2.8, 4.6)))
    cr.sort(key=lambda c: -(math.cos(c[2]) + math.sin(c[2])))
    for bx, by, a, L, w in cr:
        s.add(prism(s, bx, by, a, L, w, rng.choice([AQUA, AQUA, AMETHYST])))
    s.add(specks(150, 100, 120, rng, 40, "#e8ffff", 0.3, 0.9, 0.8))
    return s.render()


# ------------------------------------------------------------------ gems


@asset("u-gem", G, "dungeon", [0.5, 0.5], "Cut gem (any colour)", "Szlifowany klejnot (dowolny kolor)", defaultTint="#d8304e",
       tags=T("treasure", "jewel", "ruby", "loot", "skarb", "łup", "rubin"))
def gem(seed):
    s = Svg(50, 50, seed)
    s.add(tint_halo(25, 25, 24, steps=4, op=0.08))
    s.add(gem_top(s, 24, 24, 15, tint=True, rot=0.1))
    return s.render()


@asset("u-gem-rough", G, "dungeon", [0.5, 0.5], "Rough gem (any colour)", "Surowy klejnot (dowolny kolor)", defaultTint="#4ab8ff",
       tags=T("treasure", "raw", "uncut", "loot", "skarb", "surowy", "łup"))
def gem_rough(seed):
    s = Svg(50, 50, seed)
    rng = s.rng
    s.add(tint_halo(25, 25, 24, steps=4, op=0.08))
    pts = blob_pts(24, 25, 15, 12, 7, 0.25, rng, rot=0.4)
    d = P(pts)
    s.add(path(d, fill="#000", fill_opacity="0.4", transform="translate(2 2.6)"))
    s.add(path(d, fill="currentColor"))
    c = (21, 22)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        mx, my = (a[0] + b[0]) / 2 - 24, (a[1] + b[1]) / 2 - 25
        lit = -(mx + my) / (math.hypot(mx, my) or 1) * 0.7071
        s.add(path(P([a, b, c]), fill="#fff" if lit > 0 else "#000", fill_opacity=f2(abs(lit) * 0.4 + 0.04)))
    s.add(path(d, fill="none", stroke="#0c0a10", stroke_width="0.8", stroke_linejoin="round"))
    s.add(path("".join(f"M{f(c[0])} {f(c[1])}L{f(x)} {f(y)}" for x, y in pts), stroke="#fff", stroke_opacity="0.3", stroke_width="0.35"))
    # matrix rock still stuck to one side
    s.add(path(blob(32, 33, 6, 4, 7, 0.3, rng), fill="#5a5466", stroke="#1a161e", stroke_width="0.5"))
    s.add(circle(18, 18, 1.4, fill="#fff", fill_opacity="0.9"))
    return s.render()


GEM_COLS = ["#d8304e", "#2ab868", "#2a7ad8", "#9a5ae0", "#e0a01e", "#e8f4ff", "#2ab4d0"]


def gem_scatter(s, cx, cy, R, rng, n, rmin=2.2, rmax=4.2):
    out = []
    pts = []
    for _ in range(n):
        a, q = rng.uniform(0, 6.283), R * math.sqrt(rng.random())
        pts.append((cx + math.cos(a) * q, cy + math.sin(a) * q * 0.85))
    for x, y in sorted(pts, key=lambda p: p[1]):
        out.append(gem_top(s, x, y, rng.uniform(rmin, rmax), col=rng.choice(GEM_COLS), rot=rng.uniform(0, 0.8)))
    return g(out)


@asset("u-gem-pile", G, "dungeon", [1, 1], "Gem pile", "Stos klejnotów", tags=T("treasure", "hoard", "loot", "skarb", "łup", "stos"))
def gem_pile(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(halo(s, 50, 50, 50, ("#ffffff", "#ffe8b0", "#c8a040"), 0.3))
    s.add(path(blob(52, 55, 36, 28, 11, 0.15, rng), fill="#000", fill_opacity="0.35"))
    s.add(coin_pile(s, 50, 52, 30, rng, n=34))
    s.add(gem_scatter(s, 50, 50, 28, rng, 22))
    s.add(gem_top(s, 46, 44, 7, col="#d8304e", rot=0.2))
    s.add(specks(50, 50, 36, rng, 14, "#ffffff", 0.3, 0.8, 0.9))
    return s.render()


@asset("u-gem-chest", G, "dungeon", [1, 1], "Chest of gems", "Skrzynia klejnotów", tags=T("treasure", "chest", "loot", "skarb", "skrzynia", "łup"))
def gem_chest(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    x0, y0, w, h = 16, 34, 68, 50
    s.add(shadow(rect_d(x0, y0, w, h, 3), 5, 6, 0.5))
    # lid thrown open toward the top (we see its inside)
    lid = rect_d(x0 + 2, 10, w - 4, 26, 4)
    s.add(path(lid, fill=wood_grad(s, x0, 10, x0, 36, "#5a3a22"), stroke=UINK, stroke_width="1"))
    for k in range(1, 4):
        s.add(line(x0 + 4, 10 + k * 6.5, x0 + w - 4, 10 + k * 6.5, stroke="#2a1608", stroke_width="0.6", stroke_opacity="0.7"))
    s.add(path(rect_d(x0 + 2, 10, 6, 26, 0) + rect_d(x0 + w - 8, 10, 6, 26, 0), fill="#3a3c44", stroke="#141418", stroke_width="0.5"))
    # box
    s.add(path(rect_d(x0, y0, w, h, 3), fill=wood_grad(s, x0, y0, x0 + w, y0 + h, "#7a5232"), stroke=UINK, stroke_width="1.2"))
    s.add(path(rect_d(x0 + 5, y0 + 5, w - 10, h - 10, 2), fill="#1a0e08"))
    inner = s.clip(rect_d(x0 + 5, y0 + 5, w - 10, h - 10, 2))
    s.add(g([coin_pile(s, 50, 59, 30, rng, n=30), gem_scatter(s, 50, 58, 26, rng, 20, 2.4, 4.6)], clip_path=inner))
    s.add(path(rect_d(x0, y0, 7, h, 0) + rect_d(x0 + w - 7, y0, 7, h, 0), fill="#3a3c44", stroke="#141418", stroke_width="0.5"))
    s.add(path("".join(circle_d(x, y, 0.9) for x in (x0 + 3.5, x0 + w - 3.5) for y in (y0 + 6, y0 + h / 2, y0 + h - 6)), fill="#9a9ca8"))
    s.add(path(rect_d(x0, y0, w, h, 3), fill="none", stroke="#fff", stroke_opacity="0.2", stroke_width="0.8", transform="translate(-0.6 -0.6)"))
    # a few spilled gems
    s.add(gem_top(s, 22, 90, 3.6, col="#2ab868"))
    s.add(gem_top(s, 80, 92, 3, col="#d8304e"))
    s.add(gem_top(s, 88, 78, 2.8, col="#2a7ad8"))
    return s.render()


@asset("u-ore-vein", G, "terrain", [2, 2], "Mithral ore vein", "Żyła rudy mithrilu",
       tags=T("ore", "mithral", "mithril", "mine", "metal", "ruda", "mithril", "kopalnia"))
def ore_vein(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    d = blob(100, 100, 86, 78, 14, 0.18, rng)
    s.add(path(d, fill="#0e0a12", fill_opacity="0.5", transform="translate(3 4)"))
    s.add(path(d, fill=s.rg([(0, "#5a5464"), (1, "#26222c")], cx=0.42, cy=0.4, r=0.65), stroke=UINK, stroke_width="1.2"))
    cl = s.clip(d)
    s.add(speckle(s, 10, 10, 180, 180, 300, ["#1a161e", "#8a849a", "#3a3442"], rmin=0.3, rmax=1.4, op=0.6, clip=cl))
    # branching metal veins
    veins = []
    for _ in range(5):
        x, y = rng.uniform(40, 160), rng.uniform(40, 160)
        a = rng.uniform(0, 6.283)
        pts = [(x, y)]
        for _ in range(rng.randint(5, 9)):
            a += rng.uniform(-0.7, 0.7)
            x += math.cos(a) * rng.uniform(8, 16)
            y += math.sin(a) * rng.uniform(8, 16)
            pts.append((x, y))
        veins.append((pts, rng.uniform(2.0, 3.6)))
    for pts, w in veins:
        vd = P(pts, close=False)
        # milky quartz band carrying the metal
        s.add(path(vd, fill="none", stroke="#c8c4d4", stroke_opacity="0.28", stroke_width=f2(w * 3.2), stroke_linecap="round",
                   stroke_linejoin="round", clip_path=cl))
        s.add(path(vd, fill="none", stroke="#0a0a10", stroke_width=f2(w * 0.9 + 1.4), stroke_linejoin="round", clip_path=cl))
        s.add(path(vd, fill="none", stroke="#8aa4c4", stroke_width=f2(w * 0.9), stroke_linejoin="round", clip_path=cl))
        s.add(path(vd, fill="none", stroke="#f0f8ff", stroke_opacity="0.8", stroke_width=f2(w * 0.3), stroke_linejoin="round",
                   transform="translate(-0.5 -0.5)", clip_path=cl))
    # nuggets, pick marks, loose chunks
    nug = []
    for pts, w in veins:
        for x, y in pts[1::2]:
            nug.append(P(blob_pts(x + rng.uniform(-2, 2), y + rng.uniform(-2, 2), w * 1.1, w * 0.8, 6, 0.35, rng, rot=rng.uniform(0, 6.3))))
    s.add(path("".join(nug), fill=s.lg([(0, "#ffffff"), (1, "#7898b8")], 0, 0, 1, 1), stroke="#1a2230", stroke_width="0.5", clip_path=cl))
    pm = []
    for _ in range(14):
        x, y, a = rng.uniform(30, 170), rng.uniform(30, 170), rng.uniform(0, 3.14)
        pm.append(f"M{f(x)} {f(y)}l{f(math.cos(a) * 6)} {f(math.sin(a) * 6)}")
    s.add(path("".join(pm), stroke="#0e0c12", stroke_width="1.4", stroke_linecap="round", clip_path=cl))
    s.add(path("".join(pm), stroke="#b8b2c4", stroke_width="0.5", stroke_opacity="0.6", stroke_linecap="round", transform="translate(-0.7 -0.7)",
               clip_path=cl))
    s.add(specks(100, 100, 80, rng, 30, "#ffffff", 0.3, 0.7, 0.9))
    s.add(path(d, fill="none", stroke="#fff", stroke_opacity="0.15", stroke_width="1.2", transform="translate(-1 -1)"))
    return s.render()


# ------------------------------------------------------------------ mine-cart track (chainable)

GAUGE = 18.0
SLEEPER = 25.0


def ballast(s, d, clip, rng, w, h, n):
    return g([path(d, fill=s.lg([(0, "#4a4452"), (1, "#36303e")], 0, 0, 1, 1)),
              speckle(s, 0, 0, w, h, n, ["#1e1a24", "#7a7488", "#5a5464", "#9a94a6"], rmin=0.5, rmax=1.8, op=0.8)], clip_path=clip)


def sleeper(s, cx, cy, ang, rng, L=58, W=9):
    c, s_ = math.cos(ang), math.sin(ang)
    pts = [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)]
    pts = [(cx + x * c - y * s_ + rng.uniform(-0.4, 0.4), cy + x * s_ + y * c + rng.uniform(-0.4, 0.4)) for x, y in pts]
    col = vary("#6a4a30", rng, l=0.06)
    d = P(pts)
    gr = "".join(f"M{f(cx + (-L / 2 + 2) * c - o * s_)} {f(cy + (-L / 2 + 2) * s_ + o * c)}L{f(cx + (L / 2 - 2) * c - o * s_)} {f(cy + (L / 2 - 2) * s_ + o * c)}"
                 for o in (rng.uniform(-3, -1), rng.uniform(0.5, 3)))
    return g([path(d, fill="#000", fill_opacity="0.4", transform="translate(1.2 1.6)"),
              path(d, fill=col, stroke="#1e1008", stroke_width="0.6"),
              path(gr, stroke="#2a1608", stroke_width="0.5", stroke_opacity="0.6"),
              path(d, fill="none", stroke="#fff", stroke_opacity="0.12", stroke_width="0.6", transform="translate(-0.4 -0.4)")])


def rail(d, w=4.2):
    return g([path(d, fill="none", stroke="#000", stroke_opacity="0.45", stroke_width=f2(w + 1), transform="translate(1.4 1.8)"),
              path(d, fill="none", stroke="#14141a", stroke_width=f2(w + 1)),
              path(d, fill="none", stroke="#5a5c66", stroke_width=f2(w)),
              path(d, fill="none", stroke="#c8ccd6", stroke_width=f2(w * 0.32), stroke_opacity="0.85")])


def spikes(pts):
    return path("".join(circle_d(x, y, 0.8) for x, y in pts), fill="#1a1a20")


@asset("u-mine-track", G, "terrain", [1, 2], "Mine-cart track", "Tory kopalniane",
       tags=["mine", "track", "rails", "minecart", "railway", "kopalnia", "tory", "szyny", "wózek"])
def mine_track(seed):
    s = Svg(100, 200, seed)
    rng = s.rng
    cl = box_clip(s, 100, 200)
    s.add(ballast(s, rect_d(16, -2, 68, 204), s.clip(rect_d(16, 0, 68, 200)), rng, 100, 200, 420))
    s.add(g([sleeper(s, 50, 12.5 + k * SLEEPER, 0, rng) for k in range(8)], clip_path=cl))
    sp = []
    for k in range(8):
        y = 12.5 + k * SLEEPER
        sp += [(50 - GAUGE - 3.2, y), (50 - GAUGE + 3.2, y), (50 + GAUGE - 3.2, y), (50 + GAUGE + 3.2, y)]
    s.add(spikes(sp))
    s.add(g([rail(f"M{f(50 - GAUGE)} -4V204"), rail(f"M{f(50 + GAUGE)} -4V204")], clip_path=cl))
    return s.render()


@asset("u-mine-track-bend", G, "terrain", [2, 2], "Mine-cart track bend", "Zakręt torów kopalnianych",
       tags=["mine", "track", "rails", "bend", "curve", "kopalnia", "tory", "zakręt"])
def mine_track_bend(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    cl = box_clip(s, 200, 200)
    R = 150
    cx, cy = 200, 0

    def arc(r):
        return f"M{f(cx - r)} {f(cy - 4)}L{f(cx - r)} {f(cy)}A{f(r)} {f(r)} 0 0 0 {f(cx)} {f(cy + r)}L{f(cx + 4)} {f(cy + r)}"

    bed = (f"M{f(cx - R - 34)} 0A{f(R + 34)} {f(R + 34)} 0 0 0 {f(cx)} {f(R + 34)}V{f(R - 34)}"
           f"A{f(R - 34)} {f(R - 34)} 0 0 1 {f(cx - R + 34)} 0Z")
    s.add(ballast(s, bed, s.clip(bed), rng, 200, 200, 700))
    L = R * math.pi / 2
    n = round(L / SLEEPER)
    sl, sp = [], []
    for k in range(n):
        t = (k + 0.5) / n
        a = math.pi - t * math.pi / 2          # from the top edge (angle pi) to the right edge (pi/2)
        x, y = cx + math.cos(a) * R, cy + math.sin(a) * R
        sl.append(sleeper(s, x, y, a, rng))
        for o in (-GAUGE - 3.2, -GAUGE + 3.2, GAUGE - 3.2, GAUGE + 3.2):
            sp.append((cx + math.cos(a) * (R + o), cy + math.sin(a) * (R + o)))
    s.add(g(sl, clip_path=cl))
    s.add(spikes(sp))
    s.add(g([rail(arc(R - GAUGE)), rail(arc(R + GAUGE))], clip_path=cl))
    return s.render()


@asset("u-mine-track-end", G, "terrain", [1, 1], "Mine-cart track end (buffer)", "Koniec torów (odbojnica)",
       tags=["mine", "track", "rails", "end", "buffer", "stop", "kopalnia", "tory", "koniec", "odbojnica"])
def mine_track_end(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    cl = box_clip(s, 100, 100)
    bed = f"M16 -2H84V64Q84 80 68 80H32Q16 80 16 64Z"
    s.add(ballast(s, bed, s.clip(bed), rng, 100, 100, 220))
    s.add(g([sleeper(s, 50, 12.5 + k * SLEEPER, 0, rng) for k in range(3)], clip_path=cl))
    sp = []
    for k in range(3):
        y = 12.5 + k * SLEEPER
        sp += [(50 - GAUGE - 3.2, y), (50 - GAUGE + 3.2, y), (50 + GAUGE - 3.2, y), (50 + GAUGE + 3.2, y)]
    s.add(spikes(sp))
    s.add(g([rail(f"M{f(50 - GAUGE)} -4V66"), rail(f"M{f(50 + GAUGE)} -4V66")], clip_path=cl))
    # buffer stop: heavy beam on two posts, iron-faced, with a lantern-less warning stripe
    s.add(shadow(rect_d(18, 62, 64, 12, 2), 3, 4, 0.5))
    s.add(path(rect_d(18, 62, 64, 12, 2), fill=wood_grad(s, 18, 62, 18, 74, "#7a5232"), stroke=UINK, stroke_width="1"))
    s.add(path(rect_d(18, 62, 64, 3, 1), fill="#4a4c56", stroke="#14141a", stroke_width="0.4"))
    for x in (28, 72):
        s.add(circle(x, 76, 5, fill="#4a3020", stroke=UINK, stroke_width="0.8"))
        s.add(circle(x, 76, 3.4, fill="#c29a66"))
        s.add(path(circle_d(x, 76, 1.8) + circle_d(x, 76, 2.6), fill="none", stroke="#6a4a2a", stroke_width="0.3"))
    s.add(path("".join(circle_d(x, 68.5, 1) for x in (24, 36, 50, 64, 76)), fill="#9a9ca8"))
    return s.render()


@asset("u-mine-cart", G, "dungeon", [1, 1.5], "Mine cart with ore", "Wózek kopalniany z rudą",
       tags=["mine", "cart", "minecart", "ore", "gems", "kopalnia", "wózek", "ruda", "klejnoty"])
def mine_cart(seed):
    s = Svg(100, 150, seed)
    rng = s.rng
    body = P([(16, 26), (84, 26), (80, 124), (20, 124)])
    s.add(shadow(body, 6, 8, 0.55, soft=3))
    # axle ends / wheels peeking out at the sides
    for y in (44, 106):
        for x in (12, 88):
            s.add(path(rect_d(x - 4, y - 9, 8, 18, 3), fill="#26262e", stroke="#0a0a0e", stroke_width="0.6"))
            s.add(line(x, y - 8, x, y + 8, stroke="#6a6c76", stroke_width="1"))
    s.add(path(body, fill=s.lg([(0, "#7a7c88"), (1, "#3a3c46")], 0, 0, 1, 1), stroke="#0c0c10", stroke_width="1.4"))
    inner = P([(24, 34), (76, 34), (73, 116), (27, 116)])
    s.add(path(inner, fill="#14121a"))
    icl = s.clip(inner)
    # ore heap: grey-violet chunks with mithral glints and a few gems
    ch = []
    for _ in range(46):
        x, y = rng.uniform(22, 78), rng.uniform(34, 118)
        ch.append((x, y, rng.uniform(3.5, 7)))
    ore = []
    for x, y, r in sorted(ch, key=lambda c: c[1]):
        col = vary("#5a5466", rng, l=0.1)
        d = blob(x, y, r, r * 0.8, 7, 0.3, rng, rot=rng.uniform(0, 6.3))
        ore.append(path(d, fill="#000", fill_opacity="0.4", transform="translate(0.8 1)"))
        ore.append(path(d, fill=col, stroke="#141018", stroke_width="0.4"))
        ore.append(ellipse(x - r * 0.25, y - r * 0.25, r * 0.4, r * 0.25, fill="#fff", fill_opacity="0.18"))
        if rng.random() < 0.25:
            ore.append(path(blob(x + 1, y, r * 0.35, r * 0.25, 6, 0.3, rng), fill="#d8e8ff"))
    ore.append(gem_scatter(s, 50, 72, 22, rng, 7, 2.4, 4))
    s.add(g(ore, clip_path=icl))
    s.add(path(inner, fill="none", stroke="#000", stroke_width="3", stroke_opacity="0.4", clip_path=icl))
    # riveted rim and corner straps
    s.add(path(body, fill="none", stroke="#9a9ca8", stroke_width="1", stroke_opacity="0.6", transform="translate(-0.5 -0.5)"))
    rv = []
    for t in [k / 9 for k in range(10)]:
        rv += [(19 + t * 62, 29.5), (23 + t * 54, 120.5)]
    for t in [k / 7 for k in range(8)]:
        rv += [(19.5 + t * -2.6, 30 + t * 90), (80.5 + t * 2.6 - 2.6 * 2 * t, 30 + t * 90)]
    s.add(path("".join(circle_d(x, y, 0.9) for x, y in rv), fill="#c8ccd6", stroke="#14141a", stroke_width="0.3"))
    # couplers front and back
    for y0, y1 in ((26, 12), (124, 138)):
        s.add(path(f"M44 {y0}L46 {y1}H54L56 {y0}", fill="#3a3c46", stroke="#0c0c10", stroke_width="0.8"))
        s.add(circle(50, y1, 3.2, fill="none", stroke="#2a2c34", stroke_width="1.6"))
    return s.render()
