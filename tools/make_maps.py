"""Unwrapped diagnostic maps of regions: master radius, hardware apertures (red) and sweep cuts (blue).
usage: python tools/make_maps.py region [region ...]"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, _ROOT)
from panelgen.hw import Hardware
from panelgen.design import regions
from panelgen.build import Shells, OUT
import json

hw = Hardware(); R = regions(hw)
mf = os.path.join(OUT, "manifest.json")
man = json.load(open(mf)) if os.path.exists(mf) else {"parts": {}}
sh = Shells(hw, man)
for name in sys.argv[1:]:
    rg = R[name]; rg.probe(); rg.add_shells(sh); rg.fit()
    ext = [np.degrees(rg.th0), np.degrees(rg.th1), 0, rg.L * 1000]
    fig, ax = plt.subplots(1, 2, figsize=(18, 9))
    core = np.where(np.isfinite(rg.rho_core), rg.rho_core, np.nan) * 1000
    ax[0].imshow(core.T, origin="lower", extent=ext, aspect="auto", cmap="viridis"); ax[0].set_title(name + ": hardware radius mm")
    im = ax[1].imshow((rg.rho_m * 1000).T, origin="lower", extent=ext, aspect="auto", cmap="gray")
    ov = np.zeros(rg.rho_m.T.shape + (4,))
    ov[rg.cut_sweep.T] = [0.1, 0.3, 1, 0.55]
    ov[rg.cut_hw.T] = [1, 0.1, 0.1, 0.7]
    ax[1].imshow(ov, origin="lower", extent=ext, aspect="auto")
    ax[1].contour(np.degrees(rg.th), rg.v * 1000, (rg.bump * 1000).T, levels=[2, 5, 10, 20], colors="y", linewidths=0.6)
    ax[1].set_title(f"master radius mm (lift {rg.lift * 1000:.1f}, bump max {rg.bump.max() * 1000:.0f}); red = hardware through skin, blue = sweep cut")
    for a in ax:
        a.grid(True, color="w", alpha=0.3); a.set_xlabel("theta deg"); a.set_ylabel("v mm")
        a.set_xticks(np.arange(np.ceil(ext[0] / 30) * 30, ext[1] + 1, 30))
    fig.colorbar(im, ax=ax[1], fraction=0.03)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "study", f"map_{name}.png"), dpi=70)
    print(name, rg.report())
