"""Standing-pose gaps between limbs, bare and with shells: leg to leg, and leg to the hanging hand / forearm.

The clearance audit sweeps one limb at a time, so pairs whose distance depends on two limbs are reported there as
'cross'.  This gives the margin those pairs start from.  usage: python tools/limbgap.py
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys, os, json
import numpy as np
import trimesh
from scipy.spatial import cKDTree
sys.path.insert(0, _ROOT)
from panelgen.hw import Hardware

ROOT = _ROOT
hw = Hardware(); rb = hw.rb
man = json.load(open(os.path.join(ROOT, "out", "manifest.json")))["parts"]


def hw_pts(pred):
    out = []
    for b in rb.order:
        if pred(b):
            p = hw.surface_points(b, spacing=0.002); T = rb.T_rest[b]
            if len(p):
                out.append(p @ T[:3, :3].T + T[:3, 3])
    return np.vstack(out)


def shell_pts(pred):
    out = []
    for name, part in man.items():
        if pred(part["body"]):
            out.append(np.asarray(trimesh.load(os.path.join(ROOT, "out", "assembly", name + ".ply"), process=False).vertices)[::7])
    return np.vstack(out) if out else np.zeros((0, 3))


def gap(a, b):
    d, i = cKDTree(b).query(a, k=1)
    j = int(np.argmin(d))
    return float(d[j]) * 1000, a[j]


legL = lambda b: b.startswith("LL_")
legR = lambda b: b.startswith("RL_")
armL = lambda b: b.startswith("LH_shoulder_ex") or b.startswith("LH_6mm_bearing__4")
res = {}
hL, hR, hA = hw_pts(legL), hw_pts(legR), hw_pts(armL)
sL, sR = shell_pts(legL), shell_pts(legR)
sA = shell_pts(lambda b: b.startswith("LH_6mm_bearing__4"))
for label, a, b in (("leg to leg, bare", hL, hR), ("leg to leg, shelled", np.vstack([hL, sL]), np.vstack([hR, sR])),
                    ("leg to hanging hand/forearm, bare", hL, hA),
                    ("leg to hanging hand/forearm, shelled", np.vstack([hL, sL]), np.vstack([hA, sA]))):
    d, p = gap(a, b)
    res[label] = round(d, 1)
    print(f"{label:40s} {d:6.1f} mm   at z = {p[2]:.2f} m")
json.dump(res, open(os.path.join(ROOT, "out", "limbgap.json"), "w"), indent=1)
