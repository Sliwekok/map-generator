"""Roof machinery for the City Rooftops group (r-): roof planes in local eave space, roofing materials
(clay tiles, wooden shakes, thatch from the Tavern pack; slate, copper standing seam, glazed tiles, lead added here),
ridges, hips, chimneys, dormers, firewalls and small roof furniture.

Copied from scripts/tavern-pack/buildings.py (roof machinery section) so the core pack stays self-contained,
then extended. Same conventions: top-down, 100 viewBox units per cell, light from the top-left, stacked-copy
shadows, no filters / <style> / external references.
"""
import math

from lib import (INK, Svg, bevel, blob, blob_pts, circle, circle_d, el, ellipse, ellipse_d, f, f2, flame, g, grain, jitter, knot,
                 line, mix, path, P, planks, rect, rect_d, rot_pts, shade, shadow, smooth, speckle, vary, wavy)

# ============================================================== roof machinery

ROT = {"N": 0, "S": 180, "W": -90, "E": 90}


def _rot(eave):
    """Eave direction -> rotation of the local frame. "N"/"S"/"E"/"W" or a number: the outward normal of the
    eave in degrees (screen angle, y down; 0 = east, 90 = south)."""
    return ROT[eave] if isinstance(eave, str) else eave + 90.0


def to_local(pt, origin, eave):
    th = math.radians(-_rot(eave))
    x, y = pt[0] - origin[0], pt[1] - origin[1]
    return (x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th))


def _seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy or 1e-9
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def make_keep(poly):
    def keep(u, v, m=3.0):
        inside = False
        n = len(poly)
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            if (y1 > v) != (y2 > v) and u < (x2 - x1) * (v - y1) / (y2 - y1 + 1e-12) + x1:
                inside = not inside
        if inside:
            return True
        return any(_seg_dist(u, v, *poly[i], *poly[(i + 1) % n]) < m for i in range(n))
    return keep


def roof_face(s, poly, eave, origin, material, light=0.0):
    """Draw one roof plane. poly = world polygon; eave = direction the plane slopes down to;
    origin = a world point on the eave line; material(s, u0, u1, V, keep) draws in local space
    (u along the eave, v uphill from the eave)."""
    loc = [to_local(p, origin, eave) for p in poly]
    u0 = min(p[0] for p in loc) - 2
    u1 = max(p[0] for p in loc) + 2
    V = max(p[1] for p in loc) + 2
    keep = make_keep(loc)
    d = P(poly)
    cl = s.clip(d)
    body = material(s, u0, u1, V, keep)
    tf = f"translate({f(origin[0])} {f(origin[1])}) rotate({f2(_rot(eave))})"
    parts = [g(body, transform=tf)]
    # plane shading: lit planes a touch lighter, shaded planes darker toward the eave
    if light > 0:
        parts.append(path(d, fill="#fff3d8", fill_opacity=f2(light)))
    elif light < 0:
        parts.append(path(d, fill="#1a0d05", fill_opacity=f2(-light)))
    return g(parts, clip_path=cl)


def building_shadow(s, d, dx=10, dy=12, op=0.42):
    return shadow(d, dx, dy, op, soft=4)


# ------------------------------------------------------------------ materials


def _pattern(s, w, h, content, x=0, y=0):
    i = s.id("p")
    s.defs.append(el("pattern", content, id=i, patternUnits="userSpaceOnUse", x=f(x), y=f(y), width=f(w), height=f(h)))
    return f"url(#{i})"


def thatch(base="#b8904a"):
    def mat(s, u0, u1, V, keep):
        rng = s.rng
        cs = 15.0
        parts = []
        dark, hi = [], []
        weather = shade(base, -0.12, -0.12)
        # fine straw texture as a small tile (cheap), random coarse strokes on top (irregular)
        tw, th = 13.0, 17.0
        fine_d, fine_l = [], []
        for k in range(9):
            x = tw * (k + rng.uniform(0.1, 0.9)) / 9
            y0 = rng.uniform(-2, th)
            seg = f"M{f(x)} {f(y0 - th)}l{f(rng.uniform(-0.5, 0.5))} {f(th * 0.9)}M{f(x)} {f(y0)}l{f(rng.uniform(-0.5, 0.5))} {f(th * 0.9)}"
            (fine_d if k % 2 else fine_l).append(seg)
        fine = _pattern(s, tw, th, path("".join(fine_d), stroke=shade(base, -0.28), stroke_opacity="0.4", stroke_width="0.6") +
                        path("".join(fine_l), stroke=shade(base, 0.15), stroke_opacity="0.45", stroke_width="0.5"))
        b = -4.0
        while b < V:
            top = b + cs + 7
            # only the stretch of this course that lies on the plane
            xs = [u for u in range(int(u0), int(u1) + 1, 3) if keep(u, b + 2, 8) or keep(u, top - 2, 8)]
            if not xs:
                b += cs
                continue
            c0, c1 = max(u0, xs[0] - 6), min(u1, xs[-1] + 6)
            col = vary(mix(weather, base, min(1, b / (V * 0.55 + 1))), rng, l=0.035)
            parts.append(rect(c0, b - 3.5, c1 - c0, 3.5, fill="#1a0d05", fill_opacity="0.28"))
            edge = []
            u = c0
            while u < c1:
                edge.append((u, b + rng.uniform(-1.4, 1.4)))
                u += rng.uniform(2.4, 4.4)
            edge.append((c1, b))
            dd = f"M{f(c0)} {f(top)}H{f(c1)}" + "".join(f"L{f(x)} {f(y)}" for x, y in reversed(edge)) + "Z"
            parts.append(path(dd, fill=col))
            u = c0
            while u < c1:
                v0 = b + rng.uniform(-1, 1.5)
                if keep(u, v0 + cs * 0.5, 6):
                    ln = cs * rng.uniform(0.55, 1.0)
                    seg = f"M{f(u)} {f(v0)}l{f(rng.uniform(-0.8, 0.8))} {f(ln)}"
                    (dark if rng.random() < 0.6 else hi).append(seg)
                u += rng.uniform(3.0, 5.6)
            b += cs
        parts.append(rect(u0, -4, u1 - u0, V + 8, fill=fine))
        parts.append(path("".join(dark), stroke=shade(base, -0.32), stroke_opacity="0.55", stroke_width="0.9", fill="none"))
        parts.append(path("".join(hi), stroke=shade(base, 0.2), stroke_opacity="0.6", stroke_width="0.7", fill="none"))
        return g(parts, stroke_linecap="round")
    return mat


def shakes(base="#8f6b47"):
    def mat(s, u0, u1, V, keep):
        rng = s.rng
        cs = 11.0
        tones = [shade(base, d) for d in (-0.05, -0.025, 0, 0.025, 0.05)] + [shade(base, -0.03, -0.1), shade(base, 0.02, -0.08)]
        by_tone = {}
        gaps, cracks, shadows_, lights, streaks = [], [], [], [], []
        b = -3.0
        while b < V:
            u = u0 - rng.uniform(0, 10)
            shadows_.append(f"M{f(u0)} {f(b - 2.6)}H{f(u1)}V{f(b)}H{f(u0)}Z")
            lights.append(f"M{f(u0)} {f(b + 0.7)}H{f(u1)}")
            while u < u1:
                w = rng.uniform(6.5, 13.5)
                if keep(u + w / 2, b + cs / 2, 8):
                    t = rng.choice(tones)
                    jb = b + rng.uniform(-0.5, 0.5)
                    by_tone.setdefault(t, []).append(f"M{f(u)} {f(jb)}h{f(w - 0.7)}v{f(cs + 0.6)}h{f(-(w - 0.7))}Z")
                    gaps.append(f"M{f(u + w - 0.35)} {f(jb)}v{f(cs)}")
                    for _ in range(rng.randint(0, 2)):
                        streaks.append(f"M{f(u + rng.uniform(1.2, w - 1.8))} {f(jb + rng.uniform(1, 3))}v{f(rng.uniform(3, cs - 2))}")
                    if rng.random() < 0.14:
                        cu = u + rng.uniform(2, w - 2)
                        cracks.append(f"M{f(cu)} {f(jb + 1)}l{f(rng.uniform(-0.8, 0.8))} {f(rng.uniform(4, cs))}")
                u += w
            b += cs
        parts = [rect(u0, -4, u1 - u0, V + 8, fill=shade(base, -0.35))]
        for t, ds in by_tone.items():
            parts.append(path("".join(ds), fill=t))
        parts.append(path("".join(streaks), stroke=shade(base, -0.3), stroke_width="0.5", stroke_opacity="0.45"))
        parts.append(path("".join(shadows_), fill="#1a0d05", fill_opacity="0.32"))
        parts.append(path("".join(gaps), stroke="#1f140a", stroke_width="0.8", stroke_opacity="0.85"))
        parts.append(path("".join(lights), stroke="#fff", stroke_width="0.6", stroke_opacity="0.14"))
        parts.append(path("".join(cracks), stroke="#1f140a", stroke_width="0.45", stroke_opacity="0.6"))
        return g(parts)
    return mat


