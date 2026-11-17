"""DROPBEAR / CARAPACE Mk.9 body shell: the shells, as tiles of each region's faceted master surface.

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
    # theta: 0 = front, +90 = robot left, 180 = back.  v: height above z = 1.27 m in mm.  Everything stops at the rim
    # (z = 1.592 m); the chest plates and the upper back plates carry on over the collar struts (the carry handle
    # comes off the robot).
    rim = 322.0
    # --- region "plate": the breastplate on the front truss, the back plate on the rear truss.
    # Edges run 15 mm outside the centre line of the strut underneath, so every strut sits wholly under one plate and
    # carries its magnets.  Front: one straight V from the navel out to the side (the lower V struts), split along the
    # inverted V of the two cross struts into chest plates and a one-piece sternum blade.
    vee_f = lambda th: 26.0 + (th - 19.8) / 0.19            # lower V edge, front
    lam_f = lambda th: 219.0 - 1.7 * th                      # chest | sternum blade
    el_f = (219.0 - 26.0 + 19.8 / 0.19) / (1.7 + 1 / 0.19)   # where the two meet (the elbow of the truss)
    side_f = 57.0                                            # rear edge of the plate's side face
    add(id="CH-*", name="Chest plate", region="plate", mirror=True, tone="A",
        # top: one straight V along the upper edge of the collar struts, from the sternum out to the top of the shoulder bracket
        outline=Polygon([(0, lam_f(0)), (el_f, lam_f(el_f)), (side_f, vee_f(side_f)), (side_f, 353 + 1.52 * side_f), (0, 353)]),
        grooves=lines([(4, lam_f(4) + 24), (36, lam_f(36) + 24)]))
    add(id="AB", name="Sternum blade", region="plate", mirror=False, tone="A",
        outline=Polygon([(0, lam_f(0)), (el_f, lam_f(el_f)), (19.8, 26), (-19.8, 26), (-el_f, lam_f(el_f))]),
        grooves=lines([(0, 200), (0, 42)]))
    # Back: the same idea on the rear truss, round the instrument recess.
    add(id="BK-*", name="Back plate", region="plate", mirror=True, tone="A",
        outline=Polygon([(146, 155), (152, 155), (152, 265), (180, 265), (180, rim), (127, rim), (127, 250), (138.5, 215)]))
    # upper back: over the rear yoke to the upper edge of the rear collar struts (the same V as the chest)
    add(id="BU-*", name="Upper back plate", region="plate", mirror=True, tone="A",
        outline=Polygon([(180, rim), (180, 410), (139, 471), (139, rim)]))
    add(id="LB", name="Lumbar blade", region="plate", mirror=False, tone="A",
        outline=Polygon([(146, 155), (161.5, 26), (198.5, 26), (214, 155)]),
        grooves=lines([(180, 138), (180, 42)]))
    # --- region "torso": the dark sleeve round the core, 35 to 50 mm behind the plates.  Its front edge runs
    # parallel to the breastplate's V with the lower V strut showing between the two.
    hem = 8.0                                                # Mk.9: the sleeve's hem comes down 23 mm as a belt; the old hem is a panel line
    belt = 31.0
    seam = [(86, hem), (96, 282)]                            # front | rear flank, leaning with the plates
    add(id="FL-*", name="Flank, front (wraps the lower front corner of the core)", region="torso", mirror=True, tone="B",
        outline=Polygon([(33, hem), (86, hem), (96, 282), (60, 200), (60, 172), (57.5, 147)]),
        slots=vents(66, 80, 66, 5, 12, slant=5), grooves=lines([(37, belt), (86, belt)]))
    add(id="RL-*", name="Flank, rear", region="torso", mirror=True, tone="B",
        outline=Polygon([(86, hem), (136.5, hem), (130.5, 211), (121, 211), (120, 278), (115, 282), (96, 282)]),
        raceway=L((112, 46), (112, 196)), grooves=lines([(86, belt), (136, belt)]))

    # ================================================================ BELT (pelvis)
    # theta as the torso.  v: 0 at z = 1.125 m .. 185 at z = 1.31 m.
    add(id="PF", name="Belt blade (carries the breastplate's V down the pelvis)", region="pelvis", mirror=False, tone="A",
        outline=P((-19, 172), (19, 172), (21, 82), (9, 34), (-9, 34), (-21, 82)))
    add(id="PB", name="Belt, rear plate (over the two rear hip motors)", region="pelvis", mirror=False, tone="B",
        outline=P((138, 100), (141, 30), (152, 12), (208, 12), (219, 30), (222, 100), (222, 172), (138, 172)),
        saddle_contact=0.30)          # the motor ends under it are ribbed: the moulded saddle underside takes that up

    # ================================================================== ARM  (theta 0 = outboard, -90 = front, +90 = rear)
    # shoulder: v 0 at z = 1.50 m .. 100, then over the top
    add(id="SH-*", name="Shoulder shell", region="shoulder", mirror=True, tone="A",
        outline=P((-120, 22), (120, 22), (120, 160), (-120, 160)),
        lights=lines([(-36, 40), (-36, 92), (18, 106)]))
    # upper arm: v 0 at the elbow end (z = 1.30 m) .. 230 at the shoulder
    # the opening on the front is the path of the elbow linkage and the folding forearm, cut as small as that allows
    add(id="UA-*", name="Upper-arm shell", region="upper_arm", mirror=True, tone="A",
        outline=P((-118, 140), (-88, 140), (-74, 100), (-54, 60), (-36, 30), (-28, 8), (118, 8), (118, 206), (-118, 206)))
    add(id="UI-*", name="Upper-arm shell, inboard", region="upper_arm", mirror=True, tone="B",
        outline=P((118, 8), (222, 8), (222, 25), (228, 55), (236, 65), (236, 135), (242, 140), (242, 206), (118, 206)))
    # forearm cuff: v 0 at z = 1.20 m .. 130
    add(id="FA-*", name="Forearm cuff", region="forearm", mirror=True, tone="A",
        outline=P((-118, 6), (118, 6), (118, 118), (-26, 118), (-26, 98), (-36, 84), (-48, 68), (-56, 54), (-118, 54)))
    add(id="FI-*", name="Forearm cuff, inboard", region="forearm", mirror=True, tone="B",
        outline=P((118, 6), (242, 6), (242, 54), (238, 60), (238, 118), (127, 118), (127, 96), (118, 96)),
        saddle_spacing=22.0)          # a small shell: its three mounts may sit closer together


    # ================================================================== LEG
    # hip cap: theta 0 = outboard, +90 = up, -90 = down; v 0 behind the motor axis .. 80, then round the front
    add(id="HP-*", name="Hip cap", region="hip", mirror=True, tone="A",
        outline=P((-106, 6), (106, 6), (106, 178), (-106, 178)))
    # thigh: theta 0 = front, +90 = outboard, 180 = rear.  v: 0 at z = 0.735 m (knee end) .. 430 (hip end).
    add(id="TF-*", name="Thigh shell, front and outboard", region="thigh_front", mirror=True, tone="A",
        outline=P((-100, 76), (-30, 66), (0, 60), (40, 66), (120, 82), (120, 306), (-100, 306)),
        raceway=L((86, 96), (86, 290)), grooves=lines([(-48, 250), (-10, 228), (38, 250)]),
        lights=lines([(62, 110), (62, 196), (30, 228)]))
    add(id="TR-*", name="Thigh shell, rear", region="thigh_rear", mirror=True, tone="B",
        outline=P((120, 62), (146, 30), (260, 30), (260, 215), (120, 215)))
    # shin: theta 0 = front, +90 = outboard.  v 0 at z = 0.25 m (ankle end) .. 410 (knee end).
    gr = [(-52, 196), (0, 178), (52, 196), (100, 214)]            # greave: lower | upper
    add(id="SFU-*", name="Greave, upper", region="shin", mirror=True, tone="A",
        outline=Polygon(gr + [(100, 345), (52, 352), (-52, 352)]))
    add(id="SFL-*", name="Greave, lower", region="shin", mirror=True, tone="A",
        # the tongue at the bottom covers the ankle block (fixed to the shin) down to where the foot starts to move
        outline=Polygon([(-52, 56), (-42, 46), (-42, 12), (0, 6), (42, 12), (42, 46), (52, 56), (100, 100)] + gr[::-1]))
    add(id="SR-*", name="Calf shell", region="shin", mirror=True, tone="B",
        outline=P((100, 100), (130, 97), (308, 97), (308, 345), (100, 345)))
    # foot: theta 0 = top; v 0 at the heel .. 245 where the toe cap starts .. 334 at its tip
    add(id="FT-*", name="Toe shell", region="foot", mirror=True, tone="A",
        outline=P((-98, 132), (-40, 150), (0, 166), (40, 150), (98, 132), (98, 330), (-98, 330)),
        lights=lines([(-46, 296), (46, 296)]))
    from .variants import apply_specs                # Mk.10 on: the design language of the version being built
    return apply_specs(S)
