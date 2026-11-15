"""MagSeat: the hardware-side half of every magnetic mount.

Each panel boss ends in a 45-degree male cone with a recessed disc magnet.  The matching MagSeat is a short tower whose
base is moulded to the actual hardware underneath (height field ray-cast along the mount axis) so it keys onto the part
it sits on, with a female cone + magnet pocket on top.  Shear is carried by the cones, the magnets only hold it shut.
Fixing: adhesive on the conformal base plus a cable-tie waist groove; a 3.2 mm centre bore takes an optional M3 screw
and lets a magnet be pushed back out.
"""
import numpy as np
from skimage import measure
import trimesh
from .panel import smax, BIG

MM = 1000.0


def seat_probe(hw, mesh, fr, r=7.0):
    """Quick feasibility test of a mount site: fraction of the footprint with hardware under it, seat height H (mm)
    from the mating plane to the hardware, and how uneven that hardware is."""
    n, tu, tv = fr["n"], fr["tu"], fr["tv"]
    O = fr["p"] - n * (fr["boss_depth"] / MM)
    g = np.linspace(-r, r, 8)
    GX, GY = np.meshgrid(g, g, indexing="ij")
    m = np.hypot(GX, GY) <= r * 1.08
    origins = O + (GX[m][:, None] * tu + GY[m][:, None] * tv) / MM + n * 0.004
    t = hw.ray_first(mesh, origins, np.broadcast_to(-n, origins.shape).copy())
    h = (0.004 - t) * MM
    hit = np.isfinite(h)
    if hit.sum() < 4:
        return dict(support=float(hit.mean()), H=1e9, relief=1e9, contact=0.0)
    hc = h[hit]
    h_top = np.percentile(hc, 90)
    # contact: share of the footprint whose hardware lies within 2.5 mm of the main contact level
    contact = float((hit & (h >= h_top - 2.5)).mean())
    return dict(support=float(hit.mean()), H=float(-h_top), relief=float(h_top - np.percentile(hc, 10)), contact=contact)


def build_seat(hw, body, fr, o, res=0.3, exclude=None):
    """fr: site frame from Panel.site_frames() (body-local metres). Returns (mesh | None, info)."""
    n, tu, tv = fr["n"], fr["tu"], fr["tv"]
    z_b = fr["boss_depth"]
    O = fr["p"] - n * (z_b / MM)                       # mating plane centre (boss tip)
    R_out = 16.5
    g = np.arange(-R_out, R_out + 1e-6, res)
    GX, GY = np.meshgrid(g, g, indexing="ij")
    origins = O + (GX.ravel()[:, None] * tu + GY.ravel()[:, None] * tv) / MM + n * 0.004
    mesh = hw.mesh(body, exclude=exclude)
    t = hw.ray_first(mesh, origins, np.broadcast_to(-n, origins.shape).copy())
    h = (0.004 - t) * MM                               # hardware top height above mating plane (negative), mm
    h = h.reshape(GX.shape)
    rr = np.hypot(GX, GY)
    core = rr < o["boss_r"]
    hit = np.isfinite(h)
    info = dict(support=float(hit[core].mean()))
    if hit[core].mean() < 0.3:
        info["ok"] = False; info["why"] = "no hardware under site"
        return None, info
    hc = h[core & hit]
    h_top = float(np.percentile(hc, 90))               # where the seat mostly sits
    info["contact"] = float((hit[core] & (h[core] >= h_top - 2.5)).mean())
    if info["contact"] < 0.35:
        info["ok"] = False; info["why"] = "too little contact area (%.0f%%)" % (100 * info["contact"])
        return None, info
    H = -h_top                                         # tower height mating plane -> hardware
    info.update(height_mm=H, relief_mm=float(np.percentile(hc, 90) - np.percentile(hc, 10)))
    if H < 3.6:
        info["ok"] = False; info["why"] = "gap too small for a seat (%.1f mm)" % H
        return None, info
    if H > 60:
        info["ok"] = False; info["why"] = "hardware too far (%.0f mm)" % H
        return None, info
    # base: follow the hardware, but never dive more than 5 mm below the main contact level (keeps it printable)
    floor = h_top - 5.0
    hb = np.where(hit, np.maximum(h, floor), floor) + 0.15          # 0.15 mm adhesive film
    cone, rb = o["cone"], o["boss_r"]
    rm = o["magnet_d"] / 2 + o["magnet_fit"]
    z_rim = cone - 0.25                                # rim height above mating plane
    z = (np.arange(h_top - 5.6, z_rim + 0.6, res) + 0.0417).astype(np.float32)
    Z = z[None, None, :]
    r3 = rr[:, :, None]
    # tower profile: slender at the top, flaring into a bonding foot
    r_top = rb + 0.15 + z_rim + 1.3
    depth = np.clip(-Z, 0, None)
    foot = np.clip(1.0 - (Z - h_top) / 3.5, 0.0, 1.0)             # 1 at the base -> 0 at 3.5 mm above it
    r_body = r_top + np.minimum(depth * 0.18, 2.5) + 3.2 * foot * foot
    f = np.maximum(r3 - r_body, Z - z_rim)
    f = np.maximum(f, hb[:, :, None] - Z)                          # conformal underside
    # female cone (seat for the boss tip) and its flat floor
    r_cone = (rb - cone) + np.clip(Z, 0, None) + 0.15
    recess = np.maximum(r3 - r_cone, -(Z + 0.12))
    f = np.maximum(f, -recess)
    # magnet pocket below the recess floor
    pocket = np.maximum(r3 - rm, np.maximum(Z + 0.1, -(Z + 0.12 + o["magnet_h"] + 0.1)))
    f = np.maximum(f, -pocket)
    # centre bore (M3 / magnet push-out)
    f = np.maximum(f, -(r3 - 1.6))
    # cable-tie waist groove on taller seats
    if H > 9.0:
        zc = -(0.12 + o["magnet_h"] + 2.6)
        groove = np.maximum(np.abs(Z - zc) - 1.7, (r_body - 1.3) - r3)
        f = smax(f, -groove, 0.3)
    f = np.where(np.abs(f) < 2e-4, 2e-4, f)
    f = np.pad(f.astype(np.float32), 1, constant_values=BIG)
    if f.min() > 0:
        info["ok"] = False; info["why"] = "empty"
        return None, info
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
    # local print frame (mm): z up along the mount axis, origin on the mating plane
    local = np.stack([lx, ly, lz], axis=1)
    info["_local"] = trimesh.Trimesh(local, faces, process=True)
    return m, info
