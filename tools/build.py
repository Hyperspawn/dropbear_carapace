"""usage: python tools/build.py [--draft] [id_regex ...]   (no ids = clean rebuild of everything)

--draft builds at half resolution without printed saddles: for looking at the layout, not for printing.

Each region is built in its own Python process, in priority order, so the memory one region needs is given back
before the next one starts (the shells of earlier regions are read back from out/assembly).
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys, time, os, glob, re, subprocess
sys.path.insert(0, _ROOT)

t = time.time()
args = sys.argv[1:]
draft = "--draft" in args
region = args[args.index("--region") + 1] if "--region" in args else None
only = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--region")] or None

if region is None:
    from panelgen.design import ORDER
    from panelgen.panels import specs
    from panelgen.build import OUT
    if only is None:
        # full rebuild: clear this tool's own previous outputs so stale parts never linger
        for pat in ("assembly/*.ply", "print/panels/*.stl", "print/magseats/*.stl", "print/saddles/*.stl", "manifest.json"):
            for f in glob.glob(os.path.join(OUT, pat)):
                os.remove(f)
    S = specs()
    for name in ORDER:
        ids = [sp["id"] for sp in S if sp["region"] == name and (only is None or any(re.search(o, sp["id"]) for o in only))]
        if not ids:
            continue
        cmd = [sys.executable, os.path.abspath(__file__), "--region", name] + (["--draft"] if draft else []) + (only or [])
        r = subprocess.run(cmd)
        if r.returncode != 0:
            print(f"[{name}] build process failed with code {r.returncode}", flush=True)
    print("total %.0fs" % (time.time() - t), flush=True)
else:
    from panelgen.hw import Hardware
    from panelgen.design import regions, ORDER
    from panelgen.panels import specs
    from panelgen.build import build_all
    hw = Hardware()
    S = [sp for sp in specs() if sp["region"] == region]
    build_all(S, regions(hw), ORDER, hw=hw, only=only, draft=draft)
