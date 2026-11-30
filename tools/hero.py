"""Cycles hero renders (gentle on the GPU).  usage: python tools/hero.py [bone|obsidian|stealth] [view_name_regex]"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys, os, json, subprocess, re

ROOT = _ROOT
BL = _os.environ.get("BLENDER", "blender")
YC = -0.0697
cw = sys.argv[1] if len(sys.argv) > 1 else "bone"
filt = sys.argv[2] if len(sys.argv) > 2 else None
views = [
    dict(name="hero_34", cam=[3.5, 2.5 + YC, 1.50], target=[0, YC, 0.99], lens=70),
    dict(name="hero_front", cam=[6.3, YC, 1.15], target=[0, YC, 1.06], lens=95),
    dict(name="hero_back34", cam=[-3.5, 2.5 + YC, 1.55], target=[0, YC, 0.99], lens=70),
    dict(name="detail_torso", cam=[1.55, 0.95 + YC, 1.68], target=[0.06, YC, 1.45], lens=85, res=[1600, 1600]),
    dict(name="detail_back", cam=[-1.6, 0.9 + YC, 1.66], target=[-0.06, YC, 1.43], lens=85, res=[1600, 1600]),
    dict(name="detail_hand", cam=[1.25, 0.95, 1.30], target=[-0.02, 0.15, 1.15], lens=85, res=[1400, 1700]),
    dict(name="detail_leg", cam=[1.75, 1.35, 0.80], target=[0.04, 0.0, 0.62], lens=85, res=[1300, 1900]),
    dict(name="inside_thigh", cam=[-0.55, 0.22, 1.05], target=[0.07, 0.03, 0.93], lens=55, res=[1500, 1500],
         panels_only=True, only=[r"^TF-L"], no_floor=True),
    dict(name="inside_shin", cam=[-0.40, -0.16, 0.50], target=[0.09, 0.02, 0.44], lens=60, res=[1400, 1800],
         panels_only=True, only=[r"^SF[UL]-L"], no_floor=True),
]
if filt:
    views = [v for v in views if re.search(filt, v["name"])]
out = os.path.join(ROOT, "out", "renders", cw)
os.makedirs(out, exist_ok=True)
# Two passes so the scene fits in GPU memory: outside views use render-weight shells and no MagSeats (they are hidden
# under the shells anyway); inside views load only the shells they show, at full resolution, with their seats.
passes = [("ext", [v for v in views if not v.get("panels_only")], dict(seats=False, assembly_lod=os.path.join(ROOT, "out", "assembly_lod"))),
          ("int", [v for v in views if v.get("panels_only")], dict(seats=True, load_only=[r for v in views if v.get("panels_only") for r in v["only"]]))]
for tag, vs, extra in passes:
    if not vs:
        continue
    spec = dict(out=out, manifest=os.path.join(ROOT, "out", "manifest.json"), assembly=os.path.join(ROOT, "out", "assembly"),
                colorway=cw, samples=56, res=[1400, 2000], views=vs, rest_s=25, gpu_resume_c=58,
                save_blend=os.path.join(ROOT, "out", "scene", f"Dropbear_Carapace_{cw}.blend") if (tag == "ext" and not filt) else None)
    spec.update(extra)
    sp = os.path.join(ROOT, "out", "renders", f"_spec_{cw}_{tag}.json")
    json.dump(spec, open(sp, "w"), indent=1)
    r = subprocess.run([BL, "-b", os.path.join(ROOT, "out", "scene", "robot_base.blend"), "--python",
                        os.path.join(ROOT, "tools", "bl_hero.py"), "--", sp], capture_output=True, text=True)
    print(chr(10).join(l for l in r.stdout.splitlines() if l.startswith("RENDERED") or "GPU setup" in l or "Error" in l))
    if r.returncode != 0 or "Error" in r.stderr:
        print(r.stderr[-1500:])
