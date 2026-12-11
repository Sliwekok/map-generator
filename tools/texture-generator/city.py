"""City Rooftops textures (r- ids): roofing materials for painting roofs of any shape with the brush, plus street paving.
Seamless 200x200 tiles, 1 tile = 1 grid cell at texture scale 1 (same as the floor textures).

Roof textures are drawn with the eave at the BOTTOM of the tile (courses run left-right, each course overlaps the one
below it), so a roof plane painted with the brush reads as sloping down toward the bottom of the map; rotate the
stroke's texture in your head only if you need another slope - the light still comes from the top-left.
Courses are laid out on exact grids (rows divide 200), so every texture wraps without seams; elements that cross the
left/right edge are emitted twice, rows that need the course above for their hidden part draw it explicitly.
"""
from lib import *


def _part(rng, total, wmin, wmax):
    out, acc = [], 0.0
    while total - acc > wmax:
        w = rng.uniform(wmin, wmax)
        if total - acc - w < wmin:
            w = (total - acc) / 2
        out.append(w)
        acc += w
    out.append(total - acc)
    return out


def _row_spans(widths, shift):
    """(x0, x1) spans of a periodic row, covering -max..S+max (so edge pieces appear on both sides)."""
    spans = []
    for rep in (-1, 0, 1):
        x = -shift + rep * S
        for i, w in enumerate(widths):
            if x + w > -30 and x < S + 30:
                spans.append((x, x + w, i))
            x += w
    return spans


def per_index(rng, n, make):
    """One random attribute per piece of a periodic row (so both copies of an edge piece match)."""
    return [make() for _ in range(n)]


class Groups:
    """Collects path data per (fill, extra attrs) so a texture stays small."""

    def __init__(self):
        self.d = {}
        self.order = []

    def add(self, key, d):
        if key not in self.d:
            self.d[key] = []
            self.order.append(key)
        self.d[key].append(d)

    def emit(self, t):
        for key in self.order:
            t.raw(f'<path d="{"".join(self.d[key])}"{key}/>')
        self.d, self.order = {}, []


def rd(x, y, w, h, r=0.0):
    if r <= 0:
        return f"M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}Z"
    r = min(r, w / 2, h / 2)
    return (f"M{f(x + r)} {f(y)}h{f(w - 2 * r)}q{f(r)} 0 {f(r)} {f(r)}v{f(h - 2 * r)}q0 {f(r)} {f(-r)} {f(r)}"
            f"h{f(-(w - 2 * r))}q{f(-r)} 0 {f(-r)} {f(-r)}v{f(-(h - 2 * r))}q0 {f(-r)} {f(r)} {f(-r)}Z")


def lichen_spots(t, n, colors, rmin=1.5, rmax=4.0, op=(0.35, 0.6)):
    rng = t.rng
    for _ in range(n):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        r = rng.uniform(rmin, rmax)
        k = 8
        pts = [(x + math.cos(i / k * 6.283) * r * rng.uniform(0.6, 1.2), y + math.sin(i / k * 6.283) * r * rng.uniform(0.6, 1.2)) for i in range(k)]
        t.poly(pts, smooth=True, fill=rng.choice(colors), opacity=round(rng.uniform(*op), 2))


