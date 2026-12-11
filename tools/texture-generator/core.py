"""Textures of the basic + extended packs (grass, cobble, parchment, wood, water, sand, dungeon tiles, snow,
volcanic rock) and the Wilds pack (meadow, moss). Same 200x200 seamless tiles as the floor textures
(1 tile = 1 grid cell at texture scale 1). Ids are permanent: maps that use these keep working.
"""
from lib import *
from free import board_defs, wood_board


def wave_line(t, y0, amp, freq, phase, rng, wob=0.0, **a):
    """A horizontal line that wraps seamlessly (integer number of waves over the tile)."""
    pts = []
    for k in range(0, 41):
        x = -10 + k * 220 / 40
        y = y0 + amp * math.sin(6.283185 * freq * x / S + phase) + wob * math.sin(6.283185 * 3 * x / S + phase * 2)
        pts.append((x, y))
    t.line(pts, **a)


# ---------------------------------------------------------------- Grass (basic, free)
def grass():
    t = Tex(101)
    std_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#5f7d32"/>')
    noise = PNoise(rng, 6, 3)
    for _ in range(60):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        n = noise(x, y)
        c = "#4e6a28" if n < 0 else "#76933e"
        r = rng.uniform(10, 26)
        k = 9
        pts = [(x + math.cos(i / k * 6.283) * r * rng.uniform(0.6, 1.2), y + math.sin(i / k * 6.283) * r * rng.uniform(0.6, 1.2)) for i in range(k)]
        t.poly(pts, smooth=True, fill=c, opacity=round(rng.uniform(0.25, 0.5), 2))
    grain(t, 500, ["#3e5620", "#86a64a", "#9cba5a", "#4a6626"], 0.3, 0.8, (0.4, 0.8))
    greens = ["#3f5a1f", "#557a2a", "#6e9636", "#86ad45", "#9cc25a"]
    for _ in range(150):
        tuft(t, rng.uniform(0, S), rng.uniform(0, S), rng.uniform(4, 8), greens, rng.randint(4, 7))
    # clover patches + small flowers
    for _ in range(10):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        for _ in range(6):
            cx, cy = x + rng.gauss(0, 4), y + rng.gauss(0, 4)
            for k in range(3):
                a = k * 2.094 + rng.uniform(0, 0.5)
                t.circle(cx + math.cos(a) * 1.1, cy + math.sin(a) * 1.1, 1.1, fill="#4f7a2a", opacity=0.9)
    for _ in range(14):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        col = rng.choice(["#f4f0e0", "#f2d64a", "#e8a8c8", "#b8c8f0"])
        for k in range(5):
            a = k * 1.2566
            t.circle(x + math.cos(a) * 1.0, y + math.sin(a) * 1.0, 0.8, fill=col)
        t.circle(x, y, 0.5, fill="#e0a020")
    return t


# ---------------------------------------------------------------- Cobblestone (basic, free)
def cobble():
    t = Tex(102)
    std_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#3a352e"/>')
    grain(t, 300, ["#25211c", "#5a5248"], 0.3, 0.9, (0.4, 0.8))
    _, cells = periodic_voronoi(36, rng, relax=3)
    pal = ["#8a857b", "#7e796f", "#948e82", "#85807a", "#9a9286", "#7a7266", "#8f8a80"]
    noise = PNoise(rng, 5, 2)
    for c in cells:
        g = inset(c, 1.8, 3.2)
        if g.is_empty:
            continue
        base = shade(rng.choice(pal), 0.04 * noise(c.centroid.x, c.centroid.y) + rng.uniform(-0.03, 0.03))
        stone(t, g, base, bevel=3.2, rough=0.9, step=5, shadow=0.55, sh_off=(1.4, 2.0), speckle=10, cracks=(0, 1), chips=(0, 1), smooth=True, pits=2)
        t.poly(ring(inset(g, 3.5, 2)) if not inset(g, 3.5, 2).is_empty else ring(g), smooth=True, fill="url(#sheen)")
    # dirt and moss in the joints
    for c in cells:
        for (x, y) in rng.sample(ring(c), min(2, len(ring(c)))):
            if rng.random() < 0.35:
                moss(t, x, y, rng.uniform(2, 4), ["#3a4a22", "#4f6328", "#2e3a1c"])
    return t


