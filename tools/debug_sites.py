import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys
import numpy as np
sys.path.insert(0, _ROOT)
from panelgen.hw import Hardware
from panelgen.design import regions
from panelgen.panels import specs
from panelgen.panel import Panel, dist_lines
from panelgen.mounts import seat_probe

hw = Hardware()
R = regions(hw)
for pid in sys.argv[1:]:
    sp = [s for s in specs() if s["id"] == pid][0]
    rg = R[sp["region"]]
    if not hasattr(rg, "rho_m"):
        rg.probe(); rg.fit()
    kw = {k: v for k, v in sp.items() if k not in ("id", "region", "mirror", "tone", "name", "seat_exclude")}
    p = Panel(rg, pid, **kw)
    p._grid(); p._fields()
    o = p.o; t = o["skin"]; gap = p.gap_own
    inside = p.d2 < 0
    m1 = p.d2 < -o.get("site_margin", 15.0)
    m2 = m1 & (gap > 9.0)
    m3 = m2 & (gap < o.get("max_gap", 60.0))
    m4 = m3 & (p.depth_max > t + o["magnet_h"] + 0.6 + 1.6)
    print(f"== {pid}: inside {inside.sum()}  margin {m1.sum()}  gap>9 {m2.sum()}  gap<max {m3.sum()}  depth {m4.sum()}")
    g = gap[m1]
    print("   gap in margin zone: no-hw %.0f%%  pct [5,25,50,75,95] =" % (100 * (g <= 0).mean()), np.round(np.percentile(g[g > 0], [5, 25, 50, 75, 95]), 1) if (g > 0).any() else "-")
    print("   depth_max in margin zone pct:", np.round(np.percentile(p.depth_max[m1], [5, 25, 50, 75, 95]), 1))
    idx = np.argwhere(m4)[::37]
    mesh = hw.mesh(rg.body)
    stats = []
    for i, j in idx[:400]:
        fr = p._frame_at(i, j); fr["boss_depth"] = p._boss_depth(i, j)
        pr = seat_probe(hw, mesh, fr)
        stats.append((pr["support"], pr["H"], pr["relief"]))
    if stats:
        s = np.array(stats)
        print(f"   probes {len(s)}: support>=0.7 {(s[:, 0] >= 0.7).mean():.2f}  H in [3.7,46] {((s[:, 1] >= 3.7) & (s[:, 1] <= 46)).mean():.2f}  relief<7 {(s[:, 2] < 7).mean():.2f}  all {((s[:, 0] >= 0.7) & (s[:, 1] >= 3.7) & (s[:, 1] <= 46) & (s[:, 2] < 7)).mean():.2f}")
        good = s[s[:, 0] >= 0.7]
        if len(good):
            print("   H pct of supported:", np.round(np.percentile(good[:, 1], [5, 25, 50, 75, 95]), 1), " relief pct:", np.round(np.percentile(good[:, 2], [25, 50, 75]), 1))
