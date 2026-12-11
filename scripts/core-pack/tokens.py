"""Tokens and markers: hero/monster tokens, X marker, pin (basic); dragon/skeleton/wizard/archer tokens, danger,
treasure, objective star and compass rose (extended). Tintable parts use currentColor."""
import math

from clib import GOLD, INK, cached, coin_pile, gold_grad
from hlib import bone, skull
from lib import P, Svg, blob, circle, circle_d, ellipse, f, f2, g, line, path, rect, shade, smooth, speckle
from reg import asset


def token_base(s, cx, cy, r):
    """Bevelled bronze rim, tinted (currentColor) ring, dark inner field. Returns (parts, inner radius)."""
    rim = s.lg([(0, "#fbe7b0"), (0.35, "#c9963a"), (0.7, "#7a5418"), (1, "#3a2606")], 0, 0, 1, 1)
    rim2 = s.lg([(0, "#3a2606"), (0.5, "#a87a2e"), (1, "#fbe7b0")], 0, 0, 1, 1)
    parts = [circle(cx + r * 0.05, cy + r * 0.07, r, fill="#000", fill_opacity="0.45"),
             circle(cx, cy, r, fill=rim, stroke="#1e1404", stroke_width=f2(r * 0.025)),
             circle(cx, cy, r * 0.9, fill=rim2),
             circle(cx, cy, r * 0.86, fill="currentColor"),
             circle(cx, cy, r * 0.86, fill=s.rg([(0, "#fff", 0.25), (0.6, "#000", 0.05), (1, "#000", 0.45)], cx=0.4, cy=0.36, r=0.65))]
    # notches on the rim
    parts.append(path("".join(f"M{f(cx + math.cos(a) * r * 0.9)} {f(cy + math.sin(a) * r * 0.9)}L{f(cx + math.cos(a) * r * 0.99)} {f(cy + math.sin(a) * r * 0.99)}"
                              for a in [2 * math.pi * k / 36 for k in range(36)]), stroke="#3a2606", stroke_width=f2(r * 0.012), stroke_opacity="0.6"))
    inner = r * 0.72
    parts.append(circle(cx, cy, inner, fill=s.rg([(0, "#3a3530"), (1, "#141210")], cx=0.45, cy=0.42, r=0.6), stroke="#0a0806",
                        stroke_width=f2(r * 0.02)))
    parts.append(circle(cx, cy, inner, fill="none", stroke="currentColor", stroke_width=f2(r * 0.03), stroke_opacity="0.7"))
    return parts, inner


def token_gloss(cx, cy, r):
    return path(f"M{f(cx - r * 0.78)} {f(cy - r * 0.1)}A{f(r * 0.8)} {f(r * 0.8)} 0 0 1 {f(cx + r * 0.1)} {f(cy - r * 0.78)}"
                f"A{f(r * 0.95)} {f(r * 0.95)} 0 0 0 {f(cx - r * 0.78)} {f(cy - r * 0.1)}Z", fill="#fff", fill_opacity="0.22")


def emblem(s, d, cx, cy, scale, light="#f2e6c8"):
    """Emblem path drawn in a 100x100 box, centred and scaled into the token."""
    tf = f"translate({f(cx - 50 * scale)} {f(cy - 50 * scale)}) scale({f2(scale)})"
    return g([path(d, fill="#000", fill_opacity="0.5", transform=f"translate(1.2 1.6) {tf}"),
              path(d, fill=cached(s, "emb" + light, lambda: s.lg([(0, "#ffffff"), (0.5, light), (1, shade(light, -0.25))], 0, 0, 1, 1)), stroke="#1a140c",
                   stroke_width=f2(1.2 / scale), transform=tf)])


SWORD = ("M50 12L56 22V64H44V22Z"                                 # blade
         "M30 63H70V70H30Z"                                       # cross-guard
         "M46.5 70H53.5V84H46.5Z"                                 # grip
         "M50 82a5 5 0 1 1 -0.01 0Z")                             # pommel
