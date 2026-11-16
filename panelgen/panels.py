"""DROPBEAR / CARAPACE Mk.3 body shell: the shells, as tiles of each region's faceted master surface.

Outlines are polygons in region coordinates: (theta in degrees, v in millimetres along the region axis).  Seams run
along facet edges wherever they can.  Tiles of one region share their edges exactly; the builder pulls each back by
half the shut-line gap.  '*' in an id is replaced by L / R (the left part is designed, the right one is its mirror).
Tones: A = body colour, B = dark.
"""
import numpy as np
from shapely.geometry import LineString, MultiLineString, Polygon
from .panel import dist_lines


def P(*pts):
    return Polygon(pts)


def L(*pts):
    return LineString(pts)


def lines(*ls):
    return MultiLineString([LineString(l) for l in ls])


def vents(x0, x1, v0, n, pitch, slant=0.0, w=2.4):
    """A bank of n slanted vent slots (region coordinates)."""
    return [(L((x0, v0 + i * pitch), (x1, v0 + i * pitch + slant)), w) for i in range(n)]


def cut_line(line, a, b):
    """Piece of a polyline [(theta, v), ...] between theta = a and theta = b (end points interpolated)."""
    th = [p[0] for p in line]; vv = [p[1] for p in line]
    mid = [p for p in line if a < p[0] < b]
    return [(a, float(np.interp(a, th, vv)))] + mid + [(b, float(np.interp(b, th, vv)))]


def seam(line, v0, v1):
    """Point on a seam given as [(theta, v), ...] (monotonic in v) at heights v0 and v1 with the points between."""
    vv = [p[1] for p in line]; th = [p[0] for p in line]
    mid = [p for p in line if v0 < p[1] < v1]
    return [(float(np.interp(v0, vv, th)), v0)] + mid + [(float(np.interp(v1, vv, th)), v1)]


