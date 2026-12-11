"""Dungeon Depths group (d-): new dungeon kit - doors, portcullis, cell bars, walls, torches, traps, statue,
rubble, coffin, hoard, cobwebs, puddles."""
import math

from clib import (GOLD, INK, IRONC, MOSS, STONE, WATER, ashlar, boulder, cached, coin_pile, gold_grad, leaves, lerp, metal_band, pebbles,
                  tuft, water)
from hlib import IRON, IRON_D, IRON_L, bone, chain, embers, fire, glow, iron_bar, rivet, rivets, skull, spike
from lib import (P, Svg, blob, blob_pts, circle, circle_d, ellipse, f, f2, flame, g, grain, line, mix, path, planks, rect, rect_d, shade,
                 shadow, smooth, speckle, vary)
from reg import asset

G = "dungeon"
WT = 35           # wall thickness used by the tavern / hell wall pieces (0.35 cells)
DSTONE = "#7d786e"
MORT = "#2e2b27"


def rough_blocks(s, x, y, w, h, rows, rng, base=DSTONE, moss=0.08):
    parts = [rect(x, y, w, h, fill=MORT)]
    rh = h / rows
    for r in range(rows):
        yy = y + r * rh
        xx = x - (rng.uniform(4, 12) if r % 2 else 0)
        while xx < x + w:
            bw = rng.uniform(16, 32)
            x0, x1 = max(x, xx), min(x + w, xx + bw)
            if x1 - x0 > 3:
                parts.append(ashlar(s, x0 + 0.7, yy + 0.7, x1 - x0 - 1.4, rh - 1.4, rng, base=base, r=1.6, chip=0.6, moss=moss))
            xx += bw
    return g(parts)


@asset("d-dungeon-wall", G, "structures", [3, 0.5], "Dungeon wall", "Mur lochu", tags=["wall", "stone", "mur", "ściana", "loch"])
def dungeon_wall(seed):
    s = Svg(300, 50, seed)
    rng = s.rng
    s.add(path(rect_d(0, 0, 300, 50), fill="#000", fill_opacity="0.45", transform="translate(2 3)"))
    s.add(rough_blocks(s, 0, 0, 300, 50, 3, rng))
    s.add(rect(0, 0, 300, 50, fill=s.lg([(0, "#fff", 0.08), (0.5, "#fff", 0), (1, "#000", 0.25)], 0, 0, 0, 1)))
    s.add(path("M0 0.6H300M0 49.4H300", stroke=INK, stroke_width="1.2"))
    # damp stains and a crack
    s.add(path(blob(rng.uniform(40, 260), 30, 18, 8, 8, 0.4, rng), fill="#1a2418", fill_opacity="0.3"))
    return s.render()


@asset("d-iron-door", G, "structures", [1, 0.35], "Iron-bound door", "Okute drzwi", tags=["door", "iron", "drzwi", "żelazo"])
def iron_door(seed):
    s = Svg(100, WT, seed)
    rng = s.rng
    s.add(path(rect_d(0, 0, 100, WT), fill="#000", fill_opacity="0.4", transform="translate(1.5 2)"))
    for x in (0, 84):
        s.add(rough_blocks(s, x, 0, 16, WT, 2, rng, moss=0))
    s.add(rect(16, 3, 68, WT - 6, fill="#2a2622"))
    s.add(g(planks(s, 16.5, 10, 67, 15, 2, "#5e3e22", horizontal=True, joints=False, nails=False), clip_path=s.clip(rect_d(16.5, 10, 67, 15))))
    for x in (22, 46, 70):
        s.add(rect(x, 8.5, 6, 18, fill=IRON, stroke=IRON_D, stroke_width="0.6"))
        s.add(rivets([(x + 3, 11), (x + 3, 17.5), (x + 3, 24)], r=1.0))
    s.add(path(rect_d(16.5, 10, 67, 15), fill="none", stroke=INK, stroke_width="1"))
    s.add(circle(62, 29, 2.6, fill="none", stroke=IRON_D, stroke_width="1.4"))
    s.add(circle(62, 6, 2.6, fill="none", stroke=IRON_D, stroke_width="1.4"))
    s.add(rect(56, 24.5, 6, 3, fill="#1a1a1e"))   # keyhole plate edge
    return s.render()


