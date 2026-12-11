"""Furniture: table, chair, bed (basic); barrel, crate, bookshelf, throne, rug (extended)."""
import math

from clib import GOLD, INK, IRONC, cached, gold_grad, metal_band, wood_grad
from hlib import rivets
from lib import (P, Svg, blob, circle, circle_d, ellipse, f, f2, g, grain, knot, line, mix, path, planks, rect, rect_d, shade, shadow,
                 smooth, speckle, vary)
from reg import asset

OAK = "#8a5e36"
DARKWOOD = "#5e3c22"


def board_top(s, x, y, w, h, n, base, horizontal=True, r=2.0, rim=True):
    """A wooden top made of n boards with a darker rim and soft top-left light."""
    d = rect_d(x, y, w, h, r)
    parts = [path(d, fill=shade(base, -0.35), stroke=INK, stroke_width="1.2"),
             g(planks(s, x + 1.5, y + 1.5, w - 3, h - 3, n, base, horizontal=horizontal, joints=w > 150 if horizontal else h > 150, nails=False),
               clip_path=s.clip(rect_d(x + 1.5, y + 1.5, w - 3, h - 3, max(0.5, r - 1)))),
             path(rect_d(x + 1.5, y + 1.5, w - 3, h - 3, max(0.5, r - 1)),
                  fill=cached(s, "toplight", lambda: s.lg([(0, "#fff", 0.16), (0.5, "#fff", 0), (1, "#000", 0.22)], 0, 0, 1, 1)))]
    if rim:
        parts.append(path(d, fill="none", stroke=shade(base, 0.25), stroke_width="0.8", stroke_opacity="0.5", transform="translate(-0.5 -0.5)"))
    return g(parts)


def mug(s, cx, cy, r, rng, ale=True):
    return g([circle(cx + 1, cy + 1.3, r, fill="#000", fill_opacity="0.35"),
              path(f"M{f(cx + r * 0.9)} {f(cy - r * 0.4)}h{f(r * 0.7)}v{f(r * 0.8)}h{f(-r * 0.7)}", fill="none", stroke="#4a3018", stroke_width=f2(r * 0.3)),
              circle(cx, cy, r, fill="#7a5232", stroke=INK, stroke_width="0.6"),
              circle(cx, cy, r * 0.75, fill=s.rg([(0, "#fff6d8"), (0.5, "#f0d28a"), (1, "#b07a2a")], cx=0.4, cy=0.38, r=0.6) if ale else "#2a1a10"),
              circle(cx, cy, r, fill="none", stroke="#8a8c96", stroke_width=f2(r * 0.18))])


def plate(s, cx, cy, r, rng, food=True):
    parts = [circle(cx + 1, cy + 1.3, r, fill="#000", fill_opacity="0.3"),
             circle(cx, cy, r, fill=cached(s, "plate", lambda: s.rg([(0, "#ffffff"), (0.7, "#e6e2d8"), (1, "#a8a296")], cx=0.4, cy=0.38, r=0.65)),
                    stroke="#6a665c", stroke_width="0.5"),
             circle(cx, cy, r * 0.68, fill="none", stroke="#b8b2a4", stroke_width="0.5")]
    if food:
        parts.append(path(blob(cx - r * 0.1, cy, r * 0.45, r * 0.32, 8, 0.2, rng, rot=0.5), fill="#a8642a", stroke="#5a2e10", stroke_width="0.4"))
        parts.append(path(blob(cx - r * 0.2, cy - r * 0.08, r * 0.25, r * 0.15, 7, 0.2, rng), fill="#d9944a"))
        parts.append(circle(cx + r * 0.38, cy + r * 0.25, r * 0.16, fill="#5a8a2a"))
        parts.append(circle(cx + r * 0.32, cy - r * 0.35, r * 0.14, fill="#c23a2a"))
    return g(parts)