# ---------------------------------------------------------------- Clay barrel tiles
def roof_tiles(base="#b5532d", seed=301, moss_n=14):
    t = Tex(seed)
    rng = t.rng
    cw, rh, b = 20.0, 25.0, 3.2
    bg = t.lin([(0, shade(base, -0.24), 1), (0.28, shade(base, -0.02), 1), (0.5, shade(base, 0.13), 1), (0.75, base, 1), (1, shade(base, -0.24), 1)],
               0, 0, 1, 0)
    barrel = t.gid("p")
    t.defs.append(f'<pattern id="{barrel}" patternUnits="userSpaceOnUse" width="{f(cw)}" height="200"><rect width="{f(cw)}" height="200" fill="url(#{bg})"/></pattern>')
    t.raw(f'<rect width="200" height="200" fill="{shade(base, -0.4)}"/>')
    G = Groups()
    tints = ["#6e2412", "#d27a4a", "#8a3a1c", "#7a6a3a", "#caa060", "#5a1e10", shade(base, 0.1)]
    nrows = int(S / rh)
    ncol = int(S / cw)
    tint = [[rng.choice(tints) if rng.random() < 0.3 else None for _ in range(ncol)] for _ in range(nrows)]
    for k in range(-1, nrows):
        yb = (k + 1) * rh
        for i in range(-1, ncol + 1):
            x0 = i * cw
            x1, xm = x0 + cw, x0 + cw / 2
            d = (f"M{f(x0)} {f(yb - rh)}Q{f(xm)} {f(yb - rh + 2 * b)} {f(x1)} {f(yb - rh)}V{f(yb)}Q{f(xm)} {f(yb + 2 * b)} {f(x0)} {f(yb)}Z")
            G.add(f' fill="url(#{barrel})"', d)
            c = tint[k % nrows][i % ncol]
            if c:
                G.add(f' fill="{c}" fill-opacity="0.3"', d)
    G.emit(t)
    # shadow under every course edge, warm highlight on the edge itself, the trough between barrels
    for k in range(nrows + 1):
        yb = k * rh
        for i in range(-1, int(S / cw) + 1):
            x0 = i * cw
            x1, xm = x0 + cw, x0 + cw / 2
            G.add(' fill="#2a0c04" fill-opacity="0.38"',
                  f"M{f(x0)} {f(yb)}Q{f(xm)} {f(yb + 2 * b)} {f(x1)} {f(yb)}V{f(yb + 3.5)}Q{f(xm)} {f(yb + 2 * b + 3.5)} {f(x0)} {f(yb + 3.5)}Z")
            G.add(' fill="none" stroke="#ffd2a8" stroke-opacity="0.35" stroke-width="0.9"', f"M{f(x0 + 1)} {f(yb + 0.3)}Q{f(xm)} {f(yb + 2 * b)} {f(x1 - 1)} {f(yb + 0.3)}")
    for i in range(int(S / cw) + 1):
        G.add(' stroke="#3a1206" stroke-opacity="0.3" stroke-width="0.8"', f"M{f(i * cw)} 0V200")
    G.emit(t)
    blotches(t, 18, ["#b8b070", "#8a6a3a", "#5a2a14"], 4, 12, (0.08, 0.2))
    lichen_spots(t, moss_n, ["#9aa04a", "#c8c07a", "#6a7a30"], 1.5, 4.5)
    grain(t, 260, ["#3a1206", "#f0b088"], 0.25, 0.7, (0.2, 0.45))
    return t


# ---------------------------------------------------------------- Slate
def roof_slate(base="#5d6670", seed=302):
    t = Tex(seed)
    rng = t.rng
    rh = 20.0
    t.raw(f'<rect width="200" height="200" fill="{shade(base, -0.36)}"/>')
    G = Groups()
    rows = []
    for k in range(int(S / rh)):
        yb = (k + 1) * rh
        widths = _part(rng, S, 16, 27)
        shift = rng.uniform(0, 12)
        rows.append((yb, _row_spans(widths, shift)))
    tones = [base, shade(base, 0.05), shade(base, -0.05), shade(base, 0.03, 0.04, 0.03), shade(base, 0.0, 0.05, -0.04), shade(base, 0.09), shade(base, -0.1)]
    for yb, spans in rows:
        att = per_index(rng, 30, lambda: (rng.choice(tones), rng.uniform(-0.6, 0.6), False, rng.random() < 0.08,
                                          rng.uniform(2, 4), rng.uniform(1.5, 3.5)))
        for x0, x1, i in spans:
            c, j, hole, chip, c1, c2 = att[i]
            G.add(f' fill="{c}"', f"M{f(x0 + 0.6)} {f(yb - rh)}H{f(x1 - 0.6)}V{f(yb + j)}H{f(x0 + 0.6)}Z")
            if hole:
                G.add(' fill="#2a1c10"', rd(x0 + 0.6, yb - rh, x1 - x0 - 1.2, rh))
            if chip:
                G.add(' fill="#1a1e22" fill-opacity="0.8"', f"M{f(x1 - 0.6)} {f(yb)}l{f(-c1)} 0l{f(c2)} {f(-c1)}Z")
    G.emit(t)
    for yb, spans in rows:
        yy = yb % S
        G.add(' fill="#0b0d10" fill-opacity="0.42"', f"M-30 {f(yy)}H230V{f(yy + 2.8)}H-30Z")
        G.add(' fill="#0b0d10" fill-opacity="0.18"', f"M-30 {f(yy + 2.8)}H230V{f(yy + 5)}H-30Z")
        G.add(' stroke="#fff" stroke-opacity="0.14" stroke-width="0.7"', f"M-30 {f(yy - 0.6)}H230")
        for x0, x1, i in spans:
            G.add(' stroke="#14171b" stroke-opacity="0.75" stroke-width="0.9"', f"M{f(x1)} {f(yb - rh + 0.5)}V{f(yb)}")
            G.add(' stroke="#fff" stroke-opacity="0.08" stroke-width="0.6"', f"M{f(x0 + 1.2)} {f(yb - rh + 3)}V{f(yb - 1)}")
    G.emit(t)
    lichen_spots(t, 16, ["#c8c07a", "#d8d4b0", "#a8b070"], 1.2, 3.2)
    grain(t, 300, ["#1a1e22", "#a8b0b8"], 0.2, 0.6, (0.2, 0.45))
    return t