def clay_tiles(base="#b5532d"):
    def mat(s, u0, u1, V, keep):
        rng = s.rng
        cw, rh = 11.0, 12.0
        barrel = s.lg([(0, shade(base, -0.2)), (0.3, shade(base, -0.02)), (0.55, shade(base, 0.12)), (0.78, base), (1, shade(base, -0.2))],
                      0, 0, cw, 0, user=True)
        e = 6.0  # row edge position inside the tile
        tile = (rect(0, 0, cw, rh, fill=barrel)
                + path(f"M0 {f(e - 3)}Q{f(cw / 2)} {f(e - 6)} {f(cw)} {f(e - 3)}V{f(e)}Q{f(cw / 2)} {f(e - 3)} 0 {f(e)}Z", fill="#2a0c04", fill_opacity="0.36")
                + path(f"M0 {f(e)}Q{f(cw / 2)} {f(e - 3)} {f(cw)} {f(e)}", fill="none", stroke="#ffd2a8", stroke_opacity="0.32", stroke_width="0.8")
                + line(0, 0, 0, rh, stroke="#3a1206", stroke_opacity="0.25", stroke_width="0.5"))
        pat = _pattern(s, cw, rh, tile, x=u0, y=-e)
        parts = [rect(u0, -4, u1 - u0, V + 8, fill=pat)]
        spots = {}
        v = -e + e  # rows start at v = 0 (edge at v=0 because the pattern is shifted by -e)
        while v < V + rh:
            u = u0
            while u < u1:
                if rng.random() < 0.26 and keep(u + cw / 2, v + rh / 2, 6):
                    c = rng.choice(["#6e2412", "#d27a4a", "#8a3a1c", "#7a6a3a", "#caa060", "#5a1e10"])
                    spots.setdefault(c, []).append(f"M{f(u + 0.6)} {f(v + 0.4)}h{f(cw - 1.2)}v{f(rh - 1.2)}h{f(-(cw - 1.2))}Z")
                u += cw
            v += rh
        for c, ds in spots.items():
            parts.append(path("".join(ds), fill=c, fill_opacity="0.3"))
        for _ in range(int((u1 - u0) * V / 2600)):
            x, y = rng.uniform(u0, u1), rng.uniform(0, V * 0.6)
            if keep(x, y, 0):
                parts.append(path(blob(x, y, rng.uniform(3, 8), rng.uniform(2, 5), 7, 0.35, rng), fill="#b8b070", fill_opacity="0.3"))
        return g(parts)
    return mat


# ------------------------------------------------------------------ ridge, hips, trims


def ridge_tiles(s, p0, p1, w=9, base="#9a3f1e"):
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    parts = [rect(0, -w / 2 - 1.5, L, w + 3, fill="#1a0d05", fill_opacity="0.35", transform="translate(2 2.5)"),
             rect(0, -w / 2, L, w, rx=w / 2, fill=s.lg([(0, shade(base, 0.18)), (0.45, base), (1, shade(base, -0.25))], 0, 0, 0, 1),
                  stroke="#3a1206", stroke_width="0.8")]
    seg = []
    t = 0
    while t < L:
        seg.append(f"M{f(t)} {f(-w / 2)}Q{f(t + 3)} 0 {f(t)} {f(w / 2)}")
        t += 14
    parts.append(path("".join(seg), fill="none", stroke="#3a1206", stroke_width="0.8", stroke_opacity="0.8"))
    parts.append(path(f"M2 {f(-w / 2 + 1.5)}H{f(L - 2)}", stroke="#ffd2a8", stroke_opacity="0.35", stroke_width="0.9"))
    return g(parts, transform=f"translate({f(x0)} {f(y0)}) rotate({f(ang)})")


def thatch_ridge(s, p0, p1, w=22, base="#a88040"):
    rng = s.rng
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    h = w / 2
    # scalloped (block-cut) edges on both sides
    top, bot = [], []
    t = -h
    while t <= L + h:
        top.append(t)
        t += 15
    d = f"M{f(-h)} 0"
    for i in range(len(top) - 1):
        a, b_ = top[i], top[i + 1]
        d += f"L{f(a)} {f(-h + 2)}Q{f((a + b_) / 2)} {f(-h - 5)} {f(b_)} {f(-h + 2)}"
    d += f"L{f(L + h)} 0"
    for i in range(len(top) - 1, 0, -1):
        a, b_ = top[i], top[i - 1]
        d += f"L{f(a)} {f(h - 2)}Q{f((a + b_) / 2)} {f(h + 5)} {f(b_)} {f(h - 2)}"
    d += "Z"
    parts = [path(d, fill="#1a0d05", fill_opacity="0.4", transform="translate(3 4)"),
             path(d, fill=s.lg([(0, shade(base, 0.12)), (0.5, base), (1, shade(base, -0.2))], 0, 0, 0, 1), stroke="#4a3210", stroke_width="1")]
    straw = []
    t = -h
    while t < L + h:
        yy = rng.uniform(-h + 2, h - 2)
        straw.append(f"M{f(t)} {f(yy)}l{f(rng.uniform(4, 8))} {f(rng.uniform(-0.6, 0.6))}")
        t += rng.uniform(0.9, 1.8)
    parts.append(g(path("".join(straw), stroke=shade(base, -0.3), stroke_opacity="0.45", stroke_width="0.6"), clip_path=s.clip(d)))
    # hazel liggers and cross-spars
    spars = f"M{f(-h + 4)} {f(-h + 5)}H{f(L + h - 4)}M{f(-h + 4)} {f(h - 5)}H{f(L + h - 4)}"
    t = -h + 6
    while t < L + h - 8:
        spars += f"M{f(t)} {f(-h + 5)}L{f(t + 7)} {f(h - 5)}M{f(t + 7)} {f(-h + 5)}L{f(t)} {f(h - 5)}"
        t += 9
    parts.append(path(spars, fill="none", stroke="#5a4020", stroke_width="1.1", stroke_opacity="0.8"))
    parts.append(path(spars, fill="none", stroke="#e8cf90", stroke_width="0.4", stroke_opacity="0.6", transform="translate(-0.4 -0.4)"))
    return g(parts, transform=f"translate({f(x0)} {f(y0)}) rotate({f(ang)})")


def soft_line(p0, p1, color="#1a0d05", op=0.3, width=5.0):
    """A soft crease (hip / valley) built from stacked strokes."""
    parts = []
    for k, w in enumerate((width, width * 0.55, width * 0.2)):
        parts.append(line(*p0, *p1, stroke=color, stroke_opacity=f2(op * (0.35 + 0.3 * k)), stroke_width=f2(w), stroke_linecap="round"))
    return g(parts)


