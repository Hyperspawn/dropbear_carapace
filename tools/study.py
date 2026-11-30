"""Render Workbench study views of the robot with the current panel set.
usage: python tools/study.py <preset|all> [name_filter_regex]
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys, os, json, subprocess, re

ROOT = _ROOT
BL = _os.environ.get("BLENDER", "blender")
TONES = {"A": [0.86, 0.85, 0.82], "B": [0.13, 0.14, 0.155], "C": [0.85, 0.33, 0.08], "S": [0.30, 0.31, 0.33]}
YC = -0.0697
PRESETS = {
    "full": [dict(name="full_34", target=[0, YC, 0.97], dir=[1, 0.85, 0.3], scale=2.05),
             dict(name="full_front", target=[0, YC, 0.97], dir=[1, 0, 0], scale=2.05),
             dict(name="full_back34", target=[0, YC, 0.97], dir=[-1, 0.8, 0.3], scale=2.05),
             dict(name="full_side", target=[0, YC, 0.97], dir=[0, 1, 0], scale=2.05)],
    "torso": [dict(name="torso_front", target=[0.05, YC, 1.48], dir=[1, 0.0, 0.05], scale=0.85, res=[1200, 1200]),
              dict(name="torso_34", target=[0.05, YC, 1.48], dir=[1, 0.8, 0.25], scale=0.85, res=[1200, 1200]),
              dict(name="torso_back", target=[-0.05, YC, 1.48], dir=[-1, 0.0, 0.05], scale=0.85, res=[1200, 1200]),
              dict(name="torso_back34", target=[-0.05, YC, 1.48], dir=[-1, 0.8, 0.25], scale=0.85, res=[1200, 1200])],
    "leg": [dict(name="leg_34", target=[0.04, 0.03, 0.62], dir=[1, 0.9, 0.2], scale=1.3, res=[900, 1400]),
            dict(name="leg_front", target=[0.04, 0.03, 0.62], dir=[1, 0, 0], scale=1.3, res=[900, 1400]),
            dict(name="leg_side", target=[0.04, 0.03, 0.62], dir=[0, 1, 0], scale=1.3, res=[900, 1400]),
            dict(name="leg_back34", target=[0.04, 0.03, 0.62], dir=[-1, 0.9, 0.2], scale=1.3, res=[900, 1400])],
    "arm": [dict(name="arm_34", target=[-0.03, 0.16, 1.40], dir=[1, 1, 0.2], scale=0.75, res=[900, 1200]),
            dict(name="arm_side", target=[-0.03, 0.16, 1.40], dir=[0, 1, 0], scale=0.75, res=[900, 1200]),
            dict(name="arm_back34", target=[-0.03, 0.16, 1.40], dir=[-1, 1, 0.2], scale=0.75, res=[900, 1200])],
    "head": [dict(name="head_34", target=[0.0, -0.0697, 1.84], dir=[1, 0.8, 0.15], scale=0.62, res=[1100, 1100]),
             dict(name="head_front", target=[0.0, -0.0697, 1.84], dir=[1, 0, 0.0], scale=0.62, res=[1100, 1100]),
             dict(name="head_side", target=[0.0, -0.0697, 1.84], dir=[0, 1, 0.0], scale=0.62, res=[1100, 1100]),
             dict(name="head_back34", target=[0.0, -0.0697, 1.84], dir=[-1, 0.8, 0.2], scale=0.62, res=[1100, 1100])],
    "hand": [dict(name="hand_34", target=[-0.01, 0.17, 1.18], dir=[1, 1, 0.15], scale=0.52, res=[1000, 1200]),
             dict(name="hand_front", target=[-0.01, 0.12, 1.15], dir=[1, 0, 0.05], scale=0.6, res=[1000, 1200]),
             dict(name="hand_back34", target=[-0.01, 0.12, 1.15], dir=[-1, 0.7, 0.15], scale=0.6, res=[1000, 1200])],
    "pelvis": [dict(name="pelvis_34", target=[0.0, YC, 1.15], dir=[1, 0.8, 0.25], scale=0.75, res=[1200, 1000]),
               dict(name="pelvis_back34", target=[0.0, YC, 1.15], dir=[-1, 0.8, 0.25], scale=0.75, res=[1200, 1000])],
}


def main():
    forms = "--forms" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--forms"]
    which = args[0] if len(args) > 0 else "full"
    filt = args[1] if len(args) > 1 else None
    man = json.load(open(os.path.join(ROOT, "out", "manifest.json")))
    plys = []
    adir = os.path.join(ROOT, "out", "assembly")
    if forms:
        # master-surface previews written by tools/forms.py
        fdir = os.path.join(ROOT, "out", "forms")
        for f in sorted(os.listdir(fdir)):
            if f.endswith(".ply") and (not filt or re.search(filt, f)):
                plys.append(dict(path=os.path.join(fdir, f).replace("\\", "/"), color=TONES["A"], name="PANEL_" + f[:-4]))
    for name, part in ({} if forms else man["parts"]).items():
        if filt and not re.search(filt, name):
            continue
        f = os.path.join(adir, name + ".ply")
        if os.path.exists(f):
            plys.append(dict(path=f.replace("\\", "/"), color=TONES[part.get("tone", "A")], name="PANEL_" + name))
        for s in part.get("seats", []):
            for key in ("file", "mag_file"):
                if s.get(key):
                    f2 = os.path.join(adir, s[key] + ".ply")
                    if os.path.exists(f2):
                        plys.append(dict(path=f2.replace("\\", "/"), color=TONES["C"], name="SEAT_" + s[key]))
    # The Workbench renderer sometimes dies in the GL driver part-way through a run, so render what is still missing
    # in a fresh Blender process until every view of the preset is done.
    for k in (PRESETS if which == "all" else which.split(",")):
        todo = list(PRESETS[k])
        got = []
        for _ in range(6):
            if not todo:
                break
            spec = dict(res=[1000, 1500], bg=[0.62, 0.64, 0.67], ply=plys, views=todo)
            sp = os.path.join(ROOT, "out", "study", "_spec_%s.json" % k)
            json.dump(spec, open(sp, "w"))
            r = subprocess.run([BL, "-b", os.path.join(ROOT, "out", "scene", "robot_base.blend"), "--python",
                                os.path.join(ROOT, "tools", "bl_study.py"), "--", os.path.join(ROOT, "out", "study"), sp],
                               capture_output=True, text=True)
            names = [l.split()[1] for l in r.stdout.splitlines() if l.startswith("RENDERED")]
            got += names
            todo = [v for v in todo if v["name"] not in names]
        print("RENDERED " + " ".join(got) + ("   FAILED " + " ".join(v["name"] for v in todo) if todo else ""), flush=True)


if __name__ == "__main__":
    main()
