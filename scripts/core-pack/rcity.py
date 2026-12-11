"""City Rooftops group (r- ids): chainable terraced roofs, a block corner and landmark roofs for towns and cities.

Terrace grid contract (r-terrace-*, 2x3 cells; r-terrace-corner 3x3):
- the house fills the whole width (x 0..200); eaves at y = 6 (back) and y = 294 (front, the street side), ridge on y = 150
  (r-terrace-gable has its ridge on x = 100 and gables at the front and back instead);
- each side edge carries HALF of a stone party wall (x 0..5 and 195..200), so pieces placed side by side meet in one
  10-unit firewall and chain in any order; nothing is drawn past the side edges;
- the corner continues a row arriving from the left (eaves y 6 / 294, ridge y 150) and turns it down the right-hand
  street (eaves x 6 / 294, ridge x 150), so a terrace rotated 90 degrees continues it below.
Same conventions as the other packs: top-down, 100 units per cell, light from the top-left, stacked-copy shadows.
"""
import math

from lib import (INK, P, Svg, blob, circle, circle_d, ellipse, f, f2, g, line, mix, path, rect, rect_d, shade, shadow, smooth, speckle,
                 vary)
from reg import asset
from rlib import (ADOBE, COPPER, LEAD, LEAD_D, PLASTER, SLATE, bargeboard, building_shadow, chimney_brick, chimney_stone, clay_tiles,
                  coping_strip, copper, cross_finial, deck_tiles, dome, dormer, eave_line, finial, finial_gold, glazed_tiles, gutter, hatch_open,
                  hip, ivy, jar, laundry, lead_roll, light_of, moss, pigeon, poly_roof, pot_plant, pyramid, ridge_tiles, roof_face, shakes,
                  shingle_patch, skylight, slate, smoke, soft_line, thatch, thatch_ridge, valley, weathervane, parapet_ring)

G = "city"
TILE = "#b5532d"
TILE_OLD = "#93492f"
SHAKE = "#8a6a4a"
THATCH = "#bf9650"


class L(list):
    """A list whose append takes several parts at once."""

    def append(self, *items):
        self.extend(i for i in items if i)


def tags(*extra):
    return ["city", "town", "roof", "building", "miasto", "dach", "budynek", *extra]


def clipbox(s, x, y, w, h):
    return s.clip(rect_d(x, y, w, h))


# ============================================================== chainable terrace


def terrace_base(s, mat, ridge="tile", ridge_base="#9a3f1e", eave_col="#2a0c04"):
    """Two planes (N lit, S shaded), ridge, eaves, front gutter. Returns the list of parts (no firewalls)."""
    Y0, Y1, RY = 6, 294, 150
    parts = L([shadow(rect_d(0, Y0, 200, Y1 - Y0), 0, 12, 0.45, soft=4)])
    parts.append(roof_face(s, [(0, Y0), (200, Y0), (200, RY), (0, RY)], "N", (0, Y0), mat, light=0.07))
    parts.append(roof_face(s, [(0, RY), (200, RY), (200, Y1), (0, Y1)], "S", (200, Y1), mat, light=-0.16))
    parts.append(eave_line((0, Y0), (200, Y0), 2, eave_col))
    parts.append(eave_line((0, Y1), (200, Y1), 2, eave_col))
    return parts


def terrace_ridge(s, kind, base):
    if kind == "tile":
        return ridge_tiles(s, (-4, 150), (204, 150), 11, base)
    if kind == "lead":
        return lead_roll(s, (-4, 150), (204, 150), 7)
    return thatch_ridge(s, (-12, 150), (212, 150), 22, base)


def firewalls(s, y0=0, y1=300):
    return g([coping_strip(s, 0, y0, 5, y1 - y0), coping_strip(s, 195, y0, 5, y1 - y0, cast=False)])


def finish_terrace(s, parts):
    s.add(g(parts, clip_path=clipbox(s, 0, -40, 200, 380)))
    return s.render()


@asset("r-terrace-tiles", G, "structures", [2, 3], "Terraced house (clay tiles)", "Dom szeregowy (dachówka)",
       tags=tags("terrace", "row house", "tiles", "chainable", "szeregowiec", "dachówka", "kamienica"))
def terrace_tiles(seed):
    s = Svg(200, 300, seed)
    parts = terrace_base(s, clay_tiles(TILE))
    parts.append(gutter(s, (0, 294), (200, 294)))
    parts.append(skylight(s, 40, 196, 22, 26))
    parts.append(terrace_ridge(s, "tile", "#9a3f1e"))
    parts.append(chimney_brick(s, 150, 150, 38, 24, pots=3))
    parts.append(smoke(s, 160, 142, 5, 28))
    parts.append(pigeon(s, 64, 149, 8))
    parts.append(firewalls(s))
    return finish_terrace(s, parts)


@asset("r-terrace-tiles-old", G, "structures", [2, 3], "Old terraced house (mossy tiles)", "Stary szeregowiec (omszała dachówka)",
       tags=tags("terrace", "row house", "tiles", "old", "moss", "slum", "chainable", "szeregowiec", "dachówka", "stary", "mech", "slumsy"))
def terrace_tiles_old(seed):
    s = Svg(200, 300, seed)
    rng = s.rng
    parts = terrace_base(s, clay_tiles(TILE_OLD))
    parts.append(moss(s, [(8, 160), (192, 160), (192, 288), (8, 288)], 9))
    parts.append(moss(s, [(8, 12), (192, 12), (192, 140), (8, 140)], 3))
    for _ in range(7):  # slipped / missing tiles
        x, y = rng.uniform(20, 180), rng.uniform(165, 280)
        parts.append(path(rect_d(x, y, 10, 11, 1), fill="#2a1208", fill_opacity="0.75", transform=f"rotate({rng.uniform(-14, 14):.0f} {x:.0f} {y:.0f})"))
    # a patch of newer, brighter tiles and a plank nailed over a hole
    parts.append(roof_face(s, [(104, 40), (148, 40), (148, 92), (104, 92)], "N", (0, 6), clay_tiles("#c8683a"), light=0.07))
    parts.append(g([rect(30, 214, 46, 9, fill="#000", fill_opacity="0.35", transform="translate(2 3)"),
                    rect(30, 214, 46, 9, fill="#7a6a58", stroke=INK, stroke_width="0.8"),
                    circle(33, 218.5, 0.9, fill="#222"), circle(73, 218.5, 0.9, fill="#222")], transform="rotate(-8 53 218)"))
    parts.append(terrace_ridge(s, "tile", "#7d3a22"))
    parts.append(chimney_stone(s, 46, 150, 32, 36, flues=1))
    parts.append(smoke(s, 56, 140, 4, 22))
    parts.append(pigeon(s, 112, 151, 176, "#a0a3a8"), pigeon(s, 130, 148, 10), pigeon(s, 168, 60, 120, "#7d8086"))
    parts.append(firewalls(s))
    return finish_terrace(s, parts)


