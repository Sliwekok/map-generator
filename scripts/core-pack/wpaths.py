"""Woodland group (w-), part 3: chainable paths - dirt road (straight, bend, end, T-junction, crossroads),
cobblestone road (straight, bend, end), flagstone path (straight, bend) and forest trail (straight, bend).

Grid contract (same for every style, so pieces join on the grid and after 90 degree rotations):
- straight 1x2 (dirt also with a puddle): centre line x=50, enters the top edge and leaves the bottom edge;
- bend 2x2: enters the top edge at x=50 and leaves the right edge at y=150 (quarter circle, radius 150,
  centred on the top-right corner);
- end 1x1: enters the top edge at x=50 and stops inside the cell;
- T / crossroads 3x3: arms meet in the centre and leave the edges at their midpoints (x=150 / y=150).
Edge wobble, meander and wear fade to zero at the box edges, every piece is clipped to its box and nothing
that would be cut (tufts, puddles, roots) is placed within ~11 units of an edge, so the seams line up."""
import math

from clib import INK, MOSS, leaves, tuft
from lib import P, Svg, blob, circle, circle_d, ellipse, ellipse_d, f, f2, g, path, shade, smooth, speckle, vary
from nature import draw_branches, branch_path
from reg import asset
from terrain import box_clip
from wilds import ferns_small
from wlib import G, clip_multi

HW = {"dirt": 34, "cobble": 36, "flag": 34, "trail": 21}


def noise(rng, amp):
    ks = [(k, rng.uniform(0, 6.3), rng.uniform(0.4, 1.0)) for k in (2, 3, 5, 8)]
    tot = sum(w for _, _, w in ks)
    return lambda t: amp * 1.5 * sum(w * math.sin(2 * math.pi * k * t + p) for k, p, w in ks) / tot


