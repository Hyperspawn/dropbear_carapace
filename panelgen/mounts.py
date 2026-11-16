"""MagNut mounts: how a shell is held on the robot.

The robot's frame is 20 x 20 T-slot extrusion, so the shells hang straight off it.  A countersunk ring magnet (12 mm
diameter x 3 mm) is screwed to a T-nut in a slot with an M3 countersunk screw.  The shell carries a low round boss whose
tip is a cup that drops over that magnet and holds a steel strike disc (12 x 1 mm): the magnet clamps the disc, the cup
takes the shear.  Loosen the screw and the mount slides along the slot.  The whole stack is 4 mm tall, so a shell can
sit as close as 5 mm to the frame.

Where a shell has no extrusion under it (motor stacks: arm, hip, shoulder), the same magnet is screwed to a short
printed saddle whose underside is moulded to the part it sits on.

All lengths below are millimetres measured along the mount axis from the face the magnet sits on.
"""
import numpy as np
from skimage import measure
import trimesh
from .frame import struts, HALF
from .kin import inv

MM = 1000.0
BIG = 1e3
POT_D, POT_H = 12.0, 3.0            # countersunk ring magnet on the frame
STRIKE_D, STRIKE_H = 12.0, 1.0      # steel disc in the shell boss
ENGAGE = 2.0                        # how far the cup reaches down over the magnet
CUP_R = POT_D / 2 + 0.2             # cup bore radius
BOSS_R = CUP_R + 2.0                # boss outer radius
TIP = POT_H - ENGAGE                # boss tip height above the face
SEAT = POT_H + STRIKE_H             # the disc's back face: solid above this
S_MIN = SEAT + 0.7                  # least distance face -> outer skin
S_MAX = 48.0
SADDLE_STACK = SEAT + 1.2           # a saddle's top sits this far under the outer skin
RING = np.array([[np.cos(a), np.sin(a)] for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)]) * (BOSS_R + 0.6)


def _column_clear(hw, mesh, q, n, s):
    """Nothing of the body's own hardware inside the boss column between the face and the skin."""
    u = np.cross(n, [0.0, 0.0, 1.0])
    if np.linalg.norm(u) < 0.3:
        u = np.cross(n, [1.0, 0.0, 0.0])
    u /= np.linalg.norm(u); w = np.cross(n, u)
    O = np.vstack([q[None, :], q + (RING[:, :1] * u + RING[:, 1:] * w) / MM, q + 0.55 * (RING[:, :1] * u + RING[:, 1:] * w) / MM])
    O = O + n * 0.0004
    t = hw.ray_first(mesh, O, np.broadcast_to(n, O.shape).copy())
    return bool(np.all(~np.isfinite(t) | (t * MM > s + 1.5)))