@asset("d-portcullis", G, "structures", [2, 0.35], "Portcullis", "Krata bramy", tags=["gate", "portcullis", "bars", "brama", "krata"])
def portcullis(seed):
    s = Svg(200, WT, seed)
    rng = s.rng
    s.add(path(rect_d(0, 0, 200, WT), fill="#000", fill_opacity="0.4", transform="translate(1.5 2)"))
    for x in (0, 180):
        s.add(rough_blocks(s, x, 0, 20, WT, 2, rng, moss=0))
        s.add(rect(x + (16 if x == 0 else 0), 13, 4, 9, fill="#111"))   # groove
    s.add(rect(20, 6, 160, 23, fill="#0e0d0c", fill_opacity="0.75"))
    # horizontal bar + vertical bars seen from above as a row of spiked tips
    s.add(iron_bar(18, 17.5, 182, 17.5, w=4))
    for x in range(26, 180, 12):
        s.add(spike(x, 17.5, 4.2, base="#4a4c56", tip=IRON_L))
    s.add(path("M20 6H180M20 29H180", stroke="#000", stroke_opacity="0.5", stroke_width="1"))
    return s.render()


@asset("d-cell-bars", G, "structures", [3, 0.35], "Cell bars", "Kraty celi", tags=["bars", "cell", "prison", "kraty", "cela", "więzienie"])
def cell_bars(seed):
    s = Svg(300, WT, seed)
    rng = s.rng
    s.add(iron_bar(2, 6, 298, 6, w=3.4))
    s.add(iron_bar(2, 29, 298, 29, w=3.4))
    for x in range(10, 296, 11):
        s.add(circle(x + 1.2, 17.5 + 1.6, 3.2, fill="#000", fill_opacity="0.45"))
        s.add(circle(x, 17.5, 3.2, fill=s.rg([(0, "#9a9caa"), (0.5, "#4a4c56"), (1, "#1a1a20")], cx=0.35, cy=0.35, r=0.7), stroke=IRON_D,
                     stroke_width="0.6"))
        s.add(path(f"M{x} 8V15M{x} 20V27", stroke=IRON, stroke_width="2.2"))
    # cell door section with lock and hinges
    s.add(rect(118, 3, 64, 29, rx=1, fill="none", stroke=IRON_D, stroke_width="2.6"))
    s.add(rect(118, 3, 64, 29, rx=1, fill="none", stroke="#6a6c76", stroke_width="1.2"))
    s.add(rect(172, 12, 10, 11, rx=1, fill=IRON, stroke=IRON_D, stroke_width="0.8"))
    s.add(circle(177, 17.5, 1.6, fill="#0a0a0a"))
    for y in (6, 29):
        s.add(rect(115, y - 3, 6, 6, rx=1, fill="#2a2a30", stroke=IRON_D, stroke_width="0.6"))
    for x in (0, 296):
        s.add(rough_blocks(s, x if x == 0 else 292, 0, 8, WT, 2, rng, moss=0))
    return s.render()


@asset("d-wall-torch", G, "dungeon", [0.5, 0.5], "Wall torch", "Pochodnia ścienna", tags=["torch", "light", "fire", "pochodnia", "światło"])
def wall_torch(seed):
    s = Svg(50, 50, seed)
    rng = s.rng
    s.add(glow(s, 25, 26, 25, "#ff9a3a", 0.45, "#ffd36b"))
    # iron sconce ring + bracket to the wall (top edge)
    s.add(iron_bar(25, 2, 25, 18, w=3))
    s.add(circle(25, 26, 8.5, fill="none", stroke=IRON_D, stroke_width="3.4"))
    s.add(circle(25, 26, 8.5, fill="none", stroke="#6a6c76", stroke_width="1.6"))
    s.add(circle(25, 26, 6, fill="#3a2618", stroke=INK, stroke_width="0.7"))
    s.add(circle(25, 26, 4.6, fill="#1a0e08"))
    s.add(flame(25, 25, 6, rng, s))
    s.add(embers(s, 14, 12, 22, 22, 8, rng, rmax=0.7))
    return s.render()


