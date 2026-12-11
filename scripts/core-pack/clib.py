"""Core-pack helpers: foliage, stone, water, earth and token pieces on top of lib.py / hlib.py.

Same conventions as the other packs: top-down, 100 viewBox units per grid cell, light from the
top-left, soft stacked-copy shadows (lib.shadow), no filters / <style> / external references.
"""
import math

from lib import (P, Svg, blob, blob_pts, circle, circle_d, el, ellipse, ellipse_d, f, f2, g, line, mix, path, rect, rect_d,
                 rot_pts, shade, shadow, smooth, speckle, vary)

# ------------------------------------------------------------------ palette

INK = "#1e140c"
LEAF = ("#1c3613", "#2f5a1d", "#4f8a2b", "#8dbb4a")        # dark, mid, light, highlight (broadleaf)
LEAF_AUT = ("#4a2108", "#8a3d10", "#c4671c", "#efb04a")
PINE = ("#13301f", "#255a3a", "#3f8352", "#86bd7c")
LEAF_INK = "#0d1a08"
STONE = "#8d8a80"
STONE_D = "#3c3a35"
STONE_L = "#cfcabb"
MOSS = ("#33501a", "#55782a", "#8aa83f")
WATER = ("#12384a", "#1f5d73", "#3f8c99", "#9fd0cc")      # deep, mid, shallow, foam
MUD = "#4f3b26"
DIRT = "#6e5435"
BARK = "#4a3020"
WOOD = "#7a5232"
GOLD = "#d9a531"
GOLD_D = "#7a5410"
IRONC = "#4a4c54"


def cached(s, key, make):
    """One shared def (gradient, clip...) per document for things drawn many times."""
    cache = s.__dict__.setdefault("_cache", {})
    if key not in cache:
        cache[key] = make()
    return cache[key]


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ foliage


def leaf_d(x, y, L, a):
    """A tiny pointed leaf (two quadratic curves) of length L at angle a."""
    c, s_ = math.cos(a), math.sin(a)
    tx, ty = x + c * L, y + s_ * L
    w = L * 0.42
    mx, my = x + c * L * 0.5, y + s_ * L * 0.5
    return (f"M{f(x)} {f(y)}Q{f(mx - s_ * w)} {f(my + c * w)} {f(tx)} {f(ty)}"
            f"Q{f(mx + s_ * w)} {f(my - c * w)} {f(x)} {f(y)}Z")


def leaves(cx, cy, r, rng, n, cols, L=(2.2, 4.2), bias=0.0, ring=(0.0, 1.0)):
    """Scatter leaves in a disc. bias>0 pushes the first colours (highlights) toward the top-left."""
    by = {c: [] for c in cols}
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        rr = r * math.sqrt(rng.uniform(ring[0] ** 2, ring[1] ** 2))
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        # light side = top-left: choose brighter colours there
        lit = -(math.cos(a) + math.sin(a)) * 0.7071 * (rr / max(r, 1e-6))
        k = rng.random() + bias * lit
        idx = min(len(cols) - 1, max(0, int((1 - k) * len(cols) * 0.999))) if bias else rng.randrange(len(cols))
        by[cols[idx]].append(leaf_d(x, y, rng.uniform(*L), rng.uniform(0, 2 * math.pi)))
    return g([path("".join(v), fill=c) for c, v in by.items() if v])


def lobes_d(cx, cy, R, lr, n, rng, irr=0.12, rot=0.0):
    """Union of n circles of radius ~lr on a ring of radius R plus a filler disc (scalloped crown)."""
    ds = [circle_d(cx, cy, max(R, lr) * 0.98)]
    for i in range(n):
        a = rot + 2 * math.pi * (i + rng.uniform(-0.18, 0.18)) / n
        rr = R * (1 + rng.uniform(-irr, irr))
        ds.append(circle_d(cx + math.cos(a) * rr, cy + math.sin(a) * rr, lr * (1 + rng.uniform(-irr, irr) * 1.6)))
    return "".join(ds)


