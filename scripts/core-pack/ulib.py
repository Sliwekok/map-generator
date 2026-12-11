"""Shared helpers for the Underdark group (u-): cave-rock palette, top-down mushroom caps, bioluminescent glow,
crystal prisms (fixed palettes and tintable), spider-silk threads and orb webs, chainable-piece envelopes.

Same conventions as the rest of the core pack: top-down, 100 viewBox units per grid cell, light from the
top-left, soft stacked-copy shadows, no filters / <style> / external references.
"""
import math

from clib import cached, lerp
from lib import P, blob, blob_pts, circle, circle_d, el, ellipse, ellipse_d, f, f2, g, path, shade, shadow, smooth, vary

G = "underdark"

# ------------------------------------------------------------------ palette

UINK = "#120c14"            # outline: near-black violet
ROCK = "#5c5666"            # cool violet-grey cave rock
ROCK_D = "#2c2832"
ROCK_L = "#8e889a"
SILK = "#e9edf2"
SILK_SH = "#0e0a12"

# mushroom palettes: (dark, mid, light, gill, spot)
ZURKH = ("#2e1d24", "#5c3c44", "#8c6a64", "#1e1216", "#c4a88e")
TRILLI = ("#3a4a3c", "#6e8270", "#a8b8a4", "#2a3428", "#d8e0cc")
BLUECAP = ("#0e2a5a", "#2456a8", "#5a98e0", "#0a1a38", "#cfe6ff")
TIMMASK = ("#7a2a08", "#d0601a", "#f4a040", "#3a1406", "#6a2a8a")
BARREL = ("#3e3222", "#6e5a40", "#a08a66", "#2a2016", "#d4c4a0")

# glow palettes: (core, mid, edge)
GLOW_CYAN = ("#e6ffff", "#5ae6f0", "#1a9ab8")
GLOW_VIOLET = ("#fbe8ff", "#c47aff", "#6a2ac0")
GLOW_AMBER = ("#fff6d0", "#ffbe4a", "#c8661a")
GLOW_GREEN = ("#f0ffd8", "#8ef05a", "#2a9a3a")
GLOW_BLUE = ("#f0f8ff", "#9ad4ff", "#3a6ad0")

# crystal palettes: (ink, dark facet, mid, light facet, glow)
AMETHYST = ("#2a0a4a", "#6a2ab0", "#9a5ae0", "#e4c8ff", "#b46aff")
AQUA = ("#06303e", "#127a96", "#2ab4d0", "#c4f6ff", "#4ae0ff")
EMERALD = ("#06301a", "#127a42", "#2ab868", "#c8ffd8", "#4aff8a")
AMBER = ("#3a1a04", "#a85a10", "#e0901e", "#fff0b8", "#ffb43a")
RUBY = ("#3a0410", "#9a1430", "#d8304e", "#ffd0d8", "#ff4a6a")
FAERZ = ("#3a0a3e", "#9a2aa0", "#d860d8", "#ffd8fa", "#ff7af0")


def env(t, edge=0.12):
    """0 at both ends of a chainable piece, 1 in the middle (smoothstep ramps), so wobble never reaches a seam."""
    if t <= 0 or t >= 1:
        return 0.0
    a = min(1.0, t / edge, (1 - t) / edge)
    return a * a * (3 - 2 * a)


# ------------------------------------------------------------------ glow


def halo(s, cx, cy, r, pal, op=0.6):
    """Soft bioluminescent light pool (gradient in user space)."""
    core, mid, edge = pal
    gr = s.rg([(0, core, op), (0.3, mid, op * 0.45), (0.7, edge, op * 0.12), (1, edge, 0)], cx=cx, cy=cy, r=r, user=True)
    return circle(cx, cy, r, fill=gr)


def halo_unit(s, pal, op=0.6):
    """Shared objectBoundingBox halo gradient (cheap to reuse on many small circles)."""
    core, mid, edge = pal
    return cached(s, ("halo",) + pal + (op,), lambda: s.rg([(0, core, op), (0.35, mid, op * 0.4), (1, edge, 0)]))


def specks(cx, cy, r, rng, n, col, rmin=0.35, rmax=0.9, op=0.9):
    d = "".join(circle_d(cx + math.cos(a) * rr, cy + math.sin(a) * rr, rng.uniform(rmin, rmax))
                for a, rr in ((rng.uniform(0, 6.283), r * math.sqrt(rng.random())) for _ in range(n)))
    return path(d, fill=col, fill_opacity=f2(op))