# ---------------------------------------------------------------- Fish-scale slate
def roof_fishscale(base="#55606c", seed=303):
    t = Tex(seed)
    rng = t.rng
    n_rows, n_cols = 12, 14
    rh, w = S / n_rows, S / n_cols
    r = w / 2 - 0.4
    t.raw(f'<rect width="200" height="200" fill="{shade(base, -0.4)}"/>')
    tones = [base, shade(base, 0.05), shade(base, -0.05), shade(base, 0.08, 0.03), shade(base, -0.09), shade(base, 0.02, 0.05, -0.04)]
    hl = t.rad([(0, "#fff", 0.2), (0.6, "#fff", 0), (1, "#000", 0.2)], cx=0.35, cy=0.55, r=0.75)
    # rows drawn from the bottom up (each overlaps the one below); row n_rows+1 is row 1 again, below the tile
    tone = [[rng.choice(tones) for _ in range(n_cols)] for _ in range(n_rows)]
    for k in range(n_rows + 1, 0, -1):
        yb = k * rh
        off = w / 2 if k % 2 else 0
        top = yb - rh - r - 2
        G = Groups()
        for i in range(-1, n_cols + 1):
            x0 = i * w + off + 0.4
            x1 = x0 + w - 0.8
            d = f"M{f(x0)} {f(top)}V{f(yb - r)}A{f(r)} {f(r)} 0 0 0 {f(x1)} {f(yb - r)}V{f(top)}Z"
            G.add(' fill="#05070a" fill-opacity="0.45" transform="translate(0.6 1.8)"', d)
            G.add(f' fill="{tone[k % n_rows][i % n_cols]}"', d)
            G.add(f' fill="url(#{hl})"', d)
            G.add(' fill="none" stroke="#0e1216" stroke-width="0.7"', f"M{f(x0)} {f(yb - r)}A{f(r)} {f(r)} 0 0 0 {f(x1)} {f(yb - r)}")
            G.add(' fill="none" stroke="#fff" stroke-opacity="0.16" stroke-width="0.6"',
                  f"M{f(x0 + 1.2)} {f(yb - r)}A{f(r - 1.2)} {f(r - 1.2)} 0 0 0 {f(x1 - 1.2)} {f(yb - r)}")
        G.emit(t)
    lichen_spots(t, 12, ["#c8c07a", "#d8d4b0", "#a8b070"], 1.2, 3.0)
    grain(t, 260, ["#1a1e22", "#a8b0b8"], 0.2, 0.6, (0.2, 0.4))
    return t