# ---------------------------------------------------------------- Parchment (basic, free)
def parchment():
    t = Tex(103)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#e9dcb8"/>')
    blotches(t, 50, ["#dccba0", "#f2e8cc", "#d6c296", "#efe2c0"], 14, 40, (0.35, 0.6))
    blotches(t, 20, ["#c9b07a", "#b89a62"], 6, 18, (0.08, 0.18))
    # paper fibres
    for _ in range(160):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        a = rng.uniform(0, 6.283)
        L = rng.uniform(2, 7)
        pts = [(x, y), (x + math.cos(a) * L * 0.5 + rng.uniform(-0.6, 0.6), y + math.sin(a) * L * 0.5 + rng.uniform(-0.6, 0.6)),
               (x + math.cos(a) * L, y + math.sin(a) * L)]
        t.line(pts, stroke=rng.choice(["#a88e5e", "#fff8e6", "#8a744a"]), stroke_width=0.35, opacity=round(rng.uniform(0.25, 0.55), 2))
    grain(t, 500, ["#b09460", "#f8f0dc", "#9a7e4e"], 0.2, 0.6, (0.15, 0.4))
    # foxing spots + an old ring stain
    for _ in range(12):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        t.circle(x, y, rng.uniform(0.8, 2.4), fill="#a0804a", opacity=round(rng.uniform(0.15, 0.35), 2))
    x, y = rng.uniform(30, 170), rng.uniform(30, 170)
    t.circle(x, y, 16, fill="none", stroke="#a8874e", stroke_width=1.4, opacity=0.25)
    t.circle(x + 0.8, y + 0.5, 15, fill="none", stroke="#8a6a3a", stroke_width=0.5, opacity=0.25)
    return t


# ---------------------------------------------------------------- Wooden planks (extended)
def wood():
    t = Tex(104)
    std_defs(t)
    board_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#2a1a0e"/>')
    n = 5
    W = S / n
    pal = ["#9a6a3e", "#8e6038", "#a57446", "#93663c", "#87593a", "#a06e40"]
    for i in range(n):
        y = i * W
        cuts = sorted(rng.sample(range(10, 190, 5), rng.randint(1, 2)))
        for j, c in enumerate(cuts):
            nxt = cuts[j + 1] if j + 1 < len(cuts) else cuts[0] + S
            wood_board(t, c + 0.6, y + 0.6, nxt - c - 1.2, W - 1.2, shade(rng.choice(pal), rng.uniform(-0.04, 0.04)), vertical=False, grain_n=8)
    blotches(t, 8, ["#2a1d12", "#c9a070"], 8, 20, (0.06, 0.14))
    return t


# ---------------------------------------------------------------- Water (extended)
def water():
    t = Tex(105)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#2a6a80"/>')
    noise = PNoise(rng, 6, 2)
    for _ in range(70):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        n = noise(x, y)
        c = "#1d5068" if n < 0 else "#3f8a9a"
        r = rng.uniform(12, 30)
        k = 9
        pts = [(x + math.cos(i / k * 6.283) * r * rng.uniform(0.6, 1.2), y + math.sin(i / k * 6.283) * r * 0.6 * rng.uniform(0.6, 1.2)) for i in range(k)]
        t.poly(pts, smooth=True, fill=c, opacity=round(rng.uniform(0.25, 0.5), 2))
    # caustic net: short bright arcs
    for _ in range(110):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        L = rng.uniform(5, 12)
        a = rng.uniform(-0.4, 0.4)
        pts = [(x, y), (x + L * 0.5 * math.cos(a), y - rng.uniform(1, 2.5)), (x + L * math.cos(a), y + L * math.sin(a))]
        t.line(pts, stroke=rng.choice(["#7ec4c8", "#a8dcd8"]), stroke_width=round(rng.uniform(0.5, 1.1), 2), opacity=round(rng.uniform(0.25, 0.55), 2),
               stroke_linecap="round")
    # long ripple bands (wrap)
    for k in range(7):
        wave_line(t, 14 + k * 28 + rng.uniform(-4, 4), 2.2, rng.choice([2, 3]), rng.uniform(0, 6.28), rng, wob=0.8, stroke="#0f3a4e",
                  stroke_width=1.2, opacity=0.35)
    for _ in range(40):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        t.ellipse(x, y, rng.uniform(0.8, 2.2), rng.uniform(0.3, 0.6), 0, fill="#ffffff", opacity=round(rng.uniform(0.4, 0.8), 2))
    return t