def tint_halo(cx, cy, r, steps=6, op=0.07):
    """Glow made of stacked currentColor discs (gradients can't follow the tint everywhere)."""
    return g([circle(cx, cy, r * (1 - i / (steps + 1)), fill="currentColor", fill_opacity=f2(op)) for i in range(steps)])


# ------------------------------------------------------------------ mushrooms


def cap(s, cx, cy, r, rng, pal, ink=UINK, rings=3, wrinkles=True, spots=0, scales=0, umbo=True, sh=1.0, glow=None, n=13,
        irr=0.07, squash=1.0, rot=None, gills=True, gloss=0.25):
    """A mushroom cap seen from above: long soft shadow (tall stalks), gill fringe peeking out on the shaded rim,
    domed gradient body, growth rings, radial wrinkles near the rim, spots / scales, umbo and a lit crescent."""
    dark, mid, light, gill, spot = pal
    rot = rng.uniform(0, 6.3) if rot is None else rot
    pts = blob_pts(cx, cy, r, r * squash, n, irr, rng, rot=rot)
    d = smooth(pts)
    parts = []
    if sh:
        parts.append(shadow(d, r * 0.28 * sh + 1.5, r * 0.36 * sh + 2, 0.5, soft=4))
    if glow:
        parts.append(halo(s, cx, cy, r * 2.1, glow, 0.5))
    if gills:
        # underside fringe visible on the bottom-right (we look slightly past the rim)
        gd = smooth([(x + r * 0.05, y + r * 0.07) for x, y in pts])
        parts.append(path(gd, fill=gill, stroke=ink, stroke_width=f2(max(0.5, r * 0.03))))
        gl = []
        for i in range(int(18 + r * 1.2)):
            a = 2 * math.pi * i / int(18 + r * 1.2)
            gl.append(f"M{f(cx + r * 0.05 + math.cos(a) * r * 0.8)} {f(cy + r * 0.07 + math.sin(a) * r * 0.8 * squash)}"
                      f"L{f(cx + r * 0.05 + math.cos(a) * r * 1.03)} {f(cy + r * 0.07 + math.sin(a) * r * 1.03 * squash)}")
        parts.append(path("".join(gl), stroke=shade(gill, 0.18), stroke_width=f2(max(0.3, r * 0.018)), fill="none", clip_path=s.clip(gd)))
    body = s.rg([(0, light), (0.45, mid), (0.85, dark), (1, shade(dark, -0.08))], cx=cx - r * 0.22, cy=cy - r * 0.26, r=r * 1.25, user=True)
    parts.append(path(d, fill=body, stroke=ink, stroke_width=f2(max(0.6, r * 0.035)), stroke_linejoin="round"))
    cl = s.clip(d)
    det = []
    if rings:
        rd = []
        for k in range(rings):
            q = 0.3 + 0.6 * (k + 1) / (rings + 1)
            rd.append(smooth([(cx + (x - cx) * q + rng.uniform(-0.6, 0.6) * r * 0.03, cy + (y - cy) * q + rng.uniform(-0.6, 0.6) * r * 0.03)
                              for x, y in pts]))
        rr = "".join(rd)
        det.append(path(rr, fill="none", stroke=shade(dark, -0.1), stroke_width=f2(max(0.35, r * 0.022)), stroke_opacity="0.5"))
        det.append(path(rr, fill="none", stroke=light, stroke_width=f2(max(0.25, r * 0.012)), stroke_opacity="0.3",
                        transform=f"translate({f2(-r * 0.012)} {f2(-r * 0.016)})"))
    if wrinkles:
        wd = []
        for _ in range(int(14 + r * 0.9)):
            a = rng.uniform(0, 6.283)
            q0, q1 = rng.uniform(0.55, 0.78), rng.uniform(0.88, 1.0)
            wd.append(f"M{f(cx + math.cos(a) * r * q0)} {f(cy + math.sin(a) * r * q0 * squash)}"
                      f"L{f(cx + math.cos(a + 0.03) * r * q1)} {f(cy + math.sin(a + 0.03) * r * q1 * squash)}")
        det.append(path("".join(wd), fill="none", stroke=dark, stroke_width=f2(max(0.3, r * 0.016)), stroke_opacity="0.55",
                        stroke_linecap="round"))
    if scales:
        # upturned scale flakes: small filled wedges pointing outward, dark gap below, pale lit edge
        fl, fs = [], []
        for _ in range(scales):
            a, q = rng.uniform(0, 6.283), rng.uniform(0.08, 0.9) ** 0.8
            x, y = cx + math.cos(a) * r * q, cy + math.sin(a) * r * q * squash
            w = r * rng.uniform(0.014, 0.03) * (1.5 - q)
            ca, sa = math.cos(a), math.sin(a)
            tip = (x + ca * w * 1.8, y + sa * w * 1.8)
            l, rr_ = (x - sa * w, y + ca * w), (x + sa * w, y - ca * w)
            fl.append(f"M{f(l[0])} {f(l[1])}Q{f(x - ca * w * 0.3)} {f(y - sa * w * 0.3)} {f(rr_[0])} {f(rr_[1])}L{f(tip[0])} {f(tip[1])}Z")
            fs.append(f"M{f(l[0])} {f(l[1])}L{f(tip[0])} {f(tip[1])}L{f(rr_[0])} {f(rr_[1])}")
        det.append(path("".join(fl), fill=shade(dark, -0.25), fill_opacity="0.55", transform=f"translate({f2(r * 0.006)} {f2(r * 0.008)})"))
        det.append(path("".join(fl), fill=shade(dark, 0.06), fill_opacity="0.9"))
        det.append(path("".join(fs), fill="none", stroke=spot, stroke_opacity="0.45", stroke_width=f2(max(0.2, r * 0.006))))
    if spots:
        sp = []
        for _ in range(spots):
            a, q = rng.uniform(0, 6.283), math.sqrt(rng.uniform(0.0, 0.75))
            sr = r * rng.uniform(0.05, 0.12)
            sp.append(blob(cx + math.cos(a) * r * q, cy + math.sin(a) * r * q * squash, sr, sr * rng.uniform(0.7, 1), 7, 0.25, rng,
                           rot=rng.uniform(0, 6.3)))
        spd = "".join(sp)
        det.append(path(spd, fill=shade(spot, -0.3), fill_opacity="0.6", transform=f"translate({f2(r * 0.012)} {f2(r * 0.016)})"))
        det.append(path(spd, fill=spot))
    if umbo:
        det.append(ellipse(cx - r * 0.04, cy - r * 0.05, r * 0.16, r * 0.14 * squash, fill=shade(mid, 0.06), fill_opacity="0.8"))
        det.append(ellipse(cx - r * 0.08, cy - r * 0.1, r * 0.07, r * 0.05, fill="#fff", fill_opacity="0.25"))
    # lit crescent on the top-left
    det.append(path(f"M{f(cx - r * 0.86)} {f(cy + r * 0.05)}A{f(r * 0.9)} {f(r * 0.9 * squash)} 0 0 1 {f(cx + r * 0.08)} {f(cy - r * 0.86 * squash)}"
                    f"A{f(r * 1.05)} {f(r * 1.0 * squash)} 0 0 0 {f(cx - r * 0.86)} {f(cy + r * 0.05)}Z", fill="#fff", fill_opacity=f2(gloss)))
    parts.append(g(det, clip_path=cl))
    return g(parts)


