import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys
import numpy as np
sys.path.insert(0, _ROOT)
from panelgen.hw import Hardware

hw = Hardware()
for body in sys.argv[1:]:
    V, F, PID, parts = hw.raw(body)
    T = hw.rb.T_rest[body]
    W = V @ T[:3, :3].T + T[:3, 3]
    lo, hi = W.min(0), W.max(0)
    print(f"== {body}  world bbox x[{lo[0]*1000:.0f},{hi[0]*1000:.0f}] y[{lo[1]*1000:.0f},{hi[1]*1000:.0f}] z[{lo[2]*1000:.0f},{hi[2]*1000:.0f}]")
    for i, p in enumerate(parts):
        vi = np.unique(F[PID == i])
        w = W[vi]
        lo, hi = w.min(0) * 1000, w.max(0) * 1000
        print(f"   {p:45s} x[{lo[0]:6.0f},{hi[0]:6.0f}] y[{lo[1]:6.0f},{hi[1]:6.0f}] z[{lo[2]:6.0f},{hi[2]:6.0f}]")
