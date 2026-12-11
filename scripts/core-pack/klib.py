"""Shared helpers for the Castle group (c-): cut-stone courses, the chainable wall cross-section
(inner parapet, wall-walk, crenellated outer parapet with arrow slits), wood, rope, flames, wheels.

Same conventions as the other packs: top-down, 100 viewBox units per grid cell, light from the top-left,
soft stacked-copy shadows, no filters / <style> / external references.

Wall grid contract (all wall-line pieces: c-wall-*, c-gate-*, corner, breach, gatehouse middle):
- the wall is exactly 1 cell thick; the OUTER side is the bottom edge (y = 100), the inner side the top;
- merlon rhythm has a 50-unit period anchored at x = 0: crenel centred on every multiple of 50
  (crenel 20 wide, merlon 30 wide), so any piece whose length is a multiple of 50 continues the rhythm;
- ends are cut straight with no outline, so pieces butt together seamlessly (rotate 90/180/270 for other sides).
"""
import math

from clib import INK, MOSS, ashlar, cached, leaves, lerp, tuft
from lib import (P, blob, flame, circle, circle_d, ellipse, ellipse_d, f, f2, g, grain, line, mix, path, rect, rect_d, shade, smooth, speckle,
                 vary)

G = "castle"

# palettes: stone (blocks), cap (lit capstones), walk (flagstones), mortar, sill (crenel floor)
PAL_GREY = dict(stone="#8f8b80", cap="#a9a497", walk="#858075", mortar="#36322c", sill="#6e695f", moss=0.0)
PAL_OLD = dict(stone="#7b7d70", cap="#8f917f", walk="#6f7064", mortar="#2b2d26", sill="#5d5f53", moss=0.45)
PAL_SAND = dict(stone="#c3a274", cap="#d9be90", walk="#b49369", mortar="#5c4730", sill="#a08259", moss=0.0)
PAL_DARK = dict(stone="#6a6862", cap="#7e7b73", walk="#64615a", mortar="#24221f", sill="#55534d", moss=0.1)

WOOD = "#7a5232"
WOOD_L = "#a0744a"
WOOD_D = "#4a2e18"
ROPE = "#b8a070"
IRON = "#3b3b42"
IRON_D = "#1c1c21"
IRON_L = "#8d8f9a"
CANVAS = "#d8cbab"
COBBLE = "#77726a"

PARADOS = (2, 15)      # inner parapet band
WALK = (15, 68)        # wall-walk band
PARAPET = (68, 99)     # outer parapet band
PERIOD, CREN = 50, 20


def bond(s, x, y, w, h, rows, rng, base, minw=16, maxw=32, gap=1.2, moss=0.0, chip=0.4, mortar=None, r=1.2):
    """Running-bond cut stone filling a box, mortar behind."""
    parts = [rect(x, y, w, h, fill=mortar)] if mortar else []
    rh = h / rows
    for k in range(rows):
        yy = y + k * rh
        xx = x - (rng.uniform(0.3, 0.7) * maxw if k % 2 else 0)
        while xx < x + w - 0.5:
            bw = rng.uniform(minw, maxw)
            x0, x1 = max(x, xx), min(x + w, xx + bw)
            if x1 - x0 > 2.5:
                parts.append(ashlar(s, x0 + gap / 2, yy + gap / 2, x1 - x0 - gap, rh - gap, rng, base=base, chip=chip, moss=moss, r=r))
            xx += bw
    return g(parts)


def vbond(s, x, y, w, h, cols, rng, base, minh=16, maxh=32, gap=1.2, moss=0.0, chip=0.4, mortar=None):
    """Running-bond stone in vertical courses (for walls running top-bottom inside a piece)."""
    parts = [rect(x, y, w, h, fill=mortar)] if mortar else []
    cw = w / cols
    for k in range(cols):
        xx = x + k * cw
        yy = y - (rng.uniform(0.3, 0.7) * maxh if k % 2 else 0)
        while yy < y + h - 0.5:
            bh = rng.uniform(minh, maxh)
            y0, y1 = max(y, yy), min(y + h, yy + bh)
            if y1 - y0 > 2.5:
                parts.append(ashlar(s, xx + gap / 2, y0 + gap / 2, cw - gap, y1 - y0 - gap, rng, base=base, chip=chip, moss=moss))
            yy += bh
    return g(parts)


def flagstones(s, x, y, w, h, rows, rng, base, mortar, minw=18, maxw=40, moss=0.0):
    """Irregular, slightly rounded flags (walk surfaces)."""
    parts = [rect(x, y, w, h, fill=mortar)]
    rh = h / rows
    for k in range(rows):
        yy = y + k * rh
        xx = x - rng.uniform(0, maxw * 0.7) if k % 2 else x
        while xx < x + w - 0.5:
            bw = rng.uniform(minw, maxw)
            x0, x1 = max(x, xx), min(x + w, xx + bw)
            if x1 - x0 > 3:
                parts.append(ashlar(s, x0 + 0.8, yy + 0.8, x1 - x0 - 1.6, rh - 1.6, rng, base=base, r=2.4, chip=0.5, moss=moss))
            xx += bw
    return g(parts)


def cobbles(s, x, y, w, h, rng, base=COBBLE, mortar="#3a352e", size=7.0, clip=None):
    """Rounded cobblestones in loose rows (rotated-ellipse arcs keep the file small)."""
    parts = [rect(x, y, w, h, fill=mortar)]
    alld, lite, dark, hl = [], [], [], []
    yy = y + size * 0.45
    row = 0
    while yy < y + h + size:
        xx = x + (size * 0.5 if row % 2 else 0) - size * 0.4
        while xx < x + w + size:
            rx = size * rng.uniform(0.4, 0.52)
            ry = size * rng.uniform(0.33, 0.44)
            cx, cy = xx + rng.uniform(-0.8, 0.8), yy + rng.uniform(-0.7, 0.7)
            rot = rng.uniform(-25, 25)
            c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            d = (f"M{f(cx - rx * c)} {f(cy - rx * s_)}a{f(rx)} {f(ry)} {f(rot)} 1 0 {f(2 * rx * c)} {f(2 * rx * s_)}"
                 f"a{f(rx)} {f(ry)} {f(rot)} 1 0 {f(-2 * rx * c)} {f(-2 * rx * s_)}Z")
            alld.append(d)
            v = rng.random()
            (lite if v < 0.3 else dark if v > 0.75 else []).append(d) if v < 0.3 or v > 0.75 else None
            hl.append(ellipse_d(cx - rx * 0.25, cy - ry * 0.3, rx * 0.42, ry * 0.28))
            xx += size * rng.uniform(0.95, 1.1)
        yy += size * 0.84
        row += 1
    D = "".join(alld)
    parts.append(path(D, fill="#000", fill_opacity="0.35", transform="translate(0.5 0.7)"))
    parts.append(path(D, fill=base))
    parts.append(path("".join(lite), fill="#fff", fill_opacity="0.12"))
    parts.append(path("".join(dark), fill="#000", fill_opacity="0.14"))
    parts.append(path("".join(hl), fill="#fff", fill_opacity="0.18"))
    return g(parts, clip_path=clip or s.clip(rect_d(x, y, w, h)))