@asset("r-terrace-slate", G, "structures", [2, 3], "Terraced house (slate, dormers)", "Dom szeregowy (łupek, lukarny)",
       tags=tags("terrace", "row house", "slate", "dormer", "chainable", "szeregowiec", "łupek", "lukarna", "kamienica"))
def terrace_slate(seed):
    s = Svg(200, 300, seed)
    mat = slate(SLATE)
    parts = terrace_base(s, mat, eave_col="#15181c")
    parts.append(gutter(s, (0, 294), (200, 294)))
    for cx in (55, 145):
        parts.append(dormer(s, cx, 292, 222, 24, slate("#66707a", ch=6, wmin=5, wmax=8), ridge="lead"))
    parts.append(skylight(s, 120, 66, 20, 24, frame="#2e2a26"))
    parts.append(terrace_ridge(s, "lead", None))
    parts.append(chimney_brick(s, 38, 150, 46, 22, pots=4))
    parts.append(smoke(s, 50, 142, 5, 30))
    parts.append(firewalls(s))
    return finish_terrace(s, parts)


@asset("r-terrace-shingle", G, "structures", [2, 3], "Terraced house (wood shingles)", "Dom szeregowy (gont)",
       tags=tags("terrace", "row house", "shingle", "wood", "chainable", "szeregowiec", "gont", "drewno"))
def terrace_shingle(seed):
    s = Svg(200, 300, seed)
    parts = terrace_base(s, shakes(SHAKE), eave_col="#1f140a")
    parts.append(shingle_patch(s, 120, 30, 40, 30, SHAKE))
    parts.append(shingle_patch(s, 26, 230, 36, 26, SHAKE))
    parts.append(dormer(s, 100, 294, 226, 28, shakes("#90704f"), ridge_base="#5a4636"))
    parts.append(skylight(s, 32, 70, 22, 24))
    parts.append(terrace_ridge(s, "tile", "#5a4636"))
    parts.append(chimney_brick(s, 160, 150, 30, 22, pots=2))
    parts.append(smoke(s, 170, 142, 4, 24))
    parts.append(firewalls(s))
    return finish_terrace(s, parts)


@asset("r-terrace-thatch", G, "structures", [2, 3], "Terraced cottage (thatch)", "Chata szeregowa (strzecha)",
       tags=tags("terrace", "row house", "thatch", "poor", "village", "chainable", "szeregowiec", "strzecha", "biedota", "wieś"))
def terrace_thatch(seed):
    s = Svg(200, 300, seed)
    parts = terrace_base(s, thatch(THATCH), eave_col="#3a2a10")
    parts.append(moss(s, [(8, 170), (192, 170), (192, 288), (8, 288)], 6))
    parts.append(terrace_ridge(s, "thatch", "#b08a44"))
    parts.append(chimney_stone(s, 150, 150, 30, 34, flues=1))
    parts.append(smoke(s, 160, 140, 5, 30))
    parts.append(ivy(s, [(8, 296), (16, 270), (30, 250), (36, 236)], 34, 7))
    parts.append(firewalls(s))
    return finish_terrace(s, parts)


@asset("r-terrace-gable", G, "structures", [2, 3], "Gable-front townhouse (with hoist)", "Kamienica szczytowa (z żurawiem)",
       tags=tags("terrace", "row house", "gable", "hoist", "merchant", "canal", "chainable", "szeregowiec", "szczyt", "żuraw", "kupiec"))
def terrace_gable(seed):
    s = Svg(200, 300, seed)
    Y0, Y1, RX = 6, 294, 100
    mat = clay_tiles("#a24a2c")
    parts = L([shadow(rect_d(0, Y0, 200, Y1 - Y0), 0, 12, 0.45, soft=4)])
    parts.append(roof_face(s, [(0, Y0), (RX, Y0), (RX, Y1), (0, Y1)], "W", (0, Y0), mat, light=0.1))
    parts.append(roof_face(s, [(RX, Y0), (200, Y0), (200, Y1), (RX, Y1)], "E", (200, Y0), mat, light=-0.22))
    # lead valley gutters against both party walls
    parts.append(valley(s, (6, Y0), (6, Y1)))
    parts.append(valley(s, (194, Y0), (194, Y1)))
    parts.append(bargeboard((0, Y0), (200, Y0), 5), bargeboard((0, Y1), (200, Y1), 5))
    parts.append(skylight(s, 130, 80, 22, 26))
    parts.append(dormer_side(s, 64, 200, 22))
    parts.append(ridge_tiles(s, (RX, Y0 - 3), (RX, Y1 + 3), 11, "#7d3a22"))
    parts.append(finial(s, RX, Y0 - 2), finial(s, RX, Y1 + 2))
    # hoist beam sticking out of the front gable, pulley and rope with a hanging bale
    parts.append(rect(RX - 4, Y1 - 6, 8, 26, fill="#000", fill_opacity="0.35", transform="translate(4 6)"))
    parts.append(rect(RX - 4, Y1 - 6, 8, 26, rx=1, fill="#6e4726", stroke=INK, stroke_width="1"))
    parts.append(line(RX - 2.5, Y1 - 4, RX - 2.5, Y1 + 18, stroke="#c49058", stroke_opacity="0.45", stroke_width="0.8"))
    parts.append(circle(RX, Y1 + 15, 3.6, fill="#3b3b42", stroke="#111", stroke_width="0.8"))
    parts.append(rect(RX - 7, Y1 + 21, 14, 10, rx=1.5, fill="#000", fill_opacity="0.35", transform="translate(4 5)"))
    parts.append(rect(RX - 7, Y1 + 21, 14, 10, rx=1.5, fill="#c8b48a", stroke="#5a4a2a", stroke_width="0.8"))
    parts.append(path(f"M{RX - 7} {Y1 + 26}h14M{RX} {Y1 + 21}v10", stroke="#8a7650", stroke_width="0.8"))
    parts.append(chimney_brick(s, 40, 64, 24, 30, pots=2))
    parts.append(smoke(s, 48, 56, 4, 24))
    parts.append(pigeon(s, RX + 1, 180, 92, "#a0a3a8"))
    parts.append(firewalls(s))
    return finish_terrace(s, parts)


