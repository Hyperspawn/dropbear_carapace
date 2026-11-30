"""CARAPACE Mk.10 to Mk.13: four design languages on the Mk.9 shell set.

Mk.9 fixed where shells can sit (the frame's struts carry the magnets, the swept joints set the cut lines).  These four
keep that and change the language: the rule for corners, the blend between facets, which lines exist, where the skin
opens, what lights up, and the finish.  Each version is a handful of rules applied to every shell, so nothing on the
robot is an exception.

    Mk.10 GHOST   minimal consumer    one soft radius family, no drawn lines, a status bar, satin white on graphite
    Mk.11 FORGE   precision industrial chamfers, hard facets, a machined border line on every shell, signal orange
    Mk.12 EXO     exposed cybernetic  graded honeycomb where nothing needs a closed skin, light lines, bronze frame
    Mk.13 APEX    flagship            gloss black body, a raised titanium keel front and back, one line shoulder to toe
    Mk.14 APEX    the Mk.13 language regenerated around the final actuators (data/robot_final, 2026-11-29)
    Mk.15 APEX    on the re-designed motor mounts (data/robot_final2, 2026-11-29)
    Mk.16 APEX    the same, after ankle motor B moved 10 mm out clear of the 290 mm tie rod (2026-11-30)

The version built is panelgen.TAG (set by tools/mk.py).  Region coordinates as in panels.py: (theta degrees, v mm).
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import re
from shapely.geometry import LineString, MultiLineString, Polygon
from . import TAG
from .panel import dist_lines, smoothstep

INFO = {
    "mk10": dict(name="GHOST", colorway="ghost"),
    "mk11": dict(name="FORGE", colorway="forge"),
    "mk12": dict(name="EXO", colorway="exo"),
    "mk13": dict(name="APEX", colorway="apex"),
    # the final actuators (dropbear-wbc docs/ACTUATORS.md section 1) swapped into the CAD: tools/swap_actuators.py
    "mk14": dict(name="APEX / final actuators", colorway="apex", data=_os.path.join(_ROOT, "data", "robot_final"),
                 base="robot_final_base.blend"),
    # the same design on the re-designed motor mounts (tools/cad_redesign.py): new brackets, the elbow X8-120, the
    # shoulder-pitch X10-200 15.7 mm further out with the arm
    "mk15": dict(name="APEX / final hardware", colorway="apex", data=_os.path.join(_ROOT, "data", "robot_final2"),
                 base="robot_final2_base.blend"),
    # ankle motor B, its crank and the 210 mm rod's top 10 mm outboard (tools/ankle_b_offset.py), the elbow cuff's fins
    # trimmed (tools/trim_fins.py): the shin shells regenerated around them
    "mk16": dict(name="APEX / ankle B out", colorway="apex", data=_os.path.join(_ROOT, "data", "robot_final2"),
                 base="robot_final2b_base.blend"),
}

# blend radius between the flats of each region's master surface, metres (Mk.9: 3 mm on the body, 8 mm on the arms)
FORM_K = {
    "mk10": dict(plate=0.007, torso=0.007, pelvis=0.007, hip=0.009, shoulder=0.013, upper_arm=0.013, forearm=0.013,
                 thigh_front=0.008, thigh_rear=0.008, shin=0.008, foot=0.008),
    "mk11": dict(shoulder=0.0025, upper_arm=0.0025, forearm=0.0025, hip=0.0025),
    "mk12": dict(),
    "mk13": dict(shoulder=0.010, hip=0.006),
    "mk14": dict(shoulder=0.010, hip=0.006),
    "mk15": dict(shoulder=0.010, hip=0.006),
    "mk16": dict(shoulder=0.010, hip=0.006),
}


def P(*pts):
    return Polygon(pts)


def lines(*ls):
    return MultiLineString([LineString(l) for l in ls])


def _ids(S):
    return {sp["id"]: sp for sp in S}


def ridge(pts, h=2.2, w=18.0):
    """Relief: a raised keel along a line (region coordinates), h mm high, full height over a third of w, gone at w."""
    def mk(cv):
        g = cv(LineString(pts))
        return lambda X, Y: (h * (1.0 - smoothstep(w / 3.0, w, dist_lines(g, X, Y)))).astype("float32")
    return mk


SMALL = r"^(FI|FA|BK|BU|PF|HP)"


def _mk10(S):
    """GHOST.  Rules: (1) one radius family: 12 mm outline corners (8 on small shells), 2.2 mm rolled edge, 7 to 13 mm
    blends between facets; (2) no drawn lines: every groove goes, only real shut-lines remain; (3) light is
    information, not decoration: a status bar on the sternum, a bar on each shoulder, one across each toe."""
    for sp in S:
        sp.pop("grooves", None)
        sp.update(corner_r=8.0 if re.search(SMALL, sp["id"]) else 12.0, edge_r=2.2)
    s = _ids(S)
    s["SH-*"]["lights"] = lines([(-36, 44), (-36, 100)])
    s["TF-*"].pop("lights", None)
    s["AB"]["lights"] = lines([(-8, 178), (8, 178)])
    s["FT-*"]["lights"] = lines([(-40, 300), (40, 300)])


def _mk11(S):
    """FORGE.  Rules: (1) chamfers, not radii: every convex outline corner is cut by an 8 mm flat (5 on small shells),
    edges roll 1.1 mm, limb facets meet hard (2.5 mm blend); (2) every shell carries a border line 6 mm inside its
    edge, as a machined step would read; (3) colour is function: orange inlays mark the shoulder, thigh and toe
    grip points and the chest datum line."""
    for sp in S:
        sp.update(corner="chamfer", corner_r=5.0 if re.search(SMALL, sp["id"]) else 8.0, edge_r=1.1,
                  inset_groove=6.0, groove_w=1.3)
    s = _ids(S)
    ch = s["CH-*"]
    ch["lights"] = ch.pop("grooves")                 # the chest's datum line becomes an inlay


def _mk12(S):
    """EXO.  Rules: (1) closed skin only where something needs it (impact faces: chest, shoulders, greaves, toes;
    and round every magnet, raceway and edge); everywhere else the skin opens into a honeycomb graded from solid at
    the rim to 80 % open, so the mechanism reads through it; (2) light lines mark the load path: chest V, thigh,
    shin keel, toe; (3) 6 mm corners, 1.4 mm edges."""
    for sp in S:
        sp.update(corner_r=6.0, edge_r=1.4, hex_pitch=12.0)
    s = _ids(S)
    W = 0.82
    s["TF-*"]["windows"] = [(P((-92, 84), (114, 92), (114, 298), (-92, 298)), W)]
    s["TR-*"]["windows"] = [(P((126, 40), (254, 40), (254, 208), (126, 208)), W)]
    s["SR-*"]["windows"] = [(P((110, 108), (300, 108), (300, 338), (110, 338)), W)]
    s["UA-*"]["windows"] = [(P((-22, 16), (112, 16), (112, 198), (-22, 198)), W)]
    s["UI-*"]["windows"] = [(P((124, 16), (232, 16), (232, 198), (124, 198)), W)]
    s["RL-*"]["windows"] = [(P((90, 40), (132, 40), (126, 205), (98, 272)), W)]
    s["PB"]["windows"] = [(P((146, 40), (214, 40), (214, 164), (146, 164)), W)]
    ch = s["CH-*"]
    ch["lights"] = ch.pop("grooves")
    s["SFU-*"]["lights"] = lines([(0, 206), (0, 336)])


def _mk13(S):
    """APEX.  Rules: (1) two materials with one job each: gloss black shells are the body, satin titanium is the
    keel (sternum blade, belt blade, lumbar blade) and the cuffs; (2) the keel is raised 2.2 mm along the centre
    line, front and back, so the robot has a spine you can see from any side; (3) one light line runs shoulder,
    upper arm, thigh, greave, toe on each side, and the chest V; (4) 8 mm corners, a fine border line on the large
    body shells only."""
    big = r"^(CH|SH|UA|TF|SFU|SFL|SR|TR)"
    for sp in S:
        sp.update(corner_r=5.0 if re.search(SMALL, sp["id"]) else 8.0, edge_r=1.8)
        if re.search(big, sp["id"]):
            sp.update(inset_groove=5.0)
    s = _ids(S)
    for i in ("AB", "LB", "PF", "FA-*", "FL-*", "RL-*"):
        s[i]["tone"] = "B"
    for i in ("PB",):
        s[i]["tone"] = "A"
    s["AB"].pop("grooves", None); s["AB"]["relief"] = ridge([(0, 204), (0, 44)])
    s["LB"].pop("grooves", None); s["LB"]["relief"] = ridge([(180, 140), (180, 44)])
    s["PF"]["relief"] = ridge([(0, 160), (0, 46)], w=14.0)
    ch = s["CH-*"]
    ch["lights"] = ch.pop("grooves")
    s["UA-*"]["lights"] = lines([(0, 26), (0, 190)])
    s["TF-*"].pop("grooves", None)
    s["TF-*"]["lights"] = lines([(62, 98), (62, 292)])
    s["SFU-*"]["lights"] = lines([(60, 216), (60, 334)])
    s["SFL-*"]["lights"] = lines([(60, 84), (60, 184)])


def apply_specs(S):
    fn = {"mk10": _mk10, "mk11": _mk11, "mk12": _mk12, "mk13": _mk13, "mk14": _mk13, "mk15": _mk13, "mk16": _mk13}.get(TAG)
    if fn is not None:
        fn(S)
    return S


def tune_regions(R):
    for name, k in FORM_K.get(TAG, {}).items():
        if name in R and R[name].form is not None:
            R[name].form = dict(R[name].form, k=k)
    return R