@asset("d-brazier", G, "dungeon", [1, 1], "Brazier", "Kosz ogniowy", tags=["fire", "light", "brazier", "ogień", "kosz"])
def brazier(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(glow(s, 50, 50, 50, "#ff8a2a", 0.4, "#ffd36b"))
    for k in range(3):
        a = math.radians(-90 + k * 120)
        x, y = 50 + math.cos(a) * 32, 50 + math.sin(a) * 32
        s.add(iron_bar(50 + math.cos(a) * 20, 50 + math.sin(a) * 20, x, y, w=3.4))
        s.add(path(f"M{f(x)} {f(y)}c{f(math.cos(a) * 6)} {f(math.sin(a) * 6)} {f(math.cos(a + 1.4) * 6)} {f(math.sin(a + 1.4) * 6)} 0 0", fill="none",
                   stroke=IRON_D, stroke_width="2.6"))
    s.add(circle(53, 54, 24, fill="#000", fill_opacity="0.45"))
    s.add(circle(50, 50, 24, fill=s.rg([(0, "#6a6c76"), (1, "#202026")], cx=0.35, cy=0.35, r=0.7), stroke=IRON_D, stroke_width="1.4"))
    rim = "".join(f"M{f(50 + math.cos(a) * 21)} {f(50 + math.sin(a) * 21)}L{f(50 + math.cos(a) * 24)} {f(50 + math.sin(a) * 24)}"
                  for a in [k * math.pi / 8 for k in range(16)])
    s.add(path(rim, stroke=IRON_D, stroke_width="1.4"))
    s.add(circle(50, 50, 20, fill=s.rg([(0, "#ffcf6a"), (0.4, "#d8501a"), (1, "#2a0c04")], cx=0.5, cy=0.5, r=0.5)))
    coals = "".join(blob(50 + math.cos(a) * rr, 50 + math.sin(a) * rr, rng.uniform(2.4, 4), rng.uniform(2, 3.2), 6, 0.3, rng)
                    for a, rr in ((rng.uniform(0, 6.3), rng.uniform(4, 16)) for _ in range(16)))
    s.add(path(coals, fill="#2a120a", stroke="#ff7a20", stroke_width="0.7"))
    s.add(fire(s, 50, 48, 11, rng))
    s.add(embers(s, 26, 20, 48, 50, 20, rng))
    return s.render()


@asset("d-statue", G, "dungeon", [1, 1], "Hooded statue", "Posąg w kapturze", tags=["statue", "stone", "posąg", "figura"])
def statue(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(shadow(rect_d(10, 10, 80, 80, 3), 4, 5, 0.45))
    s.add(path(rect_d(10, 10, 80, 80, 3), fill=MORT, stroke=INK, stroke_width="1.2"))
    for (x, y, w, h) in ((11, 11, 39, 39), (50, 11, 39, 39), (11, 50, 39, 39), (50, 50, 39, 39)):
        s.add(ashlar(s, x + 0.5, y + 0.5, w - 1, h - 1, rng, base="#8a857a", chip=0.5))
    st = "#a29c90"
    lit = lambda d: g([path(d, fill="#000", fill_opacity="0.4", transform="translate(2 3)"),
                      path(d, fill=s.rg([(0, shade(st, 0.18)), (0.6, st), (1, shade(st, -0.25))], cx=0.38, cy=0.35, r=0.75), stroke="#3a3630",
                           stroke_width="0.9")])
    # robe (seen from above: shoulders + folds falling forward), hood, hands holding a sword downward
    s.add(lit(smooth([(24, 46), (36, 34), (64, 34), (76, 46), (72, 74), (50, 82), (28, 74)], t=0.8)))
    folds = "M36 44Q34 60 38 76M50 46V80M64 44Q66 60 62 76"
    s.add(path(folds, fill="none", stroke="#5a564c", stroke_width="1", stroke_opacity="0.6"))
    s.add(lit(smooth([(38, 40), (50, 26), (62, 40), (58, 52), (42, 52)], t=0.8)))
    s.add(path("M44 46Q50 54 56 46", fill="#2a2622", fill_opacity="0.8"))
    s.add(path("M50 56V90", stroke="#3a3630", stroke_width="5", stroke_linecap="round"))
    s.add(path("M50 56V90", stroke="#c4bdae", stroke_width="3"))
    s.add(path("M42 58H58", stroke="#3a3630", stroke_width="4", stroke_linecap="round"))
    s.add(path("M42 58H58", stroke="#b0a998", stroke_width="2.4", stroke_linecap="round"))
    s.add(lit(blob(50, 60, 7, 4.5, 8, 0.1, rng)))
    s.add(path("M30 66l5 3 -1 5M66 36l-4 4", fill="none", stroke="#3a3630", stroke_width="0.7"))
    s.add(path(blob(68, 72, 6, 4, 7, 0.4, rng), fill=MOSS[1], fill_opacity="0.7"))
    return s.render()


@asset("d-pit-trap", G, "dungeon", [1, 1], "Spiked pit", "Dół z kolcami", layer="terrain", tags=["trap", "pit", "spikes", "pułapka", "dół"])
def pit_trap(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    outer = rect_d(6, 6, 88, 88, 2)
    s.add(path(outer, fill=MORT, stroke=INK, stroke_width="1.2"))
    for (x, y, w, h) in ((7, 7, 86, 10), (7, 83, 86, 10), (7, 17, 10, 66), (83, 17, 10, 66)):
        s.add(ashlar(s, x + 0.4, y + 0.4, w - 0.8, h - 0.8, rng, base="#77726a", r=1, chip=0.5))
    # shaft walls (darker toward the bottom right), floor deep below with spikes
    s.add(path(P([(17, 17), (83, 17), (74, 26), (26, 26)]), fill="#3a3630"))
    s.add(path(P([(17, 17), (26, 26), (26, 74), (17, 83)]), fill="#2e2b27"))
    s.add(path(P([(83, 17), (83, 83), (74, 74), (74, 26)]), fill="#1e1c1a"))
    s.add(path(P([(17, 83), (83, 83), (74, 74), (26, 74)]), fill="#141210"))
    s.add(rect(26, 26, 48, 48, fill="#0c0b0a"))
    for i in range(4):
        for j in range(4):
            x, y = 32 + i * 12 + rng.uniform(-1, 1), 32 + j * 12 + rng.uniform(-1, 1)
            s.add(spike(x, y, 3.2, base="#3e3a36", tip="#a8a49a"))
    s.add(bone(44, 60, 14, 2, 30, color="#bfb59c"))
    s.add(rect(26, 26, 48, 48, fill=s.rg([(0, "#000", 0), (1, "#000", 0.55)], cx=0.5, cy=0.5, r=0.7)))
    # broken trapdoor planks hanging at the edge
    s.add(g(planks(s, 18, 17, 30, 9, 1, "#5e3e22", horizontal=True, joints=False, nails=True), transform="rotate(4 18 17)"))
    return s.render()


@asset("d-pressure-plate", G, "dungeon", [1, 1], "Pressure plate", "Płyta naciskowa", layer="terrain",
       tags=["trap", "plate", "pułapka", "płyta"])
def pressure_plate(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(path(rect_d(14, 14, 72, 72, 2), fill="#0c0b0a"))
    s.add(ashlar(s, 18, 18, 64, 64, rng, base="#77726a", r=2, chip=0))
    s.add(path(rect_d(18, 18, 64, 64, 2), fill="none", stroke="#000", stroke_width="2", stroke_opacity="0.6", transform="translate(-1 -1)"))
    # carved warning rune
    s.add(path("M50 34L62 50L50 66L38 50Z M50 40V60M42 50H58", fill="none", stroke="#3a3630", stroke_width="1.8", stroke_linejoin="round"))
    s.add(path("M50 34L62 50L50 66L38 50Z M50 40V60M42 50H58", fill="none", stroke="#c4bdae", stroke_width="0.6", stroke_opacity="0.5",
               transform="translate(0.8 0.8)"))
    s.add(speckle(s, 16, 16, 68, 68, 40, ["#3a3630", "#c4bdae"], rmin=0.3, rmax=0.8, op=0.4))
    return s.render()


@asset("d-sewer-grate", G, "dungeon", [1, 1], "Sewer grate", "Krata ściekowa", layer="terrain", tags=["grate", "sewer", "drain", "krata", "kanał"])
def sewer_grate(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    s.add(circle(50, 50, 44, fill=MORT, stroke=INK, stroke_width="1.2"))
    for i in range(10):
        a0, a1 = 2 * math.pi * i / 10 + 0.02, 2 * math.pi * (i + 1) / 10 - 0.02
        r0, r1 = 34, 43
        d = (f"M{f(50 + math.cos(a0) * r0)} {f(50 + math.sin(a0) * r0)}L{f(50 + math.cos(a0) * r1)} {f(50 + math.sin(a0) * r1)}"
             f"A{r1} {r1} 0 0 1 {f(50 + math.cos(a1) * r1)} {f(50 + math.sin(a1) * r1)}L{f(50 + math.cos(a1) * r0)} {f(50 + math.sin(a1) * r0)}"
             f"A{r0} {r0} 0 0 0 {f(50 + math.cos(a0) * r0)} {f(50 + math.sin(a0) * r0)}Z")
        am = (a0 + a1) / 2
        lit = -(math.cos(am) + math.sin(am)) * 0.7
        s.add(path(d, fill=vary("#7d786e", rng, l=0.05)))
        s.add(path(d, fill="#fff" if lit > 0 else "#000", fill_opacity=f2(abs(lit) * 0.2)))
    s.add(circle(50, 50, 34, fill="#050505"))
    s.add(circle(50, 50, 28, fill=s.rg([(0, "#2a4a3a"), (1, "#0a1410")], cx=0.55, cy=0.55, r=0.5)))
    s.add(ellipse(56, 58, 8, 2, fill="#9ac0a8", fill_opacity="0.35"))
    cl = s.clip(circle_d(50, 50, 33))
    bars = g([iron_bar(x, 14, x, 86, w=3.6) for x in range(26, 78, 8)] + [iron_bar(14, 50, 86, 50, w=4.2)], clip_path=cl)
    s.add(g(bars, transform="translate(1.6 2.2)", opacity="0.4"))
    s.add(bars)
    s.add(circle(50, 50, 33.5, fill="none", stroke=IRON, stroke_width="3"))
    s.add(circle(50, 50, 33.5, fill="none", stroke=IRON_L, stroke_width="0.7", stroke_opacity="0.6", transform="translate(-0.6 -0.6)"))
    s.add(path(blob(26, 72, 8, 4, 7, 0.4, rng), fill="#3a5a2a", fill_opacity="0.6"))
    return s.render()


@asset("d-rubble", G, "dungeon", [2, 2], "Rubble pile", "Sterta gruzu", tags=["rubble", "rocks", "debris", "gruz", "kamienie"])
def rubble(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    gd = blob(100, 104, 84, 74, 14, 0.2, rng)
    s.add(path(gd, fill="#3a352c", fill_opacity="0.35"))
    s.add(speckle(s, 16, 26, 168, 156, 260, ["#5a554c", "#2a2620", "#8a8478"], rmin=0.4, rmax=1.4, op=0.6, clip=s.clip(gd)))
    blocks = []
    for _ in range(16):
        a, rr = rng.uniform(0, 6.3), rng.uniform(0, 66)
        blocks.append((100 + math.cos(a) * rr, 104 + math.sin(a) * rr * 0.85, rng.uniform(9, 22)))
    blocks.sort(key=lambda b: b[1])
    for x, y, r in blocks:
        if rng.random() < 0.45:
            # cut block fragment
            w, h = r * 1.6, r * 1.1
            ang = rng.uniform(-40, 40)
            gp = g([path(rect_d(x - w / 2, y - h / 2, w, h, 1.5), fill="#000", fill_opacity="0.45", transform="translate(3 4)"),
                    ashlar(s, x - w / 2, y - h / 2, w, h, rng, base="#8a857a", chip=0.9)], transform=f"rotate({f(ang)} {f(x)} {f(y)})")
            s.add(gp)
        else:
            s.add(boulder(s, x, y, r * 0.8, r * 0.65, rng, base="#827d72", cracks=1, n=7, irr=0.3))
    s.add(pebbles(s, 20, 30, 160, 150, 30, rng, base="#7a7468"))
    s.add(g(planks(s, 120, 40, 60, 9, 1, "#5e3e22", horizontal=True, joints=False), transform="rotate(28 150 44)"))
    return s.render()


@asset("d-broken-pillar", G, "dungeon", [2, 1], "Fallen pillar", "Przewrócona kolumna", tags=["pillar", "column", "ruin", "kolumna", "ruina"])
def broken_pillar(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    # base stump still standing on the left
    s.add(path(rect_d(6, 22, 56, 56, 3), fill="#000", fill_opacity="0.45", transform="translate(3 4)"))
    s.add(path(rect_d(6, 22, 56, 56, 3), fill=MORT, stroke=INK, stroke_width="1"))
    s.add(ashlar(s, 7, 23, 54, 54, rng, base="#8a857a", chip=1))
    s.add(circle(34, 50, 21, fill=s.rg([(0, "#cfc9bb"), (0.6, "#a29c90"), (1, "#5e5a52")], cx=0.36, cy=0.34, r=0.72), stroke=INK, stroke_width="1"))
    brk = "".join(f"{'M' if k == 0 else 'L'}{f(34 + math.cos(a) * rr)} {f(50 + math.sin(a) * rr)}"
                  for k, (a, rr) in enumerate((2 * math.pi * k / 14, rng.uniform(8, 17)) for k in range(14))) + "Z"
    s.add(path(brk, fill="#6e6a60", stroke="#3a3630", stroke_width="0.7"))
    # fallen drums rolling to the right
    for x, y, L, ang in ((78, 52, 46, 8), (130, 58, 40, -6)):
        d = rect_d(x, y - 18, L, 36, 3)
        gp = g([path(d, fill="#000", fill_opacity="0.45", transform="translate(3 5)"),
                path(d, fill=s.lg([(0, "#dcd6c8"), (0.4, "#aaa496"), (1, "#5a564e")], 0, 0, 0, 1), stroke=INK, stroke_width="1"),
                path("".join(f"M{f(x + 2)} {f(y - 18 + k * 4.5)}H{f(x + L - 2)}" for k in range(1, 8)), stroke="#6a665c", stroke_width="0.6",
                     stroke_opacity="0.5"),
                ellipse(x + L, y, 6, 18, fill="#bdb7a8", stroke=INK, stroke_width="1"),
                ellipse(x + L, y, 3, 9, fill="none", stroke="#7a766c", stroke_width="0.6")], transform=f"rotate({ang} {x + L / 2} {y})")
        s.add(gp)
    s.add(pebbles(s, 60, 20, 130, 70, 14, rng, base="#8a8478"))
    s.add(path(blob(170, 76, 7, 4, 7, 0.4, rng), fill=MOSS[1], fill_opacity="0.7"))
    return s.render()


@asset("d-coffin", G, "dungeon", [1, 2], "Open coffin", "Otwarta trumna", tags=["coffin", "crypt", "skeleton", "trumna", "krypta"])
def coffin(seed):
    s = Svg(100, 200, seed)
    rng = s.rng
    shape = P([(32, 8), (68, 8), (86, 50), (74, 192), (26, 192), (14, 50)])
    inner = P([(35, 14), (65, 14), (80, 51), (69, 186), (31, 186), (20, 51)])
    s.add(shadow(shape, 4, 6, 0.5))
    s.add(path(shape, fill=s.lg([(0, "#7a5232"), (1, "#3e2614")], 0, 0, 1, 0), stroke=INK, stroke_width="1.4", stroke_linejoin="round"))
    s.add(grain(16, 10, 70, 180, rng, horizontal=False, color="#2a1a0e", op=0.4))
    s.add(path(inner, fill="#3a2a22"))
    s.add(path(inner, fill=s.lg([(0, "#5a1a1e"), (1, "#2a0a0e")], 0, 0, 1, 1), fill_opacity="0.9"))   # faded velvet lining
    s.add(path(inner, fill="none", stroke="#000", stroke_width="3", stroke_opacity="0.5", transform="translate(1 1)"))
    # skeleton
    s.add(skull(s, 50, 34, 10))
    rib = "".join(f"M50 {y}q{sx * 13} -1 {sx * 15} 7" for y in range(56, 84, 5) for sx in (-1, 1))
    s.add(path(rib, fill="none", stroke="#6e624a", stroke_width="2.4", stroke_linecap="round"))
    s.add(path(rib, fill="none", stroke="#e6dcc2", stroke_width="1.4", stroke_linecap="round"))
    s.add(path("".join(circle_d(50, 50 + k * 4.4, 1.6) for k in range(16)), fill="#e6dcc2", stroke="#6e624a", stroke_width="0.5"))
    for args in ((36, 72, 34, 2.6, 80), (64, 72, 34, 2.6, 100), (42, 140, 46, 3, 86), (58, 140, 46, 3, 94), (44, 104, 22, 2.4, 70), (56, 104, 22, 2.4, 110)):
        s.add(bone(*args, color="#e6dcc2"))
    s.add(path(blob(50, 112, 14, 9, 8, 0.2, rng), fill="#d8ceb4", stroke="#6e624a", stroke_width="0.6"))   # pelvis
    # lid leaning aside? -> cobweb across the lining
    web = "".join(f"M22 52L{f(22 + math.cos(a) * 26)} {f(52 + math.sin(a) * 26)}" for a in (-0.9, -0.5, -0.1, 0.3, 0.7))
    s.add(path(web, fill="none", stroke="#f0f0f0", stroke_width="0.35", stroke_opacity="0.6"))
    return s.render()


@asset("d-treasure-hoard", G, "dungeon", [2, 2], "Treasure hoard", "Skarbiec", tags=["treasure", "gold", "coins", "skarb", "złoto", "monety"])
def hoard(seed):
    s = Svg(200, 200, seed)
    rng = s.rng
    s.add(circle(100, 104, 96, fill=s.rg([(0, "#ffd86a", 0.35), (1, "#ffd86a", 0)], cx=0.5, cy=0.5, r=0.5)))
    s.add(path(blob(100, 110, 80, 62, 14, 0.15, rng), fill="#000", fill_opacity="0.35", transform="translate(3 5)"))
    s.add(path(blob(100, 110, 80, 62, 14, 0.15, rng), fill=s.rg([(0, "#ffe27a"), (0.6, "#d9a531"), (1, "#7a5410")], cx=0.42, cy=0.4, r=0.6)))
    s.add(coin_pile(s, 100, 112, 74, rng, n=260))
    # open chest at the back spilling coins
    cx, cy = 70, 58
    s.add(path(rect_d(cx - 30, cy - 20, 60, 40, 3), fill="#000", fill_opacity="0.45", transform="translate(3 4)"))
    s.add(path(rect_d(cx - 30, cy - 20, 60, 40, 3), fill="#5e3e22", stroke=INK, stroke_width="1.2"))
    s.add(path(rect_d(cx - 26, cy - 16, 52, 32, 2), fill="#2a1a0e"))
    s.add(coin_pile(s, cx, cy, 22, rng, n=40))
    s.add(rect(cx - 32, cy - 34, 64, 16, rx=4, fill=s.lg([(0, "#8a6040"), (1, "#4a2e18")], 0, 0, 0, 1), stroke=INK, stroke_width="1.1"))
    for bx in (cx - 20, cx + 14):
        s.add(metal_band(bx, cy - 34, 6, 54, horizontal=False))
    # goblet, crown, gems, sword hilt
    s.add(ellipse(140, 76, 16, 12, fill="#000", fill_opacity="0.4", transform="translate(2 3)"))
    crown = P([(124, 82), (126, 66), (132, 74), (140, 62), (148, 74), (154, 66), (156, 82)])
    s.add(path(crown, fill=gold_grad(s), stroke="#5a3a06", stroke_width="0.9"))
    for x, c in ((132, "#d02040"), (140, "#2a6ad8"), (148, "#1aa060")):
        s.add(circle(x, 77, 2.4, fill=c, stroke="#2a1a06", stroke_width="0.4"))
    for x, y, c in ((60, 130, "#2a6ad8"), (120, 140, "#d02040"), (150, 116, "#9a40d0"), (84, 156, "#1aa060"), (104, 100, "#d02040")):
        gem = P([(x, y - 6), (x + 6, y), (x, y + 6), (x - 6, y)])
        s.add(path(gem, fill="#000", fill_opacity="0.4", transform="translate(1 1.5)"))
        s.add(path(gem, fill=c, stroke=shade(c, -0.5), stroke_width="0.6"))
        s.add(path(P([(x, y - 6), (x - 6, y), (x, y)]), fill="#fff", fill_opacity="0.45"))
    s.add(g([path("M150 150L186 186", stroke="#3a3c44", stroke_width="6", stroke_linecap="round"),
             path("M150 150L186 186", stroke="#c4c8d2", stroke_width="3.6", stroke_linecap="round"),
             path("M140 158L158 140", stroke="#5a3a06", stroke_width="4", stroke_linecap="round"),
             path("M140 158L158 140", stroke=GOLD, stroke_width="2.4", stroke_linecap="round"),
             circle(142, 142, 3.4, fill=GOLD, stroke="#5a3a06", stroke_width="0.6")]))
    sp = "".join(f"M{f(x)} {f(y - 5)}l1.3 3.7 3.7 1.3 -3.7 1.3 -1.3 3.7 -1.3 -3.7 -3.7 -1.3 3.7 -1.3Z"
                 for x, y in ((50, 100), (118, 120), (160, 96), (96, 170), (78, 44)))
    s.add(path(sp, fill="#fff"))
    return s.render()


@asset("d-cobweb", G, "dungeon", [1, 1], "Cobweb (corner)", "Pajęczyna (narożnik)", tags=["web", "spider", "cobweb", "pajęczyna", "pająk"])
def cobweb(seed):
    s = Svg(100, 100, seed)
    rng = s.rng
    spokes = [math.radians(a) for a in (2, 14, 28, 44, 60, 75, 88)]
    lens = [rng.uniform(80, 96) for _ in spokes]
    d = "".join(f"M0 0L{f(math.cos(a) * L)} {f(math.sin(a) * L)}" for a, L in zip(spokes, lens))
    for r in range(12, 92, 9):
        pts = []
        for a, L in zip(spokes, lens):
            rr = min(r * rng.uniform(0.94, 1.04), L)
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
        d += "M" + "".join(f"{f(pts[i][0])} {f(pts[i][1])}" + ("Q" + f"{f((pts[i][0] + pts[i + 1][0]) / 2 * 0.9)} {f((pts[i][1] + pts[i + 1][1]) / 2 * 0.9)} " if i < len(pts) - 1 else "")
                           for i in range(len(pts)))
    s.add(path(d, fill="none", stroke="#000", stroke_opacity="0.3", stroke_width="0.9", transform="translate(1 1.4)"))
    s.add(path(d, fill="none", stroke="#f2f2f0", stroke_opacity="0.85", stroke_width="0.55"))
    # dew and a spider
    s.add(path("".join(circle_d(rng.uniform(10, 70), rng.uniform(10, 70), 0.7) for _ in range(10)), fill="#fff", fill_opacity="0.9"))
    sx, sy = 46, 40
    legs = "".join(f"M{sx} {sy}q{f(math.cos(a) * 4)} {f(math.sin(a) * 4 - 2)} {f(math.cos(a) * 7)} {f(math.sin(a) * 7)}"
                   for a in [math.radians(x) for x in (-150, -120, -60, -30, 30, 60, 120, 150)])
    s.add(path(legs, fill="none", stroke="#1a1410", stroke_width="0.8"))
    s.add(ellipse(sx, sy + 1.5, 3, 4, fill="#2a1e16"))
    s.add(circle(sx, sy - 2.4, 2, fill="#1a1410"))
    s.add(ellipse(sx - 0.8, sy + 0.5, 1, 1.4, fill="#7a2a1a"))
    return s.render()


@asset("d-puddle", G, "terrain", [2, 1], "Puddle", "Kałuża", tags=["water", "puddle", "wet", "woda", "kałuża"])
def puddle(seed):
    s = Svg(200, 100, seed)
    rng = s.rng
    pts = blob_pts(100, 50, 84, 36, 14, 0.18, rng)
    d = smooth(pts)
    s.add(path(smooth([(100 + (x - 100) * 1.08, 50 + (y - 50) * 1.12) for x, y in pts]), fill="#1a1612", fill_opacity="0.35"))
    s.add(water(s, d, 16, 14, 184, 86, rng, pal=("#1a2a2e", "#2a4448", "#4a6a6a", "#a8c8c4"), ripples=4, sparkle=10))
    for _ in range(2):
        x, y = rng.uniform(50, 150), rng.uniform(36, 64)
        s.add(circle(x, y, rng.uniform(4, 8), fill="none", stroke="#cfe4e0", stroke_width="0.6", stroke_opacity="0.45"))
    s.add(pebbles(s, 20, 20, 160, 60, 5, rng, base="#6a665e"))
    return s.render()


@asset("d-chained-skeleton", G, "dungeon", [1, 1], "Chained skeleton", "Skuty szkielet", tags=["skeleton", "chains", "prisoner", "szkielet", "łańcuchy"])
def chained_skeleton(seed):
    """Prisoner's remains slumped against the wall (top edge), wrists chained to wall rings."""
    s = Svg(100, 100, seed)
    rng = s.rng
    for x in (16, 84):
        s.add(rect(x - 4, 0, 8, 6, fill=IRON, stroke=IRON_D, stroke_width="0.7"))
        s.add(circle(x, 8, 3.4, fill="none", stroke=IRON_D, stroke_width="2"))
        s.add(circle(x, 8, 3.4, fill="none", stroke="#7a7c86", stroke_width="0.9"))
    s.add(chain([(16, 11), (24, 30), (32, 46)], link=3.6, w=1.1))
    s.add(chain([(84, 11), (78, 30), (68, 46)], link=3.6, w=1.1))
    s.add(path(blob(50, 58, 30, 26, 9, 0.3, rng), fill="#2a2018", fill_opacity="0.3"))
    s.add(skull(s, 50, 26, 9, ang=8))
    rib = "".join(f"M50 {y}q{sx * 11} -1 {sx * 13} 6" for y in range(40, 62, 5) for sx in (-1, 1))
    s.add(path(rib, fill="none", stroke="#6e624a", stroke_width="2.2", stroke_linecap="round"))
    s.add(path(rib, fill="none", stroke="#e6dcc2", stroke_width="1.3", stroke_linecap="round"))
    s.add(path("".join(circle_d(50, 36 + k * 4, 1.4) for k in range(10)), fill="#e6dcc2", stroke="#6e624a", stroke_width="0.5"))
    for args in ((38, 44, 20, 2.2, 60), (62, 44, 20, 2.2, 120), (40, 80, 30, 2.6, 30), (62, 82, 30, 2.6, 160), (24, 88, 18, 2, 10)):
        s.add(bone(*args, color="#e6dcc2"))
    for x, y in ((32, 46), (68, 46)):
        s.add(circle(x, y, 3.2, fill="none", stroke=IRON_D, stroke_width="2.4"))
        s.add(circle(x, y, 3.2, fill="none", stroke="#7a7c86", stroke_width="1"))
    s.add(path(blob(50, 72, 11, 7, 8, 0.2, rng), fill="#d8ceb4", stroke="#6e624a", stroke_width="0.6"))
    return s.render()


@asset("d-lever", G, "dungeon", [0.5, 0.5], "Wall lever", "Dźwignia", tags=["lever", "switch", "mechanism", "dźwignia", "mechanizm"])
def lever(seed):
    s = Svg(50, 50, seed)
    s.add(path(rect_d(8, 4, 34, 22, 2), fill="#000", fill_opacity="0.45", transform="translate(1.5 2)"))
    s.add(path(rect_d(8, 4, 34, 22, 2), fill=IRON, stroke=IRON_D, stroke_width="1"))
    s.add(path(rect_d(14, 8, 22, 14, 1), fill="#0e0e10"))
    s.add(rivets([(11, 7), (39, 7), (11, 23), (39, 23)], r=1))
    s.add(iron_bar(25, 15, 33, 40, w=3.6))
    s.add(circle(33.5, 41.5, 5, fill=s.rg([(0, "#d08a5a"), (1, "#5a2a12")], cx=0.38, cy=0.35, r=0.7), stroke=INK, stroke_width="0.8"))
    s.add(circle(25, 15, 2.6, fill="#5a5c66", stroke=IRON_D, stroke_width="0.7"))
    return s.render()