class Arm:
    """A ribbon along a sampled centre line with wobbly edges. Offsets are measured from the ribbon's own edge,
    so layers (feather, rim, surface, worn centre) follow the same wiggle."""

    def __init__(self, pts, hw, rng, amp=3.0, meander=0.0, ext0=14.0, ext1=14.0, hwf=None, cap=False):
        self.hw, self.hwf, self.cap = hw, hwf or (lambda t: 1.0), cap
        self.ext0, self.ext1 = ext0, ext1
        self._frame(pts)
        if meander:
            m = noise(rng, meander)
            pts = [(x - ty * m(self.cum[i] / self.L) * self.env(i), y + tx * m(self.cum[i] / self.L) * self.env(i))
                   for i, ((x, y), (tx, ty)) in enumerate(zip(pts, self.tan))]
            self._frame(pts)
        self.nz = {1: noise(rng, amp), -1: noise(rng, amp)}

    def _frame(self, pts):
        self.pts = pts
        n = len(pts)
        self.tan = []
        for i in range(n):
            a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            self.tan.append(((b[0] - a[0]) / L, (b[1] - a[1]) / L))
        self.cum = [0.0]
        for i in range(1, n):
            self.cum.append(self.cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        self.L = self.cum[-1]

    def env(self, i):
        return math.sin(math.pi * self.cum[i] / self.L) ** 2

    def half(self, t, side):
        return self.hw * self.hwf(t) + self.nz[side](t) * math.sin(math.pi * t) ** 2

    def edge(self, side, off):
        out = []
        for i, ((x, y), (tx, ty)) in enumerate(zip(self.pts, self.tan)):
            t = self.cum[i] / self.L
            w = max(0.4, self.half(t, side) + off)
            out.append((x - ty * w * side, y + tx * w * side))
        (x0, y0), (tx0, ty0) = out[0], self.tan[0]
        (x1, y1), (tx1, ty1) = out[-1], self.tan[-1]
        head = [(x0 - tx0 * self.ext0, y0 - ty0 * self.ext0)] if self.ext0 else []
        tail = [(x1 + tx1 * self.ext1, y1 + ty1 * self.ext1)] if self.ext1 else []
        return head + out + tail

    def poly(self, off):
        l, r = self.edge(1, off), self.edge(-1, off)
        if self.cap:
            # round the tip: a half circle from the left edge round to the right edge
            (x, y), (tx, ty) = self.pts[-1], self.tan[-1]
            w = max(0.5, self.half(1.0, 1) + off)
            ang = math.atan2(ty, tx)
            arc = [(x + math.cos(ang + math.pi / 2 - k * math.pi / 6) * w + tx * w * 0.6 * math.sin(k * math.pi / 6),
                    y + math.sin(ang + math.pi / 2 - k * math.pi / 6) * w + ty * w * 0.6 * math.sin(k * math.pi / 6)) for k in range(1, 6)]
            return smooth(l + arc + r[::-1], t=0.9)
        return smooth(l, close=False) + "L" + smooth(r[::-1], close=False)[1:] + "Z"

    def at(self, t, o):
        """Point at arc-length fraction t, offset o to the left of the centre line; also returns the direction."""
        t = min(1.0, max(0.0, t))
        s_ = t * self.L
        i = 0
        while i < len(self.cum) - 2 and self.cum[i + 1] < s_:
            i += 1
        seg = (self.cum[i + 1] - self.cum[i]) or 1
        u = (s_ - self.cum[i]) / seg
        (x0, y0), (x1, y1) = self.pts[i], self.pts[i + 1]
        tx = self.tan[i][0] * (1 - u) + self.tan[i + 1][0] * u
        ty = self.tan[i][1] * (1 - u) + self.tan[i + 1][1] * u
        n = math.hypot(tx, ty) or 1
        tx, ty = tx / n, ty / n
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        return x - ty * o, y + tx * o, math.atan2(ty, tx)

    def line(self, o, t0=0.0, t1=1.0, ext=(12, 12), n=40):
        pts = [self.at(t0 + (t1 - t0) * k / n, o)[:2] for k in range(n + 1)]
        (x0, y0, a0), (x1, y1, a1) = self.at(t0, o), self.at(t1, o)
        if ext[0]:
            pts.insert(0, (x0 - math.cos(a0) * ext[0], y0 - math.sin(a0) * ext[0]))
        if ext[1]:
            pts.append((x1 + math.cos(a1) * ext[1], y1 + math.sin(a1) * ext[1]))
        return smooth(pts, close=False)


# ------------------------------------------------------------------ piece geometry

def straight(hw, rng, **kw):
    return [Arm([(50, y) for y in range(0, 201, 5)], hw, rng, **kw)]


def bend(hw, rng, **kw):
    pts = [(200 + math.cos(a) * 150, math.sin(a) * 150) for a in (math.pi - k * (math.pi / 2) / 48 for k in range(49))]
    pts[0], pts[-1] = (50, 0), (200, 150)
    return [Arm(pts, hw, rng, **kw)]


def end_piece(hw, rng, stop=66, taper=True, **kw):
    hwf = (lambda t: 1.0 if t < 0.4 else 1.0 - 0.38 * ((t - 0.4) / 0.6) ** 1.4) if taper else None
    return [Arm([(50, y) for y in range(0, stop + 1, 3)], hw, rng, ext1=0, hwf=hwf, cap=taper, **kw)]


def junction(hw, rng, dirs, **kw):
    arms = []
    ends = {"top": (150, 0), "bottom": (150, 300), "left": (0, 150), "right": (300, 150)}
    for d in dirs:
        x0, y0 = ends[d]
        pts = [(x0 + (150 - x0) * k / 30, y0 + (150 - y0) * k / 30) for k in range(31)]
        arms.append(Arm(pts, hw, rng, ext1=hw, **kw))
    return arms


def band_pts(arms, rng, density, pad=2.0):
    """Random points inside the ribbons (cheaper than speckling the whole box and clipping)."""
    out = []
    for a in arms:
        n = int(a.L * (2 * a.hw + 2 * pad) * density)
        for _ in range(n):
            out.append(a.at(rng.uniform(-0.02, 1.02), rng.uniform(-a.hw - pad, a.hw + pad))[:2])
    return out


def band_speckle(arms, rng, density, cols, rmin=0.3, rmax=1.1, op=0.55, pad=2.0):
    by = {}
    for x, y in band_pts(arms, rng, density, pad):
        by.setdefault(rng.choice(cols), []).append(circle_d(x, y, rng.uniform(rmin, rmax)))
    return g([path("".join(v), fill=c) for c, v in by.items()], opacity=f2(op))


def near_edge(x, y, W, H, m=11):
    return x < m or y < m or x > W - m or y > H - m


# ------------------------------------------------------------------ styles

def fill_union(arms, off, extra=(), **kw):
    return g([path(a.poly(off)) for a in arms] + [path(d) for d in extra], **kw)


def edge_tufts(s, arms, rng, W, H, step=13, cols=None, size=(7, 11), out=1.5, center=None, avoid=0.0):
    parts = []
    for a in arms:
        n = max(2, int(a.L / step))
        for k in range(n):
            t = (k + rng.uniform(0.2, 0.8)) / n
            side = rng.choice([-1, 1])
            o = (a.half(t, side) + rng.uniform(-3, out + 3)) * side
            x, y, _ = a.at(t, o)
            if near_edge(x, y, W, H) or (center and math.hypot(x - center[0], y - center[1]) < avoid):
                continue
            kw = {"cols": cols} if cols else {}
            parts.append(tuft(x, y, rng.uniform(*size), rng, n=12, **kw))
    return g(parts)


def dirt(s, arms, rng, W, H, center=None, puddle=False):
    hw = arms[0].hw
    disc = (lambda off: [circle_d(center[0], center[1], hw * 1.2 + off)]) if center else (lambda off: [])
    parts = [fill_union(arms, 13, disc(13), fill="#4a3822", opacity="0.12"),
             fill_union(arms, 6, disc(6), fill="#4a3822", opacity="0.2"),
             fill_union(arms, 0, disc(0), fill="#5e4630"),
             fill_union(arms, -4, disc(-4), fill="#7a5f3c"),
             fill_union(arms, -hw * 0.58, disc(-hw * 0.58), fill="#9a7c50", opacity="0.4")]
    clip = clip_multi(s, [a.poly(0) for a in arms] + disc(0))
    det = [band_speckle(arms, rng, 0.02, ["#3e2e1a", "#a88a60", "#5a4630", "#c4a878"], rmin=0.3, rmax=1.2)]
    ruts = []
    for a in arms:
        t1 = 0.72 if center else (0.8 if a.cap else 1.0)
        for o in (-hw * 0.42, hw * 0.42):
            ruts.append(a.line(o, t1=t1, ext=(a.ext0, a.ext1 if t1 == 1.0 else 0)))
    rd = "".join(ruts)
    det.append(path(rd, stroke="#3e2c18", stroke_width="5", stroke_opacity="0.3", fill="none"))
    det.append(path(rd, stroke="#b49470", stroke_width="1", stroke_opacity="0.3", fill="none", transform="translate(-2 -2)"))
    # a little grass survives on the crown of the road between the ruts
    for a in arms:
        for k in range(int(a.L / 34)):
            x, y, _ = a.at(rng.uniform(0.1, 0.9), rng.uniform(-4, 4))
            if not near_edge(x, y, W, H) and not (center and math.hypot(x - center[0], y - center[1]) < hw * 1.3):
                det.append(tuft(x, y, rng.uniform(4, 6), rng, n=8))
    from clib import pebbles
    peb = []
    for x, y in band_pts(arms, rng, 0.0016, -4):
        r = rng.uniform(0.9, 2.2)
        d = blob(x, y, r, r * 0.75, 6, 0.2, rng, rot=rng.uniform(0, 6.3))
        peb.append(path(d, fill="#000", fill_opacity="0.3", transform="translate(0.5 0.7)"))
        peb.append(path(d, fill=vary("#8a7a62", rng, l=0.08), stroke="#3a2e1e", stroke_width="0.3"))
    det.append(g(peb))
    if puddle:
        a = arms[0]
        x, y, ang = a.at(rng.uniform(0.35, 0.65), rng.uniform(-8, 8))
        d = blob(x, y, 9, 15, 10, 0.25, rng)
        det.append(path(d, fill="#3a2c1a", transform="translate(0.8 1.2)"))
        from clib import water
        det.append(water(s, d, x - 9, y - 15, x + 9, y + 15, rng, pal=("#3a4442", "#55625e", "#7a8a84", "#e0e8e4"), ripples=2, sparkle=4))
    parts.append(g(det, clip_path=clip))
    if arms[0].cap:
        x, y, ang = arms[0].at(1.0, 0)
        fl = "".join(blob(x + rng.uniform(-hw, hw) * 0.8, y + rng.uniform(4, 26), rng.uniform(3, 7), rng.uniform(2, 4), 7, 0.4, rng,
                          rot=rng.uniform(0, 6.3)) for _ in range(7))
        parts.append(path(fl, fill="#6a5034", fill_opacity="0.55"))
    parts.append(edge_tufts(s, arms, rng, W, H, center=center, avoid=hw * 1.75))
    return parts


def stone_poly(corners, rng, gap, jit=0.0, inward=0.0, t=0.35):
    cx = sum(x for x, _ in corners) / 4
    cy = sum(y for _, y in corners) / 4
    out = []
    for i in range(4):
        x, y = corners[i]
        L = math.hypot(cx - x, cy - y) or 1
        k = gap + rng.uniform(0, inward)
        out.append((x + (cx - x) / L * k, y + (cy - y) / L * k))
    pts = []
    for i in range(4):
        a, b = out[i], out[(i + 1) % 4]
        pts.append(a)
        pts.append(((a[0] + b[0]) / 2 + rng.uniform(-jit, jit), (a[1] + b[1]) / 2 + rng.uniform(-jit, jit)))
    return smooth(pts, t=t)


def dome(s):
    cache = s.__dict__.setdefault("_cache", {})
    if "dome" not in cache:
        cache["dome"] = s.rg([(0, "#fff", 0.38), (0.45, "#fff", 0.05), (0.75, "#000", 0.05), (1, "#000", 0.38)], cx=0.34, cy=0.3, r=0.85)
    return cache["dome"]


def lay_stone(s, d, col):
    return [path(d, fill="#000", fill_opacity="0.5", transform="translate(0.6 0.8)"),
            path(d, fill=col, stroke=shade(col, -0.45), stroke_width="0.4"),
            path(d, fill=dome(s))]


def cobble(s, arms, rng, W, H, end_row=False):
    a = arms[0]
    hw = a.hw
    parts = [fill_union(arms, 9, fill="#4a3822", opacity="0.16"),
             fill_union(arms, 4, fill="#4a3822", opacity="0.25"),
             fill_union(arms, 0, fill="#3e382c")]
    clip = clip_multi(s, [x.poly(0) for x in arms])
    det = [band_speckle(arms, rng, 0.03, [MOSS[1], MOSS[0], "#6a5a40"], rmin=0.4, rmax=1.3, op=0.7)]
    cols = ["#8e8b84", "#7e7a72", "#9a958a", "#a8a090", "#857e70"]
    # kerb stones along both edges
    for side in (1, -1):
        sp = 0.0
        while sp < a.L - 0.1:
            ln = min(rng.uniform(20, 30), a.L - sp)
            if a.L - sp - ln < 10:
                ln = a.L - sp
            t0, t1 = sp / a.L, (sp + ln) / a.L
            o0, o1 = (hw - 8.5) * side, (hw - 0.5) * side
            cs = [a.at(t0, o0)[:2], a.at(t0, o1)[:2], a.at(t1, o1)[:2], a.at(t1, o0)[:2]]
            det += lay_stone(s, stone_poly(cs, rng, 0.8, jit=0.5), vary("#8a867c", rng, l=0.05))
            sp += ln
    # interior cobbles in rows across the road (rows start exactly at both ends of the piece)
    Lr = a.L - (9 if end_row else 0)
    N = max(1, round(Lr / 13))
    for r in range(N):
        t0, t1 = r / N * Lr / a.L, (r + 1) / N * Lr / a.L
        o = -(hw - 9) + rng.uniform(-6, 0)
        while o < hw - 9:
            w = rng.uniform(9, 14.5)
            o0, o1 = max(o, -(hw - 9)), min(o + w, hw - 9)
            if o1 - o0 > 3:
                if rng.random() < 0.035:
                    det.append(tuft(*a.at((t0 + t1) / 2, (o0 + o1) / 2)[:2], 4.5, rng, n=8))
                else:
                    cs = [a.at(t0, o0)[:2], a.at(t0, o1)[:2], a.at(t1, o1)[:2], a.at(t1, o0)[:2]]
                    det += lay_stone(s, stone_poly(cs, rng, 0.9, jit=0.7, inward=0.6), vary(rng.choice(cols), rng, l=0.05))
            o += w
    if end_row:
        o = -(hw - 9)
        while o < hw - 9 - 0.1:
            w = min(rng.uniform(14, 20), hw - 9 - o)
            cs = [a.at(Lr / a.L, o)[:2], a.at(Lr / a.L, o + w)[:2], a.at(1.0, o + w)[:2], a.at(1.0, o)[:2]]
            det += lay_stone(s, stone_poly(cs, rng, 0.8, jit=0.5), vary("#8a867c", rng, l=0.05))
            o += w
        x, y, ang = a.at(1.0, 0)
        dd = blob(x, y + 16, hw * 0.9, 16, 10, 0.25, rng)
        parts.append(path(dd, fill="#5a4630", fill_opacity="0.5"))
        # loose cobbles kicked off the end of the road
        x, y, ang = a.at(1.0, 0)
        for _ in range(9):
            px, py = x + rng.uniform(-hw, hw) * 0.8, y + rng.uniform(6, 26)
            d = stone_poly([(px - 5, py - 4), (px + 5, py - 4), (px + 5, py + 4), (px - 5, py + 4)], rng, 0.5, jit=0.8)
            parts.append(g(lay_stone(s, d, vary(rng.choice(cols), rng, l=0.05))))
    parts.insert(3, g(det, clip_path=clip))
    parts.append(edge_tufts(s, arms, rng, W, H, step=15, out=2))
    return parts


def flagstone(s, arms, rng, W, H):
    a = arms[0]
    hw = a.hw
    parts = [fill_union(arms, 6, fill="#3a4a20", opacity="0.18"), fill_union(arms, 0, fill="#4a5a2a")]
    clip = clip_multi(s, [x.poly(0) for x in arms])
    bl = []
    for x, y in band_pts(arms, rng, 0.06):
        b = rng.uniform(-2.2, -0.9)
        bl.append(f"M{f(x)} {f(y)}l{f(math.cos(b) * 2.6)} {f(math.sin(b) * 2.6)}")
    det = [path("".join(bl[::2]), stroke="#6e8a3a", stroke_width="0.6", fill="none"),
           path("".join(bl[1::2]), stroke="#2e3e18", stroke_width="0.6", fill="none")]
    N = max(1, round(a.L / 27))
    for r in range(N):
        t0, t1 = r / N, (r + 1) / N
        k = rng.choice([1, 2, 2, 2, 3])
        cuts = sorted(rng.uniform(-hw * 0.5, hw * 0.5) for _ in range(k - 1)) if k > 1 else []
        edges = [-(hw - 2)] + cuts + [hw - 2]
        for i in range(len(edges) - 1):
            o0, o1 = edges[i], edges[i + 1]
            if o1 - o0 < 8:
                continue
            cs = [a.at(t0, o0)[:2], a.at(t0, o1)[:2], a.at(t1, o1)[:2], a.at(t1, o0)[:2]]
            d = stone_poly(cs, rng, 1.8, jit=1.4, inward=2.6, t=0.25)
            c = vary(rng.choice(["#a09a8c", "#948e80", "#aaa292", "#8e8a80"]), rng, l=0.04)
            det.append(path(d, fill="#000", fill_opacity="0.45", transform="translate(1 1.4)"))
            det.append(path(d, fill=c, stroke=INK, stroke_width="0.6"))
            det.append(path(d, fill=dome(s), opacity="0.55"))
            if rng.random() < 0.3:
                x, y, ang = a.at((t0 + t1) / 2, (o0 + o1) / 2)
                det.append(path(f"M{f(x - 5)} {f(y - 2)}l4 2l3 -1l4 3", stroke=shade(c, -0.45), stroke_width="0.6", fill="none",
                                transform=f"rotate({f(math.degrees(ang))} {f(x)} {f(y)})"))
            if rng.random() < 0.35:
                x, y, _ = a.at(rng.uniform(t0, t1), rng.uniform(o0, o1))
                det.append(path(blob(x, y, 3.5, 2.5, 7, 0.4, rng), fill=MOSS[1], fill_opacity="0.75"))
    parts.append(g(det, clip_path=clip))
    parts.append(edge_tufts(s, arms, rng, W, H, step=12, out=2))
    return parts


def trail(s, arms, rng, W, H):
    a = arms[0]
    parts = [fill_union(arms, 14, fill="#3a2c1c", opacity="0.12"), fill_union(arms, 7, fill="#3a2c1c", opacity="0.2"),
             fill_union(arms, 0, fill="#4a3826"), fill_union(arms, -5, fill="#5e4a32")]
    clip = clip_multi(s, [x.poly(0) for x in arms] + [x.poly(7) for x in arms])
    det = [band_speckle(arms, rng, 0.025, ["#2a1e12", "#7a6244", "#3e3020"], pad=8, op=0.6)]
    n = int(a.L * 0.9)
    lv = []
    for _ in range(n):
        x, y, _ = a.at(rng.uniform(0, 1), rng.uniform(-a.hw - 6, a.hw + 6))
        lv.append((x, y))
    by = {}
    from clib import leaf_d
    for x, y in lv:
        c = rng.choice(["#6b4a28", "#8a6232", "#4a3520", "#7a7030", "#5a5a24", "#9a5a22"])
        by.setdefault(c, []).append(leaf_d(x, y, rng.uniform(2.2, 3.8), rng.uniform(0, 6.3)))
    det.append(g([path("".join(v), fill=c) for c, v in by.items()], opacity="0.85"))
    nd = []
    for _ in range(int(a.L * 0.5)):
        x, y, _ = a.at(rng.uniform(0, 1), rng.uniform(-a.hw, a.hw))
        b = rng.uniform(0, 6.3)
        nd.append(f"M{f(x)} {f(y)}l{f(math.cos(b) * 3)} {f(math.sin(b) * 3)}")
    det.append(path("".join(nd), stroke="#a07040", stroke_width="0.45", stroke_opacity="0.7"))
    parts.append(g(det, clip_path=clip))
    # roots snaking across the trail
    roots = []
    for k in range(max(1, int(a.L / 70))):
        t = (k + rng.uniform(0.3, 0.7)) / max(1, int(a.L / 70))
        side = rng.choice([-1, 1])
        x, y, ang = a.at(t, (a.hw + 12) * side)
        if near_edge(x, y, W, H, 18):
            continue
        branch_path(x, y, ang - side * math.pi / 2 + rng.uniform(-0.5, 0.5), a.hw * rng.uniform(1.8, 2.4), 2.6, rng, 1, roots)
    if roots:
        parts.append(g(draw_branches(roots, bark="#6e5038", sh=(1, 1.3)), clip_path=box_clip(s, W, H), opacity="0.9"))
    for k in range(max(1, int(a.L / 90))):
        t = (k + rng.uniform(0.2, 0.8)) / max(1, int(a.L / 90))
        side = rng.choice([-1, 1])
        x, y, _ = a.at(t, (a.half(t, side) + 12) * side)
        if not near_edge(x, y, W, H, 20):
            parts.append(ferns_small(s, x, y, rng))
    parts.append(edge_tufts(s, arms, rng, W, H, step=11, out=4, cols=("#22381a", "#34502a", "#4f7034", "#7a9a4e")))
    return parts


# ------------------------------------------------------------------ assets

def piece(aid, en, pl, cells, tags, build):
    @asset(aid, G, "terrain", cells, en, pl, tags=["path", "road", "ścieżka", "droga"] + tags)
    def fn(seed):
        W, H = cells[0] * 100, cells[1] * 100
        s = Svg(W, H, seed)
        s.add(g(build(s, s.rng, W, H), clip_path=box_clip(s, W, H)))
        return s.render()
    return fn


D = HW["dirt"]
piece("w-path-dirt", "Dirt road", "Polna droga", [1, 2], ["dirt", "straight", "polna", "prosta"],
      lambda s, rng, W, H: dirt(s, straight(D, rng, amp=3.5, meander=5), rng, W, H))
piece("w-path-dirt-puddle", "Dirt road with puddle", "Polna droga z kałużą", [1, 2], ["dirt", "straight", "puddle", "polna", "kałuża"],
      lambda s, rng, W, H: dirt(s, straight(D, rng, amp=3.5, meander=5), rng, W, H, puddle=True))
piece("w-path-dirt-bend", "Dirt road bend", "Zakręt polnej drogi", [2, 2], ["dirt", "bend", "curve", "polna", "zakręt"],
      lambda s, rng, W, H: dirt(s, bend(D, rng, amp=3.5, meander=4), rng, W, H))
piece("w-path-dirt-end", "Dirt road end", "Koniec polnej drogi", [1, 1], ["dirt", "end", "polna", "koniec"],
      lambda s, rng, W, H: dirt(s, end_piece(D, rng, amp=3), rng, W, H))
piece("w-path-dirt-t", "Dirt road T-junction", "Rozwidlenie polnej drogi", [3, 3], ["dirt", "junction", "fork", "polna", "rozwidlenie"],
      lambda s, rng, W, H: dirt(s, junction(D, rng, ("top", "left", "right"), amp=3.5, meander=4), rng, W, H, center=(150, 150)))
piece("w-path-dirt-cross", "Dirt crossroads", "Skrzyżowanie polnych dróg", [3, 3], ["dirt", "crossroads", "polna", "skrzyżowanie", "rozstaje"],
      lambda s, rng, W, H: dirt(s, junction(D, rng, ("top", "bottom", "left", "right"), amp=3.5, meander=4), rng, W, H, center=(150, 150)))

C = HW["cobble"]
piece("w-path-cobble", "Cobblestone road", "Brukowana droga", [1, 2], ["cobblestone", "stone", "straight", "bruk", "prosta"],
      lambda s, rng, W, H: cobble(s, straight(C, rng, amp=0.8), rng, W, H))
piece("w-path-cobble-bend", "Cobblestone road bend", "Zakręt brukowanej drogi", [2, 2], ["cobblestone", "bend", "bruk", "zakręt"],
      lambda s, rng, W, H: cobble(s, bend(C, rng, amp=0.8), rng, W, H))
piece("w-path-cobble-end", "Cobblestone road end", "Koniec brukowanej drogi", [1, 1], ["cobblestone", "end", "bruk", "koniec"],
      lambda s, rng, W, H: cobble(s, end_piece(C, rng, stop=62, taper=False, amp=0.8), rng, W, H, end_row=True))

F = HW["flag"]
piece("w-path-flagstone", "Flagstone path", "Ścieżka z płyt", [1, 2], ["flagstone", "stone", "garden", "płyty", "kamienna", "ogród"],
      lambda s, rng, W, H: flagstone(s, straight(F, rng, amp=1.5, meander=3), rng, W, H))
piece("w-path-flagstone-bend", "Flagstone path bend", "Zakręt ścieżki z płyt", [2, 2], ["flagstone", "bend", "płyty", "zakręt"],
      lambda s, rng, W, H: flagstone(s, bend(F, rng, amp=1.5, meander=3), rng, W, H))

T = HW["trail"]
piece("w-path-trail", "Forest trail", "Leśna ścieżka", [1, 2], ["trail", "forest", "footpath", "szlak", "leśna"],
      lambda s, rng, W, H: trail(s, straight(T, rng, amp=4, meander=9), rng, W, H))
piece("w-path-trail-bend", "Forest trail bend", "Zakręt leśnej ścieżki", [2, 2], ["trail", "forest", "bend", "szlak", "leśna", "zakręt"],
      lambda s, rng, W, H: trail(s, bend(T, rng, amp=4, meander=8), rng, W, H))