def dormer_side(s, cx, cy, hw, mat=None):
    """Small dormer on the west plane of a north-south ridge (front faces west)."""
    mat = mat or clay_tiles("#b05a34")
    x_f, x_t = cx - 30, cx + 12
    y0, y1 = cy - hw, cy + hw
    xv = x_t - hw
    N = [(x_f, y0), (xv, y0), (x_t, cy), (x_f, cy)]
    S_ = [(x_f, y1), (xv, y1), (x_t, cy), (x_f, cy)]
    parts = L([shadow(P([(x_f, y0), (xv, y0), (x_t, cy), (xv, y1), (x_f, y1)]), 7, 9, 0.55, soft=3),
             rect(x_f - 4, y0 + 3, 4, 2 * hw - 6, fill="#2a1c10"),
             rect(x_f - 3.2, y0 + 6, 2.4, 2 * hw - 12, fill=s.lg([(0, "#a8c4cc"), (1, "#45606a")], 0, 0, 0, 1)),
             roof_face(s, N, "N", (x_f, y0), mat, light=0.1), roof_face(s, S_, "S", (x_t, y1), mat, light=-0.32),
             valley(s, (xv, y0), (x_t, cy)), valley(s, (xv, y1), (x_t, cy)),
             bargeboard((x_f, y0), (x_f, y1), 3.5), ridge_tiles(s, (x_f - 1.5, cy), (x_t, cy), 7, "#7d3a22")])
    return g(parts)


@asset("r-terrace-ruined", G, "structures", [2, 3], "Terraced house (caved-in roof)", "Dom szeregowy (zapadnięty dach)",
       tags=tags("terrace", "row house", "ruin", "ruined", "broken", "abandoned", "chainable", "szeregowiec", "ruina", "zawalony", "opuszczony"))
def terrace_ruined(seed):
    s = Svg(200, 300, seed)
    rng = s.rng
    parts = terrace_base(s, shakes("#7a6650"), eave_col="#1f140a")
    hole = [(36, 96), (70, 78), (98, 104), (126, 86), (168, 112), (176, 160), (160, 214), (128, 236), (96, 226), (62, 244), (40, 206),
            (28, 152)]
    hole = [(x + rng.uniform(-3, 3), y + rng.uniform(-3, 3)) for x, y in hole]
    hd = smooth(hole, t=0.6)
    hc = s.clip(hd)
    inside = [rect(0, 0, 200, 300, fill="#3a2a1c")]
    # attic floor boards seen through the hole, dust, fallen shingles and rubble
    from lib import planks
    inside.append(planks(s, 20, 70, 170, 190, 12, "#6a5038", horizontal=False, nails=True, knots=False))
    inside.append(rect(0, 0, 200, 300, fill=s.rg([(0, "#000", 0.0), (0.7, "#000", 0.35), (1, "#000", 0.6)], cx=0.5, cy=0.55, r=0.6)))
    deb = []
    for _ in range(46):
        x, y = rng.uniform(40, 170), rng.uniform(100, 230)
        w, h = rng.uniform(5, 10), rng.uniform(4, 9)
        deb.append(f'<path d="{rect_d(-w / 2, -h / 2, w, h, 0.6)}" transform="translate({f(x)} {f(y)}) rotate({rng.uniform(0, 180):.0f})" '
                   f'fill="{vary("#8a6a4a", rng, l=0.08)}" stroke="#1f140a" stroke-width="0.4"/>')
    inside.append(g(deb))
    inside.append(speckle(s, 30, 80, 150, 170, 220, ["#b8a888", "#2a1c10", "#8a7a60"], 0.4, 1.4, 0.6))
    # rafters (some snapped), the ridge beam and a purlin
    from klib import beam
    for x in (24, 58, 92, 126, 160):
        if x == 92:
            inside.append(beam(s, x, 150, x + 10, 186, 7, rng, base="#5a4028"))
            inside.append(beam(s, x - 6, 196, x + 4, 262, 7, rng, base="#5a4028"))
        else:
            inside.append(beam(s, x, 40, x, 260, 7, rng, base="#6a4a2e"))
    inside.append(beam(s, 0, 150, 200, 150, 10, rng, base="#5a3e26"))
    inside.append(beam(s, 0, 214, 200, 214, 6, rng, base="#6a4a2e"))
    inside.append(beam(s, 0, 92, 200, 92, 6, rng, base="#6a4a2e"))
    parts.append(g(inside, clip_path=hc))
    # broken edge: ragged dark rim and splintered shingle ends
    parts.append(path(hd, fill="none", stroke="#140c06", stroke_width="3.2"))
    sh = []
    for i in range(len(hole)):
        (ax, ay), (bx, by) = hole[i], hole[(i + 1) % len(hole)]
        for t in (0.2, 0.5, 0.8):
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            sh.append(f'<path d="{rect_d(-3, -2.5, 6, 5, 0.4)}" transform="translate({f(x)} {f(y)}) rotate({rng.uniform(-30, 30):.0f})" '
                      f'fill="{vary("#8a7058", rng)}" stroke="#1f140a" stroke-width="0.4"/>')
    parts.append(g(sh))
    parts.append(moss(s, [(8, 240), (192, 240), (192, 288), (8, 288)], 4))
    # ridge survives only at the ends
    parts.append(g([ridge_tiles(s, (-4, 150), (34, 150), 11, "#5a4636"), ridge_tiles(s, (172, 150), (204, 150), 11, "#5a4636")]))
    parts.append(firewalls(s))
    return finish_terrace(s, parts)