def rhythm(x0, x1, period=PERIOD, cren=CREN):
    """Merlon/crenel spans between x0 and x1 for the global rhythm (crenels centred on multiples of period)."""
    out = []
    k = math.floor(x0 / period)
    while k * period - cren / 2 < x1:
        c0, c1 = k * period - cren / 2, k * period + cren / 2
        m0, m1 = c1, (k + 1) * period - cren / 2
        for a, b, kind in ((c0, c1, "c"), (m0, m1, "m")):
            a2, b2 = max(a, x0), min(b, x1)
            if b2 - a2 > 0.01:
                out.append((a2, b2, kind))
        k += 1
    return out


def merlon(s, x, y, w, h, rng, pal, slit=True, moss=0.0, broken=False, vertical=False):
    """Raised merlon block (top view): two courses, lit capstone, bevels, arrow slit running toward the walk
    (walk above for horizontal bands, to the left for vertical bands)."""
    parts = [rect(x, y, w, h, fill=pal["mortar"])]
    if vertical:
        parts.append(vbond(s, x, y, w, h, 2, rng, pal["cap"], minh=h * 0.45, maxh=h * 1.05, gap=1.0, moss=moss, chip=0.5))
    else:
        parts.append(bond(s, x, y, w, h, 2, rng, pal["cap"], minw=w * 0.45, maxw=w * 1.05, gap=1.0, moss=moss, chip=0.5))
    parts.append(rect(x, y, w, h, fill=cached(s, "merlon-l", lambda: s.lg([(0, "#fff", 0.2), (0.55, "#fff", 0.04), (1, "#000", 0.12)], 0, 0, 1, 1))))
    L = w if vertical else h
    if slit and (h if vertical else w) >= 20:
        if vertical:
            cy = y + h / 2
            parts.append(path(P([(x + 0.5, cy - 3.2), (x + L * 0.42, cy - 0.9), (x + L * 0.42, cy + 0.9), (x + 0.5, cy + 3.2)]), fill="#1a1713",
                              fill_opacity="0.8"))
            parts.append(rect(x + L * 0.4, cy - 0.85, L * 0.6 - 0.4, 1.7, fill="#0b0a08"))
        else:
            cx = x + w / 2
            parts.append(path(P([(cx - 3.2, y + 0.5), (cx + 3.2, y + 0.5), (cx + 0.9, y + L * 0.42), (cx - 0.9, y + L * 0.42)]), fill="#1a1713",
                              fill_opacity="0.8"))
            parts.append(rect(cx - 0.85, y + L * 0.4, 1.7, L * 0.6 - 0.4, fill="#0b0a08"))
    parts.append(path(f"M{f(x + 0.5)} {f(y + h - 0.5)}V{f(y + 0.5)}H{f(x + w - 0.5)}", fill="none", stroke="#fff", stroke_opacity="0.45",
                      stroke_width="1"))
    parts.append(path(f"M{f(x + w - 0.6)} {f(y + 0.5)}V{f(y + h - 0.6)}H{f(x + 0.5)}", fill="none", stroke="#000", stroke_opacity="0.5",
                      stroke_width="1.2"))
    if broken:
        parts.append(path(blob(x + w * 0.6, y + h * 0.35, w * 0.4, h * 0.35, 8, 0.35, rng), fill=shade(pal["sill"], -0.1)))
    return g(parts)


def crenel(s, x, y, w, h, rng, pal, moss=0.0, vertical=False):
    """Embrasure sill between merlons: lower, darker single stone."""
    return g([rect(x, y, w, h, fill=pal["mortar"]),
              ashlar(s, x + 0.6, y + 0.6, w - 1.2, h - 1.2, rng, base=pal["sill"], chip=0.2, r=0.8, moss=moss),
              rect(x, y, w, h, fill="#000", fill_opacity="0.22")])


def wall_section(s, x0, x1, rng, pal, slits=True, details=True, finish_left=False, finish_right=False):
    """The 1-cell-thick wall cross-section between x0 and x1 (outer side at the bottom)."""
    w = x1 - x0
    moss = pal.get("moss", 0)
    out = []
    # base mortar
    out.append(rect(x0, 0, w, 100, fill=pal["mortar"]))
    # inner parapet (parados): one course of capstones
    out.append(bond(s, x0, PARADOS[0], w, PARADOS[1] - PARADOS[0], 1, rng, pal["cap"], minw=18, maxw=34, gap=1.1, moss=moss * 0.5))
    # wall walk
    out.append(flagstones(s, x0, WALK[0], w, WALK[1] - WALK[0], 3, rng, pal["walk"], pal["mortar"], minw=14, maxw=30, moss=moss * 0.4))
    out.append(rect(x0, WALK[0], w, WALK[1] - WALK[0], fill="#000", fill_opacity="0.14"))
    out.append(rect(x0, WALK[0], w, WALK[1] - WALK[0],
                    fill=cached(s, "walk-sh", lambda: s.lg([(0, "#000", 0.42), (0.16, "#000", 0.08), (0.5, "#fff", 0.04), (0.9, "#000", 0.0),
                                                           (1, "#000", 0.16)], 0, 0, 0, 1))))
    # outer parapet: sill + merlons
    py0, py1 = PARAPET
    for a, b, kind in rhythm(x0, x1):
        if kind == "c":
            out.append(crenel(s, a, py0, b - a, py1 - py0, rng, pal, moss=moss * 0.6))
        else:
            out.append(merlon(s, a, py0, b - a, py1 - py0, rng, pal, slit=slits and b - a > 20, moss=moss))
            # merlon casts a shadow onto the next crenel (light from top-left)
            out.append(path(P([(b, py0 + 2), (b + 5, py0 + 6), (b + 5, py1), (b, py1)]), fill="#000", fill_opacity="0.32"))
    # step edges: drop below the parados (dark), raised parapet edge (lit), outer + inner faces
    out.append(path(f"M{f(x0)} {f(PARADOS[1] + 0.4)}H{f(x1)}", stroke="#000", stroke_opacity="0.55", stroke_width="1.2"))
    out.append(path(f"M{f(x0)} {f(PARADOS[0] + 0.6)}H{f(x1)}", stroke="#fff", stroke_opacity="0.3", stroke_width="0.8"))
    out.append(path(f"M{f(x0)} {f(py0 - 0.4)}H{f(x1)}", stroke="#000", stroke_opacity="0.5", stroke_width="1"))
    out.append(path(f"M{f(x0)} {f(py0 + 0.6)}H{f(x1)}", stroke="#fff", stroke_opacity="0.22", stroke_width="0.8"))
    if details:
        sp = speckle(s, x0, 0, w, 100, int(w * 0.5), [shade(pal["walk"], -0.3), shade(pal["walk"], 0.2), "#2a2520"], rmin=0.2, rmax=0.7,
                     op=0.4)
        out.append(sp)
    out.append(path(f"M{f(x0)} 0.7H{f(x1)}M{f(x0)} 99.3H{f(x1)}", stroke=INK, stroke_width="1.4"))
    if finish_left:
        out.append(end_face(s, x0, rng, pal, left=True))
    if finish_right:
        out.append(end_face(s, x1, rng, pal, left=False))
    return g(out)


