"""Shared helpers for the Woodland group (w-): branch skeletons with tips and twigs, compact branch drawing,
snow, lichen, strata and a few small decorations. Builds on lib.py / clib.py (same conventions)."""
import math

from clib import INK, LEAF_INK, leaf_d, leaves
from lib import P, blob, circle, circle_d, ellipse, f, f2, g, path, shade, smooth

G = "woodland"


def grow(x, y, a, L, w, depth, rng, segs, tips, spread=(0.35, 0.8), shrink=(0.55, 0.72), side=0.7, wob=0.28):
    """Recursive branch skeleton seen from above. segs gets (path d, width); tips gets (x, y, angle, length) of the last twigs."""
    pts = [(x, y)]
    for _ in range(4):
        a += rng.uniform(-wob, wob)
        x += math.cos(a) * L / 4
        y += math.sin(a) * L / 4
        pts.append((x, y))
    segs.append((smooth(pts, close=False), w))
    if depth > 0:
        n = 2 if depth > 1 else rng.choice([2, 3])
        for k in range(n):
            na = a + rng.uniform(*spread) * (1 if k % 2 == 0 else -1)
            grow(x, y, na, L * rng.uniform(*shrink), w * 0.62, depth - 1, rng, segs, tips, spread, shrink, side, wob)
        if rng.random() < side:
            mx, my = pts[2]
            grow(mx, my, a + rng.choice([-1, 1]) * rng.uniform(0.6, 1.1), L * 0.5, w * 0.55, depth - 1, rng, segs, tips, spread, shrink,
                 side * 0.8, wob)
    else:
        tips.append((x, y, a, L))


def draw_skel(skel, bark="#4a3020", ink=INK, sh=(4, 5), shop=0.35, snow=False):
    """Branches grouped by width (one path per width class keeps files small): shadow, outline, bark,
    lit upper edge, dark lower edge and optional snow on the lit side."""
    buckets = {}
    for d, w in skel:
        k = max(0.5, round(w * 2) / 2)
        buckets.setdefault(k, []).append(d)
    items = sorted(buckets.items(), key=lambda kv: -kv[0])

    def layer(color, wfn, cond=lambda w: True, **kw):
        return g([path("".join(ds), stroke=color, stroke_width=f2(wfn(w)), fill="none") for w, ds in items if cond(w)],
                 stroke_linecap="round", stroke_linejoin="round", **kw)

    parts = [layer("#000", lambda w: w, opacity=f2(shop), transform=f"translate({f2(sh[0])} {f2(sh[1])})"),
             layer(ink, lambda w: w + 1.4),
             layer(bark, lambda w: w),
             layer(shade(bark, 0.2), lambda w: max(0.4, w * 0.3), cond=lambda w: w > 1.2, transform="translate(-0.5 -0.5)", opacity="0.8"),
             layer(shade(bark, -0.25), lambda w: max(0.3, w * 0.16), cond=lambda w: w > 3, transform="translate(0.6 0.6)", opacity="0.6")]
    if snow:
        parts.append(layer("#f4f8fa", lambda w: max(0.5, w * 0.5), cond=lambda w: w > 0.9, transform="translate(-0.6 -0.8)", opacity="0.95"))
    return g(parts)


def twigs(tips, rng, color="#3a2a1e", n=(2, 4), k=(0.3, 0.6), w=0.7, prob=1.0, snow=False):
    """Fine twigs fanning out of every branch tip (bare crowns read as a lacy outline)."""
    d = []
    for x, y, a, L in tips:
        if rng.random() > prob:
            continue
        for _ in range(rng.randint(*n)):
            b = a + rng.uniform(-0.7, 0.7)
            l1 = L * rng.uniform(*k)
            mx, my = x + math.cos(b) * l1 * 0.5, y + math.sin(b) * l1 * 0.5
            b2 = b + rng.uniform(-0.4, 0.4)
            d.append(f"M{f(x)} {f(y)}Q{f(mx)} {f(my)} {f(mx + math.cos(b2) * l1 * 0.5)} {f(my + math.sin(b2) * l1 * 0.5)}")
    if not d:
        return ""
    dd = "".join(d)
    parts = [path(dd, stroke="#000", stroke_opacity="0.25", stroke_width=f2(w), fill="none", transform="translate(3 4)"),
             path(dd, stroke=color, stroke_width=f2(w), fill="none", stroke_linecap="round")]
    if snow:
        parts.append(path(dd, stroke="#f4f8fa", stroke_width=f2(w * 0.5), fill="none", stroke_linecap="round", transform="translate(-0.3 -0.4)",
                          opacity="0.8"))
    return g(parts)