SHIELD = "M50 30C62 30 72 26 76 24C78 46 72 70 50 84C28 70 22 46 24 24C28 26 38 30 50 30Z"
HAT = ("M20 74C34 66 66 66 80 74C70 80 30 80 20 74Z"
       "M32 70C38 52 44 34 50 22C54 14 62 10 70 12C62 14 58 20 58 28C60 42 64 56 68 70C56 66 44 66 32 70Z")
BOW = ("M36 12C70 28 70 72 36 88L31 82C60 66 60 34 31 18Z"
       "M34 16L34 84L35.5 84L35.5 16Z"
       "M22 49L74 49L74 51L22 51Z"
       "M74 44L86 50L74 56Z"
       "M22 50L14 44L20 50L14 56Z")
HORNS = ("M26 16C20 30 24 44 36 50L40 44C32 38 28 28 26 16Z"
         "M74 16C80 30 76 44 64 50L60 44C68 38 72 28 74 16Z"
         "M50 32C66 32 76 44 76 58C76 72 64 84 50 84C36 84 24 72 24 58C24 44 34 32 50 32Z")
DRAGON = ("M14 94C16 78 20 64 30 50L12 16L40 36L32 6L52 30C60 28 68 32 74 38C82 40 90 44 96 50C94 54 90 56 84 56L66 58L86 64"
          "C90 66 90 70 84 72C74 74 64 74 56 76C48 80 44 86 42 94Z"
          "M22 64L8 60L24 57Z M18 77L4 75L19 71Z M27 52L15 45L30 47Z")


@asset("token-hero", "basic", "tokens", [1, 1], "Hero token", "Żeton bohatera", defaultTint="#2f6fd6")
def token_hero(seed):
    s = Svg(100, 100, seed)
    parts, inner = token_base(s, 50, 50, 46)
    s.add(*parts)
    s.add(emblem(s, SHIELD, 50, 52, 0.66, light="#7c8596"))
    s.add(path(SHIELD, fill="none", stroke="currentColor", stroke_width="3", transform="translate(17 19) scale(0.66) translate(50 50) scale(0.82) translate(-50 -50)"))
    s.add(emblem(s, SWORD, 50, 49, 0.62, light="#f4f0e6"))
    s.add(token_gloss(50, 50, 46))
    return s.render()


@asset("token-monster", "basic", "tokens", [1, 1], "Monster token", "Żeton potwora", defaultTint="#c0392b")
def token_monster(seed):
    s = Svg(100, 100, seed)
    parts, inner = token_base(s, 50, 50, 46)
    s.add(*parts)
    s.add(emblem(s, HORNS, 50, 50, 0.62, light="#c9bfae"))
    # glowing eyes + fanged mouth (on top of the emblem, same transform)
    tf = "translate(19 19) scale(0.62)"
    s.add(path("M34 54L46 58L36 62Z M66 54L54 58L64 62Z", fill="currentColor", stroke="#000", stroke_width="1", transform=tf))
    s.add(path("M38 70L62 70L58 76L55 71L52 77L49 71L46 77L43 71L40 76Z", fill="#1a0e08", transform=tf))
    s.add(token_gloss(50, 50, 46))
    return s.render()