def glowcaps(s, cx, cy, R, rng, pal, glow, n=8, rmax=10.0, rmin=3.5, ink=UINK, dots="#ffffff"):
    """A cluster of small bioluminescent caps with one shared halo; dots on the caps."""
    out = [halo(s, cx, cy, R * 1.6, glow, 0.55)]
    caps_ = []
    for i in range(n):
        for _ in range(30):
            a, q = rng.uniform(0, 6.283), math.sqrt(rng.random()) * R
            r = lerp(rmax, rmin, i / max(1, n - 1)) * rng.uniform(0.85, 1.1)
            x, y = cx + math.cos(a) * q, cy + math.sin(a) * q
            if all(math.hypot(x - u, y - v) > (r + w) * 0.72 for u, v, w in caps_):
                caps_.append((x, y, r))
                break
    hu = halo_unit(s, glow, 0.5)
    for x, y, r in caps_:
        out.append(circle(x, y, r * 2.3, fill=hu))
    for x, y, r in sorted(caps_, key=lambda c: c[1]):
        out.append(cap(s, x, y, r, rng, pal, ink=ink, rings=1 if r > 6 else 0, wrinkles=r > 6, spots=0, umbo=r > 5, sh=0.7, gloss=0.35))
        out.append(specks(x - r * 0.1, y - r * 0.1, r * 0.75, rng, int(3 + r * 0.6), dots, 0.25, max(0.4, r * 0.07)))
    return g(out)


