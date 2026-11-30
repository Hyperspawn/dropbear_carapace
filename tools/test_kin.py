import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys, json, time
import numpy as np
sys.path.insert(0, _ROOT)
from panelgen.kin import Robot, inv
from scipy.spatial.transform import Rotation as R

rb = Robot(_os.path.join(_ROOT, "data", "robot"))


def rel_angle(T, a, b):
    Rr = (inv(T[a]) @ T[b])[:3, :3] @ (inv(rb.T_rest[a]) @ rb.T_rest[b])[:3, :3].T
    return np.degrees(np.linalg.norm(R.from_matrix(Rr).as_rotvec()))


def sweep(name, joint, values, passive, watch):
    q = {}
    print("==", name)
    for v in values:
        t = time.time()
        q, T, res = rb.solve({joint: np.radians(v)}, q_init=q, passive=passive)
        print(f"  {joint}={v:6.1f}  res={res:8.4f}  " + "  ".join(f"{a.split('_')[1][:8]}>{b[3:22]}={rel_angle(T, a, b):6.1f}" for a, b in watch) + f"  ({time.time() - t:.2f}s)")
    return q


LL = rb.limb_joints(["LL_"])
print(len(LL), "LL tree joints")
passive_knee = [j for j in LL if j not in ("LL_knee_actuator_joint", "LL_Revolute67", "LL_Revolute81") and rb.dof[j] > 0]
sweep("knee", "LL_knee_actuator_joint", [0, 5, 10, 15, 20, 25, 30], passive_knee,
      [("LL_RMD_X10_S2_MIR4__3_Stator_1", "LL_bearingstrap_1"), ("LL_RMD_X10_S2_MIR4__3_Stator_1", "LL_double_bracket_10deg_MIR_MIR_MIR_1"),
       ("LL_bearingstrap_1", "LL_double_bracket_10deg_MIR_MIR_MIR_1"), ("LL_RMD_X10_S2_MIR4__3_Stator_1", "LL_bearingstrap_inner_thigh_1")])
passive_ank = [j for j in LL if j not in ("LL_knee_actuator_joint", "LL_Revolute67", "LL_Revolute81") and rb.dof[j] > 0]
for jn in ("LL_Revolute67", "LL_Revolute81"):
    sweep("ankle " + jn, jn, [0, 10, 20, 30, 40, 50, 60], passive_ank,
          [("LL_double_bracket_10deg_MIR_MIR_MIR_1", "LL_skateboard_bearing_left_2"), ("LL_double_bracket_10deg_MIR_MIR_MIR_1", "LL_basis_left_1")])
    sweep("ankle " + jn, jn, [0, -10, -20, -30, -40, -50], passive_ank,
          [("LL_double_bracket_10deg_MIR_MIR_MIR_1", "LL_skateboard_bearing_left_2"), ("LL_double_bracket_10deg_MIR_MIR_MIR_1", "LL_basis_left_1")])
LH = rb.limb_joints(["LH_"])
pas = [j for j in LH if j not in ("LH_elbow_joint", "LH_pitch", "LH_roll", "LH_wrist_roll") and rb.dof[j] > 0]
sweep("elbow", "LH_elbow_joint", [0, 5, 10, 15, 20, 25, 30], pas,
      [("LH_RMD_X8_Pro_MIR8_MIR1__3__1", "LH_6mm_bearing__4__1"), ("LH_RMD_X8_Pro_MIR8_MIR1__3__1", "LH_6mm_bearing__9__1")])