@asset("p-token-dragon", "extended", "tokens", [3, 3], "Dragon token", "Żeton smoka", defaultTint="#b8260b")
def token_dragon(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    parts, inner = token_base(s, 150, 150, 140)
    s.add(*parts)
    # scale pattern in the field
    sc = "".join(f"M{f(x)} {f(y)}a7 7 0 0 0 14 0" for y in range(60, 250, 10) for x in range(40 + (y // 10 % 2) * 7, 260, 14)
                 if (x + 7 - 150) ** 2 + (y - 150) ** 2 < (inner - 6) ** 2)
    s.add(path(sc, fill="none", stroke="currentColor", stroke_width="1", stroke_opacity="0.35"))
    s.add(emblem(s, DRAGON, 150, 150, 1.9, light="#e8dcc0"))
    tf = "translate(55 55) scale(1.9)"
    s.add(path("M64 42a3.4 2.4 -15 1 1 0.01 0Z", fill="currentColor", stroke="#000", stroke_width="0.6", transform=tf))
    s.add(path("M30 50C40 44 52 40 62 42M38 62C46 58 54 60 60 66M28 78C36 74 44 76 50 82", fill="none", stroke="#1a140c", stroke_width="0.7",
               stroke_opacity="0.5", transform=tf))
    s.add(path("M70 57l2 4 2 -4 2 4 2 -4 2 4 2 -4M72 64l2 -3 2 3 2 -3 2 3", fill="none", stroke="#1a140c", stroke_width="0.6", transform=tf))
    s.add(circle(90, 49, 1, fill="#1a140c", transform=tf))
    s.add(path(blob(246, 140, 8, 4.5, 8, 0.3, rng) + blob(256, 132, 6, 3.5, 8, 0.3, rng), fill="#d8d0c8", fill_opacity="0.45"))
    s.add(token_gloss(150, 150, 140))
    return s.render()


@asset("p-token-skeleton", "extended", "tokens", [1, 1], "Skeleton token", "Żeton szkieletu", defaultTint="#7f8c8d")
def token_skeleton(seed):
    s = Svg(100, 100, seed)
    parts, inner = token_base(s, 50, 50, 46)
    s.add(*parts)
    s.add(bone(50, 54, 52, 4, 45, color="#e6dcc2"))
    s.add(bone(50, 54, 52, 4, -45, color="#e6dcc2"))
    s.add(skull(s, 50, 46, 15, color="#efe6cf", glow_eyes="currentColor"))
    s.add(token_gloss(50, 50, 46))
    return s.render()


@asset("p-token-wizard", "extended", "tokens", [1, 1], "Wizard token", "Żeton czarodzieja", defaultTint="#6c3fb5")
def token_wizard(seed):
    s = Svg(100, 100, seed)
    parts, inner = token_base(s, 50, 50, 46)
    s.add(*parts)
    s.add(emblem(s, HAT, 50, 50, 0.62, light="#d6cdf0"))
    tf = "translate(19 19) scale(0.62)"
    s.add(path("M30 70C44 66 56 66 68 70L67 66C56 62 44 62 31 66Z", fill="currentColor", transform=tf))
    stars = "".join(f"M{f(x)} {f(y - 4)}l1.2 2.8 2.8 1.2 -2.8 1.2 -1.2 2.8 -1.2 -2.8 -2.8 -1.2 2.8 -1.2Z" for x, y in ((47, 46), (55, 34), (52, 58)))
    s.add(path(stars, fill="#ffe680", stroke="#5a4a10", stroke_width="0.5", transform=tf))
    sp = "".join(circle_d(50 + math.cos(a) * 26, 50 + math.sin(a) * 26, 0.9) for a in [k * 0.7 for k in range(9)])
    s.add(path(sp, fill="#fff", fill_opacity="0.8"))
    s.add(token_gloss(50, 50, 46))
    return s.render()


@asset("p-token-archer", "extended", "tokens", [1, 1], "Archer token", "Żeton łucznika", defaultTint="#27ae60")
def token_archer(seed):
    s = Svg(100, 100, seed)
    parts, inner = token_base(s, 50, 50, 46)
    s.add(*parts)
    s.add(g(emblem(s, BOW, 50, 50, 0.7, light="#e8cf9a"), transform="rotate(-35 50 50)"))
    tf = "rotate(-35 50 50) translate(15 15) scale(0.7)"
    s.add(path("M20 50L14 44L18 50L14 56Z", fill="currentColor", transform=tf))
    s.add(token_gloss(50, 50, 46))
    return s.render()


@asset("marker-x", "basic", "markers", [1, 1], "X marker", "Znacznik X", defaultTint="#c0392b")
def marker_x(seed):
    """Brush-painted X, like on a treasure map."""
    s = Svg(100, 100, seed)
    rng = s.rng

    def stroke(x0, y0, x1, y1, w):
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        pts = []
        n = 8
        for i in range(n + 1):
            t = i / n
            ww = w * (0.35 + 0.65 * math.sin(math.pi * (0.1 + 0.85 * t))) * (1 + rng.uniform(-0.08, 0.08))
            pts.append((x0 + (x1 - x0) * t + nx * ww, y0 + (y1 - y0) * t + ny * ww))
        for i in range(n, -1, -1):
            t = i / n
            ww = w * (0.35 + 0.65 * math.sin(math.pi * (0.1 + 0.85 * t))) * (1 + rng.uniform(-0.08, 0.08))
            pts.append((x0 + (x1 - x0) * t - nx * ww, y0 + (y1 - y0) * t - ny * ww))
        return smooth(pts, t=0.6)

    d = stroke(18, 16, 84, 84, 8) + stroke(82, 18, 20, 82, 7.5)
    s.add(path(d, fill="#000", fill_opacity="0.4", transform="translate(2 3)"))
    s.add(path(d, fill="currentColor", stroke="#1a0606", stroke_width="1.4", stroke_linejoin="round"))
    s.add(path(d, fill=s.lg([(0, "#fff", 0.3), (0.5, "#fff", 0), (1, "#000", 0.3)], 0, 0, 1, 1)))
    # dry-brush streaks and splatter
    st = "".join(f"M{f(18 + t * 66)} {f(16 + t * 68 + rng.uniform(-3, 3))}l{f(rng.uniform(6, 12))} {f(rng.uniform(6, 12))}" for t in
                 [rng.random() * 0.8 for _ in range(6)])
    s.add(path(st, stroke="#fff", stroke_opacity="0.25", stroke_width="0.8", stroke_linecap="round"))
    sp = "".join(circle_d(rng.uniform(10, 90), rng.uniform(10, 90), rng.uniform(0.8, 2.2)) for _ in range(9))
    s.add(path(sp, fill="currentColor", stroke="#1a0606", stroke_width="0.5"))
    return s.render()


@asset("pin", "basic", "markers", [1, 1], "Pin", "Pinezka", defaultTint="#8e44ad")
def pin(seed):
    s = Svg(100, 100, seed)
    head = "M50 8C67 8 78 20 78 35C78 54 58 68 50 92C42 68 22 54 22 35C22 20 33 8 50 8Z"
    s.add(ellipse(56, 93, 10, 3.5, fill="#000", fill_opacity="0.35"))
    s.add(path(head, fill="#000", fill_opacity="0.35", transform="translate(4 4)"))
    s.add(path(head, fill="currentColor", stroke="#1a0a1e", stroke_width="1.6"))
    s.add(path(head, fill=s.lg([(0, "#fff", 0.35), (0.45, "#fff", 0.0), (1, "#000", 0.4)], 0, 0, 1, 1)))
    s.add(circle(50, 35, 13, fill="#000", fill_opacity="0.25", transform="translate(0.8 1)"))
    s.add(circle(50, 35, 13, fill=s.rg([(0, "#ffffff"), (0.7, "#e8e4f0"), (1, "#9a94a8")], cx=0.4, cy=0.38, r=0.65), stroke="#1a0a1e", stroke_width="1"))
    s.add(circle(50, 35, 5.5, fill="currentColor", stroke="#1a0a1e", stroke_width="0.8"))
    s.add(path("M30 24C34 15 42 12 48 12", fill="none", stroke="#fff", stroke_opacity="0.6", stroke_width="2.4", stroke_linecap="round"))
    return s.render()


@asset("p-skull", "extended", "markers", [1, 1], "Danger marker", "Znacznik zagrożenia")
def danger(seed):
    """Skull and crossbones on a red wax seal."""
    s = Svg(100, 100, seed)
    rng = s.rng
    pts = []
    for i in range(22):
        a = 2 * math.pi * i / 22
        rr = 44 * (1 + rng.uniform(-0.05, 0.04)) * (0.96 if i % 2 else 1)
        pts.append((50 + math.cos(a) * rr, 50 + math.sin(a) * rr))
    seal = smooth(pts, t=0.8)
    s.add(path(seal, fill="#000", fill_opacity="0.45", transform="translate(2.5 3.5)"))
    s.add(path(seal, fill=s.rg([(0, "#d84a3a"), (0.6, "#9a1e16"), (1, "#5a0c08")], cx=0.38, cy=0.35, r=0.7), stroke="#2a0402", stroke_width="1.3"))
    s.add(circle(50, 50, 34, fill="none", stroke="#5a0c08", stroke_width="2.4"))
    s.add(circle(50, 50, 34, fill="none", stroke="#f08070", stroke_width="0.8", stroke_opacity="0.5", transform="translate(-0.8 -0.8)"))
    s.add(bone(50, 54, 50, 4.4, 40, color="#efe6cf"))
    s.add(bone(50, 54, 50, 4.4, -40, color="#efe6cf"))
    s.add(skull(s, 50, 45, 15, color="#f4ecd6"))
    s.add(path("M24 30C30 20 40 15 50 14", fill="none", stroke="#fff", stroke_opacity="0.35", stroke_width="3", stroke_linecap="round"))
    return s.render()


@asset("p-treasure", "extended", "markers", [1, 1], "Treasure marker", "Znacznik skarbu")
def treasure(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(circle(50, 50, 46, fill=s.rg([(0, "#ffd86a", 0.45), (1, "#ffd86a", 0)], cx=0.5, cy=0.5, r=0.5)))
    s.add(path(blob(50, 56, 36, 26, 10, 0.12, rng), fill="#000", fill_opacity="0.35", transform="translate(2 3)"))
    s.add(coin_pile(s, 50, 56, 34, rng, n=70))
    # goblet + gems on top
    s.add(ellipse(36, 38, 10, 9, fill="#000", fill_opacity="0.35", transform="translate(1.5 2)"))
    s.add(ellipse(36, 38, 10, 9, fill=gold_grad(s), stroke="#5a3a06", stroke_width="0.9"))
    s.add(ellipse(36, 38, 7, 6, fill="#6a0e14"))
    s.add(ellipse(34, 36, 3, 2, fill="#fff", fill_opacity="0.35"))
    for x, y, c in ((64, 44, "#2a6ad8"), (56, 64, "#1aa060"), (70, 62, "#d02040"), (44, 60, "#9a40d0")):
        gem = P([(x, y - 5), (x + 5, y), (x, y + 5), (x - 5, y)])
        s.add(path(gem, fill="#000", fill_opacity="0.4", transform="translate(1 1.4)"))
        s.add(path(gem, fill=c, stroke=shade(c, -0.5), stroke_width="0.6"))
        s.add(path(P([(x, y - 5), (x - 5, y), (x, y)]), fill="#fff", fill_opacity="0.45"))
    sp = "".join(f"M{f(x)} {f(y - 4)}l1 3 3 1 -3 1 -1 3 -1 -3 -3 -1 3 -1Z" for x, y in ((24, 60), (74, 32), (60, 30)))
    s.add(path(sp, fill="#fff"))
    return s.render()


@asset("p-star", "extended", "markers", [1, 1], "Objective star", "Gwiazda celu", defaultTint="#f1c40f")
def star(seed):
    s = Svg(100, 100, seed)
    cx, cy = 50, 52
    outer, inner = 44, 18
    pts = []
    for i in range(10):
        a = -math.pi / 2 + math.pi * i / 5
        r = outer if i % 2 == 0 else inner
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d = P(pts)
    s.add(circle(cx, cy, 46, fill=s.rg([(0, "currentColor", 0.45), (1, "currentColor", 0)], cx=0.5, cy=0.5, r=0.5)))
    s.add(path(d, fill="#000", fill_opacity="0.4", transform="translate(2.5 3.5)"))
    s.add(path(d, fill="currentColor", stroke="#2a1e02", stroke_width="1.6", stroke_linejoin="round"))
    # faceted bevel: each point split into a lit and a shaded half
    for i in range(0, 10, 2):
        tip = pts[i]
        l, r_ = pts[(i - 1) % 10], pts[(i + 1) % 10]
        a = math.atan2(tip[1] - cy, tip[0] - cx)
        lit = -(math.cos(a - 0.3) + math.sin(a - 0.3)) * 0.7
        s.add(path(P([tip, l, (cx, cy)]), fill="#fff" if lit > 0 else "#000", fill_opacity=f2(0.15 + abs(lit) * 0.25)))
        s.add(path(P([tip, r_, (cx, cy)]), fill="#000" if lit > 0 else "#fff", fill_opacity=f2(0.1 + abs(lit) * 0.15)))
    s.add(path("".join(f"M{f(cx)} {f(cy)}L{f(x)} {f(y)}" for x, y in pts), stroke="#2a1e02", stroke_width="0.5", stroke_opacity="0.5"))
    s.add(circle(cx - 12, cy - 16, 3, fill="#fff", fill_opacity="0.8"))
    return s.render()


LETTERS = {"N": "M-5 7V-7L5 7V-7", "S": "M5 -6C2 -8 -5 -8 -5 -3C-5 2 5 -1 5 4C5 8 -2 8 -5 6", "E": "M5 -7H-5V7H5M-5 0H3",
           "W": "M-7 -7L-4 7L0 -3L4 7L7 -7"}


@asset("p-compass", "extended", "markers", [2, 2], "Compass rose", "Róża wiatrów")
def compass(seed):
    s = Svg(200, 200, seed)
    cx = cy = 100
    ink = "#2a1e12"
    s.add(circle(cx + 2, cy + 3, 78, fill="#000", fill_opacity="0.2"))
    s.add(circle(cx, cy, 78, fill="#efe2c2", fill_opacity="0.85", stroke=ink, stroke_width="1.6"))
    s.add(circle(cx, cy, 72, fill="none", stroke=ink, stroke_width="0.8"))
    s.add(circle(cx, cy, 62, fill="none", stroke=ink, stroke_width="0.6"))
    ticks = "".join(f"M{f(cx + math.cos(a) * 72)} {f(cy + math.sin(a) * 72)}L{f(cx + math.cos(a) * (66 if k % 5 else 62))} {f(cy + math.sin(a) * (66 if k % 5 else 62))}"
                    for k, a in ((k, 2 * math.pi * k / 60) for k in range(60)))
    s.add(path(ticks, stroke=ink, stroke_width="0.7"))

    def points(n, R, w, rot, dark, light, outline=True):
        out = []
        for k in range(n):
            a = rot + 2 * math.pi * k / n
            tip = (cx + math.cos(a) * R, cy + math.sin(a) * R)
            l = (cx + math.cos(a - math.pi / 2) * w, cy + math.sin(a - math.pi / 2) * w)
            r = (cx + math.cos(a + math.pi / 2) * w, cy + math.sin(a + math.pi / 2) * w)
            out.append(path(P([tip, l, (cx, cy)]), fill=light, stroke=ink if outline else None, stroke_width="0.7"))
            out.append(path(P([tip, r, (cx, cy)]), fill=dark, stroke=ink if outline else None, stroke_width="0.7"))
        return g(out)

    s.add(points(16, 52, 4, math.pi / 16, "#8a7a5a", "#d8c8a0"))
    s.add(points(8, 64, 8, math.pi / 8 - math.pi / 8 + math.pi / 4 / 2 * 0 + math.pi / 8, "#5a4a30", "#c9b48a"))
    s.add(points(4, 84, 12, -math.pi / 2, "#2a1e12", "#f4ead0"))
    # north point in red
    s.add(path(P([(cx, cy - 84), (cx - 12, cy), (cx, cy)]), fill="#c0392b", stroke=ink, stroke_width="0.8"))
    s.add(path(P([(cx, cy - 84), (cx + 12, cy), (cx, cy)]), fill="#7a1a12", stroke=ink, stroke_width="0.8"))
    s.add(circle(cx, cy, 8, fill=gold_grad(s), stroke=ink, stroke_width="1"))
    s.add(circle(cx, cy, 3, fill=ink))
    for lt, (dx, dy) in (("N", (0, -92)), ("S", (0, 92)), ("E", (92, 0)), ("W", (-92, 0))):
        s.add(path(LETTERS[lt], fill="none", stroke="#fff", stroke_width="4.5", stroke_linejoin="round", stroke_linecap="round",
                   transform=f"translate({cx + dx} {cy + dy})"))
        s.add(path(LETTERS[lt], fill="none", stroke=ink if lt != "N" else "#9a1e16", stroke_width="2", stroke_linejoin="round", stroke_linecap="round",
                   transform=f"translate({cx + dx} {cy + dy})"))
    return s.render()