# ---------------------------------------------------------------- Wooden shakes
def roof_shingles(base="#8a6a4a", seed=304):
    t = Tex(seed)
    rng = t.rng
    rh = 20.0
    t.raw(f'<rect width="200" height="200" fill="{shade(base, -0.38)}"/>')
    G = Groups()
    tones = [shade(base, d) for d in (-0.06, -0.03, 0, 0.03, 0.06)] + [shade(base, -0.04, -0.12), shade(base, 0.03, -0.1), mix(base, "#8a8478", 0.4)]
    rows = []
    for k in range(int(S / rh)):
        yb = (k + 1) * rh
        rows.append((yb, _row_spans(_part(rng, S, 9, 21), rng.uniform(0, 14))))
    att = []
    for yb, spans in rows:
        a = per_index(rng, 40, lambda: dict(c=rng.choice(tones), j=rng.uniform(-0.6, 0.6),
                                            streaks=[(rng.random(), rng.uniform(1, 6), rng.uniform(-0.6, 0.6), rng.uniform(6, rh - 3)) for _ in range(rng.randint(2, 4))],
                                            hi=(rng.random(), rng.uniform(5, rh - 4)) if rng.random() < 0.3 else None,
                                            crack=(rng.random(), rng.uniform(-1, 1), rng.uniform(6, rh - 2)) if rng.random() < 0.12 else None))
        att.append(a)
        for x0, x1, i in spans:
            G.add(f' fill="{a[i]["c"]}"', f"M{f(x0 + 0.5)} {f(yb - rh)}H{f(x1 - 0.5)}V{f(yb + a[i]['j'])}H{f(x0 + 0.5)}Z")
    G.emit(t)
    for (yb, spans), a in zip(rows, att):
        yy = yb % S
        G.add(' fill="#1a0d05" fill-opacity="0.4"', f"M-30 {f(yy)}H230V{f(yy + 3.4)}H-30Z")
        G.add(' stroke="#fff" stroke-opacity="0.12" stroke-width="0.7"', f"M-30 {f(yy - 0.6)}H230")
        for x0, x1, i in spans:
            G.add(' stroke="#1f140a" stroke-opacity="0.85" stroke-width="1"', f"M{f(x1)} {f(yb - rh + 0.5)}V{f(yb)}")
            W = x1 - x0 - 2.4
            for (u, sy, dx, L) in a[i]["streaks"]:  # grain streaks
                G.add(f' stroke="{shade(base, -0.3)}" stroke-opacity="0.5" stroke-width="0.5"', f"M{f(x0 + 1.2 + u * W)} {f(yb - rh + sy)}l{f(dx)} {f(L)}")
            if a[i]["hi"]:
                u, L = a[i]["hi"]
                G.add(f' stroke="{shade(base, 0.16)}" stroke-opacity="0.45" stroke-width="0.6"', f"M{f(x0 + 1.2 + u * W)} {f(yb - rh + 2)}v{f(L)}")
            if a[i]["crack"]:
                u, dx, L = a[i]["crack"]
                G.add(' stroke="#1f140a" stroke-opacity="0.7" stroke-width="0.5"', f"M{f(x0 + 2 + u * (W - 1.6))} {f(yb - rh + 4)}l{f(dx)} {f(L)}")
    G.emit(t)
    blotches(t, 12, ["#6f8a36", "#4f6a24", "#8a8478"], 4, 10, (0.08, 0.22))
    grain(t, 260, ["#2a1a0c", "#e0c49a"], 0.2, 0.6, (0.2, 0.45))
    return t


# ---------------------------------------------------------------- Thatch
def roof_thatch(base="#bf9650", seed=305):
    t = Tex(seed)
    rng = t.rng
    rh = 25.0
    n = int(S / rh)
    t.raw(f'<rect width="200" height="200" fill="{shade(base, -0.3)}"/>')
    # ragged course edges, periodic in x (sum of integer-frequency waves + fixed jitter)
    def edge(k):
        ph = [rng.random() * 6.283 for _ in range(3)]
        jit = [rng.uniform(-1.6, 1.6) for _ in range(66)]
        pts = []
        for i in range(-6, 72):
            x = i * S / 66
            y = (1.2 * math.sin(6.283 * 3 * x / S + ph[0]) + 0.8 * math.sin(6.283 * 7 * x / S + ph[1]) + jit[i % 66])
            pts.append((x, y))
        return pts
    edges = [edge(k) for k in range(n)]
    edges.append(edges[0])
    weather = shade(base, -0.1, -0.12)
    for k in range(n):
        top = [(x, y + k * rh) for x, y in edges[k]]
        bot = [(x, y + (k + 1) * rh) for x, y in edges[k + 1]]
        col = mix(weather, base, rng.uniform(0.35, 1.0))
        t.raw(f'<path d="{poly_path(top + bot[::-1])}" fill="{col}"/>')
    # straw: short strokes, dense, darker toward each course's lower edge
    G = Groups()
    for k in range(n):
        for _ in range(520):
            x = rng.uniform(0, S)
            y0 = k * rh + rng.uniform(-2, rh - 4)
            L = rng.uniform(5, 14)
            c = rng.random()
            key = (f' stroke="{shade(base, -0.32)}" stroke-opacity="0.55" stroke-width="0.6"' if c < 0.45 else
                   f' stroke="{shade(base, 0.2)}" stroke-opacity="0.6" stroke-width="0.55"' if c < 0.85 else
                   f' stroke="{shade(base, -0.5)}" stroke-opacity="0.5" stroke-width="0.5"')
            dx = rng.uniform(-0.8, 0.8)
            ys = [y0] + ([y0 - S] if y0 + L > S else []) + ([y0 + S] if y0 < 0 else [])
            for off in ((-S, 0, S) if x < 15 or x > S - 15 else (0,)):
                for yy in ys:
                    G.add(key, f"M{f(x + off)} {f(yy)}l{f(dx)} {f(L)}")
    G.emit(t)
    # shadow beneath each course edge (the course above overhangs it)
    for k in range(-1, n):
        e = [(x, y + (k + 1) * rh) for x, y in edges[(k + 1) % n]]
        e2 = [(x, y + 4.5) for x, y in e]
        t.raw(f'<path d="{poly_path(e + e2[::-1])}" fill="#1a0d05" fill-opacity="0.4"/>')
        t.raw(f'<path d="{poly_path(e, close=False)}" fill="none" stroke="{shade(base, 0.25)}" stroke-opacity="0.4" stroke-width="0.8" transform="translate(0 -0.8)"/>')
    blotches(t, 10, ["#6f8a36", "#5a7a2a", "#8a7040"], 5, 14, (0.08, 0.2))
    return t


