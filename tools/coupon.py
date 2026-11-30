"""Mount test coupon: print this before anything else.

usage: python tools/coupon.py   ->  out/print/test/mount_coupon.stl  (78 x 26 x 5.2 mm, prints flat side down, no supports)

A strip of shell skin with three MagNut bosses exactly as the shells carry them, with cup bores of 12.2, 12.4 and
12.6 mm (the shells use 12.4; the clipped corner marks the 12.2 end).  Glue a steel disc into each cup and try them on a
magnet screwed to a T-nut: the cup should drop over the magnet without force and without rattle.  If 12.4 is not the
one that fits your printer, set CUP_R in panelgen/mounts.py to half the bore that does and rebuild.
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os, sys
import numpy as np
from skimage import measure
import trimesh
sys.path.insert(0, _ROOT)
from panelgen.mounts import BOSS_R, TIP, SEAT, POT_D

ROOT = _ROOT
res = 0.1
SKIN0, SKIN1 = SEAT + 1.2, SEAT + 2.2          # 1 mm skin, its inner face 1.2 mm above the disc seat
# the grid is offset a little so no designed face falls exactly on a node (that makes degenerate triangles)
x = np.arange(-40, 40 + 1e-6, res) + 0.0417; y = np.arange(-14, 14 + 1e-6, res) + 0.0417; z = np.arange(TIP - 0.5, SKIN1 + 0.5, res) + 0.0417
X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
box = lambda hx, hy, z0, z1: np.maximum(np.maximum(np.abs(X) - hx, np.abs(Y) - hy), np.maximum(z0 - Z, Z - z1))
f = box(39, 13, SKIN0, SKIN1)
f = np.maximum(f, -(X - Y) - (39 + 13 - 7))    # clipped corner at (-x, +y): the 12.2 mm end
for cx, bore in ((-26.0, 12.2), (0.0, 12.4), (26.0, 12.6)):
    r = np.hypot(X - cx, Y)
    boss = np.maximum(r - BOSS_R, np.maximum(TIP - Z, Z - SKIN0 - 0.05))
    f = np.minimum(f, boss)
    cup = np.maximum(r - bore / 2, Z - SEAT)   # open downward: magnet (lower 2 mm) + disc (top 1 mm)
    f = np.maximum(f, -cup)
f = np.where(np.abs(f) < 2e-4, 2e-4, f)
v, faces, _, _ = measure.marching_cubes(f.astype(np.float32), level=0.0, spacing=(res, res, res))
v += np.array([x[0], y[0], z[0]])
v[:, 2] = SKIN1 - v[:, 2]                      # flip: skin on the bed, cups up
m = trimesh.Trimesh(v, faces[:, ::-1], process=True)
import fast_simplification                      # the 0.1 mm grid gives a million triangles: far more than a coupon needs
v2, f2 = fast_simplification.simplify(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.int32), target_reduction=1.0 - 90000 / len(m.faces), agg=3)
m = trimesh.Trimesh(v2, f2, process=True)
if m.volume < 0:
    m.invert()
out = os.path.join(ROOT, "out", "print", "test")
os.makedirs(out, exist_ok=True)
m.export(os.path.join(out, "mount_coupon.stl"))
print("coupon", np.round(m.extents, 1), "mm, watertight", m.is_watertight, "volume %.1f cm3" % (m.volume / 1000),
      "| magnet %.0f mm, bores 12.2 / 12.4 / 12.6, cup depth %.1f mm" % (POT_D, SEAT - TIP))