def canopy(s, cx, cy, r, rng, pal=LEAF, lobes=12, ink=LEAF_INK, detail=1.0, sh=True, flowers=None, fruit=None):
    """Broadleaf crown seen from above: scalloped silhouette, three stacked tiers of leaf clusters,
    each lit from the top-left, then hundreds of leaves and a few dark gaps between clusters."""
    dark, mid, light, hi = pal
    parts = []
    outer = lobes_d(cx, cy, r * 0.74, r * 0.30, lobes, rng)
    if sh:
        parts.append(shadow(outer, r * 0.16, r * 0.2, 0.42, soft=4))
    # tier 0 - outline + body
    gr0 = s.rg([(0, mid), (0.55, shade(dark, 0.04)), (1, shade(dark, -0.04))], cx=0.38, cy=0.34, r=0.72)
    parts.append(path(outer, fill="none", stroke=ink, stroke_width=f2(max(1.2, r * 0.035)), stroke_linejoin="round"))
    parts.append(path(outer, fill=gr0))
    # cluster gradient used by every cluster of the upper tiers (objectBoundingBox, so one def serves all)
    grc = s.rg([(0, hi), (0.35, light), (0.8, mid), (1, shade(mid, -0.06))], cx=0.36, cy=0.32, r=0.75)
    grc2 = s.rg([(0, shade(hi, 0.06)), (0.4, light), (1, shade(mid, 0.02))], cx=0.36, cy=0.32, r=0.75)
    tiers = [(0.66, 0.27, lobes, grc, 0.0), (0.42, 0.24, max(6, lobes - 4), grc, -0.05), (0.17, 0.22, 4, grc2, -0.09)]
    for R, lr, n, gr, off in tiers:
        ox, oy = cx + off * r, cy + off * r
        cl = []
        for i in range(n):
            a = rng.uniform(0, 0.4) + 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / n
            rr = R * r * (1 + rng.uniform(-0.15, 0.15))
            x, y = ox + math.cos(a) * rr, oy + math.sin(a) * rr
            cl.append((x, y, lr * r * (1 + rng.uniform(-0.2, 0.25))))
        # clusters further from the light are drawn first, so lit ones overlap them
        cl.sort(key=lambda c: -(c[0] + c[1]))
        for x, y, rad in cl:
            d = blob(x, y, rad, rad * rng.uniform(0.85, 1.0), 9, 0.1, rng, rot=rng.uniform(0, 6.3))
            parts.append(path(d, fill="#000", fill_opacity="0.22", transform=f"translate({f2(rad * 0.12)} {f2(rad * 0.16)})"))
            parts.append(path(d, fill=gr, stroke=ink, stroke_opacity="0.35", stroke_width=f2(max(0.4, r * 0.012))))
    # leaf texture
    n = int(r * r * 0.045 * detail)
    parts.append(g(leaves(cx - r * 0.04, cy - r * 0.04, r * 0.9, rng, n, [hi, light, mid, dark], L=(r * 0.03, r * 0.055), bias=1.2),
                   opacity="0.75"))
    if flowers:
        fl = "".join(circle_d(cx + math.cos(a) * rr, cy + math.sin(a) * rr, rng.uniform(0.7, 1.3) * r / 40)
                     for a, rr in ((rng.uniform(0, 6.3), r * math.sqrt(rng.uniform(0.02, 0.8))) for _ in range(int(r * 0.9))))
        parts.append(path(fl, fill=flowers, stroke=shade(flowers, -0.35), stroke_width="0.25"))
    if fruit:
        fr = []
        for _ in range(int(r * 0.25)):
            a, rr = rng.uniform(0, 6.3), r * math.sqrt(rng.uniform(0.05, 0.75))
            x, y, rad = cx + math.cos(a) * rr, cy + math.sin(a) * rr, r * 0.045
            fr.append(g([circle(x, y, rad, fill=fruit, stroke=shade(fruit, -0.4), stroke_width="0.35"),
                         circle(x - rad * 0.35, y - rad * 0.35, rad * 0.35, fill="#fff", fill_opacity="0.55")]))
        parts.append(g(fr))
    # rim light on the lit side of the crown
    parts.append(path(f"M{f(cx - r * 0.9)} {f(cy + r * 0.05)}A{f(r * 0.92)} {f(r * 0.92)} 0 0 1 {f(cx + r * 0.05)} {f(cy - r * 0.9)}",
                      fill="none", stroke=hi, stroke_opacity="0.25", stroke_width=f2(r * 0.05), stroke_linecap="round"))
    return g(parts)