@asset("r-terrace-corner", G, "structures", [3, 3], "Corner house (terrace corner)", "Dom narożny (narożnik pierzei)",
       tags=tags("terrace", "corner", "row house", "tiles", "chainable", "narożnik", "szeregowiec", "dachówka", "kamienica"))
def terrace_corner(seed):
    s = Svg(300, 300, seed)
    mat = clay_tiles("#ad5030")
    C = (150, 150)
    out = P([(0, 6), (294, 6), (294, 300), (6, 300), (6, 294), (0, 294)])
    parts = L([shadow(out, 0, 12, 0.45, soft=4)])
    parts.append(roof_face(s, [(0, 6), (294, 6), C, (0, 150)], "N", (0, 6), mat, light=0.07))
    parts.append(roof_face(s, [(294, 6), (294, 300), (150, 300), C], "E", (294, 6), mat, light=-0.24))
    parts.append(roof_face(s, [(0, 150), C, (6, 294), (0, 294)], "S", (0, 294), mat, light=-0.16))
    parts.append(roof_face(s, [C, (150, 300), (6, 300), (6, 294)], "W", (6, 300), mat, light=0.1))
    parts.append(valley(s, C, (6, 294)))
    parts.append(hip(s, (294, 6), C, "tile", "#8a3a1e"))
    parts.append(eave_line((0, 6), (294, 6)), eave_line((294, 6), (294, 300)))
    parts.append(gutter(s, (294, 6), (294, 300)))
    parts.append(dormer(s, 70, 8, 80, 22, clay_tiles("#b85c36")))
    parts.append(skylight(s, 200, 200, 22, 24))
    parts.append(ridge_tiles(s, (-4, 150), (155, 150), 11, "#8a3a1e"))
    parts.append(ridge_tiles(s, (150, 145), (150, 304), 11, "#8a3a1e"))
    parts.append(finial(s, 150, 150, 4.5))
    parts.append(chimney_brick(s, 230, 70, 26, 30, pots=2))
    parts.append(smoke(s, 238, 62, 5, 28))
    parts.append(pigeon(s, 92, 149, 4), pigeon(s, 151, 236, 96, "#a0a3a8"))
    parts.append(coping_strip(s, 0, 0, 5, 300))
    parts.append(coping_strip(s, 5, 295, 295, 5, vertical=False, cast=False))
    s.add(g(parts, clip_path=clipbox(s, 0, -40, 340, 340)))
    return s.render()


# ============================================================== landmarks


@asset("r-guildhall", G, "structures", [4, 3], "Guildhall (hipped slate, cupola)", "Ratusz cechowy (łupek, latarnia)",
       tags=tags("guildhall", "town hall", "hall", "slate", "cupola", "weathervane", "ratusz", "cech", "łupek", "latarnia", "wiatrowskaz"))
def guildhall(seed):
    s = Svg(400, 300, seed)
    x0, y0, x1, y1 = 12, 14, 388, 286
    parts = L([building_shadow(s, rect_d(x0, y0, x1 - x0, y1 - y0))])
    mat = slate("#56606b")
    parts.append(pyramid(s, 200, 150, (x1 - x0) / 2, (y1 - y0) / 2, mat, kind="lead"))
    parts.append(gutter(s, (x0, y1), (x1, y1)), gutter(s, (x0, y0), (x1, y0)))
    dm = slate("#5e6873", ch=6, wmin=5, wmax=8)
    for cx in (130, 270):
        parts.append(dormer(s, cx, y1 - 2, y1 - 62, 20, dm, ridge="lead"))
    parts.append(dormer(s, 200, y0 + 2, y0 + 58, 20, dm, ridge="lead"))
    parts.append(chimney_stone(s, 96, 96, 30, 26, flues=1), chimney_stone(s, 304, 204, 30, 26, flues=1))
    parts.append(smoke(s, 106, 88, 4, 26))
    # louvred lantern (cupola) with a copper pyramid cap and a gilded weathervane
    cx, cy, cr = 200, 150, 30
    parts.append(shadow(rect_d(cx - cr, cy - cr, 2 * cr, 2 * cr), 12, 15, 0.5, soft=4))
    parts.append(rect(cx - cr - 5, cy - cr - 5, 2 * cr + 10, 2 * cr + 10, rx=2, fill=s.lg([(0, "#e2dac8"), (1, "#a39a86")], 0, 0, 1, 1),
                      stroke="#3a342c", stroke_width="1.2"))
    parts.append(rect(cx - cr - 2, cy - cr - 2, 2 * cr + 4, 2 * cr + 4, fill="none", stroke="#6a6252", stroke_width="0.8"))
    parts.append(pyramid(s, cx, cy, cr, cr, copper(COPPER, seam=6), kind="lead"))
    parts.append(weathervane(s, cx, cy, 22))
    parts.append(finial_gold(s, cx, cy, 3.6))
    parts.append(pigeon(s, 158, 150, 4), pigeon(s, 244, 152, 180, "#a0a3a8"))
    s.add(g(parts))
    return s.render()


@asset("r-courtyard-house", G, "structures", [5, 5], "Courtyard house (four wings)", "Dom z dziedzińcem (cztery skrzydła)",
       tags=tags("courtyard", "merchant", "palazzo", "manor", "inn", "tiles", "well", "dziedziniec", "kupiec", "dwór", "zajazd", "studnia"))
