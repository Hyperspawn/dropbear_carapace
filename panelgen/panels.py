"""DROPBEAR / CARAPACE Mk.2 body shell: the shells, as tiles of each region's closed master surface.

Outlines are polygons in region coordinates: (theta in degrees, v in millimetres along the region axis).  Tiles of
one region share their edges exactly; the builder pulls each back by half the shut-line gap.
'*' in an id is replaced by L / R (the left part is designed, the right one is its mirror image).
Tones: A = body colour, B = dark (waist, joints side), C = accent.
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


def ridge(line, h=1.8, w=30.0):
    """Raised keel: height h on the line, falling to zero at distance w with a soft shoulder."""
    def make(cv):
        g = cv(LineString(line))

        def f(X, Y):
            t = np.clip(1.0 - dist_lines(g, X, Y) / w, 0.0, 1.0)
            return (h * t * t * (3 - 2 * t)).astype(np.float32)
        return f
    return make


def rsum(*makers):
    def make(cv):
        fs = [m(cv) for m in makers]

        def f(X, Y):
            out = fs[0](X, Y)
            for g in fs[1:]:
                out = out + g(X, Y)
            return out
        return f
    return make


def vents(x0, x1, v0, n, pitch, slant=0.0):
    """A bank of n slanted vent slots (region coordinates)."""
    return [(L((x0, v0 + i * pitch), (x1, v0 + i * pitch + slant)), 2.6) for i in range(n)]


def cut_line(line, a, b):
    """Piece of a polyline [(theta, v), ...] between theta = a and theta = b (end points interpolated)."""
    th = [p[0] for p in line]; vv = [p[1] for p in line]
    mid = [p for p in line if a < p[0] < b]
    return [(a, float(np.interp(a, th, vv)))] + mid + [(b, float(np.interp(b, th, vv)))]


def band(lower, upper, a, b):
    """Tile between two polylines over theta = a..b."""
    return Polygon(cut_line(lower, a, b) + cut_line(upper, a, b)[::-1])


def specs():
    S = []

    def add(**kw):
        S.append(kw)

    # ================================================================ TORSO
    # theta: 0 = front, +90 = robot left, 180 = back.  v: 0 at z = 1.13 m, 430 at the shoulder line (z = 1.56 m),
    # then over the shoulders on the cap (709 = 80 degrees up, at the neck).
    c1, c2 = 65, 125                                    # column lines (front | flank | back)
    hem = [(0, 22), (15, 36), (30, 58), (45, 86), (65, 96), (95, 96), (112, 86), (125, 64), (140, 36), (152, 14), (180, 10)]
    r1 = [(0, 135), (c1, 160), (c2, 160), (180, 140)]   # pelvis | waist
    r2 = [(0, 262), (c1, 300), (c2, 300), (180, 280)]   # waist | chest
    r3 = [(0, 505), (180, 505)]                         # chest | yoke
    neck = [(0, 578), (30, 585), (c1, 612), (c2, 618), (180, 626)]     # collar round the neck linkage
    # harness trunk down the back (left and right of the spine), vents over the electronics and at the waist
    extra = {
        "CHF": dict(grooves=lines([(5, 282), (60, 314)])),
        "CHR": dict(raceway=L((158, 300), (158, 495)), slots=vents(136, 150, 432, 4, 13, slant=5)),
        "ABR": dict(raceway=L((158, 166), (158, 284))),
        "PVR": dict(raceway=L((158, 44), (158, 148))),
        "ABS": dict(slots=vents(80, 110, 196, 4, 14, slant=8)),
    }
    for tag, where, a, b in (("F", "front", 0, c1), ("S", "side", c1, c2), ("R", "rear", c2, 180)):
        for rid, rname, tone, lo, hi in (("PV", "Pelvis shell", "A", hem, r1), ("AB", "Waist shell", "B", r1, r2),
                                         ("CH", "Chest shell", "A", r2, r3), ("YK", "Shoulder yoke", "A", r3, neck)):
            if tag == "S" and rid == "PV":
                continue                                 # the side waist shell runs down to the hem instead
            if tag == "S" and rid == "AB":
                lo, rname = hem, "Waist and hip shell"
            add(id=f"{rid}{tag}-*", name=f"{rname}, {where}", region="torso", mirror=True, tone=tone,
                outline=band(lo, hi, a, b), **extra.get(rid + tag, {}))

    # ================================================================== ARM  (theta 0 = outboard, -90 = front, +90 = rear)
    add(id="SH-*", name="Shoulder cap", region="shoulder", mirror=True, tone="A",
        outline=P((-110, 8), (110, 8), (110, 208), (-110, 208)))
    # upper arm: v 0 at the elbow end .. 230 at the shoulder.  The front of the elbow is cut away for the forearm.
    add(id="UAO-*", name="Upper-arm shell, outer", region="upper_arm", mirror=True, tone="A",
        outline=P((-45, 6), (90, 6), (90, 165), (45, 165), (30, 205), (-75, 205), (-90, 165), (-90, 104), (-62, 100), (-45, 62)),
        raceway=L((62, 18), (62, 156)))
    add(id="UAI-*", name="Upper-arm shell, inner", region="upper_arm", mirror=True, tone="B",
        outline=P((90, 6), (238, 6), (238, 96), (270, 104), (270, 165), (90, 165)))
    add(id="FAO-*", name="Forearm shell, outer", region="forearm", mirror=True, tone="A",
        outline=P((-90, 4), (90, 4), (90, 126), (-90, 126)))
    add(id="FAI-*", name="Forearm shell, inner", region="forearm", mirror=True, tone="B",
        outline=P((90, 4), (270, 4), (270, 126), (90, 126)))

    # ================================================================== LEG
    # hip pod: theta 0 = up, +90 = front; v 0..55 on the tube, then over the outboard end (203 = the pole)
    add(id="HPF-*", name="Hip pod, front", region="hip", mirror=True, tone="A",
        outline=P((0, 14), (180, 14), (180, 200), (0, 200)))
    add(id="HPR-*", name="Hip pod, rear", region="hip", mirror=True, tone="A",
        outline=P((180, 14), (360, 14), (360, 200), (180, 200)))
    # thigh: theta 0 = front, +90 = outboard, 180 = rear.  v: 0 at z = 0.72 m (knee end) .. 380 (hip end).
    # The upper front shell is turned outboard (it wraps round the outside of the hip); a tongue covers the knee.
    mid_f = [(-95, 205), (0, 176), (95, 205), (115, 212)]              # shut-line between upper and lower, front
    mid_r = [(95, 205), (180, 235), (265, 205)]
    add(id="THFU-*", name="Thigh shell, front upper", region="thigh_front", mirror=True, tone="A",
        outline=Polygon(cut_line(mid_f, -92, 115) + [(115, 372), (32, 342), (20, 312), (-42, 312), (-55, 330), (-92, 330)]),
        raceway=L((84, 226), (84, 352)), grooves=lines([(-52, 230), (-8, 208), (60, 232)]))
    add(id="THFL-*", name="Thigh shell, front lower", region="thigh_front", mirror=True, tone="A",
        outline=Polygon([(-95, 70), (-30, 66), (-18, 34), (18, 34), (30, 62), (95, 62)] + cut_line(mid_f, -95, 95)[::-1]),
        raceway=L((80, 76), (80, 192)))
    add(id="THRL-*", name="Thigh shell, rear", region="thigh_rear", mirror=True, tone="B",
        outline=Polygon([(95, 46), (265, 46)] + mid_r[::-1]))
    # shin: v 0 at z = 0.19 m (ankle end) .. 510 (knee end)
    smid_f = [(-92, 262), (0, 232), (92, 262)]
    smid_r = [(92, 262), (180, 246), (268, 262)]
    add(id="SHFU-*", name="Shin shell, front upper", region="shin", mirror=True, tone="A",
        outline=Polygon(smid_f + [(92, 455), (-92, 455)]))
    add(id="SHFL-*", name="Shin shell, front lower", region="shin", mirror=True, tone="A",
        outline=Polygon([(-92, 30), (92, 30)] + smid_f[::-1]))
    add(id="SHRU-*", name="Calf shell, upper", region="shin", mirror=True, tone="A",
        outline=Polygon(smid_r + [(268, 455), (92, 455)]), raceway=L((180, 262), (180, 444)))
    add(id="SHRL-*", name="Calf shell, lower", region="shin", mirror=True, tone="A",
        outline=Polygon([(92, 30), (122, 30), (132, 72), (228, 72), (238, 30), (268, 30)] + smid_r[::-1]),
        raceway=L((180, 86), (180, 232)))
    # foot: theta 0 = top; v 0 at the heel .. 245 where the toe cap starts .. 334 at its tip.  The ankle stays open.
    add(id="FT-*", name="Foot shell", region="foot", mirror=True, tone="A",
        outline=P((-98, 140), (-40, 160), (0, 180), (40, 160), (98, 140), (98, 330), (-98, 330)))
    # heel cup: v 0 at mid-foot .. 100 where the cap starts .. 174 behind the heel
    add(id="HL-*", name="Heel cup", region="heel", mirror=True, tone="B",
        outline=P((-98, 50), (98, 50), (98, 172), (-98, 172)))
    return S