def end_face(s, x, rng, pal, left=True):
    """Dressed quoin stones where a wall ends at a gate passage."""
    w = 7
    xx = x - w if left else x
    parts = [rect(xx, 0, w, 100, fill=pal["mortar"])]
    yy = 0.0
    k = 0
    while yy < 100:
        h = 14 if k % 2 == 0 else 10
        h = min(h, 100 - yy)
        if h > 2:
            parts.append(ashlar(s, xx + 0.5, yy + 0.5, w - 1, h - 1, rng, base=pal["cap"], chip=0.2))
        yy += h
        k += 1
    edge = x - 0.6 if left else x + 0.6
    parts.append(line(edge, 0, edge, 100, stroke=INK, stroke_width="1.4"))
    parts.append(line(x - (w - 0.5) if left else x + w - 0.5, 0, x - (w - 0.5) if left else x + w - 0.5, 100, stroke="#000",
                      stroke_opacity="0.25", stroke_width="0.8"))
    return g(parts)


# ------------------------------------------------------------------ wood, rope, metal bits


def beam(s, x0, y0, x1, y1, w, rng, base=WOOD, ink=INK, sh=True, grain_op=0.4, cap_ends=True):
    """A squared timber from p0 to p1 (top view): shadow, body, grain, lit edge, dark edge, end-grain."""
    L = math.hypot(x1 - x0, y1 - y0)
    a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    col = vary(base, rng, l=0.04)
    tf = f"translate({f(x0)} {f(y0)}) rotate({f(a)})"
    parts = []
    if sh:
        parts.append(path(rect_d(0, -w / 2, L, w), fill="#000", fill_opacity="0.35",
                          transform=f"translate({f(x0 + w * 0.25 + 1.2)} {f(y0 + w * 0.3 + 1.6)}) rotate({f(a)})"))
    body = [rect(0, -w / 2, L, w, fill=col, stroke=ink, stroke_width=f2(max(0.5, w * 0.09))),
            grain(1, -w / 2 + 0.6, L - 2, w - 1.2, rng, horizontal=True, color=shade(col, -0.3), op=grain_op, width=max(0.35, w * 0.05)),
            line(0.6, -w / 2 + w * 0.14, L - 0.6, -w / 2 + w * 0.14, stroke="#fff", stroke_opacity="0.18", stroke_width=f2(max(0.4, w * 0.12))),
            line(0.6, w / 2 - w * 0.12, L - 0.6, w / 2 - w * 0.12, stroke="#000", stroke_opacity="0.25", stroke_width=f2(max(0.4, w * 0.12)))]
    if cap_ends:
        body.append(rect(0, -w / 2, max(0.8, w * 0.12), w, fill=shade(col, 0.12), fill_opacity="0.7"))
        body.append(rect(L - max(0.8, w * 0.12), -w / 2, max(0.8, w * 0.12), w, fill=shade(col, -0.15), fill_opacity="0.7"))
    parts.append(g(body, transform=tf))
    return g(parts)


def log_end(s, cx, cy, r, rng, bark="#4e3420", wood="#c29a66"):
    """Round log / post top: bark ring, end grain rings, check crack."""
    gr = cached(s, ("logend", bark, wood), lambda: s.rg([(0, shade(wood, 0.12)), (0.75, wood), (1, shade(wood, -0.2))], cx=0.42, cy=0.4, r=0.6))
    rings = "".join(circle_d(cx + rng.uniform(-0.2, 0.2), cy + rng.uniform(-0.2, 0.2), r * k) for k in (0.22, 0.42, 0.62))
    a = rng.uniform(0, 6.3)
    return g([circle(cx + r * 0.3 + 0.8, cy + r * 0.4 + 1, r, fill="#000", fill_opacity="0.4"),
              circle(cx, cy, r, fill=bark, stroke=INK, stroke_width=f2(max(0.5, r * 0.1))),
              circle(cx, cy, r * 0.8, fill=gr),
              path(rings, fill="none", stroke=shade(wood, -0.3), stroke_width=f2(max(0.25, r * 0.04)), stroke_opacity="0.7"),
              line(cx, cy, cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78, stroke=shade(wood, -0.45), stroke_width=f2(max(0.3, r * 0.06)))])


def stake_top(s, cx, cy, r, rng, bark="#5a3c24", wood="#b08a5a"):
    """Sharpened stake / palisade log seen from above: bark ring with a faceted point (lit top-left)."""
    n = 6
    rot = rng.uniform(0, 6.3)
    tip = (cx - r * 0.12, cy - r * 0.12)
    pts = [(cx + math.cos(rot + 2 * math.pi * i / n) * r * 0.86, cy + math.sin(rot + 2 * math.pi * i / n) * r * 0.86) for i in range(n)]
    parts = [ellipse(cx + r * 0.6 + 1, cy + r * 0.75 + 1, r * 1.05, r * 0.9, fill="#000", fill_opacity="0.32"),
             circle(cx, cy, r, fill=vary(bark, rng, l=0.05), stroke=INK, stroke_width=f2(max(0.5, r * 0.09)))]
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
        lit = -(mx + my) * 0.7071 / (math.hypot(mx, my) or 1)
        col = shade(wood, lit * 0.2 - 0.04)
        parts.append(path(P([a, b, tip]), fill=col, stroke=shade(wood, -0.35), stroke_width="0.35", stroke_linejoin="round"))
    parts.append(circle(tip[0], tip[1], max(0.4, r * 0.1), fill=shade(wood, -0.4)))
    return g(parts)