@asset("table", "basic", "furniture", [2, 1], "Table", "Stół")
def table(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    x, y, w, h = 6, 8, 188, 84
    s.add(shadow(rect_d(x, y, w, h, 4), 4, 6, 0.5, soft=4))
    s.add(board_top(s, x, y, w, h, 4, OAK, r=4))
    # breadboard ends
    for bx in (x, x + w - 12):
        s.add(rect(bx + 1.2, y + 1.2, 10.8, h - 2.4, rx=2, fill=s.lg([(0, shade(OAK, 0.05)), (1, shade(OAK, -0.18))], 0, 0, 1, 0), stroke=shade(OAK, -0.45),
                   stroke_width="0.6"))
        s.add(grain(bx + 2, y + 3, 9, h - 6, rng, horizontal=False, color=shade(OAK, -0.3), op=0.4))
    # a few things on the table
    s.add(plate(s, 62, 50, 10, rng))
    s.add(mug(s, 86, 34, 5, rng))
    s.add(mug(s, 138, 62, 5, rng, ale=False))
    s.add(path(rect_d(118, 24, 26, 19, 1), fill="#000", fill_opacity="0.3", transform="rotate(-10 131 33) translate(1 1.4)"))
    s.add(g([rect(118, 24, 13, 19, fill="#ece2c6", stroke="#6a5a3a", stroke_width="0.5"), rect(131, 24, 13, 19, fill="#f6eed8", stroke="#6a5a3a",
                                                                                               stroke_width="0.5"),
             path("M120 28h9M120 31h9M120 34h7M133 28h9M133 31h9M133 34h8M133 37h5", stroke="#5a4a30", stroke_width="0.45")],
            transform="rotate(-10 131 33)"))
    s.add(path("M30 70c4 -2 9 -1 12 2", fill="none", stroke="#4a2a12", stroke_width="1.2", stroke_opacity="0.35"))  # knife scar
    s.add(path(rect_d(x, y, w, h, 4), fill="none", stroke=INK, stroke_width="1.2"))
    return s.render()


@asset("chair", "basic", "furniture", [0.6, 0.6], "Chair", "Krzesło")
def chair(seed):
    s = Svg(60, 60, seed)
    rng = s.rng
    seat = rect_d(8, 14, 44, 40, 4)
    s.add(shadow(seat + rect_d(6, 4, 48, 11, 3), 2.5, 3.5, 0.45))
    # seat: two boards with a woven rush insert
    s.add(path(seat, fill=shade(OAK, -0.3), stroke=INK, stroke_width="1"))
    s.add(path(rect_d(11, 17, 38, 34, 2), fill="#b89a5a"))
    weave = "".join(f"M11 {y}h38" for y in range(19, 51, 3)) + "".join(f"M{x} 17v34" for x in range(13, 49, 3))
    s.add(path(weave, stroke="#7a5f2a", stroke_width="0.6", stroke_opacity="0.8"))
    s.add(path(rect_d(11, 17, 38, 34, 2), fill=s.rg([(0, "#fff", 0.2), (1, "#000", 0.25)], cx=0.35, cy=0.3, r=0.8)))
    # legs at the corners (seen as end grain)
    for cx_, cy_ in ((11, 17), (49, 17), (11, 51), (49, 51)):
        s.add(circle(cx_, cy_, 3, fill=shade(OAK, -0.1), stroke=INK, stroke_width="0.6"))
    # backrest (top edge), turned finials
    s.add(rect(6, 4, 48, 11, rx=3, fill=s.lg([(0, shade(OAK, 0.18)), (1, shade(OAK, -0.2))], 0, 0, 0, 1), stroke=INK, stroke_width="1"))
    s.add(grain(8, 5.5, 44, 8, rng, horizontal=True, color=shade(OAK, -0.35), op=0.45))
    for x in (9, 51):
        s.add(circle(x, 9.5, 4, fill=s.rg([(0, shade(OAK, 0.3)), (1, shade(OAK, -0.25))], cx=0.35, cy=0.35, r=0.7), stroke=INK, stroke_width="0.7"))
    return s.render()


@asset("bed", "basic", "furniture", [1, 2], "Bed", "Łóżko")
def bed(seed):
    s = Svg(100, 200, seed)
    rng = s.rng
    frame = rect_d(6, 6, 88, 188, 3)
    s.add(shadow(frame, 4, 6, 0.5))
    s.add(path(frame, fill=s.lg([(0, shade(DARKWOOD, 0.1)), (1, shade(DARKWOOD, -0.15))], 0, 0, 1, 1), stroke=INK, stroke_width="1.3"))
    s.add(grain(8, 8, 84, 184, rng, horizontal=False, color="#2a1a0e", op=0.35))
    # headboard
    s.add(rect(4, 4, 92, 16, rx=3, fill=s.lg([(0, "#8a6040"), (1, "#4a2e18")], 0, 0, 0, 1), stroke=INK, stroke_width="1.2"))
    for x in (8, 92):
        s.add(circle(x, 12, 5, fill=s.rg([(0, "#b08058"), (1, "#3e2614")], cx=0.35, cy=0.35, r=0.7), stroke=INK, stroke_width="0.8"))
    # mattress + sheet
    s.add(rect(12, 20, 76, 166, rx=4, fill="#e8e0cc", stroke="#8a8068", stroke_width="0.6"))
    # pillow
    pil = smooth([(18, 26), (50, 23), (82, 26), (84, 44), (50, 47), (16, 44)], t=0.8)
    s.add(path(pil, fill="#000", fill_opacity="0.25", transform="translate(1.5 2)"))
    s.add(path(pil, fill=s.rg([(0, "#ffffff"), (0.7, "#ece6d8"), (1, "#bdb4a0")], cx=0.4, cy=0.4, r=0.65), stroke="#8a8068", stroke_width="0.6"))
    s.add(path("M30 35q20 -5 40 0", fill="none", stroke="#b8ae98", stroke_width="0.7"))
    # quilted blanket folded back at the top
    bl = f"M10 62Q50 58 90 62L90 186Q50 190 10 186Z"
    s.add(path(bl, fill="#000", fill_opacity="0.3", transform="translate(1 2)"))
    s.add(path(bl, fill=s.lg([(0, "#3f6aa8"), (1, "#24406e")], 0, 0, 1, 1), stroke="#14243e", stroke_width="0.8"))
    quilt = "".join(f"M10 {y}H90" for y in range(80, 186, 18)) + "".join(f"M{x} 62V188" for x in (30, 50, 70))
    s.add(path(quilt, stroke="#162a4a", stroke_width="0.8", stroke_opacity="0.7"))
    s.add(path("".join(f"M{x + 6} {y + 6}l4 4m0 -4l-4 4" for x in (10, 30, 50, 70) for y in range(62, 180, 18)), stroke="#c9d6ec",
               stroke_width="0.6", stroke_opacity="0.7"))
    fold = "M10 62Q50 58 90 62L90 74Q50 70 10 74Z"
    s.add(path(fold, fill="#efe8d6", stroke="#8a8068", stroke_width="0.6"))
    # blanket folds/creases
    s.add(path("M24 110q8 20 2 40M66 96q-6 26 4 54", fill="none", stroke="#0e1a30", stroke_width="1.6", stroke_opacity="0.3"))
    s.add(path("M23 110q8 20 2 40M65 96q-6 26 4 54", fill="none", stroke="#8aa6d4", stroke_width="0.8", stroke_opacity="0.4"))
    # footboard
    s.add(rect(6, 186, 88, 8, rx=2, fill=s.lg([(0, "#7a5034"), (1, "#3e2614")], 0, 0, 0, 1), stroke=INK, stroke_width="1"))
    return s.render()


@asset("p-barrel", "extended", "furniture", [1, 1], "Barrel", "Beczka")
def barrel(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    cx = cy = 50
    s.add(circle(cx + 4, cy + 5, 42, fill="#000", fill_opacity="0.4"))
    # staves visible at the rim (bulge) then the lid
    s.add(circle(cx, cy, 42, fill=s.rg([(0, "#a8784a"), (0.7, "#7a5232"), (1, "#3e2614")], cx=0.38, cy=0.35, r=0.7), stroke=INK, stroke_width="1.3"))
    st = "".join(f"M{f(cx + math.cos(a) * 33)} {f(cy + math.sin(a) * 33)}L{f(cx + math.cos(a) * 42)} {f(cy + math.sin(a) * 42)}"
                 for a in [2 * math.pi * k / 18 for k in range(18)])
    s.add(path(st, stroke="#2a1a0e", stroke_width="0.8"))
    for r, w in ((39.5, 3.4), (34.5, 2.2)):
        s.add(circle(cx, cy, r, fill="none", stroke="#2a2b30", stroke_width=f2(w + 0.8)))
        s.add(circle(cx, cy, r, fill="none", stroke="#6a6c76", stroke_width=f2(w)))
        s.add(circle(cx, cy, r, fill="none", stroke="#c4c6d0", stroke_width="0.5", stroke_opacity="0.5", transform="translate(-0.6 -0.6)"))
    # lid: boards
    lid = circle_d(cx, cy, 31)
    s.add(path(lid, fill="#2a1a0e"))
    s.add(g(planks(s, cx - 31, cy - 31, 62, 62, 5, "#8a6040", horizontal=False, joints=False, nails=False), clip_path=s.clip(circle_d(cx, cy, 30.4))))
    s.add(circle(cx, cy, 30.4, fill=s.rg([(0, "#fff", 0.15), (0.6, "#000", 0.0), (1, "#000", 0.35)], cx=0.4, cy=0.38, r=0.62)))
    s.add(rect(cx - 30, cy - 2.5, 60, 5, fill="#5a3a22", stroke="#2a1a0e", stroke_width="0.5"))
    s.add(circle(cx + 12, cy + 12, 3.2, fill="#3a2414", stroke="#1a0e06", stroke_width="0.6"))   # bung
    s.add(path("M24 24l6 3M70 72l5 4", stroke="#c9b48a", stroke_width="0.8", stroke_opacity="0.5"))
    return s.render()


@asset("p-crate", "extended", "furniture", [1, 1], "Crate", "Skrzynka")
def crate(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    box = rect_d(8, 8, 84, 84, 2)
    s.add(shadow(box, 4, 5, 0.5))
    s.add(path(box, fill="#3a2614", stroke=INK, stroke_width="1.3"))
    s.add(g(planks(s, 9, 9, 82, 82, 5, "#b0844e", horizontal=True, joints=False, nails=False), clip_path=s.clip(rect_d(9, 9, 82, 82))))
    # frame battens + diagonal brace
    wood = "#9a6e3e"
    for (x, y, w, h) in ((8, 8, 84, 10), (8, 82, 84, 10), (8, 8, 10, 84), (82, 8, 10, 84)):
        s.add(rect(x, y, w, h, fill=wood, stroke="#3a2614", stroke_width="0.6"))
        s.add(grain(x + 0.5, y + 0.5, w - 1, h - 1, rng, horizontal=w > h, color="#4a2e14", op=0.45))
    br = P([(18, 76), (24, 82), (82, 24), (76, 18)])
    s.add(path(br, fill="#000", fill_opacity="0.3", transform="translate(1 1.5)"))
    s.add(path(br, fill=wood, stroke="#3a2614", stroke_width="0.6"))
    s.add(path("M21 79L79 21", stroke="#4a2e14", stroke_width="0.5", stroke_opacity="0.5"))
    s.add(path(box, fill=cached(s, "toplight", lambda: s.lg([(0, "#fff", 0.18), (0.5, "#fff", 0), (1, "#000", 0.25)], 0, 0, 1, 1))))
    nails = [(13, 13), (87, 13), (13, 87), (87, 87), (50, 13), (50, 87), (13, 50), (87, 50), (30, 70), (70, 30)]
    s.add(path("".join(circle_d(x, y, 0.9) for x, y in nails), fill="#2a2420"))
    # stencilled mark
    s.add(path("M58 62l8 8m0 -8l-8 8M36 30h10v10h-10Z", fill="none", stroke="#3a2414", stroke_width="1.4", stroke_opacity="0.55"))
    s.add(path(box, fill="none", stroke=INK, stroke_width="1.3"))
    return s.render()


@asset("p-bookshelf", "extended", "furniture", [2, 0.5], "Bookshelf", "Regał z książkami")
def bookshelf(seed):
    """Seen from above: the top board of the case, with book spines/tops showing along the front."""
    s = Svg(200, 50, seed)
    rng = s.rng
    s.add(shadow(rect_d(2, 2, 196, 46, 2), 3, 4, 0.5))
    s.add(path(rect_d(2, 2, 196, 46, 2), fill="#2a1a0e", stroke=INK, stroke_width="1.2"))
    # back board
    s.add(rect(4, 4, 192, 9, fill=s.lg([(0, "#7a5232"), (1, "#4a301a")], 0, 0, 0, 1)))
    s.add(grain(5, 5, 190, 7, rng, horizontal=True, color="#2a1a0e", op=0.45))
    # books, tops seen from above: coloured rectangles with page edges
    cols = ["#7a1e1e", "#1e4a7a", "#2e6a3a", "#6a4a1e", "#4a2a6a", "#8a6a2a", "#3a3a3a", "#9a3a1a", "#1e5a5a"]
    for sec in range(3):
        x = 7 + sec * 63.3
        xe = x + 58
        while x < xe - 3:
            w = rng.uniform(3.2, 6.5)
            if x + w > xe:
                break
            depth = rng.uniform(22, 32)
            c = rng.choice(cols)
            if rng.random() < 0.07:   # a gap / leaning book
                x += w
                continue
            s.add(rect(x, 13, w - 0.4, depth, fill=c, stroke=shade(c, -0.45), stroke_width="0.35"))
            s.add(rect(x + 0.9, 14, max(0.6, w - 2.2), depth - 4, fill="#d9cba8"))         # page block
            s.add(line(x + 1.2, 15, x + 1.2, 13 + depth - 3, stroke="#fff", stroke_opacity="0.35", stroke_width="0.4"))
            s.add(rect(x, 13 + depth - 2.4, w - 0.4, 2.4, fill=shade(c, 0.15)))     # spine at the front
            if rng.random() < 0.4:
                s.add(line(x + 0.4, 13 + depth - 1.2, x + w - 0.8, 13 + depth - 1.2, stroke=GOLD, stroke_width="0.5"))
            x += w
        # a candle or a skull on some shelves
    s.add(rect(2, 41, 196, 7, rx=1.5, fill=s.lg([(0, "#9a6e46"), (1, "#5a3a22")], 0, 0, 0, 1), stroke=INK, stroke_width="0.9"))
    for x in (2, 65.3, 128.6, 192):
        s.add(rect(x, 3, 6, 45, fill=s.lg([(0, "#8a6040"), (1, "#4a2e18")], 0, 0, 1, 0), stroke=INK, stroke_width="0.7"))
    s.add(path(rect_d(2, 2, 196, 46, 2), fill="none", stroke=INK, stroke_width="1.2"))
    return s.render()


@asset("p-throne", "extended", "furniture", [1.5, 1.5], "Throne", "Tron")
def throne(seed):
    s = Svg(150, 150, seed)
    rng = s.rng
    # dais step
    s.add(shadow(rect_d(8, 8, 134, 134, 4), 5, 6, 0.45))
    s.add(path(rect_d(8, 8, 134, 134, 4), fill="#6a665c", stroke=INK, stroke_width="1.2"))
    s.add(path(rect_d(14, 14, 122, 122, 3), fill=s.lg([(0, "#a8a294"), (1, "#7a756a")], 0, 0, 1, 1), stroke="#3a3630", stroke_width="0.8"))
    # carpet runner down to the front edge
    s.add(rect(52, 100, 46, 42, fill="#8a1a20", stroke="#3a060a", stroke_width="0.6"))
    s.add(path("M56 100v42M94 100v42", stroke=GOLD, stroke_width="1.4"))
    # chair body
    gold = gold_grad(s)
    back = rect_d(28, 18, 94, 26, 6)
    s.add(path(back, fill="#000", fill_opacity="0.4", transform="translate(3 4)"))
    s.add(path(back, fill=gold, stroke="#4a3006", stroke_width="1.1"))
    # carved crest with a gem
    crest = smooth([(54, 20), (75, 6), (96, 20), (90, 30), (60, 30)], t=0.7)
    s.add(path(crest, fill=gold, stroke="#4a3006", stroke_width="1"))
    s.add(circle(75, 18, 5, fill=s.rg([(0, "#ffd0d6"), (0.4, "#d02040"), (1, "#4a0610")], cx=0.38, cy=0.35, r=0.7), stroke="#3a0408",
                 stroke_width="0.6"))
    # arms
    for x in (24, 108):
        s.add(rect(x + 2, 42 + 3, 18, 60, rx=6, fill="#000", fill_opacity="0.35"))
        s.add(rect(x, 42, 18, 60, rx=6, fill=gold, stroke="#4a3006", stroke_width="1"))
        s.add(circle(x + 9, 98, 7, fill=gold, stroke="#4a3006", stroke_width="0.9"))
        s.add(path(f"M{x + 4} 52h10M{x + 4} 60h10M{x + 4} 68h10", stroke="#7a5410", stroke_width="0.7"))
    # velvet seat + backrest cushion
    seat = rect_d(42, 42, 66, 58, 6)
    s.add(path(seat, fill=s.rg([(0, "#d0303a"), (0.7, "#8a1620"), (1, "#4a0610")], cx=0.4, cy=0.38, r=0.7), stroke="#3a060a", stroke_width="0.9"))
    tufts = [(58, 58), (75, 58), (92, 58), (58, 76), (75, 76), (92, 76), (66, 90), (84, 90)]
    s.add(path("".join(circle_d(x, y, 1.2) for x, y in tufts), fill=GOLD, stroke="#5a3a06", stroke_width="0.3"))
    s.add(path("M58 58L75 76L92 58M58 76L75 58L92 76", fill="none", stroke="#3a060a", stroke_width="0.6", stroke_opacity="0.5"))
    s.add(rect(36, 24, 78, 16, rx=5, fill=s.lg([(0, "#c02a34"), (1, "#5a0c14")], 0, 0, 0, 1), stroke="#3a060a", stroke_width="0.8"))
    s.add(speckle(s, 28, 18, 94, 26, 30, ["#fff8d0", "#7a5410"], rmin=0.3, rmax=0.8, op=0.4))
    return s.render()


@asset("p-rug", "extended", "furniture", [3, 2], "Rug", "Dywan", layer="terrain", defaultTint="#8e1b1b")
def rug(seed):
    """Ornamental carpet; the field colour is tintable (currentColor)."""
    s = Svg(300, 200, seed)
    rng = s.rng
    x, y, w, h = 14, 10, 272, 180
    body = rect_d(x, y, w, h, 2)
    s.add(path(body, fill="#000", fill_opacity="0.25", transform="translate(2 3)"))
    # fringe
    fr = "".join(f"M{f(x - 8)} {f(yy)}h8M{f(x + w)} {f(yy)}h8" for yy in [y + 3 + k * 3.4 for k in range(int((h - 4) / 3.4))])
    s.add(path(fr, stroke="#e8dcc0", stroke_width="1.2"))
    s.add(path(body, fill="currentColor", stroke="#2a0a08", stroke_width="1"))
    # outer border bands
    s.add(path(rect_d(x + 6, y + 6, w - 12, h - 12, 1), fill="none", stroke="#1e2a4a", stroke_width="8"))
    s.add(path(rect_d(x + 6, y + 6, w - 12, h - 12, 1), fill="none", stroke="#d9a531", stroke_width="1.2"))
    s.add(path(rect_d(x + 15, y + 15, w - 30, h - 30, 1), fill="none", stroke="#e8dcc0", stroke_width="2.5"))
    # border motif: small diamonds
    dm = []
    for k in range(int((w - 20) / 12)):
        cx = x + 14 + k * 12
        for cy in (y + 6, y + h - 6):
            dm.append(f"M{f(cx)} {f(cy - 3)}l3 3 -3 3 -3 -3Z")
    for k in range(int((h - 20) / 12)):
        cy = y + 14 + k * 12
        for cx in (x + 6, x + w - 6):
            dm.append(f"M{f(cx)} {f(cy - 3)}l3 3 -3 3 -3 -3Z")
    s.add(path("".join(dm), fill="#d9a531"))
    # central medallion
    cx, cy = x + w / 2, y + h / 2
    med = []
    for k in range(16):
        a = 2 * math.pi * k / 16
        rr = 50 if k % 2 == 0 else 38
        med.append((cx + math.cos(a) * rr * 1.25, cy + math.sin(a) * rr * 0.9))
    s.add(path(smooth(med, t=0.6), fill="#1e2a4a", stroke="#d9a531", stroke_width="1.4"))
    s.add(path(smooth([(cx + (px - cx) * 0.7, cy + (py - cy) * 0.7) for px, py in med], t=0.6), fill="#e8dcc0", stroke="#d9a531", stroke_width="1"))
    s.add(path(smooth([(cx + (px - cx) * 0.45, cy + (py - cy) * 0.45) for px, py in med], t=0.6), fill="currentColor", stroke="#1e2a4a", stroke_width="1.2"))
    s.add(path(P([(cx, cy - 14), (cx + 18, cy), (cx, cy + 14), (cx - 18, cy)]), fill="#d9a531", stroke="#1e2a4a", stroke_width="0.8"))
    # corner spandrels
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        ox, oy = (x + 20 if sx > 0 else x + w - 20), (y + 20 if sy > 0 else y + h - 20)
        s.add(path(f"M{f(ox)} {f(oy)}h{f(sx * 40)}q{f(-sx * 10)} {f(sy * 22)} {f(-sx * 40)} {f(sy * 26)}Z", fill="#1e2a4a", stroke="#d9a531",
                   stroke_width="0.9"))
    # pile texture + wear
    s.add(speckle(s, x, y, w, h, 700, ["#000", "#fff"], rmin=0.3, rmax=0.7, op=0.12, clip=s.clip(body)))
    s.add(path(blob(cx + 40, cy + 30, 40, 22, 9, 0.3, rng), fill="#000", fill_opacity="0.08"))
    s.add(path(body, fill=s.lg([(0, "#fff", 0.1), (1, "#000", 0.15)], 0, 0, 1, 1)))
    return s.render()