# ---------------------------------------------------------------- Sand (extended)
def sand():
    t = Tex(106)
    std_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#d8b77a"/>')
    blotches(t, 40, ["#cfa86a", "#e4c58c", "#c99f62", "#ead09a"], 14, 36, (0.3, 0.55))
    # wind ripples: wavy bands, shaded crest + lit crest
    for k in range(14):
        y0 = k * S / 14 + rng.uniform(-2, 2)
        ph = rng.uniform(0, 6.28)
        fr = rng.choice([1, 2])
        wave_line(t, y0 + 0.9, 3.5, fr, ph, rng, wob=1.2, stroke="#a8844a", stroke_width=1.4, opacity=0.45)
        wave_line(t, y0, 3.5, fr, ph, rng, wob=1.2, stroke="#f6e2b0", stroke_width=0.8, opacity=0.6)
    grain(t, 900, ["#a88a52", "#f2dcae", "#8a6e3e", "#c4a36a"], 0.2, 0.6, (0.35, 0.8))
    for _ in range(14):
        pebble(t, rng.uniform(0, S), rng.uniform(0, S), rng.uniform(1.2, 3), rng.choice(["#b8a080", "#9a8466", "#c9b89a"]))
    for _ in range(4):   # shells
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        a = rng.uniform(0, 360)
        t.ellipse(x, y, 2.6, 2, a, fill="#f4e8d8", stroke="#a89070", stroke_width=0.4)
        t.line([(x - 1.6, y), (x + 1.6, y)], smooth=False, stroke="#c4ac88", stroke_width=0.3)
    return t


# ---------------------------------------------------------------- Dungeon tiles (extended)
def dungeon():
    t = Tex(107)
    std_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#1c1a18"/>')
    grain(t, 200, ["#0e0d0c", "#3a3632"], 0.3, 0.9, (0.4, 0.8))
    pal = ["#6a655c", "#625d55", "#716b61", "#5d5850", "#68625a"]
    n = 2
    W = S / n
    for i in range(n):
        for j in range(n):
            p = box(i * W + 2.2, j * W + 2.2, (i + 1) * W - 2.2, (j + 1) * W - 2.2)
            base = shade(rng.choice(pal), rng.uniform(-0.03, 0.03))
            if rng.random() < 0.3:
                # cracked slab: split in two pieces
                cut = rng.uniform(0.3, 0.7) * W
                a = box(i * W + 2.2, j * W + 2.2, i * W + cut - 1, (j + 1) * W - 2.2)
                b = box(i * W + cut + 1, j * W + 2.2, (i + 1) * W - 2.2, (j + 1) * W - 2.2)
                for q in (a, b):
                    stone(t, q, shade(base, rng.uniform(-0.03, 0.03)), bevel=3, rough=1.0, step=8, shadow=0.5, speckle=40, cracks=(1, 2), chips=(1, 3), pits=4)
            else:
                stone(t, p, base, bevel=3.4, rough=0.9, step=8, shadow=0.5, speckle=70, cracks=(1, 3), chips=(1, 3), pits=6)
    # grime toward the joints, stains, bones-dust
    for _ in range(14):
        x, y = rng.choice([0, W]) + rng.gauss(0, 6), rng.uniform(0, S)
        t.circle(x, y, rng.uniform(4, 9), fill="#1a1814", opacity=0.25)
    blotches(t, 8, ["#2a2018", "#3a2a1a", "#4a1a14"], 6, 14, (0.12, 0.25))
    for _ in range(4):
        moss(t, rng.choice([0, W, S]) + rng.gauss(0, 2), rng.uniform(0, S), rng.uniform(2.5, 5), ["#2e3a1e", "#3e4e24", "#24301a"])
    for _ in range(18):
        pebble(t, rng.choice([0, W]) + rng.gauss(0, 2.5), rng.uniform(0, S), rng.uniform(0.8, 1.8), "#6a645a")
    return t