def bargeboard(p0, p1, w=4.5):
    return g([line(*p0, *p1, stroke="#1f140a", stroke_width=f2(w + 1.6), stroke_linecap="square"),
              line(*p0, *p1, stroke="#5a3a1c", stroke_width=f2(w), stroke_linecap="square"),
              line(p0[0] - 0.8, p0[1] - 0.8, p1[0] - 0.8, p1[1] - 0.8, stroke="#c49058", stroke_width="0.8", stroke_opacity="0.5")])


# ------------------------------------------------------------------ chimneys & roof furniture


def stones_in_rect(s, x, y, w, h, base="#8d877c", mortar="#4a453e", size=7.0):
    rng = s.rng
    parts = [rect(x, y, w, h, fill=mortar)]
    by = {}
    row_h = size * 0.8
    yy = y + 0.6
    while yy < y + h - 1:
        rh = min(row_h * rng.uniform(0.8, 1.2), y + h - yy - 0.6)
        xx = x + 0.6 - rng.uniform(0, size * 0.5)
        while xx < x + w - 0.6:
            sw = size * rng.uniform(0.8, 1.5)
            x0, x1 = max(x + 0.6, xx), min(x + w - 0.6, xx + sw - 1)
            if x1 - x0 > 1.2 and rh > 1.2:
                c = vary(base, rng, l=0.08)
                by.setdefault(c, []).append(rect_d(x0, yy, x1 - x0, rh - 1, min(1.5, rh / 3)))
            xx += sw
        yy += rh
    for c, ds in by.items():
        parts.append(path("".join(ds), fill=c))
    return g(parts)


def chimney_stone(s, cx, cy, w, h, flues=1):
    x, y = cx - w / 2, cy - h / 2
    d = rect_d(x, y, w, h, 1.5)
    parts = [shadow(d, 9, 11, 0.5, soft=4)]
    parts.append(g(stones_in_rect(s, x, y, w, h, size=6.5), clip_path=s.clip(d)))
    parts.append(path(d, fill="none", stroke="#1f1c18", stroke_width="1.4"))
    # flues with soot, a thin mortar cap around each
    fw = (w - 14 - (flues - 1) * 6) / flues
    for i in range(flues):
        fx = x + 7 + i * (fw + 6)
        parts.append(rect(fx - 2, y + 5, fw + 4, h - 10, rx=1.5, fill="#6f6a62", stroke="#2a2622", stroke_width="0.8"))
        parts.append(rect(fx, y + 7, fw, h - 14, rx=1, fill="#0d0b09"))
        parts.append(rect(fx - 3, y + 4, fw + 6, h - 8, rx=2, fill=s.rg([(0, "#000", 0.35), (0.7, "#000", 0.1), (1, "#000", 0)], r=0.6)))
    parts.append(bevel(d, lo=0.25, do=0.3, w=1.4))
    return g(parts)


def chimney_brick(s, cx, cy, w, h, pots=2):
    rng = s.rng
    x, y = cx - w / 2, cy - h / 2
    d = rect_d(x, y, w, h, 1)
    parts = [shadow(d, 9, 11, 0.5, soft=4), rect(x, y, w, h, fill="#5a3226")]
    bricks = {}
    bh, bw = 3.6, 8.0
    yy, r = y, 0
    while yy < y + h:
        xx = x - (bw / 2 if r % 2 else 0)
        while xx < x + w:
            c = vary("#9a4a32", rng, l=0.06)
            x0, x1 = max(x, xx + 0.4), min(x + w, xx + bw - 0.4)
            if x1 > x0:
                bricks.setdefault(c, []).append(rect_d(x0, yy + 0.4, x1 - x0, min(bh - 0.8, y + h - yy - 0.4)))
            xx += bw
        yy += bh
        r += 1
    parts.append(g([path("".join(v), fill=c) for c, v in bricks.items()], clip_path=s.clip(d)))
    parts.append(rect(x + 1.5, y + 1.5, w - 3, h - 3, fill="none", stroke="#e8d8c0", stroke_opacity="0.25", stroke_width="1"))
    parts.append(path(d, fill="none", stroke="#1f0f0a", stroke_width="1.3"))
    # clay pots
    for i in range(pots):
        px = x + w * (i + 0.5) / pots
        py = cy
        r_ = min(w / pots, h) * 0.3
        parts.append(circle(px + 2, py + 3, r_ + 1, fill="#1a0d05", fill_opacity="0.4"))
        parts.append(circle(px, py, r_, fill=s.rg([(0, "#e0905a"), (0.7, "#b0582e"), (1, "#6e2a12")], cx=0.35, cy=0.35), stroke="#3a1206", stroke_width="0.9"))
        parts.append(circle(px, py, r_ * 0.6, fill="#120a06"))
        parts.append(circle(px, py, r_ * 0.6, fill="none", stroke="#000", stroke_opacity="0.5", stroke_width=f2(r_ * 0.2)))
    return g(parts)


def smoke(s, cx, cy, n=5, spread=26, scale=1.0):
    rng = s.rng
    parts = []
    for i in range(n):
        t = i / max(1, n - 1)
        x = cx + t * spread + rng.uniform(-3, 3)
        y = cy - t * spread * 0.6 + rng.uniform(-3, 3)
        r = (6 + t * 10) * scale
        parts.append(path(blob(x, y, r, r * 0.8, 8, 0.2, rng), fill="#e8e6e2", fill_opacity=f2(0.34 - t * 0.22)))
    return g(parts)


def moss(s, poly, n, keep_box=None):
    rng = s.rng
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    keep = make_keep(poly)
    parts = []
    tries = 0
    while len(parts) < n and tries < n * 20:
        tries += 1
        x, y = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
        if not keep(x, y, -1):
            continue
        rx, ry = rng.uniform(6, 16), rng.uniform(4, 9)
        parts.append(path(blob(x, y, rx, ry, 8, 0.35, rng), fill=rng.choice(["#5f7a2a", "#6f8a36", "#4f6a24"]), fill_opacity="0.35"))
        parts.append(speckle(s, x - rx, y - ry, rx * 2, ry * 2, 10, ["#8faa4a", "#3f5a1a"], 0.5, 1.2, 0.4))
    return g(parts)


def ivy(s, pts, n=60, spread=9.0):
    """Ivy creeping along a polyline."""
    rng = s.rng
    parts = [path(smooth(pts, close=False), fill="none", stroke="#3a2a14", stroke_width="1.4", stroke_opacity="0.8")]
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    leaves = {}
    veins = []
    for _ in range(n):
        (ax, ay), (bx, by) = rng.choice(segs)
        t = rng.random()
        x = ax + (bx - ax) * t + rng.uniform(-spread, spread)
        y = ay + (by - ay) * t + rng.uniform(-spread, spread)
        r = rng.uniform(2.2, 4.2)
        a = rng.uniform(0, 6.28)
        tri = [(x + math.cos(a + k * 2.094) * r, y + math.sin(a + k * 2.094) * r) for k in range(3)]
        lobed = smooth(tri, t=1.6)
        leaves.setdefault(rng.choice(["#2f5a1e", "#3f6f24", "#4f8a2c", "#26481a"]), []).append(lobed)
        veins.append(f"M{f(x)} {f(y)}L{f(tri[0][0])} {f(tri[0][1])}")
    parts.append(g([path("".join(v), fill="#0d1a06", fill_opacity="0.35", transform="translate(1.4 1.8)") for v in leaves.values()]))
    for c, v in leaves.items():
        parts.append(path("".join(v), fill=c, stroke="#152a0c", stroke_width="0.35"))
    parts.append(path("".join(veins), stroke="#9ac46a", stroke_opacity="0.45", stroke_width="0.35"))
    return g(parts)