def specs():
    S = []

    def add(**kw):
        S.append(kw)

    # ================================================================ TORSO
    # theta: 0 = front, +90 = robot left, 180 = back.  v: 0 at z = 1.27 m, 290 at the shoulder line (z = 1.56 m), then
    # up over the top chamfers onto the deck (502 = the collar opening round the neck).
    hem = [(0, 26), (51, 31), (128, 31), (180, 26)]            # waist
    row = [(0, 235), (56, 248), (124, 252), (180, 246)]        # lower | upper shells
    col = 502.0                                                # collar
    s_f = [(51, 0), (56, 248)]                                 # seam along the front chamfer edge
    s_r = [(128, 0), (124, 252)]                               # seam along the rear chamfer edge

    def th_at(sm, v):
        return seam(sm, v, v)[0][0]

    f0, f1 = th_at(s_f, 31), th_at(s_f, 248)
    r0, r1 = th_at(s_r, 31), th_at(s_r, 252)
    add(id="CHU-*", name="Chest shell (wraps over the shoulder line to the collar)", region="torso", mirror=True, tone="A",
        outline=Polygon(cut_line(row, 0, 90) + [(90, col), (0, col)]),
        grooves=lines([(4, 280), (30, 298), (50, 348)]))
    add(id="CHL-*", name="Abdomen shell", region="torso", mirror=True, tone="A",
        outline=Polygon(cut_line(hem, 0, f0) + [(f1, 248)] + cut_line(row, 0, f1)[::-1][1:]))
    add(id="FL-*", name="Flank shell", region="torso", mirror=True, tone="B",
        outline=Polygon([(f0, 31), (r0, 31), (r1, 252), (f1, 248)]),
        slots=vents(76, 104, 130, 5, 13, slant=7))
    add(id="BKU-*", name="Back shell, upper (wraps over the shoulder line to the collar)", region="torso", mirror=True, tone="A",
        outline=Polygon(cut_line(row, 90, 180) + [(180, col), (90, col)]),
        raceway=L((163, 280), (163, 375)), slots=vents(134, 152, 310, 4, 13, slant=-5))
    add(id="BKL-*", name="Back shell, lower", region="torso", mirror=True, tone="A",
        outline=Polygon([(r0, 31)] + cut_line(hem, r0, 180)[1:] + cut_line(row, r1, 180)[::-1]),
        raceway=L((163, 40), (163, 150)))

    # ================================================================ BELT (pelvis)
    # theta as the torso.  v: 0 at z = 1.125 m .. 185 at z = 1.31 m.
    add(id="PF", name="Belt, front plate", region="pelvis", mirror=False, tone="B",
        outline=P((-50, 100), (-44, 44), (-22, 36), (22, 36), (44, 44), (50, 100), (50, 172), (-50, 172)))
    add(id="PB", name="Belt, rear plate (over the two rear hip motors)", region="pelvis", mirror=False, tone="B",
        outline=P((138, 100), (141, 30), (152, 12), (208, 12), (219, 30), (222, 100), (222, 172), (138, 172)))

    # ================================================================== ARM  (theta 0 = outboard, -90 = front, +90 = rear)
    # shoulder: v 0 at z = 1.50 m .. 100, then over the top
    add(id="SH-*", name="Shoulder shell", region="shoulder", mirror=True, tone="A",
        outline=P((-120, 22), (120, 22), (120, 160), (-120, 160)))
    # upper arm: v 0 at the elbow end (z = 1.30 m) .. 230 at the shoulder
    add(id="UA-*", name="Upper-arm shell", region="upper_arm", mirror=True, tone="A",
        outline=P((-118, 140), (-64, 140), (-26, 66), (-26, 8), (118, 8), (118, 206), (-118, 206)))
    # forearm cuff: v 0 at z = 1.20 m .. 130
    add(id="FA-*", name="Forearm cuff", region="forearm", mirror=True, tone="A",
        outline=P((-118, 6), (118, 6), (118, 118), (-32, 118), (-32, 94), (-58, 50), (-118, 50)))
    # gauntlet over the servo forearm: v 0 at z = 1.04 m .. 180
    add(id="GA-*", name="Gauntlet", region="gauntlet", mirror=True, tone="B",
        outline=P((-128, 6), (128, 6), (128, 168), (-128, 168)))

    # ================================================================== LEG
    # hip cap: theta 0 = outboard, +90 = up, -90 = down; v 0 behind the motor axis .. 80, then round the front
    add(id="HP-*", name="Hip cap", region="hip", mirror=True, tone="A",
        outline=P((-106, 6), (106, 6), (106, 178), (-106, 178)))
    # thigh: theta 0 = front, +90 = outboard, 180 = rear.  v: 0 at z = 0.735 m (knee end) .. 430 (hip end).
    add(id="TF-*", name="Thigh shell, front and outboard", region="thigh_front", mirror=True, tone="A",
        outline=P((-100, 76), (-30, 66), (0, 60), (40, 66), (120, 82), (120, 306), (-100, 306)),
        raceway=L((86, 96), (86, 290)), grooves=lines([(-48, 250), (-10, 228), (38, 250)]))
    add(id="TR-*", name="Thigh shell, rear", region="thigh_rear", mirror=True, tone="B",
        outline=P((120, 62), (146, 30), (260, 30), (260, 215), (120, 215)))
    # shin: theta 0 = front, +90 = outboard.  v 0 at z = 0.25 m (ankle end) .. 410 (knee end).
    gr = [(-52, 196), (0, 178), (52, 196), (100, 214)]            # greave: lower | upper
    add(id="SFU-*", name="Greave, upper", region="shin", mirror=True, tone="A",
        outline=Polygon(gr + [(100, 345), (52, 352), (-52, 352)]))
    add(id="SFL-*", name="Greave, lower", region="shin", mirror=True, tone="A",
        outline=Polygon([(-52, 56), (0, 48), (52, 56), (100, 100)] + gr[::-1]))
    add(id="SR-*", name="Calf shell", region="shin", mirror=True, tone="B",
        outline=P((100, 100), (130, 97), (308, 97), (308, 345), (100, 345)))
    # foot: theta 0 = top; v 0 at the heel .. 245 where the toe cap starts .. 334 at its tip
    add(id="FT-*", name="Toe shell", region="foot", mirror=True, tone="A",
        outline=P((-98, 132), (-40, 150), (0, 166), (40, 150), (98, 132), (98, 330), (-98, 330)))
    return S