def stalk_top(s, cx, cy, r, col, ink=UINK):
    """A cut/broken stalk or a stem seen from above (pale disc with rings)."""
    return g([circle(cx + r * 0.2, cy + r * 0.3, r, fill="#000", fill_opacity="0.35"),
              circle(cx, cy, r, fill=s.rg([(0, shade(col, 0.15)), (1, shade(col, -0.2))], cx=0.38, cy=0.35, r=0.7), stroke=ink,
                     stroke_width=f2(max(0.4, r * 0.08)))])


def mycelium(cx, cy, r, rng, n, col="#d8d0c0", op=0.35, w=0.4):
    """Pale branching threads spreading on the ground."""
    d = []
    for _ in range(n):
        a = rng.uniform(0, 6.283)
        x, y = cx + math.cos(a) * r * rng.uniform(0, 0.4), cy + math.sin(a) * r * rng.uniform(0, 0.4)
        pts = [(x, y)]
        for _ in range(rng.randint(3, 6)):
            a += rng.uniform(-0.6, 0.6)
            L = r * rng.uniform(0.08, 0.18)
            x, y = x + math.cos(a) * L, y + math.sin(a) * L
            pts.append((x, y))
        d.append(smooth(pts, close=False))
    return path("".join(d), fill="none", stroke=col, stroke_opacity=f2(op), stroke_width=f2(w), stroke_linecap="round")


# ------------------------------------------------------------------ crystals


def prism(s, bx, by, a, L, w, pal, ink=None, glow_line=True, tint=False):
    """One crystal leaning outward (base at bx,by, pointing along angle a): two long facets split by a ridge,
    a short tip, translucent inner light line and a cast shadow. tint=True draws the body in currentColor."""
    ik, dk, mid, lt, gl = pal if pal else ("#1a1a1a", "#000", "#888", "#fff", "#fff")
    ink = ink or ik
    c, s_ = math.cos(a), math.sin(a)
    nx, ny = -s_, c
    base_l, base_r = (bx + nx * w, by + ny * w), (bx - nx * w, by - ny * w)
    k = 0.7
    mid_l = (bx + c * L * k + nx * w * 0.95, by + s_ * L * k + ny * w * 0.95)
    mid_r = (bx + c * L * k - nx * w * 0.95, by + s_ * L * k - ny * w * 0.95)
    tip = (bx + c * L, by + s_ * L)
    r0, r1 = (bx + nx * w * 0.1, by + ny * w * 0.1), (bx + c * L * k + nx * w * 0.1, by + s_ * L * k + ny * w * 0.1)
    full = P([base_l, mid_l, tip, mid_r, base_r])
    lit_l = (nx + ny) < 0          # which long facet faces the light (top-left)
    out = [path(full, fill="#000", fill_opacity="0.38", transform=f"translate({f2(L * 0.08 + 1)} {f2(L * 0.11 + 1.2)})")]
    if tint:
        out.append(path(full, fill="currentColor"))
        out.append(path(P([base_l, mid_l, tip, r1, r0]), fill="#fff" if lit_l else "#000", fill_opacity="0.42" if lit_l else "0.4"))
        out.append(path(P([base_r, mid_r, tip, r1, r0]), fill="#000" if lit_l else "#fff", fill_opacity="0.4" if lit_l else "0.42"))
        out.append(path(P([mid_l, tip, mid_r, r1]), fill="#fff", fill_opacity="0.25"))
        out.append(path(full, fill="none", stroke="#0c0a10", stroke_width=f2(max(0.5, w * 0.1)), stroke_linejoin="round"))
    else:
        out.append(path(P([base_l, mid_l, tip, r1, r0]), fill=lt if lit_l else dk))
        out.append(path(P([base_r, mid_r, tip, r1, r0]), fill=dk if lit_l else mid))
        out.append(path(P([mid_l, tip, mid_r, r1]), fill=shade(lt, 0.05) if lit_l else mid, fill_opacity="0.85"))
        out.append(path(full, fill="none", stroke=ink, stroke_width=f2(max(0.5, w * 0.12)), stroke_linejoin="round"))
    if glow_line:
        out.append(path(P([(bx + c * L * 0.1, by + s_ * L * 0.1), (bx + c * L * 0.62, by + s_ * L * 0.62)], close=False),
                        stroke="#fff", stroke_opacity="0.55", stroke_width=f2(max(0.4, w * 0.18)), stroke_linecap="round"))
    out.append(path(P([r0, r1, tip], close=False), stroke="#fff", stroke_opacity="0.7", stroke_width=f2(max(0.3, w * 0.08)), fill="none"))
    # inclusion / internal fracture
    q = 0.35
    fx, fy = bx + c * L * q, by + s_ * L * q
    out.append(path(f"M{f(fx - nx * w * 0.5)} {f(fy - ny * w * 0.5)}L{f(fx + c * w * 0.6 + nx * w * 0.2)} {f(fy + s_ * w * 0.6 + ny * w * 0.2)}",
                    stroke="#fff", stroke_opacity="0.35", stroke_width=f2(max(0.25, w * 0.06))))
    return g(out)


