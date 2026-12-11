"""Woodland group (w-), part 1: tree variants (green, dark, spring, red/gold/copper autumn, blossom, fruit,
fey, frost, bare, snowy, dying, dead, burnt, ancient, sapling, conifers, palm), bushes and ground cover."""
import math

from clib import INK, LEAF_INK, blades_d, canopy, conifer, leaf_d, leaves, lerp, tuft, water
from lib import P, Svg, blob, circle, circle_d, ellipse, ellipse_d, f, f2, g, mix, path, rect, shade, shadow, smooth, speckle, vary
from nature import branch_path, draw_branches
from reg import asset
from wilds import ferns_small, flower_head
from wlib import G, draw_skel, dry_tuft, grow, litter, motes, snow_patch, trunk_top, twigs

# crown palettes: dark, mid, light, highlight
SUMMER = ("#1e3d12", "#356b1f", "#5c9e2e", "#a6d45a")
FOREST = ("#0d2410", "#1b4220", "#2d6632", "#6a9a56")
SPRING = ("#2d4a12", "#4f7e1c", "#86b832", "#d2ec80")
MAPLE = ("#4a0e0a", "#8a1c12", "#c8361c", "#f48a4a")
GOLDEN = ("#5a3e08", "#9a7212", "#d6ac2a", "#f8e47c")
COPPER = ("#4a2208", "#8a4412", "#c26a22", "#eca25a")
BLOSSOM = ("#6a2a48", "#b0587e", "#e892b6", "#fcd8e8")
WBLOSSOM = ("#3e5530", "#86987a", "#dadfcc", "#ffffff")
FEY = ("#22103c", "#4a2a7a", "#8658c2", "#d4acf6")
FROST = ("#18323e", "#386274", "#78a6b6", "#dcf2f6")
APPLE = ("#1c3a12", "#31621e", "#55922e", "#9cc856")
DYING = ("#3a2e10", "#6a5a1e", "#9a8a34", "#cebe5e")


def leafy(seed, pal, r=78, lobes=13, flowers=None, fruit=None, nb=5, lit=None, detail=1.0, size=200, ground=None):
    s = Svg(size, size, seed)
    rng = s.rng
    c = size / 2
    if ground:
        s.add(ground(s, rng, c))
    if lit:
        s.add(litter(c + 3, c + 4, r * 1.14, rng, int(r * 0.9), lit, ring=(0.78, 1.0)))
    sk = []
    for k in range(nb):
        branch_path(c, c, 2 * math.pi * k / nb + rng.uniform(-0.3, 0.3), r * 0.78, r * 0.065, rng, 1, sk)
    s.add(draw_branches(sk))
    s.add(canopy(s, c - 3, c - 3, r, rng, pal=pal, lobes=lobes, flowers=flowers, fruit=fruit, detail=detail))
    return s


def tree_asset(aid, en, pl, tags, pal, **kw):
    @asset(aid, G, "nature", [2, 2], en, pl, tags=["tree", "drzewo"] + tags)
    def fn(seed):
        return leafy(seed, pal, **kw).render()
    return fn


tree_asset("w-tree-summer", "Summer tree", "Letnie drzewo", ["summer", "green", "lato", "zielone"], SUMMER, lobes=14)
tree_asset("w-tree-forest", "Dark forest tree", "Ciemne drzewo leśne", ["forest", "dark", "las", "ciemne"], FOREST, r=80, lobes=15, detail=1.1)
tree_asset("w-tree-spring", "Spring tree", "Wiosenne drzewo", ["spring", "young", "wiosna", "młode"], SPRING, r=72, lobes=12, detail=1.2)
tree_asset("w-tree-maple", "Red maple", "Czerwony klon", ["autumn", "red", "maple", "jesień", "klon", "czerwone"], MAPLE, lobes=13,
           lit=["#c8361c", "#8a1c12", "#f48a4a", "#a8281a"])
tree_asset("w-tree-golden", "Golden autumn tree", "Złote jesienne drzewo", ["autumn", "yellow", "gold", "jesień", "żółte", "złote"], GOLDEN,
           lobes=14, lit=["#d6ac2a", "#f8e47c", "#9a7212", "#e8c440"])
tree_asset("w-tree-copper", "Copper beech", "Miedziany buk", ["autumn", "orange", "beech", "jesień", "pomarańczowe", "buk"], COPPER, r=80,
           lobes=15, lit=["#c26a22", "#8a4412", "#eca25a"])
tree_asset("w-tree-blossom", "Cherry blossom", "Kwitnąca wiśnia", ["blossom", "pink", "cherry", "spring", "kwiaty", "różowe", "wiśnia"], BLOSSOM,
           r=76, lobes=14, flowers="#fff2f8", lit=["#f8c4d8", "#fbe0ec", "#e892b6"])
tree_asset("w-tree-blossom-white", "White blossom tree", "Drzewo w białym kwiecie", ["blossom", "white", "spring", "kwiaty", "białe"], WBLOSSOM,
           r=76, lobes=13, flowers="#f6dce6", lit=["#ffffff", "#f2f0e6", "#e6e2d0"])
tree_asset("w-tree-apple", "Apple tree", "Jabłoń", ["fruit", "apple", "orchard", "owoce", "jabłko", "sad"], APPLE, r=72, lobes=12,
           fruit="#c8281e", detail=1.1)
tree_asset("w-tree-fey", "Feywild tree", "Drzewo z Krainy Fey", ["fey", "magic", "purple", "feywild", "magia", "fioletowe"], FEY, r=78, lobes=14,
           flowers="#f4e4ff", lit=["#8658c2", "#4a2a7a", "#d4acf6"])
tree_asset("w-tree-frost", "Frost-silver tree", "Szronione srebrne drzewo", ["frost", "winter", "silver", "blue", "szron", "zima", "srebrne"],
           FROST, r=76, lobes=14, flowers="#ffffff", lit=["#dcf2f6", "#ffffff", "#b8d8e2"])


