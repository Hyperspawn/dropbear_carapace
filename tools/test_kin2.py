import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys
import numpy as np
sys.path.insert(0, _ROOT)
from panelgen.kin import Robot, inv
from scipy.optimize import least_squares

rb = Robot(_os.path.join(_ROOT, "data", "robot"))


def per_closure(T, prefix):
    out = {}
    for jn in rb.closures:
        if not jn.startswith(prefix):
            continue
        j = rb.joints[jn]
        A = T[j["body0"]] @ rb.F0[jn]; B = T[j["body1"]] @ rb.F1[jn]
        C = inv(A) @ B; C0 = rb.C0[jn]
        dp = np.linalg.norm(C[:3, 3] - C0[:3, 3]) * 1000
        a = rb.axis[jn]; b0 = C0[:3, :3].T @ a
        da = np.degrees(np.arcsin(min(1, np.linalg.norm(np.cross(a, C[:3, :3] @ b0)))))
        out[jn] = (round(dp, 3), round(da, 3), j["type"], j["body0"][3:], j["body1"][3:], j.get("axis"))
    return out


LH = rb.limb_joints(["LH_"])
print("LH tree joints:", [(j, rb.joints[j]["body0"][3:20], rb.joints[j]["body1"][3:20], rb.parent[[b for b, jj in rb.tree_joint_of.items() if jj == j][0]][2]) for j in LH])
pas = [j for j in LH if j not in ("LH_elbow_joint", "LH_yaw", "LH_pitch", "LH_roll", "LH_wrist_roll") and rb.dof[j] > 0]
print("passive", pas)
q, T, res = rb.solve({"LH_elbow_joint": np.radians(10)}, passive=pas)
print("res", res, {k: (np.degrees(v) if np.ndim(v) == 0 else v) for k, v in q.items()})
for k, v in per_closure(T, "LH_").items():
    print("  ", k, v)

LL = rb.limb_joints(["LL_"])
pas = [j for j in LL if j not in ("LL_knee_actuator_joint", "LL_Revolute67", "LL_Revolute81") and rb.dof[j] > 0]
print("LL passive", pas)
q = {}
for v in (5, 10, 15, 20, 25, 30):
    q, T, res = rb.solve({"LL_knee_actuator_joint": np.radians(v)}, q_init=q, passive=pas)
print("knee 30 res", res)
for k, v in per_closure(T, "LL_").items():
    print("  ", k, v)