def courtyard_house(seed):
    s = Svg(500, 500, seed)
    rng = s.rng
    o0, o1, r0, r1, i0, i1 = 10, 490, 85, 415, 160, 340
    parts = L()
    # courtyard: cobbles, a well, a tree, barrels and a cart, roof shadows from the north and west wings
    from klib import cobbles, small_barrel, small_crate, sack
    from clib import canopy
    parts.append(cobbles(s, i0, i0, i1 - i0, i1 - i0, rng, base="#8a8478", size=11))
    parts.append(path(f"M{i0} {i0}H{i1}v22H{i0 + 22}V{i1}h-22Z", fill="#0b0805", fill_opacity="0.38"))
    parts.append(path(f"M{i0} {i0}H{i1}v10H{i0 + 10}V{i1}h-10Z", fill="#0b0805", fill_opacity="0.2"))
    wx, wy = 250, 250
    parts.append(circle(wx + 4, wy + 6, 24, fill="#000", fill_opacity="0.35"))
    parts.append(circle(wx, wy, 23, fill=s.rg([(0, "#bdb6a6"), (1, "#7a746a")], cx=0.35, cy=0.35), stroke="#2a2620", stroke_width="1.2"))
    ring = "".join(f"M{f(wx + math.cos(a) * 15)} {f(wy + math.sin(a) * 15)}L{f(wx + math.cos(a) * 23)} {f(wy + math.sin(a) * 23)}"
                   for a in [k * math.pi / 7 for k in range(14)])
    parts.append(path(ring, stroke="#4a443a", stroke_width="0.9"))
    parts.append(circle(wx, wy, 15, fill=s.rg([(0, "#0c1a20"), (1, "#22404a")], cx=0.6, cy=0.6), stroke="#2a2620", stroke_width="1"))
    parts.append(rect(wx - 26, wy - 2.5, 52, 5, fill="#000", fill_opacity="0.3", transform="translate(3 4)"))
    parts.append(rect(wx - 26, wy - 2.5, 52, 5, rx=1, fill="#6e4726", stroke=INK, stroke_width="0.9"))
    parts.append(circle(wx, wy, 4.5, fill="#4a3a2a", stroke=INK, stroke_width="0.8"))
    parts.append(canopy(s, 300, 205, 34, rng))
    for bx, by in ((184, 312), (202, 318), (190, 296)):
        parts.append(g([small_barrel(s, 0, 0, 8.5, rng)], transform=f"translate({bx} {by})"))
    parts.append(small_crate(s, 300, 300, 22, 20, rng), small_crate(s, 312, 280, 18, 16, rng))
    parts.append(sack(s, 214, 300, 7, 5, rng, 0.4), sack(s, 222, 312, 7, 5, rng, -0.3))
    parts.append(building_shadow(s, P([(o0, o0), (o1, o0), (o1, o1), (o0, o1)]) + P([(i0, i0), (i0, i1), (i1, i1), (i1, i0)])))
    mat = clay_tiles("#b25a32")
    faces = [([(o0, o0), (o1, o0), (r1, r0), (r0, r0)], "N", (o0, o0), 0.07),
             ([(o0, o1), (o1, o1), (r1, r1), (r0, r1)], "S", (o1, o1), -0.16),
             ([(o0, o0), (r0, r0), (r0, r1), (o0, o1)], "W", (o0, o0), 0.1),
             ([(o1, o0), (r1, r0), (r1, r1), (o1, o1)], "E", (o1, o0), -0.24),
             ([(r0, r0), (r1, r0), (i1, i0), (i0, i0)], "S", (i1, i0), -0.16),
             ([(r0, r1), (r1, r1), (i1, i1), (i0, i1)], "N", (i0, i1), 0.07),
             ([(r0, r0), (i0, i0), (i0, i1), (r0, r1)], "E", (i0, i0), -0.24),
             ([(r1, r0), (i1, i0), (i1, i1), (r1, r1)], "W", (i1, i0), 0.1)]
    for poly, ev, org, lt in faces:
        parts.append(roof_face(s, poly, ev, org, mat, light=lt))
    for a, b in (((o0, o0), (r0, r0)), ((o1, o0), (r1, r0)), ((o0, o1), (r0, r1)), ((o1, o1), (r1, r1))):
        parts.append(hip(s, a, b, "tile", "#8a3a1e"))
    for a, b in (((i0, i0), (r0, r0)), ((i1, i0), (r1, r0)), ((i0, i1), (r0, r1)), ((i1, i1), (r1, r1))):
        parts.append(valley(s, a, b))
    parts.append(path(P([(o0, o0), (o1, o0), (o1, o1), (o0, o1)]), fill="none", stroke="#2a0c04", stroke_width="2"))
    parts.append(path(P([(i0, i0), (i1, i0), (i1, i1), (i0, i1)]), fill="none", stroke="#2a0c04", stroke_width="2"))
    parts.append(gutter(s, (i0, i1), (i1, i1)), gutter(s, (i1, i0), (i1, i1)))
    for a, b in (((r0 - 4, r0), (r1 + 4, r0)), ((r0 - 4, r1), (r1 + 4, r1)), ((r0, r0), (r0, r1)), ((r1, r0), (r1, r1))):
        parts.append(ridge_tiles(s, a, b, 11, "#8a3a1e"))
    for c in ((r0, r0), (r1, r0), (r0, r1), (r1, r1)):
        parts.append(finial(s, *c, 4.5))
    parts.append(dormer(s, 170, o1 - 2, o1 - 56, 20, clay_tiles("#b85c36")))
    parts.append(dormer(s, 330, o1 - 2, o1 - 56, 20, clay_tiles("#b85c36")))
    parts.append(chimney_brick(s, 250, r0, 40, 24, pots=3), chimney_brick(s, r0, 330, 24, 34, pots=2), chimney_brick(s, r1, 180, 24, 30, pots=2))
    parts.append(smoke(s, 260, r0 - 8, 5, 30), smoke(s, r1 + 6, 172, 4, 24))
    parts.append(skylight(s, 400, 300, 22, 24), skylight(s, 300, 30, 22, 24))
    parts.append(ivy(s, [(o0 + 2, 300), (o0 + 8, 360), (o0 + 24, 420), (o0 + 30, 470)], 60, 9))
    parts.append(pigeon(s, 180, r0 - 1, 6), pigeon(s, r1 + 1, 300, 92, "#a0a3a8"), pigeon(s, 360, r1, 186))
    s.add(g(parts))
    return s.render()