# ---------------------------------------------------------------- Snow (extended)
def snow():
    t = Tex(108)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#e6eef4"/>')
    noise = PNoise(rng, 6, 2)
    for _ in range(60):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        n = noise(x, y)
        c = "#c8d8e6" if n < 0 else "#f8fbfd"
        r = rng.uniform(12, 30)
        k = 9
        pts = [(x + math.cos(i / k * 6.283) * r * rng.uniform(0.6, 1.2), y + math.sin(i / k * 6.283) * r * rng.uniform(0.5, 1.0)) for i in range(k)]
        t.poly(pts, smooth=True, fill=c, opacity=round(rng.uniform(0.35, 0.7), 2))
    # drift lines (soft shadows on the lee side)
    for k in range(6):
        wave_line(t, 16 + k * 34 + rng.uniform(-5, 5), 5, rng.choice([1, 2]), rng.uniform(0, 6.28), rng, wob=2, stroke="#b4c8da", stroke_width=3,
                  opacity=0.35, stroke_linecap="round")
    # dimples
    for _ in range(30):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        r = rng.uniform(1.5, 3.5)
        t.ellipse(x + 0.5, y + 0.6, r, r * 0.7, 0, fill="#aec2d6", opacity=0.4)
        t.ellipse(x - 0.3, y - 0.3, r * 0.8, r * 0.55, 0, fill="#ffffff", opacity=0.6)
    grain(t, 500, ["#ffffff", "#c2d4e4", "#dfe9f2"], 0.2, 0.7, (0.4, 0.9))
    for _ in range(40):   # glints
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        t.line([(x - 1.2, y), (x + 1.2, y)], smooth=False, stroke="#ffffff", stroke_width=0.35)
        t.line([(x, y - 1.2), (x, y + 1.2)], smooth=False, stroke="#ffffff", stroke_width=0.35)
    # a few twigs / grass poking through
    for _ in range(5):
        tuft(t, rng.uniform(0, S), rng.uniform(0, S), rng.uniform(3, 5), ["#6a6a4a", "#8a8458", "#4a4a34"], 4)
    return t


# ---------------------------------------------------------------- Volcanic rock (extended)
def lava_rock():
    t = Tex(109)
    std_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#3a1206"/>')
    _, cells = periodic_voronoi(16, rng, relax=2)
    # faint ember glow in the cracks
    for c in cells:
        pts = jitter_ring(ring(c), rng, 6, 1.2)
        t.poly(pts, smooth=True, fill="none", stroke="#ff5a10", stroke_width=3.5, opacity=0.35, stroke_linejoin="round")
        t.poly(pts, smooth=True, fill="none", stroke="#ffb040", stroke_width=1.0, opacity=0.6, stroke_linejoin="round")
    pal = ["#2e2a2a", "#353030", "#2a2626", "#3a3434", "#302b2a"]
    for c in cells:
        g = inset(c, rng.uniform(1.6, 2.8), 3)
        if g.is_empty:
            continue
        base = shade(rng.choice(pal), rng.uniform(-0.02, 0.02))
        stone(t, g, base, bevel=3, rough=1.6, step=5, shadow=0.6, sh_off=(1.2, 1.8), speckle=24, cracks=(1, 2), chips=(1, 2), smooth=False, pits=8,
              light=shade(base, 0.12))
        # vesicles (gas bubbles) and a violet sheen
        ip = inset(g, 4, 1)
        if not ip.is_empty and ip.area > 60:
            for _ in range(rng.randint(3, 7)):
                x, y = rand_in(ip, rng)
                t.circle(x, y, rng.uniform(0.5, 1.3), fill="#121010", opacity=0.8)
    grain(t, 260, ["#5a4a48", "#14100f", "#7a3a20"], 0.25, 0.7, (0.3, 0.7))
    return t