def frond_d(cx, cy, a, R, w, rng, teeth=7):
    """A serrated conifer branch seen from above, from the trunk (cx, cy) out to radius R."""
    c, s_ = math.cos(a), math.sin(a)
    left, right = [], []
    m = teeth * 2
    for j in range(1, m):
        t = j / m
        hw = w * min(1.0, t * 3.2) * (1 - t) ** 0.55 * (1.3 if j % 2 else 0.75)
        hw *= 1 + rng.uniform(-0.1, 0.1)
        ax, ay = cx + c * R * t, cy + s_ * R * t
        left.append((ax - s_ * hw, ay + c * hw))
        right.append((ax + s_ * hw, ay - c * hw))
    tip = (cx + c * R, cy + s_ * R)
    return P([(cx, cy)] + left + [tip] + right[::-1])


def conifer(s, cx, cy, r, rng, pal=PINE, ink=LEAF_INK, tiers=5, snow=False, fronds=15):
    """Pine/fir from above: tiers of serrated branches, each tier smaller, brighter and nudged toward the light."""
    dark, mid, light, hi = pal
    parts = []
    allb = []
    for t in range(tiers):
        k = t / max(1, tiers - 1)
        R = r * (1.0 - 0.72 * k)
        ox, oy = cx - k * r * 0.07, cy - k * r * 0.07
        n = max(7, int(fronds - t * 2))
        rot = rng.uniform(0, 6.3)
        fr = [frond_d(ox, oy, rot + 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / n, R * rng.uniform(0.86, 1.02), R * (0.13 + 0.05 * k), rng, teeth=9)
              for i in range(n)]
        allb.append((ox, oy, R, k, fr))
    base_d = "".join(allb[0][4])
    parts.append(shadow(base_d + circle_d(cx, cy, r * 0.7), r * 0.16, r * 0.2, 0.42, soft=4))
    parts.append(circle(cx, cy, r * 0.72, fill=shade(dark, -0.06), stroke=ink, stroke_width="1"))
    for ox, oy, R, k, fr in allb:
        gr = s.rg([(0, mix(light, hi, k * 0.6)), (0.5, mix(mid, light, k * 0.5)), (1, shade(dark, -0.02 + k * 0.08))], cx=ox - R * 0.15,
                  cy=oy - R * 0.15, r=R * 1.05, user=True)
        d = "".join(fr)
        if k > 0:
            parts.append(path(d, fill="#000", fill_opacity="0.3", transform=f"translate({f2(R * 0.05)} {f2(R * 0.07)})"))
        parts.append(path(d, fill="none", stroke=ink, stroke_width=f2(1.6 if k == 0 else 0.8), stroke_linejoin="round",
                          stroke_opacity="1" if k == 0 else "0.7"))
        parts.append(path(d, fill=gr))
        # midribs + needles
        needles_l, needles_d = [], []
        nn = int(R * 1.4)
        for _ in range(nn):
            a = rng.uniform(0, 6.3)
            rr = R * rng.uniform(0.15, 0.92)
            x, y = ox + math.cos(a) * rr, oy + math.sin(a) * rr
            b = a + rng.uniform(-0.9, 0.9)
            L = R * rng.uniform(0.04, 0.08)
            seg = f"M{f(x)} {f(y)}l{f(math.cos(b) * L)} {f(math.sin(b) * L)}"
            lit = -(math.cos(a) + math.sin(a))
            (needles_l if lit + rng.uniform(-0.8, 0.8) > 0 else needles_d).append(seg)
        cl = s.clip(d)
        parts.append(g([path("".join(needles_l), stroke=hi, stroke_width=f2(max(0.35, r * 0.01)), stroke_opacity="0.5", stroke_linecap="round"),
                        path("".join(needles_d), stroke=dark, stroke_width=f2(max(0.35, r * 0.01)), stroke_opacity="0.55", stroke_linecap="round")],
                       clip_path=cl))
        if snow and k < 1:
            sn = "".join(blob(ox + math.cos(a) * R * q, oy + math.sin(a) * R * q, R * 0.09, R * 0.05, 6, 0.3, rng, rot=a)
                         for a, q in ((rng.uniform(0, 6.3), rng.uniform(0.4, 0.8)) for _ in range(10)))
            parts.append(path(sn, fill="#eef4f6", fill_opacity="0.92"))
    ox, oy = cx - r * 0.06, cy - r * 0.06
    parts.append(circle(ox, oy, r * 0.05, fill=hi, stroke=ink, stroke_width="0.5"))
    return g(parts)