def crystal_cluster(s, cx, cy, R, rng, pal, n=9, Lr=(0.55, 1.0), wr=(0.13, 0.22), spread=0.55, lean=-0.6, glow=True, tint=False,
                    base_rock=None, center_up=True):
    """Prisms radiating from a cluster centre (light comes from the top-left so they lean that way slightly).
    Drawn back-to-front so the ones nearer the viewer's bottom-right overlap correctly."""
    out = []
    if glow:
        out.append(tint_halo(cx, cy, R * 1.5) if tint else halo(s, cx, cy, R * 1.55, (pal[3], pal[4], pal[1]), 0.5))
    if base_rock:
        out.append(base_rock)
    cr = []
    for i in range(n):
        a = rng.uniform(0, 6.283)
        q = rng.uniform(0, 0.3) * R
        bx, by = cx + math.cos(a) * q, cy + math.sin(a) * q
        ang = a + rng.uniform(-spread, spread)
        L = R * rng.uniform(*Lr)
        cr.append((bx, by, ang, L, R * rng.uniform(*wr)))
    if center_up:
        # a stubby central crystal seen almost end-on
        cr.append((cx, cy, lean - 0.8, R * 0.45, R * 0.26))
    cr.sort(key=lambda c: -(math.cos(c[2]) + math.sin(c[2])))
    for bx, by, a, L, w in cr:
        out.append(prism(s, bx, by, a, L, w, pal, tint=tint))
    return g(out)


def gem_top(s, cx, cy, r, col=None, tint=False, rot=0.0, ink="#0c0a10"):
    """A brilliant-cut gem seen from above: octagonal table, kite crown facets, dark pavilion rim, sparkle."""
    outer = [(cx + math.cos(rot + math.pi / 8 + k * math.pi / 4) * r, cy + math.sin(rot + math.pi / 8 + k * math.pi / 4) * r) for k in range(8)]
    table = [(cx + (x - cx) * 0.52, cy + (y - cy) * 0.52) for x, y in outer]
    fill = "currentColor" if tint else col
    out = [path(P(outer), fill="#000", fill_opacity="0.4", transform=f"translate({f2(r * 0.15)} {f2(r * 0.2)})"),
           path(P(outer), fill=fill, stroke=ink, stroke_width=f2(max(0.3, r * 0.07)), stroke_linejoin="round")]
    for k in range(8):
        a0, a1 = outer[k], outer[(k + 1) % 8]
        t0, t1 = table[k], table[(k + 1) % 8]
        mx, my = (a0[0] + a1[0]) / 2 - cx, (a0[1] + a1[1]) / 2 - cy
        lit = -(mx + my) / (math.hypot(mx, my) or 1) * 0.7071
        if lit > 0:
            out.append(path(P([a0, a1, t1, t0]), fill="#fff", fill_opacity=f2(0.12 + lit * 0.4)))
        else:
            out.append(path(P([a0, a1, t1, t0]), fill="#000", fill_opacity=f2(0.1 - lit * 0.4)))
    out.append(path(P(table), fill="#fff", fill_opacity="0.18", stroke="#fff", stroke_opacity="0.45", stroke_width=f2(max(0.2, r * 0.04))))
    out.append(path("".join(f"M{f(table[k][0])} {f(table[k][1])}L{f(outer[k][0])} {f(outer[k][1])}" for k in range(8)), stroke="#fff",
                    stroke_opacity="0.25", stroke_width=f2(max(0.15, r * 0.03))))
    # star sparkle
    sx, sy, sr = cx - r * 0.25, cy - r * 0.28, r * 0.38
    out.append(path(f"M{f(sx - sr)} {f(sy)}L{f(sx)} {f(sy - sr * 0.18)}L{f(sx + sr)} {f(sy)}L{f(sx)} {f(sy + sr * 0.18)}Z"
                    f"M{f(sx)} {f(sy - sr)}L{f(sx + sr * 0.18)} {f(sy)}L{f(sx)} {f(sy + sr)}L{f(sx - sr * 0.18)} {f(sy)}Z", fill="#fff",
                    fill_opacity="0.9"))
    return g(out)