def pigeon(s, x, y, ang, col="#8d9096"):
    tf = f"rotate({f(ang)} {f(x)} {f(y)})"
    return g([
        ellipse(x + 1.5, y + 2, 6.5, 3.6, fill="#1a0d05", fill_opacity="0.35"),
        path(f"M{f(x - 5)} {f(y)}L{f(x - 10)} {f(y - 3)}L{f(x - 10.5)} {f(y + 3)}Z", fill=shade(col, -0.2), stroke="#2a2c30", stroke_width="0.4"),
        ellipse(x, y, 6, 3.4, fill=s.rg([(0, shade(col, 0.15)), (1, shade(col, -0.2))], cx=0.4, cy=0.35), stroke="#2a2c30", stroke_width="0.5"),
        path(f"M{f(x - 4)} {f(y - 2.6)}Q{f(x + 1)} {f(y - 3.6)} {f(x + 3)} {f(y - 1)}M{f(x - 4)} {f(y + 2.6)}Q{f(x + 1)} {f(y + 3.6)} {f(x + 3)} {f(y + 1)}",
             fill="none", stroke="#4a4d52", stroke_width="0.6"),
        path(f"M{f(x - 2)} {f(y - 1.6)}h3M{f(x - 2)} {f(y + 1.6)}h3", stroke="#2a2c30", stroke_width="0.7"),
        circle(x + 6.2, y, 2.1, fill=shade(col, -0.05), stroke="#2a2c30", stroke_width="0.4"),
        path(f"M{f(x + 8)} {f(y - 0.6)}l1.6 0.6l-1.6 0.6z", fill="#c9a060"),
        circle(x + 6.8, y - 0.9, 0.35, fill="#e0a030"),
        path(f"M{f(x + 4.4)} {f(y - 1.4)}q1 1.4 0 2.8", fill="none", stroke="#5aa07a", stroke_width="0.5", stroke_opacity="0.8"),
    ], transform=tf)


def finial(s, x, y, r=3.4):
    return g([circle(x + 1.5, y + 2, r, fill="#1a0d05", fill_opacity="0.4"),
              circle(x, y, r, fill=s.rg([(0, "#c49058"), (1, "#3d220e")], cx=0.35, cy=0.35), stroke=INK, stroke_width="0.8"),
              circle(x - r * 0.3, y - r * 0.3, r * 0.3, fill="#ffe2b8", fill_opacity="0.5")])


def shingle_patch(s, x, y, w, h, base, vertical=False):
    """A repaired patch of newer, lighter shingles. vertical=True for planes whose eave runs up-down (W/E)."""
    rng = s.rng
    parts = []
    if vertical:
        xx = x
        while xx < x + w:
            yy = y
            while yy < y + h:
                sw = rng.uniform(6, 11)
                parts.append(rect(xx, yy, 10.4, min(sw, y + h - yy) - 0.6, fill=vary(shade(base, 0.1, 0.04), rng, l=0.03)))
                yy += sw
            parts.append(rect(xx + 10.4, y, 1.6, h, fill="#1a0d05", fill_opacity="0.3"))
            xx += 11
    else:
        yy = y
        while yy < y + h:
            xx = x
            while xx < x + w:
                sw = rng.uniform(6, 11)
                parts.append(rect(xx, yy, min(sw, x + w - xx) - 0.6, 10.4, fill=vary(shade(base, 0.1, 0.04), rng, l=0.03)))
                xx += sw
            parts.append(rect(x, yy + 10.4, w, 1.6, fill="#1a0d05", fill_opacity="0.3"))
            yy += 11
    return g(parts, clip_path=s.clip(rect_d(x, y, w, h, 2)), opacity="0.75")

# ============================================================== buildings


# ============================================================== City Rooftops additions

LEAD = "#7d8288"
LEAD_D = "#3d4146"
SLATE = "#5d6670"
COPPER = "#4f9a82"
PLASTER = "#e8dcc0"
ADOBE = "#c99a62"
COPING = "#a39d90"


def light_of(phi_deg, k=0.2):
    """Plane brightness for an outward eave normal at phi (light from the top-left)."""
    a = math.radians(phi_deg)
    return -(math.cos(a) + math.sin(a)) * 0.7071 * k


def _partition(rng, total, wmin, wmax):
    out, acc = [], 0.0
    while total - acc > wmax:
        w = rng.uniform(wmin, wmax)
        if total - acc - w < wmin:
            w = (total - acc) / 2
        out.append(w)
        acc += w
    out.append(total - acc)
    return out


def slate(base=SLATE, scallop=False, ch=9.0, wmin=8.0, wmax=13.0, lichen=0.012, missing=0.006, tint=0.32):
    """Natural slate in courses: a two-course <pattern> tile (each course shadowing the one below, fish-scale
    when scallop=True) plus per-face random tints, missing slates and lichen aligned to the same grid."""
    memo = {}

    def slate_d(x0_, x1_, b, top):
        if scallop:
            r = (x1_ - x0_) / 2
            return f"M{f(x0_)} {f(b + top)}V{f(b + r)}A{f(r)} {f(r)} 0 0 1 {f(x1_)} {f(b + r)}V{f(b + top)}Z"
        return f"M{f(x0_)} {f(b)}H{f(x1_)}V{f(b + top)}H{f(x0_)}Z"

    def make(s):
        rng = s.rng
        pw = round(6 * (wmin + wmax) / 2)
        rows = [_partition(rng, pw, wmin, wmax), _partition(rng, pw, wmin, wmax)]
        rows[1] = rows[1][1:] + rows[1][:1]
        shift = [0.0, rows[0][0] * 0.5]
        content = [rect(0, 0, pw, 2 * ch, fill=shade(base, -0.34))]
        order = [(-1, 1), (0, 0), (1, 1)] if scallop else [(0, 0), (1, 1)]
        for k, ri in order:
            b = k * ch
            dd, lt, dk, joints = [], [], [], []
            for rep in (-1, 0, 1):
                u = -shift[ri] + rep * pw
                for w in rows[ri]:
                    x0_, x1_ = u + 0.35, u + w - 0.35
                    if x1_ > -wmax and x0_ < pw + wmax:
                        d = slate_d(x0_, x1_, b, ch + (x1_ - x0_) / 2 + 1 if scallop else ch + 4)
                        dd.append(d)
                        v = rng.random()
                        (lt if v < 0.25 else dk if v > 0.72 else []).append(d)
                        joints.append(f"M{f(u + w)} {f(b + 0.5)}v{f(ch - 0.5)}")
                    u += w
            D = "".join(dd)
            col = shade(base, 0.012 * (1 if ri else -1))
            content.append(path(D, fill="#0b0d10", fill_opacity="0.42", transform="translate(0 -1.6)"))
            content.append(path(D, fill=col))
            content.append(path("".join(lt), fill=shade(base, 0.16, 0.02), fill_opacity="0.3"))
            content.append(path("".join(dk), fill="#101418", fill_opacity="0.24"))
            if not scallop:
                content.append(path("".join(joints), stroke="#14171b", stroke_width="0.6", stroke_opacity="0.7"))
            content.append(path(D, fill="none", stroke="#fff", stroke_opacity="0.09", stroke_width="0.5"))
        pid = _pattern(s, pw, 2 * ch, "".join(content))
        return pid, pw, rows, shift

    def mat(s, u0, u1, V, keep):
        rng = s.rng
        key = id(s)
        if key not in memo:
            memo[key] = make(s)
        pid, pw, rows, shift = memo[key]
        parts = [rect(u0, -4, u1 - u0, V + 8, fill=pid)]
        tints = {}
        holes, lich = [], []
        k = math.floor(-4 / ch)
        while k * ch < V:
            ri = k % 2
            b = k * ch
            u = math.floor(u0 / pw) * pw - shift[ri]
            while u < u1:
                for w in rows[ri]:
                    if u + w > u0 and u < u1 and keep(u + w / 2, b + ch / 2, 3):
                        r = rng.random()
                        if r < tint:
                            c = rng.choice([shade(base, 0.12), shade(base, -0.12), shade(base, 0.04, 0.06, 0.04), shade(base, 0.02, 0.05, -0.05),
                                            "#0e1216"])
                            tints.setdefault(c, []).append(slate_d(u + 0.35, u + w - 0.35, b, ch))
                        elif r > 1 - missing:
                            holes.append(rect_d(u + 0.35, b, w - 0.7, ch))
                        elif r > 1 - missing - lichen:
                            lich.append((u + w * rng.uniform(0.2, 0.8), b + ch * rng.uniform(0.2, 0.8)))
                    u += w
            k += 1
        for c, ds in tints.items():
            parts.append(path("".join(ds), fill=c, fill_opacity="0.28" if c != "#0e1216" else "0.2"))
        if holes:
            parts.append(path("".join(holes), fill="#2a1c10"))
            parts.append(path("".join(holes), fill="none", stroke="#7a5a36", stroke_width="1.2", stroke_dasharray="0.1 4"))
        for (x, y) in lich:
            parts.append(path(blob(x, y, rng.uniform(1.6, 3.4), rng.uniform(1.2, 2.6), 7, 0.4, rng),
                              fill=rng.choice(["#c8c07a", "#d8d4b0", "#a8b070"]), fill_opacity="0.55"))
        return g(parts)
    return mat


