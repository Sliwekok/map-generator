"""Wilds group (n-): trees (oak, birch, willow, autumn, snowy fir), bushes, hedge, ferns, reeds, flowers,
stump, mossy rocks, fallen tree, lily pads, fairy ring, leaf pile."""
import math

from clib import (BARK, INK, LEAF, LEAF_AUT, LEAF_INK, MOSS, PINE, STONE, blades_d, boulder, canopy, conifer, leaf_d, leaves, lerp,
                  lobes_d, pebbles, tuft)
from lib import P, Svg, blob, blob_pts, circle, circle_d, ellipse, f, f2, g, grain, line, mix, path, rect, shade, shadow, smooth, speckle, vary
from nature import branch_path, draw_branches, ellipse_ring
from reg import asset
from terrain import lily, reeds

G = "wilds"
BIRCH = ("#3a5a1a", "#5f8a2a", "#93bd45", "#d2e67a")
WILLOW = ("#2f4a1c", "#4f7428", "#86a844", "#c4d87a")
BERRY = ("#1a3212", "#2c5420", "#467e30", "#7eae52")


def flower_head(x, y, r, col, rng, petals=5):
    d = "".join(leaf_d(x, y, r, 2 * math.pi * k / petals + rng.uniform(-0.1, 0.1)) for k in range(petals))
    return g([path(d, fill=col, stroke=shade(col, -0.4), stroke_width="0.25"), circle(x, y, r * 0.28, fill="#f0b020")])