@asset("w-tree-fey-glow", G, "nature", [2, 2], "Glowing fey tree", "Świecące drzewo fey",
       tags=["tree", "fey", "magic", "glow", "drzewo", "magia", "świecące"])
def fey_glow(seed):
    s = leafy(seed, FEY, r=74, lobes=13, flowers="#fbeaff")
    s.add(motes(s, 98, 98, 90, s.rng, 26, col="#d8a8ff"))
    return s.render()


# ------------------------------------------------------------------ leafless and failing trees

def bare(seed, bark, depth=3, n=6, L=42, w=9, twig_col="#3a2a1e", snow=False, lit=None, ground=None, hollow=False, prob=1.0, size=200):
    s = Svg(size, size, seed)
    rng = s.rng
    c = size / 2
    if ground:
        s.add(ground(s, rng, c))
    if lit:
        s.add(litter(c + 2, c + 3, L * 2.1, rng, int(L * 2.2), lit, ring=(0.2, 1.0)))
    sk, tips = [], []
    for k in range(n):
        grow(c, c, 2 * math.pi * k / n + rng.uniform(-0.3, 0.3), L * rng.uniform(0.9, 1.1), w, depth, rng, sk, tips)
    s.add(twigs(tips, rng, color=twig_col, prob=prob, snow=snow))
    s.add(draw_skel(sk, bark=bark, snow=snow))
    s.add(trunk_top(s, c, c, w * 0.95, bark, rng, rings=False, hollow=hollow))
    return s, rng, tips


@asset("w-tree-bare", G, "nature", [2, 2], "Bare tree", "Bezlistne drzewo", tags=["tree", "bare", "winter", "leafless", "drzewo", "nagie", "zima"])
def tree_bare(seed):
    s, rng, _ = bare(seed, "#5e4a3a", lit=["#6b4a28", "#8a6232", "#4a3520", "#7a5a30"])
    return s.render()


@asset("w-tree-bare-snowy", G, "nature", [2, 2], "Snowy bare tree", "Ośnieżone bezlistne drzewo",
       tags=["tree", "bare", "snow", "winter", "drzewo", "śnieg", "zima"])
def tree_bare_snowy(seed):
    def ground(s, rng, c):
        return g([snow_patch(s, c + 4, c + 6, 46, 40, rng, n=12, op=0.75), snow_patch(s, c - 52, c + 44, 18, 10, rng, op=0.7),
                  snow_patch(s, c + 56, c - 30, 14, 8, rng, op=0.7)])
    s, rng, _ = bare(seed, "#4e3e32", snow=True, ground=ground)
    return s.render()


