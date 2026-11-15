"""Render Workbench study views of the robot with the current panel set.
usage: python tools/study.py <preset|all> [name_filter_regex]
"""
import sys, os, json, subprocess, re

ROOT = r"H:\dropbear\dropbear_panels"
BL = r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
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
    "pelvis": [dict(name="pelvis_34", target=[0.0, YC, 1.15], dir=[1, 0.8, 0.25], scale=0.75, res=[1200, 1000]),
               dict(name="pelvis_back34", target=[0.0, YC, 1.15], dir=[-1, 0.8, 0.25], scale=0.75, res=[1200, 1000])],
}


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "full"
    filt = sys.argv[2] if len(sys.argv) > 2 else None
    man = json.load(open(os.path.join(ROOT, "out", "manifest.json")))
    plys = []
    adir = os.path.join(ROOT, "out", "assembly")
    for name, part in man["parts"].items():
        if filt and not re.search(filt, name):
            continue
        f = os.path.join(adir, name + ".ply")
        if os.path.exists(f):
            plys.append(dict(path=f.replace("\\", "/"), color=TONES[part.get("tone", "A")], name="PANEL_" + name))
        for s in part.get("seats", []):
            if s.get("file"):
                f2 = os.path.join(adir, s["file"] + ".ply")
                if os.path.exists(f2):
                    plys.append(dict(path=f2.replace("\\", "/"), color=TONES["C"], name="SEAT_" + s["file"]))
    # one Blender process per preset: the Workbench renderer sometimes dies in the GL driver when a run mixes resolutions
    for k in (PRESETS if which == "all" else which.split(",")):
        spec = dict(res=[1000, 1500], bg=[0.62, 0.64, 0.67], ply=plys, views=PRESETS[k])
        sp = os.path.join(ROOT, "out", "study", "_spec_%s.json" % k)
        json.dump(spec, open(sp, "w"))
        for attempt in range(3):
            r = subprocess.run([BL, "-b", os.path.join(ROOT, "out", "scene", "robot_base.blend"), "--python",
                                os.path.join(ROOT, "tools", "bl_study.py"), "--", os.path.join(ROOT, "out", "study"), sp],
                               capture_output=True, text=True)
            done = [l for l in r.stdout.splitlines() if l.startswith("RENDERED")]
            if len(done) == len(PRESETS[k]):
                break
        print(" ".join(done) if done else "FAILED " + k, flush=True)


if __name__ == "__main__":
    main()