def copper(base=COPPER, seam=10.0, aged=0.6):
    """Standing-seam copper sheet, mostly verdigris with a few brown, unweathered pans."""
    def mat(s, u0, u1, V, keep):
        rng = s.rng
        parts = [rect(u0, -4, u1 - u0, V + 8, fill=base)]
        tones = {}
        u = u0 - (u0 % seam)
        while u < u1:
            v = -4.0
            while v < V + 4:
                L = rng.uniform(30, 60)
                r = rng.random()
                c = (mix(base, "#8a5a32", rng.uniform(0.45, 0.8)) if r > aged + 0.35 else
                     shade(base, rng.uniform(0.04, 0.1), -0.05) if r < 0.3 else shade(base, rng.uniform(-0.07, 0.0)))
                tones.setdefault(c, []).append(rect_d(u + 0.6, v, seam - 1.2, L))
                v += L
            u += seam
        for c, ds in tones.items():
            parts.append(path("".join(ds), fill=c))
        seams, hl, cross, streak = [], [], [], []
        u = u0 - (u0 % seam)
        while u < u1:
            seams.append(f"M{f(u)} -4V{f(V + 4)}")
            hl.append(f"M{f(u - 0.7)} -4V{f(V + 4)}")
            v = rng.uniform(10, 40)
            while v < V:
                cross.append(f"M{f(u + 0.6)} {f(v)}h{f(seam - 1.2)}")
                v += rng.uniform(35, 55)
            for _ in range(rng.randint(0, 2)):
                sx = u + rng.uniform(1.5, seam - 1.5)
                sv = rng.uniform(V * 0.2, V)
                streak.append(f"M{f(sx)} {f(sv)}v{f(-rng.uniform(8, 30))}")
            u += seam
        parts.append(path("".join(streak), stroke="#cfeee0", stroke_opacity="0.25", stroke_width="1.4", stroke_linecap="round"))
        parts.append(path("".join(cross), stroke="#1d3c33", stroke_opacity="0.5", stroke_width="0.6"))
        parts.append(path("".join(seams), stroke="#1c3a31", stroke_width="1.6", stroke_opacity="0.8"))
        parts.append(path("".join(hl), stroke="#c8f0dc", stroke_width="0.6", stroke_opacity="0.45"))
        return g(parts)
    return mat


def glazed_tiles(base="#2f6b4a", gloss="#f4fff0"):
    """Glossy glazed barrel tiles (clay tiles + a regular specular glint on every tile)."""
    inner = clay_tiles(base)

    def mat(s, u0, u1, V, keep):
        body = inner(s, u0, u1, V, keep)
        cw, rh = 11.0, 12.0
        tile = (path(f"M6.2 2.2q1.2 3 0.6 7", fill="none", stroke=gloss, stroke_opacity="0.55", stroke_width="1.1", stroke_linecap="round")
                + circle(6.6, 2.4, 0.8, fill=gloss, fill_opacity="0.7"))
        pat = _pattern(s, cw, rh, tile, x=u0, y=0)
        return g([body, rect(u0, -4, u1 - u0, V + 8, fill=pat)])
    return mat


# ------------------------------------------------------------------ lines along roofs


def lead_roll(s, p0, p1, w=6.0, base=LEAD):
    """Lead-covered ridge / hip roll."""
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    parts = [rect(0, -w / 2 - 1, L, w + 2, rx=w / 2, fill="#0b0d10", fill_opacity="0.35", transform="translate(1.5 2)"),
             rect(0, -w / 2, L, w, rx=w / 2, fill=s.lg([(0, shade(base, 0.22)), (0.45, base), (1, shade(base, -0.28))], 0, 0, 0, 1),
                  stroke=LEAD_D, stroke_width="0.7")]
    t, joints = 30.0, []
    while t < L:
        joints.append(f"M{f(t)} {f(-w / 2)}v{f(w)}")
        t += 30
    parts.append(path("".join(joints), stroke=LEAD_D, stroke_width="0.7", stroke_opacity="0.7"))
    parts.append(path(f"M1.5 {f(-w / 2 + 1.2)}H{f(L - 1.5)}", stroke="#fff", stroke_opacity="0.3", stroke_width="0.8"))
    return g(parts, transform=f"translate({f(x0)} {f(y0)}) rotate({f(ang)})")


def hip(s, a, b, kind="tile", base="#9a3f1e"):
    """Hip (outside corner) line: tiled roll, lead roll or a thatch crease."""
    if kind == "tile":
        return g([soft_line(a, b, op=0.3, width=8), ridge_tiles(s, a, b, 7, base)])
    if kind == "lead":
        return g([soft_line(a, b, op=0.3, width=7), lead_roll(s, a, b, 5)])
    return g([soft_line(a, b, op=0.35, width=7), line(a[0] - 1, a[1] - 1, b[0] - 1, b[1] - 1, stroke="#f3dc9a", stroke_opacity="0.25",
                                                       stroke_width="1.2")])


def valley(s, a, b, lead=True):
    """Valley (inside corner): dark crease with a lead gutter."""
    parts = [soft_line(a, b, op=0.6, width=8)]
    if lead:
        parts.append(line(*a, *b, stroke=LEAD_D, stroke_width="2.4", stroke_linecap="round", stroke_opacity="0.85"))
        parts.append(line(*a, *b, stroke="#9aa0a6", stroke_width="0.9", stroke_linecap="round", stroke_opacity="0.55"))
    return g(parts)


def eave_line(a, b, w=2.0, col="#2a0c04"):
    return line(*a, *b, stroke=col, stroke_width=f2(w))


def gutter(s, a, b, w=3.2):
    """Lead / iron gutter along an eave."""
    return g([line(a[0] + 1, a[1] + 1.6, b[0] + 1, b[1] + 1.6, stroke="#000", stroke_opacity="0.35", stroke_width=f2(w + 1)),
              line(*a, *b, stroke=LEAD_D, stroke_width=f2(w + 0.8)),
              line(*a, *b, stroke=LEAD, stroke_width=f2(w)),
              line(a[0], a[1] - w * 0.25, b[0], b[1] - w * 0.25, stroke="#dfe4e8", stroke_opacity="0.4", stroke_width="0.6")])


# ------------------------------------------------------------------ party walls, parapets