# ---------------------------------------------------------------- Meadow + moss (Wilds pack)
def meadow():
    t = Tex(110)
    std_defs(t)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#6a8a36"/>')
    noise = PNoise(rng, 6, 3)
    for _ in range(70):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        c = "#5a7a2c" if noise(x, y) < 0 else "#88a648"
        r = rng.uniform(10, 24)
        pts = [(x + math.cos(i / 9 * 6.283) * r * rng.uniform(0.6, 1.2), y + math.sin(i / 9 * 6.283) * r * rng.uniform(0.6, 1.2)) for i in range(9)]
        t.poly(pts, smooth=True, fill=c, opacity=round(rng.uniform(0.3, 0.55), 2))
    grain(t, 400, ["#4a6224", "#a6c060", "#b8a04a"], 0.3, 0.8, (0.4, 0.8))
    greens = ["#4f6e24", "#6a8e30", "#86aa42", "#a4c45a", "#b8b860"]
    for _ in range(190):
        tuft(t, rng.uniform(0, S), rng.uniform(0, S), rng.uniform(5, 9), greens, rng.randint(5, 8))
    for _ in range(36):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        col = rng.choice(["#f6f2e4", "#f4d23a", "#e05a6a", "#9a7ae0", "#f4a6c8", "#ffffff"])
        for k in range(5):
            a = k * 1.2566
            t.circle(x + math.cos(a) * 1.3, y + math.sin(a) * 1.3, 1.0, fill=col)
        t.circle(x, y, 0.7, fill="#e8a020")
    return t


def moss_tex():
    t = Tex(111)
    rng = t.rng
    t.raw('<rect width="200" height="200" fill="#3f5a22"/>')
    noise = PNoise(rng, 6, 3)
    for _ in range(80):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        c = "#2e4418" if noise(x, y) < 0 else "#5a7a2e"
        r = rng.uniform(8, 22)
        pts = [(x + math.cos(i / 9 * 6.283) * r * rng.uniform(0.6, 1.2), y + math.sin(i / 9 * 6.283) * r * rng.uniform(0.6, 1.2)) for i in range(9)]
        t.poly(pts, smooth=True, fill=c, opacity=round(rng.uniform(0.35, 0.65), 2))
    for _ in range(120):
        moss(t, rng.uniform(0, S), rng.uniform(0, S), rng.uniform(3, 7), ["#2a3e16", "#4a6a24", "#6a8e34", "#88aa48", "#a6c25a"])
    for _ in range(30):   # sporophytes
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        t.line([(x, y), (x + rng.uniform(-1, 1), y - rng.uniform(2, 4))], smooth=False, stroke="#8a6a2a", stroke_width=0.35)
        t.circle(x, y - 3, 0.6, fill="#c49a4a")
    grain(t, 300, ["#1e2c10", "#b8d070"], 0.2, 0.6, (0.3, 0.7))
    return t


CORE = {
    "basic": {"grass": grass, "cobble": cobble, "parchment": parchment},
    "extended": {"p-wood": wood, "p-water": water, "p-sand": sand, "p-dungeon": dungeon, "p-snow": snow, "p-lava-rock": lava_rock},
    "wilds": {"n-meadow": meadow, "n-moss": moss_tex},
}