# ------------------------------------------------------------------ silk


def silk(d, w=0.5, op=0.75, sh=(1.6, 2.2), shop=0.35, col=SILK):
    """A silk thread: faint dark shadow on the ground below plus the bright strand."""
    return g([path(d, fill="none", stroke=SILK_SH, stroke_opacity=f2(shop), stroke_width=f2(w * 1.1), transform=f"translate({f2(sh[0])} {f2(sh[1])})"),
              path(d, fill="none", stroke=col, stroke_opacity=f2(op), stroke_width=f2(w))], stroke_linecap="round", stroke_linejoin="round")


def sag(p0, p1, k, toward):
    """Quadratic thread from p0 to p1 sagging by k toward point `toward`."""
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    dx, dy = toward[0] - mx, toward[1] - my
    L = math.hypot(dx, dy) or 1
    return f"M{f(p0[0])} {f(p0[1])}Q{f(mx + dx / L * k)} {f(my + dy / L * k)} {f(p1[0])} {f(p1[1])}"


def orb_web(cx, cy, anchors, rng, rings=14, start=0.1, broken=0.08, hub=None, w=0.45, sagk=0.08):
    """Orb web: spokes from the hub to each anchor, a capture spiral stepping outward (segments between
    neighbouring spokes sag toward the hub), a few broken segments and a dense hub. Returns path strings
    (spokes, spiral) to be drawn with silk()."""
    hub = hub or (cx, cy)
    spokes = []
    n = len(anchors)
    angs = []
    for ax, ay in anchors:
        spokes.append(f"M{f(hub[0])} {f(hub[1])}L{f(ax)} {f(ay)}")
        angs.append(math.atan2(ay - hub[1], ax - hub[0]))
    order = sorted(range(n), key=lambda i: angs[i])
    sp = []
    total = rings * n
    for step in range(total):
        i0 = order[step % n]
        i1 = order[(step + 1) % n]
        q0 = start + (1 - start) * 0.92 * step / total
        q1 = start + (1 - start) * 0.92 * (step + 1) / total
        if rng.random() < broken:
            continue
        a0 = (hub[0] + (anchors[i0][0] - hub[0]) * q0, hub[1] + (anchors[i0][1] - hub[1]) * q0)
        a1 = (hub[0] + (anchors[i1][0] - hub[0]) * q1, hub[1] + (anchors[i1][1] - hub[1]) * q1)
        L = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
        sp.append(sag(a0, a1, L * sagk, hub))
    return "".join(spokes), "".join(sp)


def dangling(x, y, rng, n=3, L=(6, 16)):
    """Loose broken strands hanging off a point."""
    d = []
    for _ in range(n):
        a = rng.uniform(0, 6.283)
        l = rng.uniform(*L)
        ex, ey = x + math.cos(a) * l, y + math.sin(a) * l
        d.append(f"M{f(x)} {f(y)}Q{f((x + ex) / 2 + rng.uniform(-3, 3))} {f((y + ey) / 2 + rng.uniform(-3, 3))} {f(ex)} {f(ey)}")
    return "".join(d)


def silk_sheet(s, d, op=0.32):
    """A translucent silk membrane (filled area) with a lit edge."""
    return g([path(d, fill=SILK_SH, fill_opacity=f2(op * 0.6), transform="translate(2 2.6)"),
              path(d, fill=SILK, fill_opacity=f2(op)),
              path(d, fill="none", stroke=SILK, stroke_opacity=f2(min(1, op * 1.8)), stroke_width="0.4")])


# ------------------------------------------------------------------ rock


def cave_floor_patch(s, d, rng, x0, y0, x1, y1, base=ROCK, n=80):
    """Ground under a decal: darker violet-grey grit."""
    from lib import speckle
    parts = [path(d, fill=s.rg([(0, shade(base, -0.02)), (1, shade(base, -0.16))], cx=0.45, cy=0.42, r=0.65))]
    parts.append(speckle(s, x0, y0, x1 - x0, y1 - y0, n, [shade(base, -0.22), shade(base, 0.12), "#1a161e"], rmin=0.3, rmax=1.1, op=0.55,
                         clip=s.clip(d)))
    return g(parts)


def multi_clip(s, ds):
    i = s.id("c")
    s.defs.append(el("clipPath", "".join(path(d) for d in ds), id=i))
    return f"url(#{i})"