# ---------------------------------------------------------------- Copper (verdigris) standing seam
def roof_copper(base="#4f9a82", seed=306):
    t = Tex(seed)
    rng = t.rng
    sw = 20.0
    t.raw(f'<rect width="200" height="200" fill="{base}"/>')
    G = Groups()
    for i in range(int(S / sw)):
        x = i * sw
        cuts = sorted(rng.uniform(0, S) for _ in range(3))
        segs = list(zip(cuts, cuts[1:] + [cuts[0] + S]))
        for a, b in segs:
            r = rng.random()
            c = (mix(base, "#8a5a32", rng.uniform(0.45, 0.8)) if r > 0.9 else shade(base, rng.uniform(0.04, 0.1), -0.05) if r < 0.35 else
                 shade(base, rng.uniform(-0.07, 0.01)))
            for off in (0, -S):
                if b + off > 0 and a + off < S:
                    G.add(f' fill="{c}"', f"M{f(x + 1.2)} {f(a + off)}h{f(sw - 2.4)}V{f(b + off)}h{f(-(sw - 2.4))}Z")
            G.add(' stroke="#1d3c33" stroke-opacity="0.55" stroke-width="0.8"', f"M{f(x + 1.2)} {f(a % S)}h{f(sw - 2.4)}")
        # verdigris streaks washing down from the seams above
        for _ in range(rng.randint(2, 4)):
            sx = x + rng.uniform(2, sw - 2)
            sy = rng.uniform(0, S)
            L = rng.uniform(15, 50)
            for off in ((0, -S) if sy + L > S else (0,)):
                G.add(' stroke="#d4f4e4" stroke-opacity="0.22" stroke-width="2" stroke-linecap="round"', f"M{f(sx)} {f(sy + off)}v{f(L)}")
    G.emit(t)
    blotches(t, 14, ["#2f6a58", "#8ad0b4", "#6a4a2a"], 6, 18, (0.08, 0.2))
    for i in range(int(S / sw) + 1):
        x = i * sw
        G.add(' stroke="#0f2a22" stroke-opacity="0.45" stroke-width="4"', f"M{f(x + 1.4)} 0V200")
        G.add(' stroke="#1c3a31" stroke-width="2.2"', f"M{f(x)} 0V200")
        G.add(' stroke="#c8f0dc" stroke-opacity="0.5" stroke-width="0.7"', f"M{f(x - 0.8)} 0V200")
    G.emit(t)
    grain(t, 260, ["#0f2a22", "#d8f8e8"], 0.2, 0.6, (0.15, 0.4))
    return t