def rope_line(d, w=1.6, col=ROPE):
    """Twisted rope along a path (dash pattern suggests the lay)."""
    return g([path(d, fill="none", stroke="#000", stroke_opacity="0.35", stroke_width=f2(w), transform="translate(0.8 1.1)",
                   stroke_linecap="round"),
              path(d, fill="none", stroke=shade(col, -0.4), stroke_width=f2(w + 0.6), stroke_linecap="round"),
              path(d, fill="none", stroke=col, stroke_width=f2(w), stroke_linecap="round"),
              path(d, fill="none", stroke=shade(col, -0.35), stroke_width=f2(w * 0.9), stroke_dasharray=f"{f2(w * 0.35)} {f2(w * 0.65)}")])


def rope_coil(s, cx, cy, r, rng, col=ROPE):
    d = []
    rr = r
    a = rng.uniform(0, 6.3)
    pts = []
    while rr > r * 0.35:
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        a += 0.45
        rr -= r * 0.012
    d = smooth(pts, close=False)
    return g([circle(cx + 1.2, cy + 1.6, r, fill="#000", fill_opacity="0.35"), circle(cx, cy, r, fill=shade(col, -0.45)), rope_line(d, w=r * 0.13, col=col)])


def iron_band_rect(x, y, w, h, studs=True):
    parts = [rect(x, y, w, h, fill=IRON, stroke=IRON_D, stroke_width="0.5"),
             line(x + 0.4, y + 0.5, x + w - 0.4, y + 0.5, stroke=IRON_L, stroke_opacity="0.6", stroke_width="0.45") if w > h else
             line(x + 0.5, y + 0.4, x + 0.5, y + h - 0.4, stroke=IRON_L, stroke_opacity="0.6", stroke_width="0.45")]
    if studs:
        n = max(2, int(max(w, h) / 8))
        pts = [(x + w * (i + 0.5) / n, y + h / 2) if w > h else (x + w / 2, y + h * (i + 0.5) / n) for i in range(n)]
        r = min(w, h) * 0.28
        parts.append(path("".join(circle_d(px + 0.25, py + 0.3, r) for px, py in pts), fill="#000", fill_opacity="0.5"))
        parts.append(path("".join(circle_d(px, py, r) for px, py in pts), fill="#9a9ca8", stroke=IRON_D, stroke_width="0.25"))
    return g(parts)


def wheel_side(s, cx, cy, L, w, rng, spokes=True, side=0):
    """A cart wheel seen from above: a narrow upright disc (tyre band + hub), length L along y."""
    parts = [path(rect_d(cx - w / 2, cy - L / 2, w, L, w * 0.45), fill="#000", fill_opacity="0.4", transform="translate(2 2.6)"),
             path(rect_d(cx - w / 2, cy - L / 2, w, L, w * 0.45), fill=s.lg([(0, WOOD_L), (0.5, WOOD), (1, WOOD_D)], 0, 0, 1, 0), stroke=INK,
                  stroke_width="0.9"),
             rect(cx - w / 2 - 0.3, cy - L / 2 + 1, w + 0.6, 2.4, fill=IRON, stroke=IRON_D, stroke_width="0.3"),
             rect(cx - w / 2 - 0.3, cy + L / 2 - 3.4, w + 0.6, 2.4, fill=IRON, stroke=IRON_D, stroke_width="0.3"),
             line(cx - w / 2 + 0.6, cy - L / 2 + 3, cx - w / 2 + 0.6, cy + L / 2 - 3, stroke="#fff", stroke_opacity="0.25", stroke_width="0.6")]
    if spokes:
        parts.append(path("".join(f"M{f(cx - w / 2 + 0.5)} {f(cy + L * k)}h{f(w - 1)}" for k in (-0.3, -0.15, 0.15, 0.3)), stroke=WOOD_D,
                          stroke_width="0.6", stroke_opacity="0.7"))
    hub = cached(s, "hub", lambda: s.rg([(0, "#9a9ca8"), (0.6, IRON), (1, IRON_D)], cx=0.38, cy=0.35, r=0.7))
    hx = cx + side * w * 0.55
    parts.append(ellipse(hx, cy, w * 0.42, w * 0.62, fill=hub, stroke=IRON_D, stroke_width="0.5"))
    parts.append(circle(hx + side * w * 0.12, cy, w * 0.16, fill=IRON_D))
    return g(parts)


def sack(s, cx, cy, rx, ry, rng, ang=0.0, col="#c8b48a"):
    d = blob(cx, cy, rx, ry, 9, 0.12, rng, rot=ang)
    tie = (cx + math.cos(ang) * rx * 0.95, cy + math.sin(ang) * rx * 0.95)
    return g([path(d, fill="#000", fill_opacity="0.35", transform="translate(1.4 1.8)"),
              path(d, fill=s.rg([(0, shade(col, 0.12)), (0.7, col), (1, shade(col, -0.25))], cx=0.4, cy=0.38, r=0.65), stroke=shade(col, -0.55),
                   stroke_width="0.7"),
              path(f"M{f(cx - rx * 0.3)} {f(cy - ry * 0.2)}q{f(rx * 0.2)} {f(ry * 0.25)} {f(rx * 0.5)} {f(ry * 0.1)}"
                   f"M{f(cx - rx * 0.1)} {f(cy + ry * 0.35)}q{f(rx * 0.25)} {f(-ry * 0.15)} {f(rx * 0.45)} {f(ry * 0.05)}", fill="none",
                   stroke=shade(col, -0.35), stroke_width="0.5", stroke_opacity="0.7"),
              circle(tie[0], tie[1], max(1.0, rx * 0.16), fill=shade(col, -0.2), stroke=shade(col, -0.55), stroke_width="0.5"),
              speckle(s, cx - rx, cy - ry, rx * 2, ry * 2, int(rx * ry * 0.25), [shade(col, -0.2), shade(col, 0.15)], rmin=0.15, rmax=0.4,
                      op=0.5, clip=s.clip(d))])


