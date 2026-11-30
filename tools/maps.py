"""Unwrapped design maps of the regions: facets (colour), cuts (black), height contours in the robot frame (world z,
labelled in mm), frame-strut mount candidates (dots) and the shell outlines drawn on top.

usage: python tools/maps.py <region regex | all>
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys, os, re, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, _ROOT)
from panelgen.hw import Hardware
from panelgen import design, panels
from panelgen.build import Shells, OUT


def main():
    pat = sys.argv[1] if len(sys.argv) > 1 else "all"
    hw = Hardware(); R = design.regions(hw)
    mf = os.path.join(OUT, "manifest.json")
    man = json.load(open(mf)) if os.path.exists(mf) else {"parts": {}}
    sh = Shells(hw, man)
    specs = panels.specs()
    for name in design.ORDER:
        if pat != "all" and not re.search(pat, name):
            continue
        rg = R[name]; rg.probe(); rg.add_shells(sh); rg.fit()
        ext = [np.degrees(rg.th0), np.degrees(rg.th1), 0, rg.L * 1000]
        TH, V = np.meshgrid(rg.th, rg.v, indexing="ij")
        P = rg.point(TH, V, rg.rho_m)
        Pw = P @ rg.T_rest[:3, :3].T + rg.T_rest[:3, 3]
        if rg.form is not None:
            best = np.full(P.shape[:2], -1e9); idx = np.zeros(P.shape[:2], int); off = 0
            for b in rg.blocks:
                g = P @ b["N"].T - b["d"]
                j = g.argmax(axis=2); gm = g.max(axis=2)
                take = gm > best
                best = np.where(take, gm, best); idx = np.where(take, j + off, idx); off += len(b["d"])
        else:
            idx = np.zeros(P.shape[:2], int)
        ok = (rg.cut_sd > 0) if rg.cut_sd is not None else np.ones(idx.shape, bool)
        w = max(9.0, min(26.0, (ext[1] - ext[0]) / 360.0 * 2 * np.pi * rg.r_nom * 1000 / 28.0))
        h = max(6.0, min(22.0, rg.L * 1000 / 28.0))
        fig, ax = plt.subplots(figsize=(w, h))
        img = plt.get_cmap("tab20")(idx % 20)
        img[..., :3] = 0.55 + 0.45 * img[..., :3]
        img[~ok] = [0.08, 0.08, 0.1, 1]
        ax.imshow(np.transpose(img, (1, 0, 2)), origin="lower", extent=ext, aspect="auto")
        for comp, col, lv in ((2, "k", 50),):
            z = Pw[..., comp] * 1000
            cs = ax.contour(np.degrees(rg.th), rg.v * 1000, z.T, levels=np.arange(np.floor(z.min() / lv) * lv, z.max(), lv), colors=col, linewidths=0.5)
            ax.clabel(cs, fmt="z%.0f", fontsize=7)
        gap = np.where(np.isfinite(rg.gap_own), rg.gap_own * 1000, np.nan)
        ax.contour(np.degrees(rg.th), rg.v * 1000, gap.T, levels=[12, 25], colors=["#aa5500", "#cc0000"], linewidths=0.5)
        try:
            from panelgen.mounts import strut_sites
            for s in strut_sites(rg):
                ax.plot(np.degrees(s["th"]), s["v"] * 1000, "o", ms=3, color="m" if s["ok"] else "0.6")
        except Exception as e:
            print("no strut sites:", e)
        for sp in specs:
            if sp["region"] != name:
                continue
            x, y = sp["outline"].exterior.xy
            for shift in (-360, 0, 360):
                ax.plot(np.array(x) + shift, y, "-", color="w", lw=2.2); ax.plot(np.array(x) + shift, y, "-", color="r", lw=1.0)
            c = sp["outline"].representative_point()
            ax.text(c.x, c.y, sp["id"], color="r", fontsize=10, ha="center")
        ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3])
        ax.set_xticks(np.arange(np.ceil(ext[0] / 15) * 15, ext[1] + 1, 15)); ax.tick_params(axis="x", labelsize=7, rotation=90)
        ax.set_yticks(np.arange(0, ext[3] + 1, 20)); ax.tick_params(axis="y", labelsize=7)
        ax.grid(True, color="w", alpha=0.35, lw=0.4)
        ax.set_title(f"{name}: facets (colour), cut (black), world z (black lines), gap to hardware 12 / 25 mm (brown / red)")
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, "study", f"map_{name}.png"), dpi=75)
        plt.close(fig)
        print(name, "ok", flush=True)


if __name__ == "__main__":
    main()