# ---------------------------------------------------------------- Granite setts (street)
def street_setts(seed=311):
    t = Tex(seed)
    rng = t.rng
    rh = 12.5
    t.raw('<rect width="200" height="200" fill="#38342e"/>')
    grain(t, 260, ["#24211c", "#5a5248"], 0.3, 0.9, (0.4, 0.8))
    pal = ["#8a857b", "#7e796f", "#948e82", "#85807a", "#9a9286", "#7a7266", "#8f8a80", "#a09a8c", "#736d64"]
    noise = PNoise(rng, 5, 2)
    G = Groups()
    stones = []
    for k in range(int(S / rh)):
        y0 = k * rh
        widths = _part(rng, S, 15, 24)
        att = per_index(rng, len(widths), lambda: (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.choice(pal), rng.random() < 0.25,
                                                   [(rng.random(), rng.random(), rng.uniform(0.3, 0.7), rng.choice(["#2a2620", "#c8c2b4", "#5a554c"]))
                                                    for _ in range(3)]))
        for x0, x1, i in _row_spans(widths, rng.uniform(0, 14)):
            ins = 1.1
            jx0, jx1, c, hl, sp = att[i]
            stones.append((x0 + ins + jx0, y0 + ins, x1 - x0 - 2 * ins + jx1 - jx0, rh - 2 * ins, c, hl, sp))
    for x, y, w, h, c, hl, sp in stones:
        G.add(' fill="#000" fill-opacity="0.45" transform="translate(0.9 1.3)"', rd(x, y, w, h, 2.6))
    for x, y, w, h, c, hl, sp in stones:
        G.add(f' fill="{shade(c, 0.05 * noise(x % S, y))}"', rd(x, y, w, h, 2.6))
    for x, y, w, h, c, hl, sp in stones:
        G.add(' fill="none" stroke="#fff" stroke-opacity="0.3" stroke-width="1.1" stroke-linecap="round"',
              f"M{f(x + 1.2)} {f(y + h - 2.6)}V{f(y + 2)}Q{f(x + 1.2)} {f(y + 1.2)} {f(x + 2.4)} {f(y + 1.2)}H{f(x + w - 2.6)}")
        G.add(' fill="none" stroke="#000" stroke-opacity="0.3" stroke-width="1.1" stroke-linecap="round"',
              f"M{f(x + w - 1.2)} {f(y + 2.6)}V{f(y + h - 2)}Q{f(x + w - 1.2)} {f(y + h - 1.2)} {f(x + w - 2.4)} {f(y + h - 1.2)}H{f(x + 2.6)}")
        if hl:
            G.add(' fill="#fff" fill-opacity="0.12"', rd(x + 1.5, y + 1.5, w * 0.5, h * 0.35, 1.5))
    G.emit(t)
    for x, y, w, h, c, hl, sp in stones:
        if -2 < x < S:
            for (u, v, r, col) in sp:
                t.circle(x + 1 + u * (w - 2), y + 1 + v * (h - 2), r, fill=col, opacity=0.6)
    # dirt and the odd weed in the joints, a dark puddle stain
    blotches(t, 10, ["#4a3e30", "#2a2620"], 6, 16, (0.12, 0.25))
    for _ in range(14):
        x, y = rng.uniform(0, S), round(rng.uniform(0, S) / rh) * rh
        tuft(t, x, y, rng.uniform(3, 5), ["#3f5a1f", "#557a2a", "#6e9636"], 5)
    return t


# ---------------------------------------------------------------- Town-square flagstones
def plaza_flags(seed=312):
    t = Tex(seed)
    std_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#4a453d"/>')
    grain(t, 200, ["#2e2a24", "#6a6256"], 0.3, 0.9, (0.4, 0.8))
    pal = ["#a8a092", "#9c9486", "#b2aa9a", "#958d80", "#a39a8a", "#b8af9e"]
    heights = [50, 40, 60, 50]
    y = 0.0
    for h in heights:
        for x0, x1, i in _row_spans(_part(rng, S, 36, 64), rng.uniform(0, 30)):
            if not (0 <= x0 < S):
                continue
            poly = Polygon([(x0 + 1.6, y + 1.6), (x1 - 1.6, y + 1.6), (x1 - 1.6, y + h - 1.6), (x0 + 1.6, y + h - 1.6)])
            stone(t, poly, rng.choice(pal), bevel=2.4, rough=0.5, step=7, shadow=0.45, sh_off=(1.0, 1.4), speckle=14, cracks=(0, 1), chips=(0, 2), pits=1)
        y += h
    for _ in range(10):
        moss(t, rng.uniform(0, S), rng.choice([0, 50, 90, 150]) + rng.uniform(-1, 1), rng.uniform(1.5, 3), ["#3a4a22", "#4f6328", "#2e3a1c"])
    blotches(t, 8, ["#6a5a44", "#3a342c"], 8, 20, (0.06, 0.14))
    return t


CITY = {"city": {
    "r-roof-tiles": roof_tiles,
    "r-roof-slate": roof_slate,
    "r-roof-fishscale": roof_fishscale,
    "r-roof-shingles": roof_shingles,
    "r-roof-thatch": roof_thatch,
    "r-roof-copper": roof_copper,
    "r-street-setts": street_setts,
    "r-plaza-flags": plaza_flags,
}}