def coping_strip(s, x, y, w, h, base=COPING, vertical=True, cast=True):
    """Top of a raised stone wall (firewall / parapet) with coping slabs and a cast shadow to the bottom-right."""
    rng = s.rng
    parts = []
    if cast:
        parts.append(rect(x, y, w, h, fill="#0b0805", fill_opacity="0.4", transform="translate(3 4)"))
        parts.append(rect(x, y, w, h, fill="#0b0805", fill_opacity="0.25", transform="translate(6 7)"))
    parts.append(rect(x, y, w, h, fill=shade(base, -0.35)))
    by = {}
    if vertical:
        yy = y
        while yy < y + h - 0.5:
            L = min(rng.uniform(14, 24), y + h - yy)
            c = vary(base, rng, l=0.06)
            by.setdefault(c, []).append(rect_d(x + 0.5, yy + 0.4, w - 1, L - 0.8, 0.8))
            yy += L
    else:
        xx = x
        while xx < x + w - 0.5:
            L = min(rng.uniform(14, 24), x + w - xx)
            c = vary(base, rng, l=0.06)
            by.setdefault(c, []).append(rect_d(xx + 0.4, y + 0.5, L - 0.8, h - 1, 0.8))
            xx += L
    for c, ds in by.items():
        parts.append(path("".join(ds), fill=c))
    if vertical:
        parts.append(rect(x + 0.6, y, min(1.4, w * 0.3), h, fill="#fff", fill_opacity="0.22"))
    else:
        parts.append(rect(x, y + 0.6, w, min(1.4, h * 0.3), fill="#fff", fill_opacity="0.22"))
    parts.append(speckle(s, x, y, w, h, int(w * h / 18), ["#5a554c", "#d8d2c4"], 0.2, 0.6, 0.45))
    return g(parts, clip_path=None)


def parapet_ring(s, x0, y0, x1, y1, t, base=COPING, plaster=None):
    """Four raised wall tops around a flat roof (outer box x0..x1, y0..y1, thickness t)."""
    parts = []
    # inner shadow cast onto the deck by the north and west walls
    parts.append(path(f"M{f(x0 + t)} {f(y0 + t)}H{f(x1 - t)}v7H{f(x0 + t + 7)}V{f(y1 - t)}h-7Z", fill="#0b0805", fill_opacity="0.32"))
    parts.append(path(f"M{f(x0 + t)} {f(y0 + t)}H{f(x1 - t)}v3H{f(x0 + t + 3)}V{f(y1 - t)}h-3Z", fill="#0b0805", fill_opacity="0.2"))
    if plaster:
        d = P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]) + P([(x0 + t, y0 + t), (x0 + t, y1 - t), (x1 - t, y1 - t), (x1 - t, y0 + t)])
        parts.append(path(d, fill=plaster, fill_rule="evenodd"))
        parts.append(path(d, fill=s.lg([(0, "#fff", 0.25), (0.5, "#fff", 0), (1, "#000", 0.18)], 0, 0, 1, 1), fill_rule="evenodd"))
        parts.append(g(speckle(s, x0, y0, x1 - x0, y1 - y0, int((x1 - x0 + y1 - y0) * t / 6), [shade(plaster, -0.2), "#fff"], 0.2, 0.7, 0.4),
                       clip_path=s.clip(d)))
        parts.append(path(P([(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]), fill="none",
                          stroke=shade(plaster, -0.45), stroke_width="0.9"))
        parts.append(path(P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), fill="none", stroke=shade(plaster, -0.55), stroke_width="1.2"))
    else:
        parts.append(coping_strip(s, x0, y0, x1 - x0, t, base, vertical=False, cast=False))
        parts.append(coping_strip(s, x0, y1 - t, x1 - x0, t, base, vertical=False, cast=False))
        parts.append(coping_strip(s, x0, y0 + t, t, y1 - y0 - 2 * t, base, vertical=True, cast=False))
        parts.append(coping_strip(s, x1 - t, y0 + t, t, y1 - y0 - 2 * t, base, vertical=True, cast=False))
        parts.append(path(P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), fill="none", stroke="#2a2620", stroke_width="1.2"))
    return g(parts)


def deck_tiles(s, x, y, w, h, base="#b8673c", size=12.5, grout="#6a4a32"):
    """Square terracotta roof-terrace tiles (a pattern tile + random tinted tiles)."""
    rng = s.rng
    tile = (rect(0, 0, size, size, fill=grout) + rect(0.6, 0.6, size - 1.2, size - 1.2, rx=0.6, fill=base)
            + rect(0.6, 0.6, size - 1.2, 1.2, fill="#fff", fill_opacity="0.16") + rect(0.6, size - 1.8, size - 1.2, 1.2, fill="#000", fill_opacity="0.14"))
    pat = _pattern(s, size, size, tile, x=x, y=y)
    parts = [rect(x, y, w, h, fill=pat)]
    by = {}
    for i in range(int(w / size) + 1):
        for j in range(int(h / size) + 1):
            if rng.random() < 0.3:
                c = rng.choice([shade(base, 0.08), shade(base, -0.1), "#9a5030", "#c88a5a", "#7a3e24"])
                by.setdefault(c, []).append(rect_d(x + i * size + 0.6, y + j * size + 0.6, size - 1.2, size - 1.2, 0.6))
    for c, ds in by.items():
        parts.append(path("".join(ds), fill=c, fill_opacity="0.55"))
    parts.append(speckle(s, x, y, w, h, int(w * h / 40), ["#5a3a20", "#f0c8a0"], 0.2, 0.7, 0.4))
    return g(parts, clip_path=s.clip(rect_d(x, y, w, h)))


# ------------------------------------------------------------------ dormers, skylights, lanterns


def dormer(s, cx, yf, yt, hw, mat, ridge_base="#9a3f1e", ridge="tile", window=True):
    """Gabled dormer on a plane whose eave runs east-west. yf = front (eave side) y, yt = tip where its ridge
    meets the main roof; front faces north when yf < yt, south when yf > yt."""
    sg = 1 if yt > yf else -1
    x0, x1 = cx - hw, cx + hw
    yv = yt - sg * hw            # where the valleys start
    W = [(x0, yf), (x0, yv), (cx, yt), (cx, yf)]
    E = [(x1, yf), (x1, yv), (cx, yt), (cx, yf)]
    out = P([(x0, yf), (x0, yv), (cx, yt), (x1, yv), (x1, yf)])
    parts = [shadow(out, 7, 9, 0.55, soft=3)]
    if window:
        fy = yf - sg * 4
        wy = min(yf, fy)
        parts.append(rect(x0 + 3, wy, 2 * hw - 6, 4, fill="#2a1c10"))
        parts.append(rect(x0 + 6, wy + 0.8, 2 * hw - 12, 2.4, fill=s.lg([(0, "#a8c4cc"), (1, "#45606a")], 0, 0, 1, 0)))
    parts.append(roof_face(s, W, "W", (x0, yf), mat, light=0.06))
    parts.append(roof_face(s, E, "E", (x1, yf), mat, light=-0.36))
    parts.append(valley(s, (x0, yv), (cx, yt), lead=True))
    parts.append(valley(s, (x1, yv), (cx, yt), lead=True))
    parts.append(bargeboard((x0, yf), (x1, yf), 3.5))
    if ridge == "lead":
        parts.append(lead_roll(s, (cx, yf), (cx, yt), 3.6))
    else:
        parts.append(ridge_tiles(s, (cx, yf - sg * 1.5), (cx, yt), 7, ridge_base))
    parts.append(line(x0, yf, x0, yv, stroke="#1f140a", stroke_width="1.4"))
    parts.append(line(x1, yf, x1, yv, stroke="#1f140a", stroke_width="1.4"))
    return g(parts)


def skylight(s, x, y, w, h, frame="#4a2c14", panes=(2, 2), lit=False):
    d = rect_d(x, y, w, h, 1)
    parts = [shadow(d, 3, 4, 0.45), rect(x, y, w, h, rx=1, fill=frame, stroke=INK, stroke_width="1.2")]
    glass = s.lg([(0, "#ffe0a0"), (1, "#c07a30")], 0, 0, 1, 1) if lit else s.lg([(0, "#9fb7c0"), (1, "#3f5a66")], 0, 0, 1, 1)
    parts.append(rect(x + 3, y + 3, w - 6, h - 6, fill=glass))
    bars = ""
    for i in range(1, panes[0]):
        bars += f"M{f(x + 3 + (w - 6) * i / panes[0])} {f(y + 3)}V{f(y + h - 3)}"
    for j in range(1, panes[1]):
        bars += f"M{f(x + 3)} {f(y + 3 + (h - 6) * j / panes[1])}H{f(x + w - 3)}"
    if bars:
        parts.append(path(bars, stroke="#2a1a0c", stroke_width="1.3"))
    parts.append(path(f"M{f(x + 4)} {f(y + 4)}l{f(min(w, h) * 0.25)} 0l{f(-min(w, h) * 0.25)} {f(min(w, h) * 0.25)}z", fill="#fff", fill_opacity="0.35"))
    return g(parts)