__all__ = ["G", "UINK", "ROCK", "ROCK_D", "ROCK_L", "SILK", "env", "halo", "halo_unit", "specks", "tint_halo", "cap", "glowcaps",
           "stalk_top", "mycelium", "prism", "crystal_cluster", "gem_top", "silk", "sag", "orb_web", "dangling", "silk_sheet",
           "cave_floor_patch", "multi_clip", "vary", "ellipse_d", "spider"]


# ------------------------------------------------------------------ spider figure (statue, shrine relief, giant spider)


def spider(s, cx, cy, L, rng, heading=-math.pi / 2, body=("#1a1214", "#3a2a2a", "#7a5a52"), leg="#2a1c1c", ink="#060404",
           eyes="#ff3030", hairs=True, mark=None, sh=(5.0, 6.5), shop=0.45, gloss=0.35, spread=1.0):
    """A spider seen from above, facing `heading`: eight three-segment legs (femur, tibia, tarsus) fanning from the
    cephalothorax, glossy abdomen with an optional marking, eye cluster and fangs. L = body length (head to spinnerets)."""
    ch, cs = math.cos(heading), math.sin(heading)

    def tr(u, v):          # u along the body (forward +), v to the right
        return (cx + u * ch - v * cs, cy + u * cs + v * ch)

    legs_d = {0: [], 1: [], 2: []}
    for side in (1, -1):
        for k, base_a in enumerate((0.55, 1.15, 1.95, 2.55)):
            a = heading + side * base_a * spread
            bx, by = tr(0.06 * L - k * 0.06 * L, side * 0.13 * L)
            femur = 0.42 * L * (1.08 if k in (0, 3) else 1.0)
            kx, ky = bx + math.cos(a) * femur, by + math.sin(a) * femur
            bend = side * (0.45 if k < 2 else -0.45) * (1 if k != 1 else 0.6)
            a2 = a - bend
            tib = 0.5 * L * (1.1 if k in (0, 3) else 1.0)
            tx, ty = kx + math.cos(a2) * tib, ky + math.sin(a2) * tib
            a3 = a2 - bend * 0.4
            fx, fy = tx + math.cos(a3) * 0.22 * L, ty + math.sin(a3) * 0.22 * L
            legs_d[0].append(f"M{f(bx)} {f(by)}L{f(kx)} {f(ky)}")
            legs_d[1].append(f"M{f(kx)} {f(ky)}L{f(tx)} {f(ty)}")
            legs_d[2].append(f"M{f(tx)} {f(ty)}L{f(fx)} {f(fy)}")
    widths = (0.075 * L, 0.055 * L, 0.03 * L)
    a_c = tr(-0.36 * L, 0)
    c_c = tr(0.06 * L, 0)
    h_c = tr(0.27 * L, 0)
    rot = math.degrees(heading) + 90
    out = []
    # shadow of the whole figure
    shd = [path("".join(legs_d[i]), stroke="#000", stroke_width=f2(widths[i]), fill="none", stroke_linecap="round") for i in range(3)]
    shd.append(ellipse(a_c[0], a_c[1], 0.3 * L, 0.4 * L, fill="#000", transform=f"rotate({f(rot)} {f(a_c[0])} {f(a_c[1])})"))
    shd.append(ellipse(c_c[0], c_c[1], 0.21 * L, 0.24 * L, fill="#000", transform=f"rotate({f(rot)} {f(c_c[0])} {f(c_c[1])})"))
    out.append(g(shd, opacity=f2(shop), transform=f"translate({f2(sh[0])} {f2(sh[1])})"))
    # legs: dark outline, then colour, then a lit upper edge; joints as small knobs
    for i in range(3):
        d = "".join(legs_d[i])
        out.append(path(d, stroke=ink, stroke_width=f2(widths[i] + 1.2), fill="none", stroke_linecap="round"))
    for i in range(3):
        d = "".join(legs_d[i])
        out.append(path(d, stroke=leg, stroke_width=f2(widths[i]), fill="none", stroke_linecap="round"))
        out.append(path(d, stroke="#fff", stroke_opacity=f2(gloss * 0.6), stroke_width=f2(widths[i] * 0.25), fill="none", stroke_linecap="round",
                        transform=f"translate({f2(-widths[i] * 0.2)} {f2(-widths[i] * 0.2)})"))
    if hairs:
        hd = []
        for i in (0, 1):
            for seg in legs_d[i]:
                nums = [float(v) for v in seg[1:].replace("L", " ").split()]
                x0, y0, x1, y1 = nums
                for t in (0.25, 0.5, 0.75):
                    x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                    a = math.atan2(y1 - y0, x1 - x0) + rng.choice([1, -1]) * 1.2
                    hd.append(f"M{f(x)} {f(y)}l{f(math.cos(a) * L * 0.05)} {f(math.sin(a) * L * 0.05)}")
        out.append(path("".join(hd), stroke=ink, stroke_width=f2(max(0.3, L * 0.008)), stroke_linecap="round"))
    # abdomen
    dark, mid, light = body
    out.append(ellipse(a_c[0], a_c[1], 0.3 * L, 0.4 * L, fill=s.rg([(0, light), (0.45, mid), (1, dark)], cx=0.36, cy=0.32, r=0.75),
                       stroke=ink, stroke_width=f2(L * 0.012), transform=f"rotate({f(rot)} {f(a_c[0])} {f(a_c[1])})"))
    if mark:
        # chevron / hourglass marking down the back of the abdomen
        pts = [tr(-0.2 * L, 0), tr(-0.3 * L, 0.08 * L), tr(-0.4 * L, 0), tr(-0.5 * L, 0.07 * L), tr(-0.6 * L, 0),
               tr(-0.5 * L, -0.07 * L), tr(-0.4 * L, 0), tr(-0.3 * L, -0.08 * L)]
        out.append(path(P(pts), fill=mark, fill_opacity="0.9", stroke=ink, stroke_width=f2(L * 0.006)))
    out.append(ellipse(a_c[0], a_c[1], 0.3 * L, 0.4 * L, fill="none", stroke="#fff", stroke_opacity=f2(gloss * 0.5), stroke_width=f2(L * 0.01),
                       stroke_dasharray=f"{f2(L * 0.35)} {f2(L * 2)}", transform=f"rotate({f(rot)} {f(a_c[0])} {f(a_c[1])})"))
    gl = tr(-0.22 * L, -0.12 * L)
    out.append(ellipse(gl[0], gl[1], 0.08 * L, 0.05 * L, fill="#fff", fill_opacity=f2(gloss), transform=f"rotate({f(rot - 30)} {f(gl[0])} {f(gl[1])})"))
    # cephalothorax + head
    out.append(ellipse(c_c[0], c_c[1], 0.19 * L, 0.22 * L, fill=s.rg([(0, light), (0.5, mid), (1, dark)], cx=0.36, cy=0.32, r=0.75), stroke=ink,
                       stroke_width=f2(L * 0.012), transform=f"rotate({f(rot)} {f(c_c[0])} {f(c_c[1])})"))
    out.append(path(f"M{f(tr(0.18 * L, 0)[0])} {f(tr(0.18 * L, 0)[1])}L{f(tr(-0.06 * L, 0)[0])} {f(tr(-0.06 * L, 0)[1])}", stroke=ink,
                    stroke_width=f2(L * 0.01), stroke_opacity="0.6"))
    out.append(ellipse(h_c[0], h_c[1], 0.1 * L, 0.08 * L, fill=mid, stroke=ink, stroke_width=f2(L * 0.01),
                       transform=f"rotate({f(rot)} {f(h_c[0])} {f(h_c[1])})"))
    # fangs
    for side in (1, -1):
        p0 = tr(0.33 * L, side * 0.04 * L)
        p1 = tr(0.42 * L, side * 0.02 * L)
        out.append(path(f"M{f(p0[0])} {f(p0[1])}L{f(p1[0])} {f(p1[1])}", stroke=ink, stroke_width=f2(L * 0.035), stroke_linecap="round"))
    # eyes: two big, six small
    ey = []
    for u, v, r in ((0.31, 0.035, 0.028), (0.31, -0.035, 0.028), (0.28, 0.08, 0.018), (0.28, -0.08, 0.018), (0.25, 0.05, 0.016),
                    (0.25, -0.05, 0.016), (0.22, 0.09, 0.014), (0.22, -0.09, 0.014)):
        x, y = tr(u * L, v * L)
        ey.append(circle_d(x, y, r * L))
    out.append(path("".join(ey), fill=eyes, stroke=ink, stroke_width=f2(L * 0.004)))
    out.append(path("".join(circle_d(*tr(u * L - 0.008 * L, v * L - 0.008 * L), 0.009 * L) for u, v in ((0.31, 0.035), (0.31, -0.035))),
                    fill="#fff", fill_opacity="0.8"))
    return g(out)