def small_barrel(s, cx, cy, r, rng, wood="#8a6040", lid=True):
    parts = [circle(cx + r * 0.12 + 1, cy + r * 0.16 + 1.3, r, fill="#000", fill_opacity="0.4"),
             circle(cx, cy, r, fill=cached(s, ("sbar", wood), lambda: s.rg([(0, shade(wood, 0.15)), (0.7, wood), (1, shade(wood, -0.3))], cx=0.38,
                                                                          cy=0.35, r=0.7)), stroke=INK, stroke_width=f2(max(0.6, r * 0.05)))]
    parts.append(path("".join(f"M{f(cx + math.cos(a) * r * 0.78)} {f(cy + math.sin(a) * r * 0.78)}L{f(cx + math.cos(a) * r)} {f(cy + math.sin(a) * r)}"
                              for a in [2 * math.pi * k / 16 for k in range(16)]), stroke=shade(wood, -0.45), stroke_width="0.5"))
    for k, w in ((0.94, 0.07), (0.83, 0.045)):
        parts.append(circle(cx, cy, r * k, fill="none", stroke="#2a2b30", stroke_width=f2(r * w + 0.5)))
        parts.append(circle(cx, cy, r * k, fill="none", stroke="#7a7c86", stroke_width=f2(r * w)))
    if lid:
        parts.append(circle(cx, cy, r * 0.72, fill=shade(wood, 0.05), stroke=shade(wood, -0.45), stroke_width="0.5"))
        parts.append(path("".join(f"M{f(cx + dx)} {f(cy - math.sqrt(max(0, (r * 0.72) ** 2 - dx * dx)))}v{f(2 * math.sqrt(max(0, (r * 0.72) ** 2 - dx * dx)))}"
                                  for dx in (-r * 0.36, 0, r * 0.36)), stroke=shade(wood, -0.4), stroke_width="0.45"))
        parts.append(circle(cx, cy, r * 0.72, fill=cached(s, "lidlight", lambda: s.rg([(0, "#fff", 0.16), (0.7, "#000", 0), (1, "#000", 0.3)], cx=0.4,
                                                                                    cy=0.38, r=0.62))))
    return g(parts)


def small_crate(s, x, y, w, h, rng, wood="#a67c4a"):
    from lib import planks
    d = rect_d(x, y, w, h, 1)
    t = max(2.0, min(w, h) * 0.12)
    parts = [path(d, fill="#000", fill_opacity="0.4", transform="translate(1.6 2.1)"),
             path(d, fill=shade(wood, -0.4), stroke=INK, stroke_width="0.8"),
             g(planks(s, x + 0.6, y + 0.6, w - 1.2, h - 1.2, max(2, int(h / 7)), wood, horizontal=True, joints=False, nails=False, knots=False),
               clip_path=s.clip(rect_d(x + 0.6, y + 0.6, w - 1.2, h - 1.2)))]
    fr = shade(wood, -0.1)
    for (bx, by, bw, bh) in ((x, y, w, t), (x, y + h - t, w, t), (x, y, t, h), (x + w - t, y, t, h)):
        parts.append(rect(bx, by, bw, bh, fill=fr, stroke=shade(wood, -0.5), stroke_width="0.4"))
    parts.append(path(P([(x + t, y + h - t * 1.6), (x + t * 1.6, y + h - t), (x + w - t, y + t * 1.6), (x + w - t * 1.6, y + t)]), fill=fr,
                      stroke=shade(wood, -0.5), stroke_width="0.4"))
    parts.append(path(d, fill=cached(s, "toplight", lambda: s.lg([(0, "#fff", 0.18), (0.5, "#fff", 0), (1, "#000", 0.25)], 0, 0, 1, 1))))
    return g(parts)


def round_shot(s, cx, cy, r, rng, base="#8a8478"):
    """A dressed stone ball (catapult shot)."""
    gr = cached(s, ("shot", base), lambda: s.rg([(0, shade(base, 0.25)), (0.55, base), (1, shade(base, -0.35))], cx=0.36, cy=0.33, r=0.72))
    return g([circle(cx + r * 0.3 + 0.6, cy + r * 0.4 + 0.8, r, fill="#000", fill_opacity="0.4"),
              circle(cx, cy, r, fill=gr, stroke=INK, stroke_width=f2(max(0.4, r * 0.08))),
              path(f"M{f(cx - r * 0.5)} {f(cy + r * 0.1)}q{f(r * 0.3)} {f(r * 0.3)} {f(r * 0.7)} {f(r * 0.2)}", fill="none", stroke=shade(base, -0.4),
                   stroke_width=f2(max(0.25, r * 0.07)), stroke_opacity="0.6"),
              ellipse(cx - r * 0.35, cy - r * 0.38, r * 0.28, r * 0.18, fill="#fff", fill_opacity="0.3")])