def trunk_top(s, cx, cy, r, bark, rng, rings=True, hollow=False):
    """Where the branches meet: bark-rimmed knot, optional broken top with growth rings or a dark hollow."""
    parts = [circle(cx, cy, r, fill=s.rg([(0, shade(bark, 0.15)), (1, shade(bark, -0.15))], cx=0.38, cy=0.36, r=0.7), stroke=INK,
                    stroke_width="1.1")]
    if hollow:
        parts.append(ellipse(cx + r * 0.08, cy + r * 0.1, r * 0.55, r * 0.45, fill="#120c08", stroke=shade(bark, -0.3), stroke_width="0.6"))
    elif rings:
        parts.append(circle(cx, cy, r * 0.78, fill=s.rg([(0, "#cdb08a"), (1, "#8a6a48")], cx=0.4, cy=0.38, r=0.7)))
        parts.append(path("".join(circle_d(cx + rng.uniform(-0.3, 0.3), cy + rng.uniform(-0.3, 0.3), r * k) for k in (0.25, 0.45, 0.65)),
                          fill="none", stroke="#6a4a2a", stroke_width="0.4", stroke_opacity="0.7"))
    return g(parts)


def litter(cx, cy, r, rng, n, cols, L=(2.5, 4.5), ring=(0.0, 1.0)):
    return leaves(cx, cy, r, rng, n, cols, L=L, ring=ring)


def dry_tuft(cx, cy, size, rng, n=14):
    from clib import tuft
    return tuft(cx, cy, size, rng, cols=("#5a4a22", "#7a6a30", "#a08a44", "#c8b468"), n=n)


def snow_patch(s, cx, cy, rx, ry, rng, n=10, op=0.9):
    d = blob(cx, cy, rx, ry, n, 0.22, rng, rot=rng.uniform(0, 6.3))
    return g([path(d, fill="#b8c8d4", fill_opacity=f2(op * 0.7), transform="translate(1 1.4)"),
              path(d, fill=s.rg([(0, "#ffffff"), (0.7, "#eef4f8"), (1, "#d4e0e8")], cx=0.4, cy=0.38, r=0.7), fill_opacity=f2(op))])


def lichen(s, clip, x0, y0, w, h, rng, n, cols=("#d8a23a", "#b8c070", "#e8d890")):
    """Crusty lichen rosettes (clipped to a stone)."""
    out = []
    for _ in range(n):
        cx, cy = x0 + rng.uniform(0, w), y0 + rng.uniform(0, h)
        r = rng.uniform(1.2, 3.6) * max(1, w / 60)
        c = rng.choice(cols)
        d = blob(cx, cy, r, r * rng.uniform(0.7, 1), 8, 0.35, rng, rot=rng.uniform(0, 6.3))
        out.append(path(d, fill=c, fill_opacity="0.75"))
        out.append(path(d, fill="none", stroke=shade(c, 0.15), stroke_width="0.35", stroke_dasharray="0.8 0.6"))
    return g(out, clip_path=clip)


def strata(clip, cx, cy, rx, ry, rng, col, n=6, ang=None, op=0.45, w=0.8):
    """Layered sedimentary bands across a stone."""
    ang = rng.uniform(-0.5, 0.5) if ang is None else ang
    c, s_ = math.cos(ang), math.sin(ang)
    ds = []
    for i in range(n):
        o = (i + 0.5 - n / 2) / n * 2 * ry
        pts = []
        for k in range(9):
            t = k / 8 * 2 - 1
            u = t * rx * 1.3
            v = o + rng.uniform(-1, 1) * ry * 0.04
            pts.append((cx + u * c - v * s_, cy + u * s_ + v * c))
        ds.append(smooth(pts, close=False))
    d = "".join(ds)
    return g([path(d, fill="none", stroke=col, stroke_width=f2(w), stroke_opacity=f2(op)),
              path(d, fill="none", stroke="#fff", stroke_width=f2(w * 0.6), stroke_opacity=f2(op * 0.45), transform="translate(-0.5 -0.6)")],
             clip_path=clip)


def motes(s, cx, cy, r, rng, n, col="#e8d4ff"):
    """Soft glowing specks (radial gradient discs, no filters)."""
    gr = s.rg([(0, "#ffffff", 0.95), (0.25, col, 0.75), (1, col, 0)])
    out = []
    for _ in range(n):
        a, rr = rng.uniform(0, 6.3), r * math.sqrt(rng.random())
        out.append(circle(cx + math.cos(a) * rr, cy + math.sin(a) * rr, rng.uniform(1.6, 3.4), fill=gr))
    return g(out)


def clip_multi(s, ds):
    i = s.id("c")
    from lib import el
    s.defs.append(el("clipPath", "".join(path(d) for d in ds), id=i))
    return f"url(#{i})"


__all__ = ["G", "grow", "draw_skel", "twigs", "trunk_top", "litter", "dry_tuft", "snow_patch", "lichen", "strata", "motes", "clip_multi",
           "leaf_d", "LEAF_INK", "P", "ellipse"]