@asset("w-tree-dying", G, "nature", [2, 2], "Dying tree", "Usychające drzewo", tags=["tree", "dying", "sick", "blight", "drzewo", "usychające", "zaraza"])
def tree_dying(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(litter(102, 104, 92, rng, 110, ["#8a6a28", "#6a4a20", "#b09a40", "#5a4a24", "#a07a30"], ring=(0.3, 1.0)))
    for _ in range(5):
        a = rng.uniform(0, 6.3)
        s.add(dry_tuft(100 + math.cos(a) * 84, 100 + math.sin(a) * 78, rng.uniform(8, 11), rng))
    sk, tips = [], []
    for k in range(6):
        grow(100, 100, 2 * math.pi * k / 6 + rng.uniform(-0.3, 0.3), rng.uniform(40, 46), 8, 2, rng, sk, tips)
    s.add(twigs(tips, rng, color="#4a3a2a", prob=0.6))
    s.add(draw_skel(sk, bark="#5a4636"))
    # surviving leaf clusters, browning toward the tips
    grs = [s.rg([(0, DYING[3]), (0.4, DYING[2]), (1, DYING[1])], cx=0.36, cy=0.32, r=0.75),
           s.rg([(0, "#a8b45a"), (0.45, "#6e7e2e"), (1, "#45521c")], cx=0.36, cy=0.32, r=0.75),
           s.rg([(0, "#d8a04a"), (0.45, "#a06a24"), (1, "#6a4012")], cx=0.36, cy=0.32, r=0.75)]
    cl = []
    for x, y, a, L in tips:
        if rng.random() < 0.7:
            d = math.hypot(x - 100, y - 100)
            cl.append((x - math.cos(a) * 5, y - math.sin(a) * 5, rng.uniform(10, 16), grs[1] if d < 50 and rng.random() < 0.6 else rng.choice([grs[0], grs[2]])))
    cl.sort(key=lambda c: -(c[0] + c[1]))
    for x, y, r, gr in cl:
        d = blob(x, y, r, r * 0.85, 9, 0.22, rng, rot=rng.uniform(0, 6.3))
        s.add(path(d, fill="#000", fill_opacity="0.3", transform="translate(2.5 3.2)"))
        s.add(path(d, fill=gr, stroke=LEAF_INK, stroke_opacity="0.5", stroke_width="0.6"))
        s.add(g(leaves(x, y, r * 0.95, rng, int(r * 3.2), ["#e0cc6a", "#a08a34", "#7a5a20", "#c09040"], L=(1.6, 3)), opacity="0.8"))
    # broken limb hanging off one side
    s.add(path("M128 70l14 -6", stroke="#3a2a1e", stroke_width="2.4", stroke_linecap="round"))
    s.add(trunk_top(s, 100, 100, 7.5, "#5a4636", rng, rings=False))
    return s.render()


@asset("w-tree-dead", G, "nature", [2, 2], "Dead grey tree", "Martwe szare drzewo",
       tags=["tree", "dead", "grey", "bleached", "drzewo", "martwe", "suche"])
def tree_dead(seed):
    def ground(s, rng, c):
        out = [path(blob(c + 4, c + 6, 58, 50, 11, 0.2, rng), fill="#6a5a3e", fill_opacity="0.3")]
        for _ in range(7):
            a = rng.uniform(0, 6.3)
            out.append(dry_tuft(c + math.cos(a) * 62, c + math.sin(a) * 56, rng.uniform(8, 12), rng))
        return g(out)
    s, rng, tips = bare(seed, "#8e877a", depth=2, n=5, L=50, w=10, twig_col="#6a6458", ground=ground, hollow=True, prob=0.35)
    # snapped branch ends (pale splinters) and bracket fungus on the trunk
    for x, y, a, L in tips[::3]:
        s.add(path(f"M{f(x)} {f(y)}l{f(math.cos(a + 0.5) * 2.5)} {f(math.sin(a + 0.5) * 2.5)}M{f(x)} {f(y)}l{f(math.cos(a - 0.4) * 3)} {f(math.sin(a - 0.4) * 3)}",
                   stroke="#e4dccb", stroke_width="0.8", stroke_linecap="round"))
    for a in (0.6, 2.4):
        x, y = 100 + math.cos(a) * 10, 100 + math.sin(a) * 10
        d = f"M{f(x - math.sin(a) * 5)} {f(y + math.cos(a) * 5)}A5 4.2 0 0 1 {f(x + math.sin(a) * 5)} {f(y - math.cos(a) * 5)}Z"
        s.add(path(d, fill="#000", fill_opacity="0.3", transform="translate(1 1.3)"))
        s.add(path(d, fill=s.lg([(0, "#e8d4a8"), (1, "#a07a48")], 0, 0, 1, 1), stroke="#4a3420", stroke_width="0.6"))
    # crack running down the trunk
    s.add(path("M96 96l-3 4l2 3l-2 4", stroke="#3a3428", stroke_width="0.9", fill="none"))
    return s.render()


@asset("w-tree-burnt", G, "nature", [2, 2], "Burnt tree", "Spalone drzewo", tags=["tree", "burnt", "charred", "fire", "drzewo", "spalone", "pożar"])
def tree_burnt(seed):
    def ground(s, rng, c):
        d = blob(c + 3, c + 4, 80, 72, 13, 0.22, rng)
        out = [path(d, fill=s.rg([(0, "#2a2622"), (0.6, "#4a4440", 0.85), (1, "#6a6460", 0)], cx=0.5, cy=0.5, r=0.5))]
        out.append(speckle(s, c - 80, c - 72, 160, 150, 260, ["#111", "#8a8680", "#5a5450", "#c8c0b8"], rmin=0.3, rmax=1.3, op=0.6, clip=s.clip(d)))
        # last embers
        gl = s.rg([(0, "#ffd36b", 0.9), (0.4, "#ff6a1a", 0.5), (1, "#ff3a00", 0)])
        for _ in range(9):
            a, rr = rng.uniform(0, 6.3), rng.uniform(10, 60)
            out.append(circle(c + math.cos(a) * rr, c + math.sin(a) * rr, rng.uniform(1.6, 3.2), fill=gl))
        return g(out)
    s, rng, tips = bare(seed, "#2c2522", depth=2, n=6, L=46, w=9, twig_col="#1a1614", ground=ground, prob=0.3)
    # glowing cracks on the charred trunk top
    s.add(path("M96 98l3 2l-1 3l4 2M101 95l3 -2", stroke="#ff7a22", stroke_width="0.9", fill="none", stroke_linecap="round"))
    s.add(path("M96 98l3 2l-1 3l4 2M101 95l3 -2", stroke="#ffd36b", stroke_width="0.35", fill="none", stroke_linecap="round"))
    return s.render()


@asset("w-tree-ancient", G, "nature", [3, 3], "Ancient tree", "Prastare drzewo", tags=["tree", "ancient", "giant", "old", "drzewo", "prastare", "olbrzymie"])
def tree_ancient(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    c = 150
    s.add(litter(c + 4, c + 6, 142, rng, 140, ["#4a3a1e", "#6a5228", "#3a5a22", "#5a7a2e"], ring=(0.7, 1.0)))
    # huge buttress roots that reach past the crown
    roots = []
    for k in range(9):
        a = 2 * math.pi * k / 9 + rng.uniform(-0.15, 0.15)
        branch_path(c, c, a, rng.uniform(100, 112), 16, rng, 1, roots)
    s.add(draw_branches(roots, bark="#5a4434", sh=(5, 6)))
    for d, w in roots:
        if w > 9:
            s.add(path(d, stroke="#7a9a3a", stroke_width=f2(w * 0.35), stroke_opacity="0.45", fill="none", stroke_linecap="round",
                       stroke_dasharray="6 9", transform="translate(-1 -1.5)"))
    s.add(canopy(s, c - 4, c - 4, 116, rng, pal=FOREST, lobes=19, detail=0.85))
    # hanging moss strands at the crown edge
    st = []
    for _ in range(40):
        a = rng.uniform(0, 6.3)
        x, y = c - 4 + math.cos(a) * 108, c - 4 + math.sin(a) * 108
        L = rng.uniform(6, 12)
        st.append(f"M{f(x)} {f(y)}q{f(math.cos(a) * L * 0.5 + 2)} {f(math.sin(a) * L * 0.5)} {f(math.cos(a) * L)} {f(math.sin(a) * L)}")
    s.add(path("".join(st), stroke="#8a9a5a", stroke_width="1.1", fill="none", stroke_linecap="round", stroke_opacity="0.75"))
    return s.render()


@asset("w-sapling", G, "nature", [1, 1], "Sapling", "Sadzonka", tags=["tree", "young", "sapling", "small", "drzewo", "młode", "sadzonka"])
def sapling(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    md = blob(50, 52, 22, 20, 9, 0.15, rng)
    s.add(path(md, fill="#3a2a1a", fill_opacity="0.75"))
    s.add(speckle(s, 26, 30, 50, 46, 60, ["#5a4028", "#1e140c", "#7a5a38"], rmin=0.4, rmax=1.1, op=0.8, clip=s.clip(md)))
    # support stake with a rope tie
    s.add(canopy(s, 46, 45, 25, rng, pal=SPRING, lobes=9, detail=1.8))
    s.add(rect(74.5, 72.5, 6, 6, fill="#000", fill_opacity="0.35"))
    s.add(path("M50 50Q64 60 73 72", stroke="#d8c48a", stroke_width="1.2", fill="none"))
    s.add(rect(72, 70, 6, 6, fill="#9a7a52", stroke=INK, stroke_width="0.8"))
    s.add(path("M73 71l4 4M75 70.5v5", stroke="#6a4a2a", stroke_width="0.5"))
    return s.render()


# ------------------------------------------------------------------ conifers & palm

def conifer_asset(aid, en, pl, tags, pal, r=84, size=200, tiers=5, fronds=15, extra=None):
    @asset(aid, G, "nature", [size // 100, size // 100], en, pl, tags=["tree", "drzewo"] + tags)
    def fn(seed):
        s = Svg(size, size, seed)
        c = size * 0.48
        if extra:
            s.add(extra(s, s.rng, c, r))
        s.add(conifer(s, c, c, r, s.rng, pal=pal, tiers=tiers, fronds=fronds))
        return s.render()
    return fn


def needles_ring(s, rng, c, r):
    d = []
    for _ in range(160):
        a, rr = rng.uniform(0, 6.3), r * rng.uniform(0.85, 1.12)
        x, y = c + 4 + math.cos(a) * rr, c + 5 + math.sin(a) * rr
        b = rng.uniform(0, 6.3)
        d.append(f"M{f(x)} {f(y)}l{f(math.cos(b) * 3)} {f(math.sin(b) * 3)}")
    out = [path("".join(d), stroke="#9a6a32", stroke_width="0.6", stroke_opacity="0.8")]
    # a few dead grey branches poking out of the crown
    for _ in range(5):
        a = rng.uniform(0, 6.3)
        x0, y0 = c + math.cos(a) * r * 0.7, c + math.sin(a) * r * 0.7
        x1, y1 = c + math.cos(a) * r * 1.08, c + math.sin(a) * r * 1.08
        out.append(path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}l{f(math.cos(a + 0.6) * 5)} {f(math.sin(a + 0.6) * 5)}M{f((x0 + x1) / 2)} {f((y0 + y1) / 2)}l{f(math.cos(a - 0.7) * 6)} {f(math.sin(a - 0.7) * 6)}",
                        stroke="#6a6052", stroke_width="1.3", fill="none", stroke_linecap="round"))
    return g(out)


conifer_asset("w-pine-dark", "Dark pine", "Ciemna sosna", ["pine", "conifer", "dark", "sosna", "iglaste", "ciemne"],
              ("#0c2216", "#1a4228", "#2e6a40", "#6e9e70"), tiers=6, fronds=16)
conifer_asset("w-pine-dying", "Dying pine", "Usychająca sosna", ["pine", "dying", "brown", "sosna", "usychająca", "brązowa"],
              ("#2e2210", "#5a4418", "#8a6a2a", "#c8a056"), tiers=5, fronds=13, extra=needles_ring)
conifer_asset("w-spruce-blue", "Blue spruce", "Świerk srebrny", ["spruce", "blue", "conifer", "świerk", "niebieski", "iglaste"],
              ("#14303a", "#285464", "#4a8292", "#a8d0d8"), tiers=6, fronds=17)
conifer_asset("w-larch-golden", "Golden larch", "Złoty modrzew", ["larch", "autumn", "gold", "modrzew", "jesień", "złoty"],
              ("#4a3208", "#8a6214", "#c69c2a", "#f4da72"), tiers=5, fronds=15,
              extra=lambda s, rng, c, r: litter(c + 4, c + 5, r * 1.12, rng, 90, ["#c69c2a", "#f4da72", "#8a6214"], L=(1.5, 3), ring=(0.8, 1.0)))
conifer_asset("w-pine-young", "Young pine", "Młoda sosna", ["pine", "young", "small", "sosna", "młoda", "mała"],
              ("#173822", "#2a5e36", "#47904e", "#9acc84"), r=40, size=100, tiers=4, fronds=11)


@asset("w-palm", G, "nature", [2, 2], "Palm tree", "Palma", tags=["tree", "palm", "tropical", "beach", "drzewo", "palma", "tropiki", "plaża"])
def palm(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    cx, cy = 92, 90
    bx, by = 128, 132
    # leaning ringed trunk (seen slightly from above, base toward the bottom-right) and its long shadow
    s.add(path(f"M{bx + 10} {by + 12}L{cx + 40} {cy + 52}", stroke="#000", stroke_opacity="0.25", stroke_width="9", stroke_linecap="round"))
    s.add(path(f"M{bx} {by}L{cx} {cy}", stroke=INK, stroke_width="11", stroke_linecap="round"))
    s.add(path(f"M{bx} {by}L{cx} {cy}", stroke=s.lg([(0, "#a8865a"), (1, "#6a5032")], bx - 4, by - 4, bx + 4, by + 4, user=True), stroke_width="9",
               stroke_linecap="round"))
    rings = "".join(f"M{f(lerp(bx, cx, t) - 3.4)} {f(lerp(by, cy, t) + 3.4)}l6.8 -6.8" for t in [k / 10 for k in range(1, 10)])
    s.add(path(rings, stroke="#4a3420", stroke_width="0.9"))
    # fronds: arched midribs with long narrow leaflets, lower layer darker
    fr = []
    n = 10
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.15, 0.15)
        fr.append((a, rng.uniform(70, 86), i % 2))
    shadow_d = []
    for layer in (0, 1):
        for a, L, lay in fr:
            if lay != layer:
                continue
            curl = rng.uniform(-0.25, 0.25)
            pts = [(cx + math.cos(a + curl * t * t) * L * t, cy + math.sin(a + curl * t * t) * L * t) for t in [k / 14 for k in range(15)]]
            lf = []
            for k in range(2, 14):
                t = k / 14
                x, y = pts[k]
                aa = a + curl * t * t
                size = 20 * math.sin(math.pi * min(1, t * 1.15)) + 4
                for sgn in (-1, 1):
                    lf.append(leaf_d(x, y, size * rng.uniform(0.85, 1.05), aa + sgn * 0.75 + rng.uniform(-0.1, 0.1)))
            d = "".join(lf)
            shadow_d.append(d)
            lit = -(math.cos(a) + math.sin(a)) * 0.7
            col = mix("#2a5a1e", "#7ab040", 0.35 + 0.3 * lit + 0.25 * layer)
            s.add(path(d, fill="#000", fill_opacity="0.28", transform="translate(5 6)"))
            s.add(path(d, fill=col, stroke=LEAF_INK, stroke_width="0.35"))
            s.add(path(smooth(pts, close=False), stroke=shade(col, 0.25), stroke_width="1.2", fill="none", stroke_linecap="round"))
    for k in range(4):
        a = k * 1.6 + 0.4
        x, y = cx + math.cos(a) * 5, cy + math.sin(a) * 5
        s.add(circle(x + 1, y + 1.4, 4.2, fill="#000", fill_opacity="0.35"))
        s.add(circle(x, y, 4.2, fill=s.rg([(0, "#a0a050"), (0.6, "#6a6a2a"), (1, "#3a3a14")], cx=0.35, cy=0.3, r=0.75), stroke=INK, stroke_width="0.6"))
    s.add(circle(cx, cy, 3.2, fill="#a8c860", stroke=LEAF_INK, stroke_width="0.5"))
    return s.render()


# ------------------------------------------------------------------ bushes

def bush_asset(aid, en, pl, tags, pal, **kw):
    @asset(aid, G, "nature", [1, 1], en, pl, tags=["bush", "krzak"] + tags)
    def fn(seed):
        s = Svg(100, 100, seed)
        o = dict(lobes=10, detail=1.4)
        o.update(kw)
        s.add(canopy(s, 48, 48, 41, s.rng, pal=pal, **o))
        return s.render()
    return fn


bush_asset("w-bush-green", "Green bush", "Zielony krzak", ["green", "zielony"], ("#1f4014", "#386e22", "#62a234", "#b0da64"))
bush_asset("w-bush-dark", "Evergreen shrub", "Zimozielony krzew", ["evergreen", "dark", "boxwood", "zimozielony", "bukszpan"],
           ("#0c2010", "#1a3c1e", "#2c5e30", "#5e8e56"), lobes=12, detail=1.8)
bush_asset("w-bush-red", "Autumn bush", "Jesienny krzak", ["autumn", "red", "jesień", "czerwony"], ("#4a0c10", "#8a1a1a", "#c83a22", "#f4904a"))
bush_asset("w-bush-gorse", "Gorse", "Janowiec", ["yellow", "flowers", "gorse", "żółty", "kwiaty"], ("#14301a", "#24502a", "#3c7438", "#76a05a"),
           flowers="#f6d22a", lobes=11, detail=1.7)
bush_asset("w-bush-white", "White-flowered bush", "Krzew o białych kwiatach", ["flowers", "white", "kwiaty", "białe"],
           ("#1e3a18", "#33602a", "#579040", "#9cc46a"), flowers="#fbfbf2", detail=1.2)


@asset("w-bush-lavender", G, "nature", [1, 1], "Lavender", "Lawenda", tags=["bush", "lavender", "purple", "flowers", "krzak", "lawenda", "fioletowy"])
def lavender(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(canopy(s, 48, 48, 38, rng, pal=("#2e3e32", "#4e6250", "#7e9680", "#b4c4b0"), lobes=11, detail=1.2))
    # flower spikes radiating out of the mound: little purple ovals, brighter on the lit side
    cols = {"#5a3a98": [], "#7a56bc": [], "#9e7ad8": [], "#c8aaf0": []}
    ks = list(cols)
    for _ in range(70):
        a, rr = rng.uniform(0, 6.3), 38 * math.sqrt(rng.uniform(0.05, 0.95))
        x, y = 48 + math.cos(a) * rr, 48 + math.sin(a) * rr
        lit = -(math.cos(a) + math.sin(a)) * 0.7 * rr / 38 + rng.uniform(-0.6, 0.6)
        idx = 3 if lit > 0.5 else 2 if lit > 0 else 1 if lit > -0.5 else 0
        for k in range(4):
            px, py = x + math.cos(a) * k * 1.6, y + math.sin(a) * k * 1.6
            cols[ks[idx]].append(ellipse_d(px, py, 1.3 - k * 0.15, 0.9))
    for c, ds in cols.items():
        s.add(path("".join(ds), fill=c, stroke=shade(c, -0.3), stroke_width="0.2"))
    return s.render()


@asset("w-bush-dry", G, "nature", [1, 1], "Dry bush", "Suchy krzak", tags=["bush", "dry", "dead", "tumbleweed", "krzak", "suchy", "martwy"])
def bush_dry(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(blob(51, 53, 36, 32, 10, 0.2, rng), fill="#5a4a2a", fill_opacity="0.25"))
    for _ in range(4):
        a = rng.uniform(0, 6.3)
        s.add(dry_tuft(50 + math.cos(a) * 30, 50 + math.sin(a) * 28, rng.uniform(8, 11), rng))
    sk, tips = [], []
    for k in range(7):
        grow(50, 50, 2 * math.pi * k / 7 + rng.uniform(-0.3, 0.3), rng.uniform(19, 23), 2.8, 2, rng, sk, tips, wob=0.4)
    s.add(twigs(tips, rng, color="#5a4632", n=(2, 3), w=0.55))
    s.add(draw_skel(sk, bark="#7a6248", sh=(2, 3)))
    s.add(leaves(50, 50, 34, rng, 26, ["#8a6a2a", "#a08040", "#6a4a20"], L=(1.6, 2.8)))
    return s.render()


@asset("w-bush-snowy", G, "nature", [1, 1], "Snowy bush", "Ośnieżony krzak", tags=["bush", "snow", "winter", "krzak", "śnieg", "zima"])
def bush_snowy(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(snow_patch(s, 52, 54, 42, 38, rng, op=0.7))
    s.add(canopy(s, 48, 48, 38, rng, pal=("#132a1a", "#21422a", "#376040", "#6e9478"), lobes=10, detail=1.2))
    caps = "".join(blob(48 + math.cos(a) * rr - 4, 48 + math.sin(a) * rr - 4, rng.uniform(5, 9), rng.uniform(3.5, 6), 8, 0.3, rng, rot=a)
                   for a, rr in ((rng.uniform(0, 6.3), 30 * math.sqrt(rng.uniform(0, 0.9))) for _ in range(11)))
    s.add(path(caps, fill="#a8bccb", transform="translate(1 1.3)"))
    s.add(path(caps, fill=s.rg([(0, "#ffffff"), (1, "#dfe9f0")], cx=0.35, cy=0.3, r=0.8)))
    return s.render()


@asset("w-bramble", G, "nature", [2, 1], "Bramble", "Jeżyny", tags=["bush", "bramble", "blackberry", "thorns", "krzak", "jeżyny", "ciernie"])
def bramble(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    s.add(path(blob(102, 54, 92, 42, 14, 0.14, rng), fill="#000", fill_opacity="0.22"))
    canes = []
    for _ in range(14):
        x0, y0 = rng.uniform(25, 175), rng.uniform(25, 75)
        a = rng.uniform(0, 6.3)
        L = rng.uniform(40, 70)
        pts = []
        for k in range(6):
            a += rng.uniform(-0.35, 0.35)
            pts.append((x0, y0))
            x0 += math.cos(a) * L / 5
            y0 += math.sin(a) * L / 5
        pts = [(min(196, max(4, x)), min(96, max(4, y))) for x, y in pts]
        canes.append(pts)

    def draw_canes(cs):
        ds = "".join(smooth(p, close=False) for p in cs)
        th = []
        for p in cs:
            for i in range(len(p) - 1):
                (x0, y0), (x1, y1) = p[i], p[i + 1]
                a = math.atan2(y1 - y0, x1 - x0)
                for t in (0.3, 0.75):
                    x, y = lerp(x0, x1, t), lerp(y0, y1, t)
                    sg = 1 if (i + t > 0.5) else -1
                    nx, ny = -math.sin(a) * sg, math.cos(a) * sg
                    th.append(P([(x - math.cos(a) * 0.8, y - math.sin(a) * 0.8), (x + nx * 2.2 - math.cos(a) * 1.2, y + ny * 2.2 - math.sin(a) * 1.2),
                                 (x + math.cos(a) * 0.8, y + math.sin(a) * 0.8)]))
        return g([path(ds, stroke="#000", stroke_opacity="0.3", stroke_width="2.6", fill="none", transform="translate(1.5 2)"),
                  path(ds, stroke="#1e0c10", stroke_width="3", fill="none", stroke_linecap="round"),
                  path(ds, stroke="#4e3a2a", stroke_width="1.8", fill="none", stroke_linecap="round"),
                  path(ds, stroke="#8a6a4a", stroke_width="0.5", fill="none", transform="translate(-0.4 -0.4)", stroke_opacity="0.6"),
                  path("".join(th), fill="#2a1a14")])

    s.add(draw_canes(canes[:9]))
    # trifoliate leaves
    by = {"#1a3414": [], "#2c5420": [], "#477a30": [], "#79a852": []}
    ks = list(by)
    for _ in range(130):
        x, y = rng.uniform(16, 184), rng.uniform(14, 86)
        if ((x - 100) / 92) ** 2 + ((y - 50) / 42) ** 2 > 1:
            continue
        a = rng.uniform(0, 6.3)
        lit = -((x - 100) / 92 + (y - 50) / 42) * 0.7 + rng.uniform(-0.7, 0.7)
        c = ks[3 if lit > 0.6 else 2 if lit > 0 else 1 if lit > -0.6 else 0]
        for da in (-0.8, 0, 0.8):
            by[c].append(leaf_d(x, y, rng.uniform(6.5, 9.5), a + da))
    for c, ds in by.items():
        d = "".join(ds)
        s.add(path(d, fill="#000", fill_opacity="0.25", transform="translate(1 1.4)"))
        s.add(path(d, fill=c, stroke=LEAF_INK, stroke_width="0.35"))
    s.add(draw_canes(canes[9:]))
    # blackberries: clusters of drupelets, a few still red
    for _ in range(20):
        x, y = rng.uniform(22, 178), rng.uniform(20, 80)
        if ((x - 100) / 88) ** 2 + ((y - 50) / 38) ** 2 > 1:
            continue
        ripe = rng.random() < 0.75
        col = "#2a0e30" if ripe else "#b02030"
        dd = "".join(circle_d(x + math.cos(k * 1.3) * 1.5 * (k > 0), y + math.sin(k * 1.3) * 1.5 * (k > 0), 1.2) for k in range(6))
        s.add(path(dd, fill="#000", fill_opacity="0.35", transform="translate(0.6 0.8)"))
        s.add(path(dd, fill=col, stroke="#0c0408", stroke_width="0.3"))
        s.add(circle(x - 0.8, y - 0.9, 0.6, fill="#fff", fill_opacity="0.7"))
    return s.render()


@asset("w-thicket", G, "nature", [2, 2], "Thicket", "Gęstwina", tags=["bush", "thicket", "shrubs", "undergrowth", "krzaki", "gęstwina", "zarośla"])
def thicket(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    pals = [("#1a3212", "#2c5420", "#467e30", "#7eae52"), ("#0c2010", "#1a3c1e", "#2c5e30", "#5e8e56"), ("#1f4014", "#386e22", "#62a234", "#b0da64"),
            ("#2a3a12", "#4a6a1e", "#78a032", "#bcd870")]
    for x, y, r in sorted([(64, 62, 40), (132, 70, 36), (100, 128, 42), (150, 140, 30), (50, 138, 28)], key=lambda b: -(b[0] + b[1])):
        s.add(canopy(s, x, y, r, rng, pal=rng.choice(pals), lobes=10, detail=1.2))
    s.add(ferns_small(s, 170, 34, rng))
    s.add(ferns_small(s, 30, 100, rng))
    for _ in range(8):
        a = rng.uniform(0, 6.3)
        s.add(tuft(100 + math.cos(a) * 88, 100 + math.sin(a) * 84, rng.uniform(8, 12), rng, n=12))
    return s.render()


@asset("w-glowshrooms", G, "nature", [1, 1], "Glowing mushrooms", "Świecące grzyby",
       tags=["mushrooms", "glow", "magic", "underdark", "grzyby", "świecące", "magia"])
def glowshrooms(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    gd = blob(50, 54, 40, 34, 11, 0.18, rng)
    s.add(path(gd, fill="#1a2420", fill_opacity="0.6"))
    s.add(leaves(50, 54, 36, rng, 80, ["#2a4a3a", "#1e3a30", "#3a6a5a"], L=(1.2, 2.4)))
    halo = s.rg([(0, "#9af6ff", 0.55), (0.5, "#3ad0e0", 0.18), (1, "#1aa0c0", 0)])
    caps = [(40, 40, 11), (62, 50, 9), (46, 66, 8), (70, 70, 6), (28, 58, 6), (60, 28, 5), (34, 76, 4.5), (76, 38, 4)]
    for x, y, r in caps:
        s.add(circle(x, y, r * 2.6, fill=halo))
    for x, y, r in sorted(caps, key=lambda c: c[1]):
        s.add(ellipse(x + r * 0.25, y + r * 0.35, r * 1.05, r * 0.95, fill="#000", fill_opacity="0.4"))
        s.add(circle(x, y, r, fill=s.rg([(0, "#f0ffff"), (0.35, "#7aeaf4"), (0.8, "#2a9ab8"), (1, "#165a78")], cx=0.38, cy=0.34, r=0.72),
                     stroke="#0a2a3a", stroke_width="0.7"))
        dots = "".join(circle_d(x + math.cos(a) * r * q, y + math.sin(a) * r * q, r * 0.09)
                       for a, q in ((rng.uniform(0, 6.3), rng.uniform(0.2, 0.75)) for _ in range(int(r))))
        s.add(path(dots, fill="#e8ffd8"))
    sp = "".join(circle_d(rng.uniform(15, 85), rng.uniform(15, 85), rng.uniform(0.4, 0.9)) for _ in range(26))
    s.add(path(sp, fill="#c8fcff", fill_opacity="0.85"))
    return s.render()


# ------------------------------------------------------------------ ground cover (terrain layer)

@asset("w-tall-grass", G, "terrain", [1, 1], "Tall grass", "Wysoka trawa", tags=["grass", "tall", "meadow", "trawa", "wysoka", "łąka"])
def tall_grass(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(blob(52, 55, 42, 38, 11, 0.15, rng), fill="#000", fill_opacity="0.12"))
    cols = ("#3a4a1a", "#5a6e24", "#86983a", "#b8c062")
    s.add(path(blob(50, 52, 40, 36, 11, 0.15, rng), fill="#3a4a1a", fill_opacity="0.45"))
    spots = [(rng.uniform(18, 82), rng.uniform(18, 82), rng.uniform(22, 32)) for _ in range(16)]
    for x, y, sz in sorted(spots, key=lambda t: t[1]):
        s.add(tuft(x, y, sz, rng, cols=cols, n=44))
    heads = []
    for _ in range(26):
        a, rr = rng.uniform(0, 6.3), rng.uniform(4, 44)
        x, y = 50 + math.cos(a) * rr, 52 + math.sin(a) * rr
        b = rng.uniform(0, 6.3)
        heads.append(f"M{f(x)} {f(y)}l{f(math.cos(b) * 4)} {f(math.sin(b) * 4)}")
    s.add(path("".join(heads), stroke="#6a5a2a", stroke_width="2.2", stroke_linecap="round"))
    s.add(path("".join(heads), stroke="#e0cc80", stroke_width="1.2", stroke_linecap="round", transform="translate(-0.3 -0.3)"))
    return s.render()


def flower_patch(s, rng, draw_flower, n=26, tufts=9):
    for _ in range(tufts):
        s.add(tuft(rng.uniform(18, 82), rng.uniform(18, 82), rng.uniform(13, 19), rng, n=24))
    pts = []
    for _ in range(n):
        a, rr = rng.uniform(0, 6.3), 38 * math.sqrt(rng.random())
        pts.append((50 + math.cos(a) * rr, 50 + math.sin(a) * rr))
    for x, y in sorted(pts, key=lambda p: p[1]):
        s.add(draw_flower(x, y))


@asset("w-poppies", G, "terrain", [1, 1], "Poppies", "Maki", tags=["flowers", "poppy", "red", "meadow", "kwiaty", "maki", "czerwone"])
def poppies(seed):
    s = Svg(100, 100, seed)
    rng = s.rng

    def poppy(x, y):
        r = rng.uniform(3.6, 5.2)
        a0 = rng.uniform(0, 6.3)
        pet = "".join(blob(x + math.cos(a0 + k * 1.57) * r * 0.45, y + math.sin(a0 + k * 1.57) * r * 0.45, r * 0.62, r * 0.5, 7, 0.12, rng,
                           rot=a0 + k * 1.57) for k in range(4))
        return g([path(pet, fill="#000", fill_opacity="0.3", transform="translate(0.7 0.9)"),
                  path(pet, fill=s.rg([(0, "#ff7a5a"), (0.6, "#e0281e"), (1, "#a01410")], cx=0.4, cy=0.38, r=0.7), stroke="#5a0806", stroke_width="0.35"),
                  circle(x, y, r * 0.3, fill="#1a1414"), circle(x, y, r * 0.14, fill="#7a8a4a")])

    flower_patch(s, rng, poppy, n=22)
    return s.render()


@asset("w-bluebells", G, "terrain", [1, 1], "Bluebells", "Dzwonki", tags=["flowers", "bluebell", "blue", "forest", "kwiaty", "dzwonki", "niebieskie"])
def bluebells(seed):
    s = Svg(100, 100, seed)
    rng = s.rng

    def bell(x, y):
        a = rng.uniform(0, 6.3)
        out = []
        stem = f"M{f(x)} {f(y)}q{f(math.cos(a) * 5)} {f(math.sin(a) * 5 - 2)} {f(math.cos(a) * 9)} {f(math.sin(a) * 9)}"
        out.append(path(stem, stroke="#3a6a24", stroke_width="0.8", fill="none"))
        for k in range(4):
            t = 0.35 + k * 0.2
            bx, by = x + math.cos(a) * 9 * t + math.cos(a + 1.57) * 1.8, y + math.sin(a) * 9 * t + math.sin(a + 1.57) * 1.8
            c = rng.choice(["#4a54c8", "#6a6ae0", "#8a84f0"])
            out.append(circle(bx + 0.4, by + 0.5, 1.6, fill="#000", fill_opacity="0.3"))
            out.append(circle(bx, by, 1.6, fill=c, stroke="#22246a", stroke_width="0.3"))
            out.append(circle(bx - 0.5, by - 0.5, 0.5, fill="#dcdcff", fill_opacity="0.8"))
        return g(out)

    flower_patch(s, rng, bell, n=24)
    return s.render()


@asset("w-daisies", G, "terrain", [1, 1], "Daisies", "Stokrotki", tags=["flowers", "daisy", "white", "meadow", "kwiaty", "stokrotki", "białe"])
def daisies(seed):
    s = Svg(100, 100, seed)
    rng = s.rng

    def daisy(x, y):
        r = rng.uniform(2.6, 3.8)
        n = 11
        pet = "".join(leaf_d(x, y, r, 2 * math.pi * k / n + rng.uniform(-0.08, 0.08)) for k in range(n))
        return g([path(pet, fill="#000", fill_opacity="0.25", transform="translate(0.5 0.7)"),
                  path(pet, fill="#fbfaf2", stroke="#8a8a7a", stroke_width="0.2"), circle(x, y, r * 0.32, fill="#f2c21a", stroke="#a07a10", stroke_width="0.25")])

    flower_patch(s, rng, daisy, n=34)
    return s.render()


@asset("w-mud", G, "terrain", [2, 1], "Mud patch", "Błoto", tags=["mud", "puddle", "tracks", "błoto", "kałuża", "ślady"])
def mud(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    outer = blob(100, 52, 90, 40, 14, 0.14, rng)
    s.add(path(outer, fill="#3a2a18", fill_opacity="0.25", transform="scale(1.04) translate(-4 -2)"))
    s.add(path(outer, fill=s.rg([(0, "#4a3824"), (0.7, "#5a4630"), (1, "#6e5838")], cx=0.5, cy=0.5, r=0.55)))
    s.add(speckle(s, 10, 10, 180, 84, 260, ["#2a1e12", "#7a6444", "#3a2c1c"], rmin=0.4, rmax=1.4, op=0.6, clip=s.clip(outer)))
    pud = blob(96, 54, 42, 17, 11, 0.2, rng)
    s.add(water(s, pud, 54, 36, 140, 72, rng, pal=("#1e1a12", "#33301e", "#5a5034", "#b8b49a"), ripples=3, sparkle=5))
    # hoof prints and a boot trail crossing the mud
    pr = []
    for i in range(6):
        x, y = 28 + i * 28 + rng.uniform(-2, 2), 30 + (i % 2) * 14 + rng.uniform(-2, 2)
        if 60 < x < 135 and 40 < y < 66:
            continue
        pr.append(f"M{f(x - 2.6)} {f(y)}a2.6 3 0 1 0 2.2 -2.8z M{f(x + 2.6)} {f(y)}a2.6 3 0 1 1 -2.2 -2.8z")
    s.add(path("".join(pr), fill="#2a1e12", stroke="#7a6444", stroke_width="0.5"))
    bt = "".join(ellipse_d(40 + i * 22 + (i % 2) * 3, 74 - (i % 2) * 7, 3.6, 2.2) for i in range(7))
    s.add(path(bt, fill="#30241a", fill_opacity="0.8", stroke="#806a4a", stroke_width="0.4"))
    for _ in range(12):
        a = rng.uniform(0, 6.3)
        s.add(tuft(100 + math.cos(a) * 88, 52 + math.sin(a) * 40, rng.uniform(7, 10), rng, n=10))
    return s.render()
