"""Underdark group (u-), part 5: creatures seen from above, drawn full-body so they work as tokens - giant spider,
myconid adult, myconid sovereign, rothé (cave ox) and a swarm of cave bats. All face the top edge."""
import math

from lib import P, Svg, blob, blob_pts, circle, circle_d, ellipse, ellipse_d, f, f2, g, path, shade, shadow, smooth, speckle
from reg import asset
from ulib import G, GLOW_VIOLET, UINK, cap, halo, specks, spider

BEAST = ["creature", "monster", "underdark", "token", "stwór", "potwór", "podmrok", "żeton"]


def T(*extra):
    return BEAST + list(extra)


@asset("u-giant-spider", G, "tokens", [2, 2], "Giant spider", "Olbrzymi pająk", tags=T("spider", "giant", "pająk", "olbrzymi"))
def giant_spider(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(spider(s, 100, 106, 72, rng, body=("#1a0e0a", "#4a2a1a", "#8a5a3a"), leg="#3a2216", ink="#0a0604", eyes="#ff2a1a",
                 mark="#c8281a", sh=(6, 8), gloss=0.35, spread=1.0))
    # bristles on the abdomen
    br = []
    for _ in range(70):
        a, q = rng.uniform(0, 6.283), math.sqrt(rng.random())
        x, y = 100 + math.cos(a) * 20 * q, 106 + 26 + math.sin(a) * 27 * q
        b = math.atan2(y - 132, x - 100)
        br.append(f"M{f(x)} {f(y)}l{f(math.cos(b) * 2.6)} {f(math.sin(b) * 2.6)}")
    s.add(path("".join(br), stroke="#0a0604", stroke_width="0.5", stroke_opacity="0.6", stroke_linecap="round"))
    s.add(path("".join(br), stroke="#c8966a", stroke_width="0.3", stroke_opacity="0.35", stroke_linecap="round", transform="translate(-0.5 -0.5)"))
    return s.render()


def myconid(s, cx, cy, r, rng, pal, arms=True, frill=False, glow=None):
    """A walking mushroom-person from above: stubby fungal arms out from under a big cap, spore dust around."""
    out = []
    if glow:
        out.append(halo(s, cx, cy, r * 2.6, glow, 0.45))
    if arms:
        skin = shade(pal[2], -0.12, -0.15)
        for side in (1, -1):
            a = -math.pi / 2 + side * 1.45
            x0, y0 = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
            x1, y1 = cx + math.cos(a + side * 0.28) * r * 1.38, cy + math.sin(a + side * 0.28) * r * 1.38
            d = f"M{f(x0)} {f(y0)}Q{f(cx + math.cos(a) * r * 1.0)} {f(cy + math.sin(a) * r * 1.0)} {f(x1)} {f(y1)}"
            out.append(path(d, stroke="#000", stroke_opacity="0.4", stroke_width=f2(r * 0.36), fill="none", stroke_linecap="round",
                            transform=f"translate({f2(r * 0.12)} {f2(r * 0.16)})"))
            out.append(path(d, stroke=UINK, stroke_width=f2(r * 0.38), fill="none", stroke_linecap="round"))
            out.append(path(d, stroke=skin, stroke_width=f2(r * 0.3), fill="none", stroke_linecap="round"))
            out.append(path(d, stroke="#fff", stroke_opacity="0.3", stroke_width=f2(r * 0.09), fill="none", stroke_linecap="round",
                            transform=f"translate({f2(-r * 0.05)} {f2(-r * 0.05)})"))
            # knobbly fungal hand
            out.append(circle(x1, y1, r * 0.2, fill=shade(skin, -0.05), stroke=UINK, stroke_width=f2(r * 0.03)))
            out.append(specks(x1, y1, r * 0.14, rng, 4, shade(skin, 0.25), r * 0.03, r * 0.05, 0.9))
    out.append(cap(s, cx, cy, r, rng, pal, rings=2, spots=int(r * 0.4), scales=int(r * 0.6) if frill else 0, sh=0.8, gloss=0.3))
    if frill:
        fr = "".join(f"M{f(cx + math.cos(a) * r * 0.96)} {f(cy + math.sin(a) * r * 0.96)}l{f(math.cos(a) * r * 0.12)} {f(math.sin(a) * r * 0.12)}"
                     for a in [2 * math.pi * k / 30 for k in range(30)])
        out.append(path(fr, stroke=pal[0], stroke_width=f2(r * 0.05), stroke_linecap="round"))
    out.append(specks(cx, cy, r * 1.4, rng, int(r * 0.9), "#e8dcff", 0.3, max(0.5, r * 0.03), 0.75))
    return g(out)


MYCO = ("#4a2a4a", "#8a5a7a", "#d0a8b8", "#2a1428", "#f0dce4")
SOVEREIGN = ("#3a1a3a", "#7a3a6a", "#c890b0", "#1e0a1e", "#ffe0f0")


@asset("u-myconid", G, "tokens", [1, 1], "Myconid", "Mykonid", tags=T("myconid", "mushroom", "fungus", "mykonid", "grzyb"))
def myconid_adult(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(myconid(s, 50, 56, 28, rng, MYCO))
    return s.render()


@asset("u-myconid-sovereign", G, "tokens", [2, 2], "Myconid sovereign", "Mykonid władca",
       tags=T("myconid", "sovereign", "king", "boss", "mykonid", "władca", "król"))
def myconid_sovereign(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(myconid(s, 100, 104, 52, rng, SOVEREIGN, frill=True, glow=GLOW_VIOLET))
    # spore sacs swelling on the crown, glowing faintly
    for x, y, r in ((86, 84, 7), (104, 78, 6), (118, 90, 5)):
        s.add(halo(s, x, y, r * 2.6, GLOW_VIOLET, 0.5))
        s.add(circle(x, y, r, fill=s.rg([(0, "#ffffff"), (0.4, "#e8c8f8"), (1, "#8a5aa8")], cx=0.38, cy=0.35, r=0.7), stroke="#2a0a3a", stroke_width="0.6"))
    return s.render()


@asset("u-rothe", G, "tokens", [2, 2], "Rothé (cave ox)", "Rothé (jaskiniowy wół)",
       tags=T("rothe", "ox", "cattle", "beast", "herd", "wół", "bydło", "zwierzę"))
def rothe(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    cx, cy = 100, 112
    prof = [(0, -60), (26, -54), (42, -34), (44, -6), (38, 26), (32, 50), (16, 62), (0, 64)]
    right = [(cx + x + rng.uniform(-1, 1), cy + y) for x, y in prof]
    left = [(cx - x + rng.uniform(-1, 1), cy + y) for x, y in reversed(prof[1:-1])]
    body = smooth(right + left)
    legs = [(cx - 30, cy - 36), (cx + 30, cy - 36), (cx - 26, cy + 46), (cx + 26, cy + 46)]
    lg = "".join(ellipse_d(x + (6 if x > cx else -6), y, 7, 6) for x, y in legs)
    s.add(path(body, fill="#000", fill_opacity="0.4", transform="translate(6 8)"))
    s.add(path(lg, fill="#0a0a0e", stroke="#000", stroke_width="0.8"))
    # tail
    s.add(path(f"M{cx} {cy + 58}Q{cx + 8} {cy + 74} {cx + 2} {cy + 84}", stroke="#14121c", stroke_width="4", fill="none", stroke_linecap="round"))
    s.add(path(body, fill=s.rg([(0, "#6a6a8a"), (0.6, "#34344a"), (1, "#18182a")], cx=0.38, cy=0.36, r=0.72), stroke="#060608", stroke_width="1.2"))
    cl = s.clip(body)
    # shaggy fur: long strands flowing back from the spine
    fur = []
    for _ in range(260):
        x, y = cx + rng.uniform(-40, 40), cy + rng.uniform(-60, 60)
        side = 1 if x > cx else -1
        L = rng.uniform(5, 11)
        a = math.pi / 2 + side * rng.uniform(0.3, 0.9)
        fur.append(f"M{f(x)} {f(y)}q{f(math.cos(a) * L * 0.5 + side * 1.5)} {f(math.sin(a) * L * 0.5)} {f(math.cos(a) * L)} {f(math.sin(a) * L)}")
    fd = "".join(fur)
    s.add(g([path(fd, stroke="#0a0a12", stroke_width="1.1", fill="none", stroke_opacity="0.6", stroke_linecap="round"),
             path(fd, stroke="#a8a8c8", stroke_width="0.6", fill="none", stroke_opacity="0.55", stroke_linecap="round", transform="translate(-0.6 -0.6)")],
            clip_path=cl))
    s.add(path(f"M{cx} {cy - 52}Q{cx - 2} {cy} {cx} {cy + 54}", stroke="#0a0a12", stroke_width="2", fill="none", stroke_opacity="0.5"))
    # head with heavy brow and back-curving horns
    hx, hy = cx, cy - 66
    head = smooth(blob_pts(hx, hy, 18, 20, 10, 0.06, rng))
    for side in (1, -1):
        # broad musk-ox horns: boss on the brow sweeping out, down and forward
        h = (f"M{f(hx + side * 4)} {f(hy - 8)}C{f(hx + side * 30)} {f(hy - 20)} {f(hx + side * 48)} {f(hy - 6)} {f(hx + side * 44)} {f(hy + 14)}"
             f"C{f(hx + side * 42)} {f(hy + 22)} {f(hx + side * 36)} {f(hy + 20)} {f(hx + side * 36)} {f(hy + 14)}"
             f"C{f(hx + side * 38)} {f(hy + 2)} {f(hx + side * 26)} {f(hy - 6)} {f(hx + side * 6)} {f(hy + 2)}Z")
        s.add(path(h, fill="#000", fill_opacity="0.4", transform="translate(3 4)"))
        s.add(path(h, fill=s.lg([(0, "#f4ead0"), (0.6, "#b8a47a"), (1, "#5a4a2a")], 0, 0, 1, 1), stroke="#1a140a", stroke_width="0.9"))
        s.add(path("".join(f"M{f(hx + side * (12 + k * 6))} {f(hy - 10 - (k * 1.0) + (k * k * 0.5))}l{f(side * 1.5)} {f(5)}" for k in range(5)),
                   stroke="#5a4a2a", stroke_width="0.7", stroke_opacity="0.7"))
    s.add(path(head, fill=s.rg([(0, "#4a4a64"), (1, "#14141e")], cx=0.4, cy=0.36, r=0.7), stroke="#060608", stroke_width="1"))
    s.add(path(f"M{hx - 12} {hy - 6}Q{hx} {hy - 16} {hx + 12} {hy - 6}", stroke="#8a8aa8", stroke_width="1", fill="none", stroke_opacity="0.4"))
    s.add(ellipse(hx, hy - 14, 9, 6, fill="#2a2a38", stroke="#060608", stroke_width="0.6"))
    s.add(path(circle_d(hx - 3.5, hy - 15, 1.4) + circle_d(hx + 3.5, hy - 15, 1.4), fill="#000"))
    # pale eyes adapted to the dark
    s.add(path(circle_d(hx - 9, hy - 4, 1.8) + circle_d(hx + 9, hy - 4, 1.8), fill="#c8e0ff", stroke="#000", stroke_width="0.4"))
    return s.render()


def bat(s, cx, cy, span, ang, rng):
    """A bat with wings spread, seen from above: membrane between finger bones, furry body, ears."""
    c, s_ = math.cos(ang), math.sin(ang)

    def tr(u, v):
        return (cx + u * c - v * s_, cy + u * s_ + v * c)
    w = span / 2
    pts = []
    for side in (1, -1):
        seq = [(0.05, 0.12), (0.35, 0.32), (0.62, 0.38), (1.0, 0.18), (0.82, 0.02), (0.78, -0.12), (0.56, -0.08), (0.48, -0.26), (0.3, -0.12),
               (0.18, -0.3), (0.06, -0.22)]
        side_pts = [tr(side * u * w, -v * w) for u, v in seq]
        pts.append(side_pts if side > 0 else list(reversed(side_pts)))
    wing = P(pts[0] + pts[1])
    out = [path(wing, fill="#000", fill_opacity="0.35", transform=f"translate({f2(span * 0.14)} {f2(span * 0.18)})"),
           path(wing, fill="#2a1e24", stroke="#060404", stroke_width=f2(max(0.4, span * 0.012)), stroke_linejoin="round")]
    bones = []
    for side in (1, -1):
        sh_ = tr(side * 0.05 * w, -0.12 * w)
        el_ = tr(side * 0.35 * w, -0.32 * w)
        wr = tr(side * 0.6 * w, -0.3 * w)
        bones.append(f"M{f(sh_[0])} {f(sh_[1])}L{f(el_[0])} {f(el_[1])}L{f(wr[0])} {f(wr[1])}")
        for tip in ((1.0, 0.18), (0.78, -0.12), (0.48, -0.26)):
            t = tr(side * tip[0] * w, -tip[1] * w)
            bones.append(f"M{f(wr[0])} {f(wr[1])}L{f(t[0])} {f(t[1])}")
    out.append(path("".join(bones), stroke="#5a464e", stroke_width=f2(max(0.4, span * 0.018)), fill="none", stroke_linecap="round"))
    b0 = tr(0, -0.02 * w)
    out.append(ellipse(b0[0], b0[1], span * 0.07, span * 0.13, fill="#4a3a32", stroke="#060404", stroke_width="0.4",
                       transform=f"rotate({f(math.degrees(ang))} {f(b0[0])} {f(b0[1])})"))
    hd = tr(0, -0.2 * w)
    out.append(circle(hd[0], hd[1], span * 0.05, fill="#5a463a", stroke="#060404", stroke_width="0.4"))
    for side in (1, -1):
        e = tr(side * 0.05 * w, -0.3 * w)
        out.append(path(P([tr(side * 0.02 * w, -0.22 * w), e, tr(side * 0.07 * w, -0.2 * w)]), fill="#3a2a24"))
    return g(out)


@asset("u-cave-bats", G, "tokens", [1, 1], "Cave bat swarm", "Rój nietoperzy", tags=T("bats", "bat", "swarm", "nietoperze", "rój"))
def cave_bats(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    bats = [(44, 38, 48, -0.3), (72, 66, 34, 0.5), (26, 72, 28, -0.8), (78, 24, 22, 0.2), (16, 30, 18, -1.2), (52, 86, 18, 0.9)]
    for x, y, sp, a in bats:
        s.add(bat(s, x, y, sp, a, rng))
    return s.render()