def arrow_top(x0, y0, x1, y1, fletch="#e8e2d2", shaft="#a07848", head="#5a5c66", w=0.9):
    """An arrow lying flat from nock (p0) to head (p1)."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    hx, hy = x1 - ux * 4.5, y1 - uy * 4.5
    fx0, fy0 = x0 + ux * 1.5, y0 + uy * 1.5
    fx1, fy1 = x0 + ux * 9, y0 + uy * 9
    return g([line(x0 + 0.6, y0 + 0.9, x1 + 0.6, y1 + 0.9, stroke="#000", stroke_opacity="0.3", stroke_width=f2(w + 0.4)),
              line(x0, y0, hx, hy, stroke=shaft, stroke_width=f2(w)),
              path(P([(fx0 + nx * 2.2, fy0 + ny * 2.2), (fx1 + nx * 0.6, fy1 + ny * 0.6), (fx1 - nx * 0.6, fy1 - ny * 0.6),
                      (fx0 - nx * 2.2, fy0 - ny * 2.2)]), fill=fletch, stroke=shade(fletch, -0.4), stroke_width="0.3"),
              path(P([(hx + nx * 1.5, hy + ny * 1.5), (x1, y1), (hx - nx * 1.5, hy - ny * 1.5)]), fill=head, stroke="#1a1a20", stroke_width="0.3")])


def fletch_top(s, cx, cy, r, rng, col="#e8e2d2"):
    """An arrow seen end-on from above (standing in a barrel/quiver): three vanes around the nock."""
    a = rng.uniform(0, 6.3)
    d = "".join(P([(cx, cy), (cx + math.cos(a + k * 2.094 - 0.25) * r, cy + math.sin(a + k * 2.094 - 0.25) * r),
                   (cx + math.cos(a + k * 2.094 + 0.25) * r, cy + math.sin(a + k * 2.094 + 0.25) * r)]) for k in range(3))
    return g([path(d, fill="#000", fill_opacity="0.3", transform="translate(0.6 0.8)"),
              path(d, fill=col, stroke=shade(col, -0.45), stroke_width="0.3"),
              circle(cx, cy, r * 0.22, fill="#5a3a22")])


def flame_glow(s, cx, cy, r, col="#ff9a3a", core="#ffd36b", op=0.5):
    gr = s.rg([(0, core, op), (0.35, col, op * 0.5), (1, col, 0)])
    return circle(cx, cy, r, fill=gr)


def moss_tufts(s, pts, rng, size=4.0):
    return g([tuft(x, y, size * rng.uniform(0.7, 1.2), rng, cols=("#2a4716", "#40692a", "#62923a", "#93bd57"), n=10) for x, y in pts])


def ivy(s, x0, y0, x1, y1, rng, leaves_n=40, droop=6):
    """A creeping ivy runner with leaves."""
    pts = []
    n = 7
    for i in range(n + 1):
        t = i / n
        pts.append((lerp(x0, x1, t) + rng.uniform(-2, 2), lerp(y0, y1, t) + math.sin(t * 9) * droop * 0.4 + rng.uniform(-droop, droop) * 0.3))
    d = smooth(pts, close=False)
    lv = []
    for _ in range(leaves_n):
        i = rng.randrange(len(pts))
        px, py = pts[i]
        lv.append((px + rng.uniform(-6, 6), py + rng.uniform(-5, 5)))
    leafd = {c: [] for c in ("#1f3d14", "#2f5a1d", "#4a7f2a", "#6fa23c")}
    for (lx, ly) in lv:
        c = rng.choice(list(leafd))
        r = rng.uniform(1.6, 3.0)
        a = rng.uniform(0, 6.3)
        leafd[c].append(P([(lx + math.cos(a + k * 1.257) * r * (1 if k % 2 == 0 else 0.55), ly + math.sin(a + k * 1.257) * r * (1 if k % 2 == 0 else 0.55))
                           for k in range(5)]))
    return g([path(d, fill="none", stroke="#000", stroke_opacity="0.3", stroke_width="1.4", transform="translate(0.8 1)"),
              path(d, fill="none", stroke="#4a3a22", stroke_width="1.0"),
              path("".join(sum(leafd.values(), [])), fill="#000", fill_opacity="0.3", transform="translate(0.7 0.9)")] +
             [path("".join(v), fill=c, stroke="#0d1a08", stroke_width="0.25") for c, v in leafd.items() if v])


__all__ = [n for n in dir() if not n.startswith("_")]


# ------------------------------------------------------------------ tower outlines & ring parapets


def outline_circle(cx, cy, r, n=96):
    return [(cx + math.cos(2 * math.pi * i / n) * r, cy + math.sin(2 * math.pi * i / n) * r) for i in range(n)]


def outline_rect(x0, y0, x1, y1, step=6.0):
    pts = []
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        n = max(1, int(math.hypot(bx - ax, by - ay) / step))
        pts += [(lerp(ax, bx, i / n), lerp(ay, by, i / n)) for i in range(n)]
    return pts


def outline_d(x0, y0, x1, yc, step=5.0):
    """D-shaped tower: square back (top, y0), straight sides down to yc, semicircular front below."""
    r = (x1 - x0) / 2
    cx = (x0 + x1) / 2
    pts = []
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, yc))):
        n = max(1, int(math.hypot(bx - ax, by - ay) / step))
        pts += [(lerp(ax, bx, i / n), lerp(ay, by, i / n)) for i in range(n)]
    n = int(math.pi * r / step)
    pts += [(cx + math.cos(math.pi * i / n) * r, yc + math.sin(math.pi * i / n) * r) for i in range(n)]
    n = max(1, int((yc - y0) / step))
    pts += [(x0, lerp(yc, y0, i / n)) for i in range(n)]
    return pts


def inset(pts, band):
    """Offset a closed convex outline inward by band (mitred)."""
    n = len(pts)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        ns = []
        for a, b in ((p0, p1), (p1, p2)):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            if nx * (cx - p1[0]) + ny * (cy - p1[1]) < 0:
                nx, ny = -nx, -ny
            ns.append((nx, ny))
        mx, my = ns[0][0] + ns[1][0], ns[0][1] + ns[1][1]
        L = math.hypot(mx, my) or 1
        mx, my = mx / L, my / L
        k = band / max(0.35, mx * ns[0][0] + my * ns[0][1])
        out.append((p1[0] + mx * k, p1[1] + my * k))
    return out


def _arc(pts):
    acc = [0.0]
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return acc


def _at(pts, acc, s_):
    L = acc[-1]
    s_ %= L
    lo, hi = 0, len(pts)
    while hi - lo > 1:
        m = (lo + hi) // 2
        if acc[m] <= s_:
            lo = m
        else:
            hi = m
    a, b = pts[lo], pts[(lo + 1) % len(pts)]
    t = (s_ - acc[lo]) / ((acc[lo + 1] - acc[lo]) or 1)
    return lo, (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


def _span(pts, acc, s0, s1):
    i0, p0 = _at(pts, acc, s0)
    i1, p1 = _at(pts, acc, s1)
    out = [p0]
    i = (i0 + 1) % len(pts)
    guard = 0
    while i != (i1 + 1) % len(pts) and guard < len(pts):
        out.append(pts[i])
        i = (i + 1) % len(pts)
        guard += 1
    out.append(p1)
    return out


def ring_parapet(s, outer, band, rng, pal, period=40.0, mfrac=0.6, slits=True, floor_shadow=None):
    """Crenellated parapet following a closed outline: sill band, bevelled merlons with a joint and a slit,
    cast shadows. Returns (group, inner_outline). floor_shadow: clip of the floor to receive the parapet's shadow."""
    inner = inset(outer, band)
    acc_o, acc_i = _arc(outer), _arc(inner)
    L = acc_o[-1]
    ri = acc_i[-1] / L
    k = max(4, round(L / period))
    P_ = L / k
    ring = P(outer) + P(inner[::-1])
    ccx = sum(p[0] for p in outer) / len(outer)
    ccy = sum(p[1] for p in outer) / len(outer)
    parts = []
    if floor_shadow:
        parts.append(g([path(ring, fill="#000", fill_opacity="0.42", transform="translate(4 5)", fill_rule="evenodd")], clip_path=floor_shadow))
    parts.append(path(ring, fill=shade(pal["sill"], -0.04), fill_rule="evenodd"))
    sills, mshadow, mbody, mtex = [], [], [], []
    for j in range(k):
        c0 = j * P_
        m0 = c0 + P_ * (1 - mfrac) / 2
        m1 = m0 + P_ * mfrac
        mo = _span(outer, acc_o, m0, m1)
        mi = _span(inner, acc_i, m0 * ri, m1 * ri)
        poly = mo + mi[::-1]
        # sill joints either side of the merlon
        for sj in (c0, ):
            _, a1 = _at(outer, acc_o, sj)
            _, a2 = _at(inner, acc_i, sj * ri)
            sills.append(f"M{f(a1[0])} {f(a1[1])}L{f(a2[0])} {f(a2[1])}")
        mx = sum(p[0] for p in poly) / len(poly)
        my = sum(p[1] for p in poly) / len(poly)
        nx, ny = mx - ccx, my - ccy
        nl = math.hypot(nx, ny) or 1
        lit = -(nx + ny) / nl * 0.7071          # > 0: outer edge faces the light
        col = vary(pal["cap"], rng, l=0.05)
        mshadow.append(P(poly))
        mbody.append(path(P(poly), fill=col, stroke="#000", stroke_opacity="0.3", stroke_width="0.5", stroke_linejoin="round"))
        mbody.append(path(P(mo, close=False), fill="none", stroke="#fff" if lit > 0 else "#000", stroke_opacity=f2(0.1 + abs(lit) * 0.35),
                          stroke_width="1.1"))
        mbody.append(path(P(mi, close=False), fill="none", stroke="#000" if lit > 0 else "#fff", stroke_opacity=f2(0.1 + abs(lit) * 0.3),
                          stroke_width="1"))
        # side edges: the one facing the light is lit
        for e0, e1 in ((mo[0], mi[0]), (mo[-1], mi[-1])):
            ex, ey = (e0[0] + e1[0]) / 2 - mx, (e0[1] + e1[1]) / 2 - my
            el_ = -(ex + ey) / (math.hypot(ex, ey) or 1) * 0.7071
            mbody.append(path(f"M{f(e0[0])} {f(e0[1])}L{f(e1[0])} {f(e1[1])}", stroke="#fff" if el_ > 0 else "#000",
                              stroke_opacity=f2(0.08 + abs(el_) * 0.35), stroke_width="1"))
        _, jo = _at(outer, acc_o, (m0 + m1) / 2 + rng.uniform(-P_ * 0.12, P_ * 0.12))
        _, ji = _at(inner, acc_i, (m0 + m1) / 2 * ri)
        if slits and P_ * mfrac > 15 and j % 2 == 0:
            _, so = _at(outer, acc_o, (m0 + m1) / 2)
            ax, ay = lerp(ji[0], so[0], 0.3), lerp(ji[1], so[1], 0.3)
            ux, uy = so[0] - ji[0], so[1] - ji[1]
            ul = math.hypot(ux, uy) or 1
            px, py = -uy / ul, ux / ul
            mtex.append(path(P([(ji[0] + px * 3, ji[1] + py * 3), (ax + px * 0.7, ay + py * 0.7), (so[0] + px * 0.7, so[1] + py * 0.7),
                                (so[0] - px * 0.7, so[1] - py * 0.7), (ax - px * 0.7, ay - py * 0.7), (ji[0] - px * 3, ji[1] - py * 3)]),
                             fill="#0d0c0a", fill_opacity="0.85"))
        else:
            mtex.append(path(f"M{f(lerp(ji[0], jo[0], 0.05))} {f(lerp(ji[1], jo[1], 0.05))}L{f(lerp(ji[0], jo[0], 0.95))} {f(lerp(ji[1], jo[1], 0.95))}",
                             stroke=pal["mortar"], stroke_width="0.8", stroke_opacity="0.8"))
    parts.append(path("".join(sills), stroke="#000", stroke_opacity="0.35", stroke_width="0.6"))
    parts.append(path("".join(mshadow), fill="#000", fill_opacity="0.4", transform="translate(2.2 2.8)"))
    parts += mbody
    parts.append(g([path("".join(mshadow), fill=cached(s, ("ringlit", ccx, ccy), lambda: s.lg([(0, "#fff", 0.14), (1, "#000", 0.12)], 0, 0, 1, 1)))]))
    parts += mtex
    parts.append(path(P(outer), fill="none", stroke=INK, stroke_width="1.6", stroke_linejoin="round"))
    parts.append(path(P(inner), fill="none", stroke="#000", stroke_opacity="0.6", stroke_width="1.1", stroke_linejoin="round"))
    return g(parts), inner