@asset("r-chapel", G, "structures", [3, 6], "Chapel (cross plan, spire)", "Kaplica (na planie krzyża, iglica)",
       tags=tags("chapel", "church", "temple", "shrine", "spire", "bell tower", "slate", "kaplica", "kościół", "świątynia", "iglica", "dzwonnica"))
def chapel(seed):
    s = Svg(300, 600, seed)
    parts = L()
    nx0, nx1, ny0, ny1, NX = 70, 230, 140, 470, 150
    tx0, tx1, ty0, ty1, TY = 20, 280, 265, 425, 345
    AR = 80
    outline = P([(nx0, ny0), (nx1, ny0), (nx1, ty0), (tx1, ty0), (tx1, ty1), (nx1, ty1), (nx1, ny1), (nx0, ny1), (nx0, ty1), (tx0, ty1),
                 (tx0, ty0), (nx0, ty0)]) + circle_d(NX, ny1, AR)
    parts.append(building_shadow(s, outline))
    # buttresses along the nave and apse
    but = []
    for y in (185, 235, 450):
        but += [rect_d(nx0 - 11, y - 6, 12, 12, 1), rect_d(nx1 - 1, y - 6, 12, 12, 1)]
    for a in (30, 75, 105, 150):
        bx, by = NX + math.cos(math.radians(a)) * (AR + 5), ny1 + math.sin(math.radians(a)) * (AR + 5)
        but.append(rect_d(bx - 6, by - 6, 12, 12, 1))
    parts.append(path("".join(but), fill="#000", fill_opacity="0.35", transform="translate(4 5)"))
    parts.append(path("".join(but), fill="#a59f92", stroke="#3a352c", stroke_width="1"))
    mat = slate("#4f5863")
    parts.append(poly_roof(s, NX, ny1, AR, 12, slate("#4f5863", ch=7, wmin=6, wmax=9), a0=0, kind="lead", arc=(0, 180), outline=False))
    parts.append(path(f"M{nx0} {ny1}A{AR} {AR} 0 0 0 {nx1} {ny1}", fill="none", stroke="#14100c", stroke_width="1.6"))
    for poly, ev, org, lt in (([(nx0, ny0), (NX, ny0), (NX, TY), (nx0, ty0)], "W", (nx0, ny0), 0.1),
                              ([(nx0, ty1), (NX, TY), (NX, ny1), (nx0, ny1)], "W", (nx0, ny1), 0.1),
                              ([(nx1, ny0), (NX, ny0), (NX, TY), (nx1, ty0)], "E", (nx1, ny0), -0.24),
                              ([(nx1, ty1), (NX, TY), (NX, ny1), (nx1, ny1)], "E", (nx1, ny1), -0.24),
                              ([(tx0, ty0), (nx0, ty0), (NX, TY), (tx0, TY)], "N", (tx0, ty0), 0.07),
                              ([(tx0, ty1), (nx0, ty1), (NX, TY), (tx0, TY)], "S", (tx0, ty1), -0.16),
                              ([(nx1, ty0), (tx1, ty0), (tx1, TY), (NX, TY)], "N", (tx1, ty0), 0.07),
                              ([(nx1, ty1), (tx1, ty1), (tx1, TY), (NX, TY)], "S", (tx1, ty1), -0.16)):
        parts.append(roof_face(s, poly, ev, org, mat, light=lt))
    for c in ((nx0, ty0), (nx1, ty0), (nx0, ty1), (nx1, ty1)):
        parts.append(valley(s, c, (NX, TY)))
    parts.append(path(f"M{nx0} {ny0}V{ty0}H{tx0}V{ty1}H{nx0}V{ny1}M{nx1} {ny0}V{ty0}H{tx1}V{ty1}H{nx1}V{ny1}", fill="none", stroke="#14100c",
                      stroke_width="1.8"))
    # stone gable copings on the transept ends
    parts.append(coping_strip(s, tx0 - 4, ty0 - 2, 8, ty1 - ty0 + 4), coping_strip(s, tx1 - 4, ty0 - 2, 8, ty1 - ty0 + 4))
    parts.append(lead_roll(s, (NX, ny0), (NX, ny1), 7), lead_roll(s, (tx0, TY), (tx1, TY), 7))
    parts.append(cross_finial(s, tx0 - 2, TY, 9), cross_finial(s, tx1 + 2, TY, 9), finial_gold(s, NX, TY, 4.5))
    # bell tower: stone parapet, octagonal fish-scale spire, corner pinnacles, gilded cross
    bx0, by0, bw = 88, 18, 124
    parts.append(building_shadow(s, rect_d(bx0, by0, bw, bw)))
    parts.append(rect(bx0, by0, bw, bw, fill="#6a645a"))
    parts.append(parapet_ring(s, bx0, by0, bx0 + bw, by0 + bw, 11))
    parts.append(poly_roof(s, NX, by0 + bw / 2, 48, 8, slate("#58626d", scallop=True, ch=6, wmin=5, wmax=7), kind="lead"))
    for px, py in ((bx0 + 9, by0 + 9), (bx0 + bw - 9, by0 + 9), (bx0 + 9, by0 + bw - 9), (bx0 + bw - 9, by0 + bw - 9)):
        parts.append(shadow(rect_d(px - 8, py - 8, 16, 16), 5, 7, 0.5, soft=3))
        parts.append(pyramid(s, px, py, 8, 8, slate("#9a9488", ch=4, wmin=3, wmax=5), kind="lead"))
    parts.append(cross_finial(s, NX, by0 + bw / 2, 14))
    parts.append(pigeon(s, NX - 1, 300, 92, "#a0a3a8"), pigeon(s, 90, TY - 1, 6))
    s.add(g(parts))
    return s.render()


@asset("r-dome-temple", G, "structures", [3, 3], "Domed temple (copper dome)", "Świątynia z kopułą (miedziana kopuła)",
       tags=tags("temple", "dome", "copper", "shrine", "mage tower", "observatory", "świątynia", "kopuła", "miedź", "sanktuarium", "obserwatorium"))