def weathervane(s, cx, cy, r=17, col="#1b1b1e", bird=True):
    parts = [path(f"M{f(cx)} {f(cy - r)}V{f(cy + r)}M{f(cx - r)} {f(cy)}H{f(cx + r)}", stroke=col, stroke_width="4", stroke_opacity="0.25",
                  transform="translate(6 8)"),
             path(f"M{f(cx)} {f(cy - r)}V{f(cy + r)}M{f(cx - r)} {f(cy)}H{f(cx + r)}", stroke=col, stroke_width="1.5"),
             circle(cx, cy, 2.6, fill="#2e2e32", stroke="#111", stroke_width="0.7")]
    if bird:  # cockerel arrow pointing east
        parts.append(path(f"M{f(cx + r)} {f(cy)}l-5 -3.5v7z", fill=col))
        parts.append(path(f"M{f(cx - r - 5)} {f(cy)}l6 -4l-2 4l2 4z", fill=col))
        parts.append(path(f"M{f(cx - 7)} {f(cy - 1)}q4 -6 9 -2q-2 1 -1 3q-5 2 -8 -1z", fill="#b08a2a", stroke="#3a2a0a", stroke_width="0.5"))
    for (dx, dy, ch) in ((0, -r - 5, "N"),):
        parts.append(path(f"M{f(cx + dx - 2)} {f(cy + dy + 2.5)}v-5l4 5v-5", fill="none", stroke=col, stroke_width="1"))
    return g(parts)