def ring_floor(s, cx, cy, r, rng, base, mortar, ring_w=13.0):
    """Concentric rings of curved flagstones (round tower roofs / floors)."""
    parts = [circle(cx, cy, r, fill=mortar)]
    rr = r
    k = 0
    while rr > ring_w * 0.8:
        r0 = max(0, rr - ring_w)
        n = max(5, int(2 * math.pi * rr / rng.uniform(22, 30)))
        off = rng.uniform(0, 1)
        for i in range(n):
            a0 = 2 * math.pi * (i + off) / n + 0.01 * 60 / rr
            a1 = 2 * math.pi * (i + 1 + off) / n - 0.01 * 60 / rr
            ri, ro = r0 + 0.6, rr - 0.6
            d = (f"M{f(cx + math.cos(a0) * ri)} {f(cy + math.sin(a0) * ri)}L{f(cx + math.cos(a0) * ro)} {f(cy + math.sin(a0) * ro)}"
                 f"A{f(ro)} {f(ro)} 0 0 1 {f(cx + math.cos(a1) * ro)} {f(cy + math.sin(a1) * ro)}"
                 f"L{f(cx + math.cos(a1) * ri)} {f(cy + math.sin(a1) * ri)}A{f(ri)} {f(ri)} 0 0 0 {f(cx + math.cos(a0) * ri)} {f(cy + math.sin(a0) * ri)}Z")
            parts.append(path(d, fill=vary(base, rng, l=0.06), stroke="#fff", stroke_opacity="0.12", stroke_width="0.5"))
        rr = r0
        k += 1
    parts.append(circle(cx, cy, rr, fill=vary(base, rng, l=0.04), stroke=mortar, stroke_width="1.2"))
    parts.append(circle(cx, cy, r, fill=cached(s, "floor-vig", lambda: s.rg([(0, "#fff", 0.06), (0.7, "#000", 0), (1, "#000", 0.25)]))))
    return g(parts)


