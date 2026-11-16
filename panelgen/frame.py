"""The robot's structural frame: every 20 x 20 mm T-slot aluminium extrusion ('2020' / 'exal' parts in the CAD).

Each strut is reported in the frame of the rigid body it belongs to: centre c, unit axis a, length L (metres) and the two
unit face normals u, w (the four slotted faces are +-u and +-w, each 10 mm from the axis).  Shells take their facet
directions from these faces and are held by magnet nuts in the slots.
"""
import re
import numpy as np

STRUT_RE = re.compile(r"2020|exal|girdle_100m")
HALF = 0.010                      # half width of the section


def _strut(V, F):
    """Fit axis / faces to the vertices and faces of one extrusion part (body-local metres)."""
    c = V.mean(axis=0)
    _, s, vt = np.linalg.svd(V - c, full_matrices=False)
    a = vt[0]
    t = (V - c) @ a
    L = float(t.max() - t.min())
    c = c + a * float(0.5 * (t.max() + t.min()))
    # face normals: area-weighted direction of the mesh normals perpendicular to the axis, folded by 90 degrees
    tri = V[F]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(n, axis=1)
    ok = area > 1e-12
    n = n[ok] / area[ok, None]; area = area[ok]
    side = np.abs(n @ a) < 0.2
    e1 = vt[1]; e2 = np.cross(a, e1)
    ang = np.arctan2(n[side] @ e2, n[side] @ e1)
    # only the big flat faces count: weight by area and by how far the face sits from the axis
    cen = tri[ok][side].mean(axis=1) - c
    rad = np.linalg.norm(cen - np.outer(cen @ a, a), axis=1)
    wgt = area[side] * (rad > 0.0085)
    z = (wgt * np.exp(4j * ang)).sum()
    phi = np.angle(z) / 4.0
    u = np.cos(phi) * e1 + np.sin(phi) * e2
    w = np.cross(a, u)
    # true section size along u and w
    rel = V - c
    su = float(np.percentile(np.abs(rel @ u), 99)); sw = float(np.percentile(np.abs(rel @ w), 99))
    return dict(c=c, a=a, L=L, u=u, w=w, su=su, sw=sw)


def struts(hw, body):
    """All extrusions of one rigid body (body-local metres), duplicates in the CAD removed."""
    r = hw.raw(body)
    out = []
    if r is None:
        return out
    V, F, PID, parts = r
    for i, p in enumerate(parts):
        if not STRUT_RE.search(p):
            continue
        f = F[PID == i]
        vi = np.unique(f)
        if len(vi) < 8:
            continue
        remap = -np.ones(len(V), int); remap[vi] = np.arange(len(vi))
        s = _strut(V[vi], remap[f])
        if s["L"] < 0.06 or not (0.008 < s["su"] < 0.0125 and 0.008 < s["sw"] < 0.0125):
            continue
        if any(np.linalg.norm(s["c"] - q["c"]) < 0.004 and abs(s["a"] @ q["a"]) > 0.98 for q in out):
            continue
        s["part"] = p; s["body"] = body
        out.append(s)
    return out


def faces(strut):
    """The four slotted faces: (point on the slot centreline at mid length, outward unit normal)."""
    for n in (strut["u"], -strut["u"], strut["w"], -strut["w"]):
        yield strut["c"] + n * HALF, n
