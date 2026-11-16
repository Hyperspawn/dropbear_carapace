"""DROPBEAR / CARAPACE Mk.4 body shell: the shells, as tiles of each region's faceted master surface.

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
    # theta: 0 = front, +90 = robot left, 180 = back.  v: height above z = 1.27 m in mm.  The cuirass stops at the rim
    # (z = 1.592 m), under the handle and the collar struts: the shoulder yoke and the neck stay open above it.
    hem = [(0, 26), (51, 31), (128, 31), (180, 26)]            # waist
    rim = 322.0
    s_f, s_r = 52.5, 120.0                                     # seams on the front and rear corner edges
    arch_f = [(0, 200), (s_f, 140)]                            # chest | abdomen: an arch that peaks on the sternum
    arch_r = [(s_r, 128), (180, 147)]                          # back | lumbar, passing under the instrument recess
    # the rim is notched where the frame comes up through it: on the sternum, on the corner struts, on the spine
    arm = [(77, rim), (79, 306), (85, 289), (91, 280), (108, 280), (114.5, 289), (121, 303), (129, rim)]   # armhole
    arm_f = [p for p in arm if p[0] < s_r] + [(s_r, 301)]
    arm_r = [(s_r, 301)] + [p for p in arm if p[0] > s_r]
    add(id="CH-*", name="Chest plate", region="torso", mirror=True, tone="A",
        outline=Polygon(arch_f + [(s_f, 304), (43, rim), (13, rim), (0, 303)]),
        grooves=lines([(6, 214), (47, 167)]))
    add(id="AB-*", name="Abdomen plate", region="torso", mirror=True, tone="B",
        outline=Polygon(cut_line(hem, 0, s_f) + arch_f[::-1]))
    add(id="FL-*", name="Flank shell (scooped under the shoulder motor)", region="torso", mirror=True, tone="B",
        outline=Polygon(cut_line(hem, s_f, s_r) + arm_f[::-1] + [(62, rim), (s_f, 304)]),
        slots=vents(76, 104, 130, 5, 13, slant=7))
    add(id="BK-*", name="Back plate (wraps the instrument recess)", region="torso", mirror=True, tone="A",
        outline=Polygon(cut_line(arch_r, s_r, 150) + [(150, 265), (180, 265), (180, 305), (167, rim)] + arm_r[::-1]),
        raceway=L((173, 272), (173, 300)), slots=vents(124, 138, 190, 4, 13, slant=-5))
    add(id="LB-*", name="Lumbar plate", region="torso", mirror=True, tone="B",
        outline=Polygon(cut_line(hem, s_r, 180) + arch_r[::-1]),
        raceway=L((163, 40), (163, 132)))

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