@asset("n-oak", G, "nature", [3, 3], "Great oak", "Wielki dąb", tags=["tree", "oak", "forest", "drzewo", "dąb", "las"])
def oak(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    sk = []
    for k in range(7):
        a = 2 * math.pi * k / 7 + rng.uniform(-0.25, 0.25)
        branch_path(148, 148, a, 84, 9, rng, 1, sk)
    s.add(draw_branches(sk, sh=(6, 8)))
    s.add(canopy(s, 146, 146, 122, rng, lobes=17, detail=0.9))
    # acorns on the crown edge
    return s.render()


@asset("n-birch", G, "nature", [2, 2], "Birch", "Brzoza", tags=["tree", "birch", "forest", "drzewo", "brzoza"])
def birch(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    # pale trunk peeking out at the side, with black marks
    tr = "M100 100L168 150"
    s.add(path(tr, stroke="#000", stroke_opacity="0.35", stroke_width="13", stroke_linecap="round", transform="translate(4 5)"))
    s.add(path(tr, stroke=INK, stroke_width="12.5", stroke_linecap="round"))
    s.add(path(tr, stroke="#ece8dc", stroke_width="11", stroke_linecap="round"))
    marks = "".join(f"M{f(100 + 68 * t)} {f(100 + 50 * t - 4)}l{f(rng.uniform(-2, 2))} {f(rng.uniform(5, 8))}" for t in [rng.uniform(0.3, 0.95) for _ in range(7)])
    s.add(path(marks, stroke="#1e1a16", stroke_width="1.6", stroke_linecap="round"))
    s.add(canopy(s, 92, 90, 74, rng, pal=BIRCH, lobes=15, detail=1.3))
    s.add(leaves(140, 150, 40, rng, 16, ["#d8c24a", "#a8b840"], L=(2.5, 4)))
    return s.render()


@asset("n-willow", G, "nature", [3, 3], "Weeping willow", "Wierzba płacząca", tags=["tree", "willow", "river", "drzewo", "wierzba"])
def willow(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    cx = cy = 146
    R = 124
    base = lobes_d(cx, cy, R * 0.78, R * 0.26, 20, rng)
    s.add(shadow(base, 18, 24, 0.4, soft=4))
    s.add(path(base, fill="none", stroke=LEAF_INK, stroke_width="2"))
    s.add(path(base, fill=s.rg([(0, WILLOW[2]), (0.6, WILLOW[1]), (1, WILLOW[0])], cx=0.4, cy=0.38, r=0.7)))
    # hanging strands: curtains of small leaves running from the crown outward, lit on the top-left
    cols = {WILLOW[0]: [], WILLOW[1]: [], WILLOW[2]: [], WILLOW[3]: []}
    stems = []
    for i in range(120):
        a = 2 * math.pi * i / 120 + rng.uniform(-0.02, 0.02)
        r0, r1 = R * rng.uniform(0.3, 0.55), R * rng.uniform(0.86, 1.02)
        bend = rng.uniform(-0.08, 0.08)
        light = -(math.cos(a) + math.sin(a)) * 0.7
        pts = []
        for k in range(9):
            t_ = k / 8
            aa = a + bend * t_ * t_
            rr = lerp(r0, r1, t_)
            pts.append((cx + math.cos(aa) * rr, cy + math.sin(aa) * rr))
        stems.append(smooth(pts, close=False))
        for k in range(2, 9):
            x, y = pts[k]
            tone = light * 1.4 + k / 8 * 0.8 + rng.uniform(-0.9, 0.9)
            c = WILLOW[3] if tone > 1.2 else WILLOW[2] if tone > 0.3 else WILLOW[1] if tone > -0.6 else WILLOW[0]
            for sgn in (-1, 1):
                cols[c].append(leaf_d(x, y, rng.uniform(3.5, 5.5), a + sgn * 0.5 + rng.uniform(-0.3, 0.3)))
    s.add(path("".join(stems), fill="none", stroke="#2a3a14", stroke_width="0.8", stroke_opacity="0.6"))
    for c, ds in cols.items():
        if ds:
            s.add(path("".join(ds), fill=c))
    s.add(canopy(s, cx - 8, cy - 8, 44, rng, pal=WILLOW, lobes=9, sh=False, detail=0.8))
    return s.render()


@asset("n-autumn-tree", G, "nature", [2, 2], "Autumn tree", "Jesienne drzewo", tags=["tree", "autumn", "fall", "drzewo", "jesień"])
def autumn_tree(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(leaves(100, 104, 92, rng, 70, ["#c4671c", "#8a3d10", "#efb04a", "#a84a14"], L=(3, 5)))
    sk = []
    for k in range(5):
        branch_path(98, 98, 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3), 62, 5, rng, 1, sk)
    s.add(draw_branches(sk))
    s.add(canopy(s, 96, 96, 76, rng, pal=LEAF_AUT, lobes=13))
    return s.render()


@asset("n-snowy-fir", G, "nature", [2, 2], "Snowy fir", "Ośnieżona jodła", tags=["tree", "fir", "pine", "snow", "winter", "drzewo", "jodła", "śnieg", "zima"])
def snowy_fir(seed):
    s = Svg(200, 200, seed)
    s.add(conifer(s, 96, 96, 84, s.rng, pal=("#16302a", "#264e40", "#3f7660", "#88b8a0"), snow=True))
    return s.render()


@asset("n-berry-bush", G, "nature", [1, 1], "Berry bush", "Krzak z jagodami", tags=["bush", "berries", "krzak", "jagody"])
def berry_bush(seed):
    s = Svg(100, 100, seed)
    s.add(canopy(s, 48, 48, 41, s.rng, pal=BERRY, lobes=10, detail=1.4, fruit="#c0182a"))
    return s.render()


@asset("n-flowering-bush", G, "nature", [1, 1], "Flowering bush", "Kwitnący krzew", tags=["bush", "flowers", "krzew", "kwiaty"])
def flowering_bush(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(canopy(s, 48, 48, 41, rng, pal=("#1e3a18", "#33602a", "#579040", "#9cc46a"), lobes=10, detail=1.1))
    for _ in range(26):
        a, rr = rng.uniform(0, 6.3), 38 * math.sqrt(rng.uniform(0.02, 0.85))
        s.add(flower_head(46 + math.cos(a) * rr, 46 + math.sin(a) * rr, rng.uniform(2.2, 3.4), rng.choice(["#f6a8c8", "#f490b8", "#fbd0e0"]), rng))
    return s.render()


@asset("n-hedge", G, "nature", [3, 1], "Hedge", "Żywopłot", tags=["hedge", "bush", "wall", "żywopłot", "krzewy"])
def hedge(seed):
    s = Svg(300, 100, seed)
    rng = s.rng
    pal = ("#1a3414", "#2e5a22", "#4f8634", "#8ab858")
    ds = []
    for i in range(14):
        x = 14 + i * 272 / 13
        for y in (30, 70):
            ds.append(circle_d(x + rng.uniform(-3, 3), y + rng.uniform(-4, 4), rng.uniform(17, 22)))
    ds.append(rect_d_(14, 26, 272, 48))
    outer = "".join(ds)
    s.add(shadow(outer, 8, 10, 0.4, soft=4))
    s.add(path(outer, fill="none", stroke=LEAF_INK, stroke_width="2"))
    s.add(path(outer, fill=s.lg([(0, pal[1]), (1, pal[0])], 0, 0, 0, 1)))
    gr = s.rg([(0, pal[3]), (0.4, pal[2]), (1, pal[1])], cx=0.36, cy=0.32, r=0.75)
    cl = []
    for i in range(22):
        x = 16 + i * 268 / 21 + rng.uniform(-4, 4)
        y = rng.uniform(36, 62)
        cl.append((x, y, rng.uniform(12, 17)))
    cl.sort(key=lambda c: -(c[0] + c[1]))
    for x, y, r in cl:
        d = blob(x, y, r, r * 0.9, 9, 0.1, rng)
        s.add(path(d, fill="#000", fill_opacity="0.2", transform="translate(1.5 2)"))
        s.add(path(d, fill=gr, stroke=LEAF_INK, stroke_opacity="0.35", stroke_width="0.6"))
    s.add(g(leaves(150, 50, 140, rng, 700, [pal[3], pal[2], pal[1], pal[0]], L=(2.2, 3.8)), opacity="0.7", clip_path=s.clip(outer)))
    return s.render()


def rect_d_(x, y, w, h):
    return f"M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}Z"


def fern_frond(cx, cy, a, L, rng, pairs=13):
    """Pinnate fern frond: curved rachis with tapering leaflets on both sides."""
    out = []
    pts = []
    curl = rng.uniform(-0.25, 0.25)
    for i in range(pairs + 1):
        t = i / pairs
        aa = a + curl * t * t
        pts.append((cx + math.cos(aa) * L * t, cy + math.sin(aa) * L * t))
    for i in range(1, pairs):
        t = i / pairs
        x, y = pts[i]
        aa = a + curl * t * t
        size = L * 0.26 * (1 - t) ** 0.7 * min(1, t * 4)
        for sgn in (-1, 1):
            out.append(leaf_d(x, y, size, aa + sgn * 1.05))
    return smooth(pts, close=False), "".join(out)


@asset("n-ferns", G, "nature", [1, 1], "Ferns", "Paprocie", tags=["fern", "plant", "forest", "paproć", "roślina"])
def ferns(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ellipse(52, 54, 36, 30, fill="#000", fill_opacity="0.2"))
    ribs, dark, light = [], [], []
    n = 9
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
        rib, lf = fern_frond(50, 50, a, rng.uniform(34, 44), rng)
        ribs.append(rib)
        (light if -(math.cos(a) + math.sin(a)) > -0.3 else dark).append(lf)
    s.add(path("".join(dark), fill="#000", fill_opacity="0.3", transform="translate(1.5 2)"))
    s.add(path("".join(light), fill="#000", fill_opacity="0.3", transform="translate(1.5 2)"))
    s.add(path("".join(dark), fill="#2f5a24", stroke="#163010", stroke_width="0.35"))
    s.add(path("".join(light), fill="#5f9a3a", stroke="#1e3a14", stroke_width="0.35"))
    s.add(path("".join(ribs), fill="none", stroke="#a8c86a", stroke_width="0.6", stroke_opacity="0.8"))
    # young fiddleheads in the middle
    for k in range(3):
        a = rng.uniform(0, 6.3)
        x, y = 50 + math.cos(a) * 4, 50 + math.sin(a) * 4
        s.add(path(f"M{f(x)} {f(y)}a2.2 2.2 0 1 1 2.2 2.2", fill="none", stroke="#8ab84a", stroke_width="1.4", stroke_linecap="round"))
    return s.render()


@asset("n-reeds", G, "nature", [1, 1], "Reeds & cattails", "Trzciny i pałki", tags=["reeds", "cattail", "water", "trzcina", "pałka", "woda"])
def reeds_asset(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(ellipse(52, 55, 32, 26, fill="#1a2a22", fill_opacity="0.3"))
    for x, y, sz in ((30, 36, 28), (66, 40, 30), (40, 66, 28), (72, 70, 24), (52, 50, 32)):
        s.add(reeds(x, y, sz, rng, n=18))
    return s.render()


@asset("n-flowers", G, "terrain", [1, 1], "Wildflowers", "Polne kwiaty", tags=["flowers", "meadow", "kwiaty", "łąka"])
def wildflowers(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    for _ in range(12):
        s.add(tuft(rng.uniform(18, 82), rng.uniform(18, 82), rng.uniform(14, 20), rng, n=26))
    cols = ["#f4f0e0", "#f4d23a", "#e05a6a", "#9a7ae0", "#f4a6c8", "#5a8ae0"]
    for _ in range(34):
        a, rr = rng.uniform(0, 6.3), 38 * math.sqrt(rng.random())
        s.add(flower_head(50 + math.cos(a) * rr, 50 + math.sin(a) * rr, rng.uniform(3, 4.6), rng.choice(cols), rng, petals=rng.choice([5, 6])))
    return s.render()


@asset("n-stump", G, "nature", [1, 1], "Tree stump", "Pniak", tags=["stump", "tree", "wood", "pniak", "pień"])
def stump(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    roots = []
    for k in range(6):
        branch_path(50, 50, 2 * math.pi * k / 6 + rng.uniform(-0.3, 0.3), rng.uniform(26, 36), 8, rng, 0, roots)
    s.add(draw_branches(roots, bark="#5a4030"))
    s.add(circle(53, 54, 25, fill="#000", fill_opacity="0.4"))
    s.add(circle(50, 50, 25, fill="#4a3424", stroke=INK, stroke_width="1.4"))
    bark = "".join(f"M{f(50 + math.cos(a) * 21)} {f(50 + math.sin(a) * 21)}L{f(50 + math.cos(a + 0.05) * 25)} {f(50 + math.sin(a + 0.05) * 25)}"
                   for a in [k * 0.3 for k in range(21)])
    s.add(path(bark, stroke="#2a1a10", stroke_width="1.2"))
    s.add(circle(50, 50, 20.5, fill=s.rg([(0, "#e0c494"), (0.6, "#c4a06a"), (1, "#8a6a42")], cx=0.42, cy=0.4, r=0.65), stroke="#5a3e22",
                 stroke_width="0.8"))
    s.add(path("".join(ellipse_ring(50 + rng.uniform(-0.6, 0.6), 50 + rng.uniform(-0.6, 0.6), r, r * rng.uniform(0.95, 1.0)) for r in range(3, 20, 2)),
               fill="none", stroke="#8a6a42", stroke_width="0.45", stroke_opacity="0.8"))
    s.add(path("M50 50l12 -8M50 50l-7 13", stroke="#3a2614", stroke_width="1", stroke_linecap="round"))
    s.add(path(blob(36, 60, 9, 6, 7, 0.4, rng), fill=MOSS[1], fill_opacity="0.8"))
    s.add(leaves(36, 60, 8, rng, 26, [MOSS[2], MOSS[0]], L=(0.8, 1.5)))
    # an axe left in the stump
    s.add(g([path("M62 40L84 18", stroke="#000", stroke_opacity="0.35", stroke_width="3.4", stroke_linecap="round", transform="translate(1.5 2)"),
             path("M62 40L84 18", stroke="#7a5232", stroke_width="3", stroke_linecap="round"),
             path("M58 36L66 44L70 38L62 30Z", fill="#8a8c96", stroke="#2a2a30", stroke_width="0.8"),
             path("M58 36L62 30", stroke="#e0e2ea", stroke_width="0.8")]))
    return s.render()


@asset("n-mossy-rock", G, "nature", [2, 2], "Mossy boulder", "Omszały głaz", tags=["rock", "boulder", "moss", "skała", "głaz", "mech"])
def mossy_rock(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(path(blob(100, 108, 84, 70, 12, 0.18, rng), fill="#2c271f", fill_opacity="0.2"))
    s.add(boulder(s, 96, 96, 72, 58, rng, base="#868278", moss=1.0, cracks=2, n=11))
    s.add(boulder(s, 160, 150, 20, 16, rng, moss=0.5, cracks=0))
    s.add(pebbles(s, 30, 140, 120, 40, 7, rng))
    for _ in range(6):
        a = rng.uniform(0, 6.3)
        s.add(tuft(100 + math.cos(a) * 76, 100 + math.sin(a) * 64, rng.uniform(8, 12), rng, n=12))
    s.add(ferns_small(s, 40, 152, rng))
    return s.render()


def ferns_small(s, cx, cy, rng):
    ribs, lf = [], []
    for k in range(6):
        a = 2 * math.pi * k / 6 + rng.uniform(-0.2, 0.2)
        rb, l_ = fern_frond(cx, cy, a, rng.uniform(14, 18), rng, pairs=9)
        ribs.append(rb)
        lf.append(l_)
    return g([path("".join(lf), fill="#000", fill_opacity="0.3", transform="translate(1 1.4)"),
              path("".join(lf), fill="#4f8a32", stroke="#1e3a14", stroke_width="0.3"),
              path("".join(ribs), fill="none", stroke="#a8c86a", stroke_width="0.5")])


@asset("n-stones", G, "terrain", [1, 1], "Scattered stones", "Rozrzucone kamienie", tags=["stones", "rocks", "pebbles", "kamienie", "otoczaki"])
def stones(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    for x, y, rx, ry in ((36, 40, 14, 11), (66, 56, 11, 9), (44, 70, 8, 6.5), (70, 28, 7, 6)):
        s.add(boulder(s, x, y, rx, ry, rng, moss=0.4 if rng.random() < 0.5 else 0, cracks=1, n=8))
    s.add(pebbles(s, 14, 14, 72, 72, 9, rng, rmin=1.2, rmax=2.6))
    s.add(tuft(56, 40, 8, rng, n=10))
    return s.render()


@asset("n-lily-pads", G, "terrain", [1, 1], "Lily pads", "Lilie wodne", tags=["water", "lily", "pond", "lilie", "staw", "woda"])
def lily_pads(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    for x, y, r, fl in ((34, 36, 13, True), (64, 44, 10, False), (46, 66, 11, False), (72, 72, 7, True), (22, 62, 6, False), (60, 20, 6, False)):
        s.add(circle(x, y, r * 1.5, fill="none", stroke="#d8eeea", stroke_width="0.5", stroke_opacity="0.35"))
        s.add(lily(s, x, y, r, rng, flower=fl))
    return s.render()


@asset("n-fallen-tree", G, "nature", [4, 1.2], "Fallen tree", "Powalone drzewo", tags=["tree", "log", "fallen", "drzewo", "kłoda", "powalone"])
def fallen_tree(seed):
    s = Svg(400, 120, seed)
    rng = s.rng
    cy = 60
    # root plate at the left (dirt clinging to the roots)
    rp = blob(34, cy, 28, 46, 12, 0.22, rng)
    s.add(shadow(rp, 5, 7, 0.45))
    s.add(path(rp, fill="#4a3624", stroke=INK, stroke_width="1.3"))
    s.add(speckle(s, 6, 14, 56, 92, 120, ["#2a1e14", "#7a6044", "#5a4a32"], rmin=0.4, rmax=1.3, op=0.7, clip=s.clip(rp)))
    rts = []
    for k in range(9):
        a = math.pi * 0.5 + math.pi * k / 8 + rng.uniform(-0.1, 0.1)
        branch_path(36, cy, a, rng.uniform(26, 40), 4.5, rng, 0, rts)
    s.add(draw_branches(rts, bark="#5a4030", sh=(2, 3)))
    # trunk
    x0, x1, r = 44, 330, 22
    body = f"M{x0} {cy - r}C{x0 + 90} {cy - r - 2} {x1 - 90} {cy - r + 4} {x1} {cy - r + 6}L{x1} {cy + r - 6}C{x1 - 90} {cy + r - 3} {x0 + 90} {cy + r + 1} {x0} {cy + r}Z"
    s.add(shadow(body, 5, 8, 0.45, soft=3))
    s.add(path(body, fill=s.lg([(0, "#8a6a4a"), (0.35, "#6e5036"), (0.75, "#4a3424"), (1, "#2a1e16")], 0, 0, 0, 1), stroke=INK, stroke_width="1.4"))
    rid = []
    for i in range(18):
        y = cy - r + 3 + i * (2 * r - 6) / 17 + rng.uniform(-0.6, 0.6)
        xa, xb = x0 + rng.uniform(4, 60), x1 - rng.uniform(4, 60)
        rid.append(smooth([(xa + (xb - xa) * t / 8, y + rng.uniform(-0.9, 0.9)) for t in range(9)], close=False))
    s.add(path("".join(rid), fill="none", stroke="#24180e", stroke_width="0.8", stroke_opacity="0.6", stroke_linecap="round"))
    s.add(path("".join(rid[:6]), fill="none", stroke="#c2a27a", stroke_width="0.5", stroke_opacity="0.4", transform="translate(0 -0.8)"))
    # broken crown branches at the right
    br = []
    for a in (-0.6, -0.25, 0.1, 0.45, 0.8):
        branch_path(x1 - 6, cy + a * 10, a, rng.uniform(40, 60), 6, rng, 1, br)
    s.add(draw_branches(br, sh=(3, 5)))
    s.add(leaves(370, cy, 30, rng, 70, ["#6b4a28", "#8a6232", "#4f6a2a", "#6a8a34"], L=(2.5, 4.5)))
    # moss + mushrooms on the trunk
    ms = "".join(blob(rng.uniform(80, 300), cy - r * 0.45 + rng.uniform(-3, 3), rng.uniform(10, 20), rng.uniform(3, 5), 7, 0.35, rng) for _ in range(5))
    s.add(path(ms, fill=MOSS[1], fill_opacity="0.9"))
    s.add(leaves(190, cy - r * 0.5, 120, rng, 120, [MOSS[2], MOSS[0], "#a4c05a"], L=(0.8, 1.6)))
    for x in (150, 160, 240):
        s.add(ellipse(x, cy + r - 4, 5, 3, fill="#d8b48a", stroke="#6a4a2a", stroke_width="0.6"))
    return s.render()


@asset("n-fairy-ring", G, "terrain", [2, 2], "Fairy ring", "Czarci krąg", tags=["mushrooms", "ring", "magic", "grzyby", "krąg", "magia"])
def fairy_ring(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(circle(100, 100, 70, fill="none", stroke="#2a4a1a", stroke_width="22", stroke_opacity="0.35"))
    s.add(circle(100, 100, 70, fill="none", stroke="#7aa848", stroke_width="5", stroke_opacity="0.3"))
    s.add(circle(100, 100, 60, fill="#d8f0a0", fill_opacity="0.06"))
    n = 26
    caps = []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.06, 0.06)
        rr = 70 + rng.uniform(-6, 6)
        caps.append((100 + math.cos(a) * rr, 100 + math.sin(a) * rr, rng.uniform(4, 7.5)))
    caps.sort(key=lambda c: c[1])
    for x, y, r in caps:
        col = rng.choice(["#e8dcc0", "#d8c49a", "#f0e6d0"])
        s.add(ellipse(x + r * 0.25, y + r * 0.35, r, r * 0.9, fill="#000", fill_opacity="0.35"))
        s.add(circle(x, y, r, fill=s.rg([(0, "#fffaf0"), (0.6, col), (1, shade(col, -0.3))], cx=0.36, cy=0.32, r=0.75), stroke="#5a4a30",
                     stroke_width="0.6"))
        s.add(circle(x, y, r * 0.25, fill=shade(col, -0.25)))
    sp = "".join(circle_d(100 + math.cos(a) * rr, 100 + math.sin(a) * rr, rng.uniform(0.6, 1.4))
                 for a, rr in ((rng.uniform(0, 6.3), rng.uniform(20, 80)) for _ in range(30)))
    s.add(path(sp, fill="#f6ffd0", fill_opacity="0.9"))
    for _ in range(8):
        a = rng.uniform(0, 6.3)
        s.add(tuft(100 + math.cos(a) * 84, 100 + math.sin(a) * 84, rng.uniform(7, 10), rng, n=10))
    return s.render()


@asset("n-leaf-pile", G, "terrain", [1, 1], "Leaf pile", "Sterta liści", tags=["leaves", "autumn", "liście", "jesień"])
def leaf_pile(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(blob(50, 54, 38, 30, 10, 0.2, rng), fill="#000", fill_opacity="0.25"))
    cols = ["#c4671c", "#8a3d10", "#efb04a", "#a84a14", "#d89030", "#6a4a20", "#b8a03a"]
    for k in range(4):
        s.add(leaves(50 - k, 52 - k, 34 - k * 6, rng, 120 - k * 20, cols, L=(4, 7.5)))
    s.add(path("M30 30l10 6M66 70l8 4", stroke="#3a2614", stroke_width="1.2", stroke_linecap="round"))
    return s.render()