def pyramid(s, cx, cy, hw, hh, mat, kind="tile", base="#9a3f1e", top=None):
    """Hipped (pyramid when hw == hh) roof over a box; ridge along the longer side."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hh, cy + hh
    if hw >= hh:
        a, b = (x0 + hh, cy), (x1 - hh, cy)
    else:
        a, b = (cx, y0 + hw), (cx, y1 - hw)
    N = [(x0, y0), (x1, y0), b, a] if hw >= hh else [(x0, y0), (x1, y0), a]
    S_ = [(x0, y1), (x1, y1), b, a] if hw >= hh else [(x0, y1), (x1, y1), b]
    W = [(x0, y0), a, (x0, y1)] if hw >= hh else [(x0, y0), a, b, (x0, y1)]
    E = [(x1, y0), b, (x1, y1)] if hw >= hh else [(x1, y0), a, b, (x1, y1)]
    parts = [roof_face(s, N, "N", (x0, y0), mat, light=0.08), roof_face(s, W, "W", (x0, y0), mat, light=0.12),
             roof_face(s, S_, "S", (x1, y1), mat, light=-0.18), roof_face(s, E, "E", (x1, y0), mat, light=-0.26)]
    if hw >= hh:
        hips = [((x0, y0), a), ((x0, y1), a), ((x1, y0), b), ((x1, y1), b)]
    else:
        hips = [((x0, y0), a), ((x1, y0), a), ((x0, y1), b), ((x1, y1), b)]
    for p, q in hips:
        parts.append(hip(s, p, q, kind, base))
    if a != b:
        parts.append(ridge_tiles(s, a, b, 9, base) if kind == "tile" else lead_roll(s, a, b, 6) if kind == "lead" else
                     thatch_ridge(s, a, b, 20, base))
    parts.append(path(P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), fill="none", stroke="#1f140a", stroke_width="1.6"))
    return g(parts)


def poly_roof(s, cx, cy, R, n, mat, a0=None, kind="lead", base="#9a3f1e", arc=None, outline=True):
    """Regular n-gon pyramid (spires, turrets, apse half-cones). arc=(start_deg, end_deg) draws only those
    sectors (a half-cone)."""
    a0 = -90 - 180 / n if a0 is None else a0
    verts = [(cx + R * math.cos(math.radians(a0 + 360 * k / n)), cy + R * math.sin(math.radians(a0 + 360 * k / n))) for k in range(n + 1)]
    parts = []
    lines_ = []
    for k in range(n):
        phi = a0 + 360 * (k + 0.5) / n
        if arc and not (arc[0] - 1e-6 <= (phi - arc[0]) % 360 + arc[0] <= arc[1] + 1e-6):
            continue
        tri = [verts[k], verts[k + 1], (cx, cy)]
        parts.append(roof_face(s, tri, phi, verts[k], mat, light=light_of(phi, 0.26)))
        lines_.append((verts[k], verts[k + 1]))
    for k in range(n + 1 if arc else n):
        kk = k % n
        phi_a, phi_b = a0 + 360 * (kk - 0.5) / n, a0 + 360 * (kk + 0.5) / n
        if arc:
            ina = arc[0] <= (phi_a - arc[0]) % 360 + arc[0] <= arc[1]
            inb = arc[0] <= (phi_b - arc[0]) % 360 + arc[0] <= arc[1]
            if not (ina or inb):
                continue
        parts.append(hip(s, verts[kk], (cx, cy), kind, base))
    if outline:
        for p, q in lines_:
            parts.append(line(*p, *q, stroke="#14100c", stroke_width="1.5"))
    return g(parts)


def dome(s, cx, cy, R, base=COPPER, ribs=16, rings=5, lantern=True):
    """Ribbed copper dome seen from above: meridian ribs are radial lines, the seams concentric circles."""
    rng = s.rng
    d = circle_d(cx, cy, R)
    parts = [shadow(d, R * 0.12, R * 0.15, 0.5, soft=4)]
    parts.append(circle(cx, cy, R, fill=s.rg([(0, shade(base, 0.22)), (0.55, base), (0.85, shade(base, -0.14)), (1, shade(base, -0.3))],
                                            cx=0.4, cy=0.38, r=0.68)))
    # panels: alternate tones, a few brown copper patches
    pan = []
    for k in range(ribs):
        if k % 2:
            a0, a1 = 2 * math.pi * k / ribs, 2 * math.pi * (k + 1) / ribs
            pan.append(f"M{f(cx)} {f(cy)}L{f(cx + R * math.cos(a0))} {f(cy + R * math.sin(a0))}A{f(R)} {f(R)} 0 0 1 "
                       f"{f(cx + R * math.cos(a1))} {f(cy + R * math.sin(a1))}Z")
    parts.append(path("".join(pan), fill="#0a1a14", fill_opacity="0.08"))
    blot = []
    for _ in range(int(R / 6)):
        a = rng.uniform(0, 6.283)
        rr = R * math.sqrt(rng.uniform(0.05, 0.9))
        blot.append(blob(cx + math.cos(a) * rr, cy + math.sin(a) * rr, rng.uniform(3, R * 0.12), rng.uniform(2, R * 0.08), 7, 0.4, rng))
    parts.append(path("".join(blot), fill="#8a5a32", fill_opacity="0.22"))
    streaks = []
    for _ in range(int(R * 0.6)):
        a = rng.uniform(0, 6.283)
        r0 = R * rng.uniform(0.2, 0.85)
        r1 = min(R - 1, r0 + rng.uniform(4, 14))
        streaks.append(f"M{f(cx + math.cos(a) * r0)} {f(cy + math.sin(a) * r0)}L{f(cx + math.cos(a) * r1)} {f(cy + math.sin(a) * r1)}")
    parts.append(path("".join(streaks), stroke="#d8f4e6", stroke_opacity="0.22", stroke_width="1.2", stroke_linecap="round"))
    rib = "".join(f"M{f(cx + math.cos(2 * math.pi * k / ribs) * R * 0.12)} {f(cy + math.sin(2 * math.pi * k / ribs) * R * 0.12)}"
                  f"L{f(cx + math.cos(2 * math.pi * k / ribs) * R)} {f(cy + math.sin(2 * math.pi * k / ribs) * R)}" for k in range(ribs))
    parts.append(path(rib, stroke="#173229", stroke_width="2.4", stroke_opacity="0.8"))
    parts.append(path(rib, stroke="#c8f0dc", stroke_width="0.8", stroke_opacity="0.4", transform="translate(-0.8 -0.8)"))
    ringd = "".join(circle_d(cx, cy, R * math.cos(math.radians(90 * k / (rings + 1))) ) for k in range(1, rings + 1))
    parts.append(path(ringd, fill="none", stroke="#173229", stroke_width="0.8", stroke_opacity="0.6"))
    parts.append(circle(cx, cy, R, fill="none", stroke="#0e1f19", stroke_width="1.8"))
    # sun glint
    parts.append(ellipse(cx - R * 0.38, cy - R * 0.4, R * 0.22, R * 0.12, fill="#fff", fill_opacity="0.25",
                         transform=f"rotate(-45 {f(cx - R * 0.38)} {f(cy - R * 0.4)})"))
    if lantern:
        lr = R * 0.2
        parts.append(shadow(circle_d(cx, cy, lr), 5, 7, 0.55, soft=3))
        parts.append(poly_roof(s, cx, cy, lr, 8, copper(shade(base, 0.04), seam=4), kind="lead"))
        parts.append(circle(cx, cy, 2.6, fill=s.rg([(0, "#ffe9a0"), (1, "#8a6010")], cx=0.35, cy=0.35), stroke="#3a2a0a", stroke_width="0.6"))
    return g(parts)


def finial_gold(s, x, y, r=3.4):
    return g([circle(x + 1.5, y + 2, r, fill="#1a0d05", fill_opacity="0.4"),
              circle(x, y, r, fill=s.rg([(0, "#fff0b0"), (0.5, "#d9a531"), (1, "#6a4810")], cx=0.35, cy=0.35), stroke="#3a2a0a", stroke_width="0.7")])


def cross_finial(s, x, y, L=12, col="#c9a24a"):
    return g([path(f"M{f(x)} {f(y - L)}V{f(y + L)}M{f(x - L * 0.6)} {f(y - L * 0.25)}H{f(x + L * 0.6)}", stroke="#000", stroke_opacity="0.3",
                   stroke_width="3", transform="translate(5 7)"),
              path(f"M{f(x)} {f(y - L)}V{f(y + L)}M{f(x - L * 0.6)} {f(y - L * 0.25)}H{f(x + L * 0.6)}", stroke="#3a2a0a", stroke_width="3",
                   stroke_linecap="round"),
              path(f"M{f(x)} {f(y - L)}V{f(y + L)}M{f(x - L * 0.6)} {f(y - L * 0.25)}H{f(x + L * 0.6)}", stroke=col, stroke_width="1.6",
                   stroke_linecap="round")])


# ------------------------------------------------------------------ roof-terrace clutter


def laundry(s, p0, p1, cols, sag=6.0):
    rng = s.rng
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + sag
    parts = [path(f"M{f(x0)} {f(y0)}Q{f(mx)} {f(my)} {f(x1)} {f(y1)}", fill="none", stroke="#000", stroke_opacity="0.25", stroke_width="1",
                  transform="translate(4 6)"),
             path(f"M{f(x0)} {f(y0)}Q{f(mx)} {f(my)} {f(x1)} {f(y1)}", fill="none", stroke="#d8cfb8", stroke_width="0.7")]
    L = math.hypot(x1 - x0, y1 - y0)
    t = 0.08
    i = 0
    while t < 0.92:
        w = rng.uniform(9, 17) / L
        tm = t + w / 2
        bx = (1 - tm) ** 2 * x0 + 2 * (1 - tm) * tm * mx + tm ** 2 * x1
        by = (1 - tm) ** 2 * y0 + 2 * (1 - tm) * tm * my + tm ** 2 * y1
        cw, chh = w * L, rng.uniform(7, 12)
        c = cols[i % len(cols)]
        d = f"M{f(bx - cw / 2)} {f(by)}h{f(cw)}l{f(rng.uniform(-1, 1))} {f(chh)}h{f(-cw)}z"
        parts.append(path(d, fill="#000", fill_opacity="0.3", transform="translate(4 6)"))
        parts.append(path(d, fill=c, stroke=shade(c, -0.35), stroke_width="0.5"))
        parts.append(path(f"M{f(bx - cw / 2 + 2)} {f(by + 1)}v{f(chh - 2)}M{f(bx)} {f(by + 1)}v{f(chh - 2)}", stroke="#000",
                          stroke_opacity="0.15", stroke_width="0.6"))
        parts.append(rect(bx - cw / 2 + 1, by - 1, 1.2, 2.4, fill="#8a6a40"))
        t += w + rng.uniform(0.02, 0.06)
        i += 1
    return g(parts)


def pot_plant(s, cx, cy, r, leaves_col=("#2f5a1e", "#4f8a2c", "#7ab04a"), flowers=None, pot="#b0603a"):
    rng = s.rng
    parts = [circle(cx + r * 0.3, cy + r * 0.4, r * 1.05, fill="#000", fill_opacity="0.3"),
             circle(cx, cy, r, fill=s.rg([(0, shade(pot, 0.15)), (1, shade(pot, -0.25))], cx=0.35, cy=0.35), stroke="#3a1a0a", stroke_width="0.7"),
             circle(cx, cy, r * 0.8, fill="#3a2414")]
    for k in range(int(r * 2.2)):
        a = rng.uniform(0, 6.283)
        rr = r * rng.uniform(0.1, 1.15)
        parts.append(path(blob(cx + math.cos(a) * rr * 0.7, cy + math.sin(a) * rr * 0.7, r * 0.32, r * 0.22, 6, 0.3, rng, rot=a),
                          fill=rng.choice(leaves_col)))
    if flowers:
        for k in range(int(r)):
            a = rng.uniform(0, 6.283)
            rr = r * rng.uniform(0.1, 0.9)
            parts.append(circle(cx + math.cos(a) * rr, cy + math.sin(a) * rr, r * 0.12, fill=rng.choice(flowers)))
    return g(parts)


def jar(s, cx, cy, r, col="#b86a3c"):
    return g([circle(cx + r * 0.35, cy + r * 0.45, r, fill="#000", fill_opacity="0.32"),
              circle(cx, cy, r, fill=s.rg([(0, shade(col, 0.2)), (0.7, col), (1, shade(col, -0.3))], cx=0.35, cy=0.35), stroke="#3a1a0a",
                     stroke_width="0.7"),
              circle(cx, cy, r * 0.42, fill="#2a1208"), circle(cx, cy, r * 0.42, fill="none", stroke=shade(col, 0.15), stroke_width=f2(r * 0.12))])


def hatch_open(s, x, y, w, h):
    """Open roof hatch: dark opening, ladder rungs, lid leaning back."""
    parts = [rect(x - 1.5, y - 1.5, w + 3, h + 3, rx=1, fill="#4a2c14", stroke=INK, stroke_width="1.1"),
             rect(x, y, w, h, fill="#0e0905")]
    rungs = "".join(f"M{f(x + 3)} {f(y + h * k / 5)}H{f(x + w - 3)}" for k in range(1, 5))
    parts.append(path(f"M{f(x + 3)} {f(y)}V{f(y + h)}M{f(x + w - 3)} {f(y)}V{f(y + h)}" + rungs, stroke="#6e4a26", stroke_width="1.3"))
    parts.append(g(planks(s, 0, 0, w, h * 0.55, 3, "#7a5232", horizontal=False, nails=False, knots=False), transform=f"translate({f(x)} {f(y - h * 0.55 - 1.5)})"))
    parts.append(rect(x, y - h * 0.55 - 1.5, w, h * 0.55, fill="none", stroke=INK, stroke_width="1"))
    return g(parts)