def strut_sites(rg, step=0.006, end=0.014):
    """Candidate MagNut positions for a region: points along every outward-facing slot of the frame struts of the
    region's body, with the distance s (mm) from the strut face to the outer skin along the face normal."""
    if rg._strut_sites is not None:
        return rg._strut_sites
    hw = rg.hw
    out = []
    nrm = rg.normals()
    mesh = hw.mesh(rg.body)
    others = []
    for b in rg.rigid:
        m = hw.mesh(b)
        if m is not None:
            m = m.copy(); m.apply_transform(inv(rg.T_rest) @ hw.rb.T_rest[b])
            others.append(m)
    if others:
        mesh = trimesh.util.concatenate([mesh] + others)
    ss = np.arange(3.0, S_MAX + 14.0, 0.5) / MM
    for b in [rg.body] + list(rg.rigid):
        Trel = inv(rg.T_rest) @ hw.rb.T_rest[b]
        for st in struts(hw, b):
            c = Trel[:3, :3] @ st["c"] + Trel[:3, 3]
            a = Trel[:3, :3] @ st["a"]
            for fi, nf in enumerate((st["u"], -st["u"], st["w"], -st["w"])):
                n = Trel[:3, :3] @ nf
                for t in np.arange(-st["L"] / 2 + end, st["L"] / 2 - end + 1e-9, step):
                    q = c + a * t + n * HALF
                    th, v, r = rg.coords(q[None, :] + ss[:, None] * n)
                    inside = (v > 0) & (v < rg.L)
                    if not rg.periodic:
                        inside &= (th > rg.th0) & (th < rg.th1)
                    rho = rg.sample_pts(rg.rho_m, th, v)
                    k = np.nonzero(inside & (r >= rho))[0]
                    if len(k) == 0 or k[0] == 0 or not inside[k[0] - 1]:
                        continue
                    k = k[0]
                    s = ss[k] * MM
                    row = dict(q=q, n=n, s=float(s), th=float(th[k]), v=float(v[k]), part=st["part"], body=b,
                               along=float((t + st["L"] / 2) * MM), face=fi, ok=False, why="")
                    out.append(row)
                    if not (S_MIN <= s <= S_MAX):
                        row["why"] = "skin %.0f mm from the face" % s; continue
                    ti = int(np.clip((th[k] - rg.th0) / (rg.th1 - rg.th0) * rg.nt, 0, rg.nt - 1)); vi = int(np.clip(v[k] / rg.L * rg.nv, 0, rg.nv - 1))
                    if float(nrm[ti, vi] @ n) < 0.8:
                        row["why"] = "skin too oblique"; continue
                    if rg.cut_sd is not None and float(rg.sample_pts(rg.cut_sd, th[k:k + 1], v[k:k + 1])[0]) < BOSS_R + 4.0:
                        row["why"] = "at an aperture"; continue
                    if not _column_clear(hw, mesh, q, n, s):
                        row["why"] = "hardware in the way"; continue
                    # moving neighbours must not pass through the boss
                    hh = np.arange(0.0, s, 2.0) / MM
                    u = np.cross(n, a); u /= np.linalg.norm(u)
                    pts = [q + h * n + (BOSS_R + 2.5) / MM * (np.cos(al) * a + np.sin(al) * u) for h in hh for al in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
                    if rg.occupied(np.array(pts)).any():
                        row["why"] = "in a neighbour's sweep"; continue
                    row["ok"] = True
    rg._strut_sites = out
    return out


def seat_probe(hw, mesh, fr, r=9.0):
    """Feasibility of a saddle: fraction of the footprint with hardware under it, height H (mm) from the saddle top
    down to that hardware, and how uneven the hardware is.  fr: dict(q=top centre, n, tu, tv)."""
    n, tu, tv = fr["n"], fr["tu"], fr["tv"]
    g = np.linspace(-r, r, 8)
    GX, GY = np.meshgrid(g, g, indexing="ij")
    m = np.hypot(GX, GY) <= r * 1.08
    origins = fr["q"] + (GX[m][:, None] * tu + GY[m][:, None] * tv) / MM + n * 0.012
    t = hw.ray_first(mesh, origins, np.broadcast_to(-n, origins.shape).copy())
    h = (0.012 - t) * MM
    hit = np.isfinite(h)
    if hit.sum() < 4:
        return dict(support=float(hit.mean()), H=1e9, relief=1e9, contact=0.0, above=False)
    hc = h[hit]
    h_top = np.percentile(hc, 92)
    contact = float((hit & (h >= h_top - 2.5)).mean())
    return dict(support=float(hit.mean()), H=float(-h_top), relief=float(h_top - np.percentile(hc, 10)), contact=contact,
                above=bool(hc.max() > -1.0))


def build_saddle(hw, body, fr, res=0.3, exclude=None, min_contact=0.35):
    """Printed saddle: flat top (the pot magnet screws onto it with an M3 thread-forming screw), underside moulded to
    the hardware beneath.  fr: dict(q=top centre (body-local m), n, tu, tv).  Returns (mesh | None, info)."""
    n, tu, tv = fr["n"], fr["tu"], fr["tv"]
    O = fr["q"]
    R_top = POT_D / 2 + 1.0
    R_out = R_top + 7.0
    g = np.arange(-R_out, R_out + 1e-6, res)
    GX, GY = np.meshgrid(g, g, indexing="ij")
    origins = O + (GX.ravel()[:, None] * tu + GY.ravel()[:, None] * tv) / MM + n * 0.012
    mesh = hw.mesh(body, exclude=exclude)
    t = hw.ray_first(mesh, origins, np.broadcast_to(-n, origins.shape).copy())
    h = ((0.012 - t) * MM).reshape(GX.shape)            # hardware height relative to the saddle top (negative)
    rr = np.hypot(GX, GY)
    core = rr < R_top
    hit = np.isfinite(h)
    info = dict(kind="saddle", support=float(hit[core].mean()))
    if hit[core].mean() < 0.3:
        info.update(ok=False, why="no hardware under site"); return None, info
    hc = h[core & hit]
    h_top = float(np.percentile(hc, 92))
    info["contact"] = float((hit[core] & (h[core] >= h_top - 2.5)).mean())
    H = -h_top
    info.update(height_mm=H)
    if info["contact"] < min_contact:
        info.update(ok=False, why="too little contact area (%.0f%%)" % (100 * info["contact"])); return None, info
    if H < 2.6:
        info.update(ok=False, why="gap too small for a saddle (%.1f mm)" % H); return None, info
    if H > 40:
        info.update(ok=False, why="hardware too far (%.0f mm)" % H); return None, info
    floor = h_top - 5.0
    hb = np.where(hit, np.maximum(h, floor), floor) + 0.15          # 0.15 mm adhesive film
    z = (np.arange(h_top - 5.6, 0.6, res) + 0.0417).astype(np.float32)
    Z = z[None, None, :]
    r3 = rr[:, :, None]
    foot = np.clip(1.0 - (Z - h_top) / 4.0, 0.0, 1.0)             # 1 at the base -> 0 at 4 mm above it
    r_body = R_top + np.minimum(np.clip(-Z, 0, None) * 0.15, 2.0) + 3.6 * foot * foot
    f = np.maximum(r3 - r_body, Z)                                 # flat top at Z = 0
    f = np.maximum(f, hb[:, :, None] - Z)                          # conformal underside
    f = np.maximum(f, -np.maximum(r3 - 1.25, -(Z + min(H - 0.8, 7.0))))      # 2.5 mm pilot for the M3 screw
    if H > 8.0:                                                    # cable-tie waist on the taller ones
        zc = -4.0
        f = np.maximum(f, -np.maximum(np.abs(Z - zc) - 1.7, (r_body - 1.2) - r3))
    f = np.where(np.abs(f) < 2e-4, 2e-4, f)
    f = np.pad(f.astype(np.float32), 1, constant_values=BIG)
    if f.min() > 0:
        info.update(ok=False, why="empty"); return None, info
    v, faces, _, _ = measure.marching_cubes(f, level=0.0)
    v -= 1.0
    lx = g[0] + v[:, 0] * res; ly = g[0] + v[:, 1] * res; lz = z[0] + v[:, 2] * res
    P = O + (lx[:, None] * tu + ly[:, None] * tv + lz[:, None] * n) / MM
    m = trimesh.Trimesh(P, faces, process=True)
    if m.volume < 0:
        m.invert()
    comps = m.split(only_watertight=False)
    if len(comps) > 1:
        m = max(comps, key=lambda c: abs(c.volume))
    info.update(ok=True, volume_cm3=float(abs(m.volume) * 1e6), watertight=bool(m.is_watertight))
    info["_local"] = trimesh.Trimesh(np.stack([lx, ly, lz], axis=1), faces, process=True)
    return m, info