def blades_d(cx, cy, size, rng, n, spread=math.pi * 2, rot=-math.pi / 2, curl=0.35):
    """Grass blades radiating from a clump: thin curved triangles."""
    ds = []
    for i in range(n):
        a = rot + (i / max(1, n - 1) - 0.5) * spread if spread < 6 else rng.uniform(0, 2 * math.pi)
        a += rng.uniform(-0.15, 0.15)
        L = size * rng.uniform(0.55, 1.0)
        w = size * rng.uniform(0.06, 0.11)
        bx, by = cx + rng.uniform(-size, size) * 0.12, cy + rng.uniform(-size, size) * 0.12
        tx, ty = bx + math.cos(a) * L, by + math.sin(a) * L
        cu = rng.uniform(-curl, curl) * L
        mx, my = (bx + tx) / 2 - math.sin(a) * cu, (by + ty) / 2 + math.cos(a) * cu
        ds.append(f"M{f(bx - math.sin(a) * w)} {f(by + math.cos(a) * w)}Q{f(mx)} {f(my)} {f(tx)} {f(ty)}"
                  f"Q{f(mx)} {f(my)} {f(bx + math.sin(a) * w)} {f(by - math.cos(a) * w)}Z")
    return "".join(ds)


def tuft(cx, cy, size, rng, cols=("#2a4716", "#40692a", "#62923a", "#93bd57"), n=16):
    """Grass clump: dark blades underneath, lighter blades on top, tiny shadow."""
    parts = [ellipse(cx + size * 0.1, cy + size * 0.14, size * 0.55, size * 0.4, fill="#000", fill_opacity="0.18")]
    per = max(3, n // len(cols))
    for i, c in enumerate(cols):
        parts.append(path(blades_d(cx - i * size * 0.02, cy - i * size * 0.02, size * (1 - i * 0.12), rng, per), fill=c))
    return g(parts)


# ------------------------------------------------------------------ stone


def boulder(s, cx, cy, rx, ry, rng, base=STONE, n=9, moss=0.0, irr=0.22, cracks=1, sh=True, ink=INK, top=0.55, rot=None):
    """Chiselled boulder: soft shadow, gradient body, flat lit top facet, shaded side facets,
    edge highlights, cracks, speckles and optional moss on the top."""
    rot = rng.uniform(0, 6.3) if rot is None else rot
    pts = blob_pts(cx, cy, rx, ry, n, irr, rng, rot=rot)
    d = smooth(pts, t=0.45)
    parts = []
    if sh:
        parts.append(shadow(d, rx * 0.16 + 1.5, ry * 0.2 + 2, 0.45, soft=3))
    body = s.lg([(0, shade(base, 0.1)), (1, shade(base, -0.22))], cx - rx, cy - ry, cx + rx, cy + ry, user=True)
    parts.append(path(d, fill=body, stroke=ink, stroke_width=f2(max(0.8, min(rx, ry) * 0.05)), stroke_linejoin="round"))
    # top facet: inner polygon shifted toward the light
    tx, ty = cx - rx * 0.12, cy - ry * 0.16
    inner = [(lerp(tx, x, top) + rng.uniform(-1, 1) * rx * 0.04, lerp(ty, y, top) + rng.uniform(-1, 1) * ry * 0.04) for x, y in pts]
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        ia, ib = inner[i], inner[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
        lit = -(mx + my) * 0.7071 / (math.hypot(mx, my) or 1)
        if lit > 0:
            parts.append(path(P([a, b, ib, ia]), fill="#fff", fill_opacity=f2(0.05 + lit * 0.16)))
        else:
            parts.append(path(P([a, b, ib, ia]), fill="#000", fill_opacity=f2(0.06 - lit * 0.26)))
    topd = smooth(inner, t=0.4)
    parts.append(path(topd, fill=s.lg([(0, shade(base, 0.16)), (1, shade(base, 0.02))], 0, 0, 1, 1)))
    parts.append(path(topd, fill="none", stroke="#fff", stroke_opacity="0.25", stroke_width=f2(max(0.5, rx * 0.025)),
                      transform=f"translate({f2(-rx * 0.01)} {f2(-ry * 0.01)})"))
    # facet ridges
    parts.append(path("".join(f"M{f(inner[i][0])} {f(inner[i][1])}L{f(pts[i][0])} {f(pts[i][1])}" for i in range(0, n, 2)),
                      stroke=shade(base, -0.35), stroke_width=f2(max(0.35, rx * 0.015)), stroke_opacity="0.45"))
    cl = s.clip(d)
    det = [speckle(s, cx - rx, cy - ry, rx * 2, ry * 2, int(rx * ry * 0.12), [shade(base, -0.3), shade(base, 0.25), shade(base, -0.15)],
                   rmin=0.2, rmax=max(0.4, rx * 0.03), op=0.5)]
    for _ in range(cracks):
        x, y = rng.uniform(cx - rx * 0.4, cx + rx * 0.2), rng.uniform(cy - ry * 0.4, cy + ry * 0.2)
        a = rng.uniform(0, 6.3)
        seg = [(x, y)]
        for _ in range(4):
            a += rng.uniform(-0.7, 0.7)
            x += math.cos(a) * rx * 0.18
            y += math.sin(a) * ry * 0.18
            seg.append((x, y))
        det.append(path(P(seg, close=False), fill="none", stroke=shade(base, -0.45), stroke_width=f2(max(0.4, rx * 0.02)),
                        stroke_linecap="round", stroke_linejoin="round"))
        det.append(path(P(seg, close=False), fill="none", stroke="#fff", stroke_opacity="0.2", stroke_width=f2(max(0.3, rx * 0.012)),
                        transform="translate(0.4 0.5)"))
    if moss > 0:
        mp = []
        for _ in range(int(3 + moss * 6)):
            a = rng.uniform(math.pi * 0.9, math.pi * 1.9)
            rr = rng.uniform(0.1, 0.65)
            mx_, my_ = tx + math.cos(a) * rx * rr, ty + math.sin(a) * ry * rr
            mp.append(blob(mx_, my_, rx * 0.2 * moss, ry * 0.14 * moss, 8, 0.45, rng, rot=rng.uniform(0, 6.3)))
        md = "".join(mp)
        det.append(path(md, fill=MOSS[0], fill_opacity="0.85"))
        det.append(path(md, fill=MOSS[1], transform=f"translate({f2(-rx * 0.015)} {f2(-ry * 0.02)}) "))
        det.append(leaves(tx, ty, min(rx, ry) * 0.6, rng, int(30 * moss * (rx / 20)), [MOSS[2], MOSS[1], "#a9c255"], L=(0.7, 1.5)))
    parts.append(g(det, clip_path=cl))
    return g(parts)


def pebbles(s, x, y, w, h, n, rng, base=STONE, rmin=1.2, rmax=3.2):
    out = []
    for _ in range(n):
        r = rng.uniform(rmin, rmax)
        px, py = x + rng.uniform(0, w), y + rng.uniform(0, h)
        d = blob(px, py, r, r * rng.uniform(0.6, 0.9), 7, 0.2, rng, rot=rng.uniform(0, 6.3))
        c = vary(base, rng, l=0.08)
        out.append(path(d, fill="#000", fill_opacity="0.3", transform="translate(0.6 0.8)"))
        out.append(path(d, fill=c, stroke=shade(c, -0.4), stroke_width="0.4"))
        out.append(ellipse(px - r * 0.25, py - r * 0.3, r * 0.45, r * 0.3, fill="#fff", fill_opacity="0.3"))
    return g(out)


def ashlar(s, x, y, w, h, rng, base=STONE, r=1.2, chip=0.4, moss=0.0):
    """One cut stone block (top face): varied colour, bevelled lit edge, dark lower edge, speckle, chips."""
    c = vary(base, rng, l=0.06, s=0.02)
    d = rect_d(x, y, w, h, r)
    parts = [path(d, fill=c),
             path(d, fill=cached(s, "ashlar", lambda: s.lg([(0, "#fff", 0.22), (0.45, "#fff", 0), (0.55, "#000", 0), (1, "#000", 0.3)], 0, 0, 1, 1))),
             path(f"M{f(x + 0.5)} {f(y + h - 0.8)}V{f(y + 0.5)}H{f(x + w - 0.8)}", fill="none", stroke="#fff", stroke_opacity="0.35",
                  stroke_width="0.7"),
             path(f"M{f(x + w - 0.4)} {f(y + 0.8)}V{f(y + h - 0.4)}H{f(x + 0.8)}", fill="none", stroke="#000", stroke_opacity="0.35",
                  stroke_width="0.7")]
    if rng.random() < chip:
        cx_, cy_ = rng.choice([(x + 1, y + 1), (x + w - 1, y + 1), (x + 1, y + h - 1), (x + w - 1, y + h - 1)])
        parts.append(path(blob(cx_, cy_, min(w, h) * 0.18, min(w, h) * 0.14, 6, 0.4, rng), fill=shade(c, -0.25)))
    if rng.random() < 0.35:
        sx = x + rng.uniform(0.25, 0.75) * w
        parts.append(path(f"M{f(sx)} {f(y + 0.8)}l{f(rng.uniform(-2, 2))} {f(h * 0.45)}l{f(rng.uniform(-2, 2))} {f(h * 0.3)}", fill="none",
                          stroke=shade(c, -0.45), stroke_width="0.45"))
    if moss and rng.random() < moss:
        mx_, my_ = x + rng.uniform(0.1, 0.9) * w, y + rng.choice([0.1, 0.9]) * h
        parts.append(path(blob(mx_, my_, w * 0.2, h * 0.25, 7, 0.4, rng), fill=MOSS[1], fill_opacity="0.8"))
    return g(parts)


# ------------------------------------------------------------------ water & earth


def water(s, d, x0, y0, x1, y1, rng, pal=WATER, ripples=6, sparkle=8, shore=True, clip=True):
    """Water inside path d: depth gradient (deep middle), lighter shallows along the edge, ripples, glints."""
    deep, mid, shallow, foam = pal
    cl = s.clip(d) if clip else None
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    R = max(x1 - x0, y1 - y0) * 0.55
    parts = [path(d, fill=s.rg([(0, deep), (0.55, mid), (1, shallow)], cx=cx + R * 0.05, cy=cy + R * 0.05, r=R, user=True))]
    if shore:
        parts.append(path(d, fill="none", stroke=shallow, stroke_width=f2(R * 0.22), stroke_opacity="0.55"))
        parts.append(path(d, fill="none", stroke=foam, stroke_width=f2(R * 0.05), stroke_opacity="0.35"))
        parts.append(path(d, fill="none", stroke="#000", stroke_width=f2(R * 0.035), stroke_opacity="0.35",
                          transform=f"translate({f2(R * 0.012)} {f2(R * 0.018)})"))
    rp = []
    for _ in range(ripples):
        x, y = rng.uniform(x0 + (x1 - x0) * 0.2, x1 - (x1 - x0) * 0.2), rng.uniform(y0 + (y1 - y0) * 0.2, y1 - (y1 - y0) * 0.2)
        L = rng.uniform(0.08, 0.16) * R
        rp.append(f"M{f(x - L)} {f(y)}q{f(L * 0.5)} {f(-L * 0.3)} {f(L)} 0t{f(L)} 0")
    parts.append(path("".join(rp), fill="none", stroke=foam, stroke_width=f2(max(0.6, R * 0.012)), stroke_opacity="0.45", stroke_linecap="round"))
    gl = []
    for _ in range(sparkle):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        gl.append(ellipse_d(x, y, rng.uniform(0.6, 1.8), rng.uniform(0.3, 0.6)))
    parts.append(path("".join(gl), fill="#fff", fill_opacity="0.6"))
    return g(parts, clip_path=cl)


def ground_patch(s, d, rng, x0, y0, x1, y1, base=DIRT, n=60):
    """Bare earth: gradient fill with speckle and tiny pebbles."""
    parts = [path(d, fill=s.rg([(0, shade(base, 0.06)), (1, shade(base, -0.12))], cx=0.45, cy=0.42, r=0.65))]
    parts.append(speckle(s, x0, y0, x1 - x0, y1 - y0, n, [shade(base, -0.2), shade(base, 0.15), "#2e2416"], rmin=0.3, rmax=1.0, op=0.5,
                         clip=s.clip(d)))
    return g(parts)


# ------------------------------------------------------------------ wood & metal bits


def wood_grad(s, x0, y0, x1, y1, base=WOOD):
    return s.lg([(0, shade(base, 0.1)), (0.5, base), (1, shade(base, -0.12))], x0, y0, x1, y1, user=True)


def metal_band(x, y, w, h, base=IRONC, studs=True, horizontal=True):
    parts = [rect(x, y, w, h, fill=base, stroke="#15161a", stroke_width="0.5"),
             line(x, y + 0.5, x + w, y + 0.5, stroke="#fff", stroke_opacity="0.3", stroke_width="0.5") if horizontal else
             line(x + 0.5, y, x + 0.5, y + h, stroke="#fff", stroke_opacity="0.3", stroke_width="0.5")]
    if studs:
        if horizontal:
            k = max(2, int(w / 9))
            for i in range(k):
                px = x + w * (i + 0.5) / k
                parts.append(circle(px, y + h / 2, min(h * 0.3, 1.1), fill="#9a9ca6", stroke="#15161a", stroke_width="0.3"))
        else:
            k = max(2, int(h / 9))
            for i in range(k):
                py = y + h * (i + 0.5) / k
                parts.append(circle(x + w / 2, py, min(w * 0.3, 1.1), fill="#9a9ca6", stroke="#15161a", stroke_width="0.3"))
    return g(parts)


def gold_grad(s):
    return s.lg([(0, "#fff1b8"), (0.3, "#f0c44c"), (0.65, GOLD), (1, GOLD_D)], 0, 0, 1, 1)


def coin_pile(s, cx, cy, r, rng, n=40):
    out = []
    gr = s.rg([(0, "#fff3c0"), (0.5, "#f2c64e"), (1, "#a8780f")], cx=0.35, cy=0.3, r=0.75)
    pts = []
    for _ in range(n):
        a, rr = rng.uniform(0, 6.3), r * math.sqrt(rng.random())
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.8))
    pts.sort(key=lambda p: p[1])
    for x, y in pts:
        cr = rng.uniform(0.09, 0.13) * r
        out.append(ellipse(x + 0.4, y + 0.6, cr, cr * 0.75, fill="#000", fill_opacity="0.35"))
        out.append(ellipse(x, y, cr, cr * 0.75, fill=gr, stroke="#6b4a06", stroke_width="0.35"))
        out.append(ellipse(x, y, cr * 0.6, cr * 0.42, fill="none", stroke="#8a6410", stroke_width="0.25", stroke_opacity="0.6"))
    return g(out)