def dome_temple(seed):
    s = Svg(300, 300, seed)
    rng = s.rng
    parts = L([building_shadow(s, rect_d(16, 16, 268, 268))])
    # flat lead deck with rolls, stone parapet
    parts.append(rect(16, 16, 268, 268, fill=s.lg([(0, "#9aa0a6"), (1, "#6d7378")], 0, 0, 1, 1)))
    rolls = "".join(f"M{x} 16V284" for x in range(40, 284, 24))
    parts.append(path(rolls, stroke="#4a5056", stroke_width="2.4"), path(rolls, stroke="#c8ccd0", stroke_width="0.7", stroke_opacity="0.6",
                                                                         transform="translate(-1 0)"))
    parts.append(speckle(s, 16, 16, 268, 268, 300, ["#5a6066", "#b8bec4", "#c8c07a"], 0.3, 1.2, 0.35))
    parts.append(parapet_ring(s, 12, 12, 288, 288, 12))
    # octagonal stone drum with a cornice, the dome, four corner turrets
    oct_ = [(150 + 116 * math.cos(math.radians(22.5 + 45 * k)), 150 + 116 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    parts.append(shadow(P(oct_), 8, 10, 0.5, soft=4))
    parts.append(path(P(oct_), fill=s.lg([(0, "#d6cfbf"), (1, "#8f887a")], 0, 0, 1, 1), stroke="#3a352c", stroke_width="1.4"))
    blocks = "".join(f"M{f(150 + 104 * math.cos(math.radians(a)))} {f(150 + 104 * math.sin(math.radians(a)))}"
                     f"L{f(150 + 116 * math.cos(math.radians(a)))} {f(150 + 116 * math.sin(math.radians(a)))}" for a in range(0, 360, 9))
    parts.append(path(blocks, stroke="#5a554c", stroke_width="0.8"))
    parts.append(dome(s, 150, 150, 102, COPPER, ribs=16, rings=5))
    for tx, ty in ((44, 44), (256, 44), (44, 256), (256, 256)):
        parts.append(circle(tx, ty, 25, fill="#b0a99a", stroke="#3a352c", stroke_width="1.2"))
        parts.append(dome(s, tx, ty, 20, shade(COPPER, 0.02), ribs=8, rings=2, lantern=False))
        parts.append(finial_gold(s, tx, ty, 3))
    parts.append(finial_gold(s, 150, 150, 3.2))
    s.add(g(parts))
    return s.render()


@asset("r-spire-tower", G, "structures", [2, 2], "Spire tower", "Wieża z iglicą",
       tags=tags("tower", "spire", "steeple", "slate", "belfry", "wieża", "iglica", "hełm", "łupek", "dzwonnica"))
def spire_tower(seed):
    s = Svg(200, 200, seed)
    parts = L([building_shadow(s, rect_d(20, 20, 160, 160))])
    parts.append(rect(20, 20, 160, 160, fill="#6a645a"))
    parts.append(parapet_ring(s, 20, 20, 180, 180, 13))
    parts.append(poly_roof(s, 100, 100, 62, 8, slate("#5a6470", scallop=True, ch=6.5, wmin=5, wmax=7.5), kind="lead"))
    for px, py in ((31, 31), (169, 31), (31, 169), (169, 169)):
        parts.append(shadow(rect_d(px - 10, py - 10, 20, 20), 6, 8, 0.5, soft=3))
        parts.append(poly_roof(s, px, py, 12, 8, slate("#a39d90", ch=4, wmin=3, wmax=5), kind="lead"))
        parts.append(finial_gold(s, px, py, 2.4))
    parts.append(weathervane(s, 100, 100, 18), finial_gold(s, 100, 100, 3.6))
    s.add(g(parts))
    return s.render()


@asset("r-tower-house", G, "structures", [2, 2], "Tower house (pyramid roof)", "Dom wieżowy (dach namiotowy)",
       tags=tags("tower house", "tower", "pyramid", "tiles", "dom wieżowy", "wieża", "dach namiotowy", "dachówka"))
def tower_house(seed):
    s = Svg(200, 200, seed)
    parts = L([building_shadow(s, rect_d(12, 12, 176, 176))])
    parts.append(pyramid(s, 100, 100, 88, 88, clay_tiles("#a95330"), kind="tile", base="#8a3a1e"))
    parts.append(gutter(s, (12, 188), (188, 188)))
    parts.append(chimney_brick(s, 140, 60, 22, 26, pots=2), smoke(s, 148, 52, 4, 22))
    parts.append(dormer(s, 100, 186, 140, 16, clay_tiles("#b85c36")))
    parts.append(finial_gold(s, 100, 100, 4.6), pigeon(s, 64, 64, 45, "#a0a3a8"))
    s.add(g(parts))
    return s.render()


@asset("r-mansard", G, "structures", [4, 3], "Mansard mansion", "Pałac z dachem mansardowym",
       tags=tags("mansion", "mansard", "noble", "palace", "slate", "dormer", "rich", "pałac", "mansarda", "rezydencja", "łupek", "lukarna", "bogaci"))
def mansard(seed):
    s = Svg(400, 300, seed)
    x0, y0, x1, y1 = 12, 12, 388, 288
    i0x, i0y, i1x, i1y = 64, 64, 336, 236
    parts = L([building_shadow(s, rect_d(x0, y0, x1 - x0, y1 - y0))])
    mat = slate("#46505c", scallop=True, ch=6.5, wmin=5, wmax=7.5)
    for poly, ev, org, lt in (([(x0, y0), (x1, y0), (i1x, i0y), (i0x, i0y)], "N", (x0, y0), 0.06),
                              ([(x0, y1), (x1, y1), (i1x, i1y), (i0x, i1y)], "S", (x1, y1), -0.2),
                              ([(x0, y0), (i0x, i0y), (i0x, i1y), (x0, y1)], "W", (x0, y0), 0.1),
                              ([(x1, y0), (i1x, i0y), (i1x, i1y), (x1, y1)], "E", (x1, y0), -0.28)):
        parts.append(roof_face(s, poly, ev, org, mat, light=lt))
    for a, b in (((x0, y0), (i0x, i0y)), ((x1, y0), (i1x, i0y)), ((x0, y1), (i0x, i1y)), ((x1, y1), (i1x, i1y))):
        parts.append(hip(s, a, b, "lead"))
    parts.append(roof_face(s, [(i0x, i0y), (i1x, i0y), (i1x, i1y), (i0x, i1y)], "N", (i0x, i0y), copper("#6c7379", seam=12, aged=1.0), light=-0.04))
    parts.append(path(P([(i0x, i0y), (i1x, i0y), (i1x, i1y), (i0x, i1y)]), fill="none", stroke=LEAD_D, stroke_width="5"))
    parts.append(path(P([(i0x, i0y), (i1x, i0y), (i1x, i1y), (i0x, i1y)]), fill="none", stroke=LEAD, stroke_width="3"))
    parts.append(path(P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), fill="none", stroke="#14100c", stroke_width="1.8"))
    # iron cresting along the curb
    crest = []
    for (ax, ay, bx, by) in ((i0x, i0y, i1x, i0y), (i0x, i1y, i1x, i1y), (i0x, i0y, i0x, i1y), (i1x, i0y, i1x, i1y)):
        L_ = math.hypot(bx - ax, by - ay)
        n = int(L_ / 9)
        for k in range(1, n):
            px, py = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            crest.append(circle_d(px, py, 1.3))
    parts.append(path("".join(crest), fill="#000", fill_opacity="0.4", transform="translate(2 3)"))
    parts.append(path("".join(crest), fill="#1b1b1e"))
    dm = slate("#4e5864", ch=5, wmin=4, wmax=6)
    for cx in (110, 200, 290):
        parts.append(dormer(s, cx, y1 - 2, i1y + 2, 15, dm, ridge="lead"))
        parts.append(dormer(s, cx, y0 + 2, i0y - 2, 15, dm, ridge="lead"))
    for cx, cy in ((100, 110), (300, 110), (100, 190), (300, 190)):
        parts.append(chimney_stone(s, cx, cy, 34, 22, flues=2))
    parts.append(smoke(s, 110, 100, 4, 26), smoke(s, 310, 180, 4, 26))
    parts.append(skylight(s, 176, 128, 48, 44, frame="#2a2a2e", panes=(4, 3)))
    parts.append(weathervane(s, 200, 90, 14))
    s.add(g(parts))
    return s.render()


@asset("r-warehouse", G, "structures", [3, 4], "Warehouse (hoist loft)", "Magazyn (z żurawiem)",
       tags=tags("warehouse", "granary", "storehouse", "docks", "hoist", "shingle", "magazyn", "spichlerz", "port", "żuraw", "gont"))
def warehouse(seed):
    s = Svg(300, 400, seed)
    rng = s.rng
    x0, y0, x1, y1, RX = 14, 12, 286, 372, 150
    parts = L([building_shadow(s, rect_d(x0, y0, x1 - x0, y1 - y0))])
    base = "#7d7466"
    parts.append(roof_face(s, [(x0, y0), (RX, y0), (RX, y1), (x0, y1)], "W", (x0, y0), shakes(base), light=0.08))
    parts.append(roof_face(s, [(RX, y0), (x1, y0), (x1, y1), (RX, y1)], "E", (x1, y0), shakes(base), light=-0.24))
    parts.append(shingle_patch(s, 40, 70, 44, 40, base, vertical=True), shingle_patch(s, 200, 250, 40, 34, base, vertical=True))
    parts.append(moss(s, [(RX + 8, 120), (x1 - 6, 120), (x1 - 6, y1 - 6), (RX + 8, y1 - 6)], 7))
    parts.append(skylight(s, 196, 70, 30, 34, panes=(2, 3)), skylight(s, 196, 170, 30, 34, panes=(2, 3)))
    parts.append(hatch_open(s, 66, 226, 26, 30))
    parts.append(bargeboard((x0, y0), (x1, y0), 5), bargeboard((x0, y1), (x1, y1), 5))
    parts.append(line(x0, y0, x0, y1, stroke="#1f140a", stroke_width="2"), line(x1, y0, x1, y1, stroke="#1f140a", stroke_width="2"))
    parts.append(gutter(s, (x0, y0), (x0, y1)))
    parts.append(ridge_tiles(s, (RX, y0 - 3), (RX, y1 + 3), 11, "#4e4840"))
    # louvred ridge vent
    parts.append(pyramid(s, RX, 120, 20, 16, shakes("#6a6256"), kind="tile", base="#4e4840"))
    # hoist hood projecting over the front gable, beam, pulley, rope and a crate on the hook
    hx0, hx1, hy0, hy1 = RX - 30, RX + 30, y1 - 10, y1 + 22
    parts.append(shadow(rect_d(hx0, hy0, hx1 - hx0, hy1 - hy0), 6, 8, 0.5, soft=3))
    parts.append(roof_face(s, [(hx0, hy0), (RX, hy0), (RX, hy1), (hx0, hy1)], "W", (hx0, hy0), shakes("#857a6a"), light=0.08))
    parts.append(roof_face(s, [(RX, hy0), (hx1, hy0), (hx1, hy1), (RX, hy1)], "E", (hx1, hy0), shakes("#857a6a"), light=-0.24))
    parts.append(bargeboard((hx0, hy1), (hx1, hy1), 4), ridge_tiles(s, (RX, hy0), (RX, hy1 + 2), 8, "#4e4840"))
    parts.append(rect(RX - 4, hy1 - 2, 8, 12, rx=1, fill="#6e4726", stroke=INK, stroke_width="1"))
    parts.append(circle(RX, hy1 + 8, 3.4, fill="#3b3b42", stroke="#111", stroke_width="0.8"))
    from klib import small_crate
    parts.append(small_crate(s, RX - 10, hy1 + 14, 20, 16, rng))
    parts.append(line(RX, hy1 + 8, RX, hy1 + 15, stroke="#b8a070", stroke_width="1.2"))
    parts.append(pigeon(s, RX + 1, 60, 92, "#a0a3a8"), pigeon(s, RX - 1, 300, 268))
    s.add(g(parts))
    return s.render()