def spiral_stair(s, cx, cy, r, rng, base, mortar, steps=12, ccw=False):
    """Stair well seen from above: wedge steps descending into darkness around a newel."""
    parts = [circle(cx + 1.5, cy + 2, r + 2, fill="#000", fill_opacity="0.4"), circle(cx, cy, r + 2.2, fill=mortar, stroke=INK, stroke_width="1.2")]
    a = rng.uniform(0, 6.3)
    da = 2 * math.pi * 0.78 / steps
    for i in range(steps):
        t = i / (steps - 1)
        a0 = a + (-1 if ccw else 1) * i * da
        a1 = a0 + (-1 if ccw else 1) * da * 0.94
        ri, ro = r * 0.24, r
        col = mix(shade(base, 0.08), "#0e0c0a", t * 0.9)
        sw = 0 if ccw else 1
        d = (f"M{f(cx + math.cos(a0) * ri)} {f(cy + math.sin(a0) * ri)}L{f(cx + math.cos(a0) * ro)} {f(cy + math.sin(a0) * ro)}"
             f"A{f(ro)} {f(ro)} 0 0 {sw} {f(cx + math.cos(a1) * ro)} {f(cy + math.sin(a1) * ro)}L{f(cx + math.cos(a1) * ri)} {f(cy + math.sin(a1) * ri)}Z")
        parts.append(path(d, fill=col, stroke="#000", stroke_opacity="0.6", stroke_width="0.6"))
        parts.append(path(f"M{f(cx + math.cos(a0) * ri)} {f(cy + math.sin(a0) * ri)}L{f(cx + math.cos(a0) * ro)} {f(cy + math.sin(a0) * ro)}",
                          stroke="#fff", stroke_opacity=f2(0.25 * (1 - t)), stroke_width="0.7"))
    # the dark gap where the stair drops below the first step
    a2 = a + (-1 if ccw else 1) * steps * da
    parts.append(path(f"M{f(cx)} {f(cy)}L{f(cx + math.cos(a2) * r)} {f(cy + math.sin(a2) * r)}A{f(r)} {f(r)} 0 0 {0 if ccw else 1} "
                      f"{f(cx + math.cos(a) * r)} {f(cy + math.sin(a) * r)}Z", fill="#070605", fill_opacity="0.9"))
    parts.append(circle(cx, cy, r * 0.26, fill=s.rg([(0, shade(base, 0.2)), (1, shade(base, -0.25))], cx=0.38, cy=0.35, r=0.7), stroke=INK,
                        stroke_width="0.8"))
    parts.append(circle(cx, cy, r + 2.2, fill="none", stroke=shade(base, 0.2), stroke_opacity="0.5", stroke_width="1.2", transform="translate(-0.6 -0.6)"))
    return g(parts)


def hatch(s, x, y, w, h, rng, open_=False):
    """Wooden trapdoor in a floor (closed: planks + iron strap hinges + ring; open: dark hole with a ladder)."""
    from lib import planks
    parts = [rect(x - 2, y - 2, w + 4, h + 4, fill="#2a2520", stroke=INK, stroke_width="0.9")]
    if open_:
        parts.append(rect(x, y, w, h, fill="#0b0908"))
        for k in range(1, 5):
            yy = y + h * k / 5
            parts.append(rect(x + w * 0.22, yy - 1.2, w * 0.56, 2.4, fill=mix(WOOD, "#0b0908", k / 6)))
        parts.append(rect(x + w * 0.18, y, 2.4, h, fill=mix(WOOD, "#0b0908", 0.3)))
        parts.append(rect(x + w * 0.82 - 2.4, y, 2.4, h, fill=mix(WOOD, "#0b0908", 0.3)))
    else:
        parts.append(g(planks(s, x, y, w, h, max(3, int(w / 7)), "#7a5636", horizontal=False, joints=False, nails=False),
                       clip_path=s.clip(rect_d(x, y, w, h))))
        for yy in (y + h * 0.22, y + h * 0.72):
            parts.append(iron_band_rect(x - 1, yy, w * 0.7, 3.2))
        parts.append(circle(x + w * 0.82, y + h / 2, 2.6, fill="none", stroke=IRON_D, stroke_width="1.4"))
        parts.append(circle(x + w * 0.82, y + h / 2, 2.6, fill="none", stroke=IRON_L, stroke_width="0.5", stroke_opacity="0.6",
                            transform="translate(-0.3 -0.3)"))
        parts.append(rect(x, y, w, h, fill=cached(s, "toplight", lambda: s.lg([(0, "#fff", 0.18), (0.5, "#fff", 0), (1, "#000", 0.25)], 0, 0, 1, 1))))
    return g(parts)


def brazier_small(s, cx, cy, r, rng):
    """Iron fire bowl on a parapet / tower top."""
    from hlib import embers, glow
    return g([glow(s, cx, cy, r * 3, "#ff9a3a", 0.4, "#ffd36b"),
              circle(cx + r * 0.25 + 1, cy + r * 0.3 + 1.2, r * 1.1, fill="#000", fill_opacity="0.45"),
              circle(cx, cy, r * 1.1, fill=s.rg([(0, "#6a6c76"), (0.6, IRON), (1, IRON_D)], cx=0.36, cy=0.33, r=0.7), stroke=IRON_D,
                     stroke_width="0.8"),
              circle(cx, cy, r * 0.85, fill="#1a0e08"),
              path("".join(f"M{f(cx + math.cos(a) * r * 0.2)} {f(cy + math.sin(a) * r * 0.2)}L{f(cx + math.cos(a) * r * 0.8)} {f(cy + math.sin(a) * r * 0.8)}"
                           for a in [rng.uniform(0, 6.3) for _ in range(5)]), stroke="#3a2010", stroke_width=f2(r * 0.18), stroke_linecap="round"),
              flame(cx, cy - r * 0.1, r * 0.62, rng, s),
              embers(s, cx - r * 1.6, cy - r * 1.8, r * 3.2, r * 3.2, 9, rng, rmax=0.8)])


def stone_pile(s, cx, cy, rng, n=7, r=6.0, base="#8a8478"):
    """Pyramid of catapult shot."""
    out = []
    ring = [(0, 0)] if n < 4 else [(math.cos(2 * math.pi * i / (n - 1)) * r * 1.8, math.sin(2 * math.pi * i / (n - 1)) * r * 1.8) for i in range(n - 1)]
    ring.sort(key=lambda p: p[1])
    for dx, dy in ring:
        out.append(round_shot(s, cx + dx, cy + dy, r * rng.uniform(0.92, 1.05), rng, base=base))
    if n >= 4:
        out.append(round_shot(s, cx - 0.5, cy - 0.8, r * 1.02, rng, base=base))
    return g(out)
