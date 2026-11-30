"""Preview the master surfaces (no shells built): fit each region, export its surface with the automatic cuts opened
up, and render fast study views of it on the robot.

usage: python tools/forms.py <region regex | all> [preset,preset...]
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys, os, re, json, subprocess, time
import numpy as np
import trimesh
sys.path.insert(0, _ROOT)
from panelgen.hw import Hardware, mirror_world
from panelgen import design

ROOT = _ROOT
OUT = os.path.join(ROOT, "out", "forms")


def surface_mesh(rg, step=1):
    nt, nv = rg.nt, rg.nv
    TH, V = np.meshgrid(rg.th, rg.v, indexing="ij")
    P = rg.point(TH, V, rg.rho_m)
    Pw = P.reshape(-1, 3) @ rg.T_rest[:3, :3].T + rg.T_rest[:3, 3]
    keep = (rg.cut_sd > 1.0) if rg.cut_sd is not None else np.ones((nt, nv), bool)
    idx = np.arange(nt * nv).reshape(nt, nv)
    ii = np.arange(nt if rg.periodic else nt - 1)
    i2 = (ii + 1) % nt
    a = idx[ii][:, :-1]; b = idx[i2][:, :-1]; c = idx[i2][:, 1:]; d = idx[ii][:, 1:]
    ok = keep[ii][:, :-1] & keep[i2][:, :-1] & keep[i2][:, 1:] & keep[ii][:, 1:]
    F = np.concatenate([np.stack([a[ok], b[ok], c[ok]], 1), np.stack([a[ok], c[ok], d[ok]], 1)])
    m = trimesh.Trimesh(Pw, F, process=False)
    m.remove_unreferenced_vertices()
    return m


def main():
    pat = sys.argv[1] if len(sys.argv) > 1 else "all"
    presets = sys.argv[2] if len(sys.argv) > 2 else "full"
    os.makedirs(OUT, exist_ok=True)
    hw = Hardware()
    R = design.regions(hw)
    for name in design.ORDER:
        if pat != "all" and not re.search(pat, name):
            continue
        rg = R[name]
        t0 = time.time()
        rg.probe(); rg.occ_shell = None; rg.fit()
        rep = rg.report()
        m = surface_mesh(rg)
        m.export(os.path.join(OUT, name + ".ply"))
        if not rg.symmetric:
            mr = trimesh.Trimesh(mirror_world(m.vertices), m.faces[:, ::-1], process=False)
            mr.export(os.path.join(OUT, name + "_R.ply"))
        extra = ""
        if rg.form is not None:
            extra = " planes=%d iters=%d" % (sum(len(b["d"]) for b in rg.blocks), rg.form_iters)
        print(f"[{name}] {time.time() - t0:4.0f}s grid={rep['grid']} gap med={rep['gap_mm']['med']:.0f} p90={rep['gap_mm']['p90']:.0f} "
              f"min={rep['gap_mm']['min']:.1f} cut_hw={rep['cut_hw'] * 100:.0f}% cut_sweep={rep['cut_sweep'] * 100:.0f}%" + extra, flush=True)
    if presets != "none":
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "study.py"), presets, "--forms"])


if __name__ == "__main__":
    main()
