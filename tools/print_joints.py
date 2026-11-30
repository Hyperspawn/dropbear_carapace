import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys
import numpy as np
sys.path.insert(0, _ROOT)
from panelgen.kin import Robot

rb = Robot(_os.path.join(_ROOT, "data", "robot"))
pref = sys.argv[1] if len(sys.argv) > 1 else "LL_"
for jn, j in rb.joints.items():
    if not jn.startswith(pref) or j["body0"] is None:
        continue
    A = rb.T_rest[j["body0"]] @ rb.F0[jn]
    B = rb.T_rest[j["body1"]] @ rb.F1[jn]
    ax = A[:3, :3] @ rb.axis[jn]
    print(f"{jn:24s} {j['type'][:4]} excl={int(j['exclude'])} {j['body0'][3:30]:28s}->{j['body1'][3:30]:28s} "
          f"pA={np.round(A[:3, 3] * 1000, 1)} pB={np.round(B[:3, 3] * 1000, 1)} ax={np.round(ax, 2)}")
