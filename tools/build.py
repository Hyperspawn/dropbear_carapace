"""usage: python tools/build.py [--draft] [id_regex ...]   (no ids = clean rebuild of everything)

--draft builds at half resolution without MagSeats: for looking at the layout, not for printing.
"""
import sys, time, os, glob
sys.path.insert(0, r"H:\dropbear\dropbear_panels")
from panelgen.hw import Hardware
from panelgen.design import regions, ORDER
from panelgen.panels import specs
from panelgen.build import build_all, OUT

t = time.time()
args = sys.argv[1:]
draft = "--draft" in args
only = [a for a in args if not a.startswith("--")] or None
if only is None:
    # full rebuild: clear this tool's own previous outputs so stale parts never linger
    for pat in ("assembly/*.ply", "print/panels/*.stl", "print/magseats/*.stl", "manifest.json"):
        for f in glob.glob(os.path.join(OUT, pat)):
            os.remove(f)
hw = Hardware()
build_all(specs(), regions(hw), ORDER, hw=hw, only=only, draft=draft)
print("total %.0fs" % (time.time() - t))
