"""Freeze the current shell set as a version.

usage: python tools/snapshot.py <tag> [--force]        e.g.  python tools/snapshot.py mk4

Copies to versions/<tag>/: the generator (panelgen/, tools/), README.md, VERSIONS.md, the reports of the current build
(out/PARTS.md, MOUNTS.md, manifest.json, coverage.json, clearance.json), the renders (out/renders/<colourway>/) and the
Blender scene of the robot wearing the set (out/scene/Dropbear_Carapace_*.blend, about 0.5 GB; --no-scene skips it).
STLs and assembly meshes are not copied (about 1 GB per set): they come back by running the frozen generator.
Take the snapshot BEFORE starting on the next version; never edit a folder under versions/ afterwards.
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os, sys, shutil, glob

ROOT = _ROOT


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__); sys.exit(2)
    dst = os.path.join(ROOT, "versions", args[0])
    if os.path.exists(dst):
        if "--force" not in sys.argv:
            print(f"{dst} exists: a frozen version is not overwritten (pass --force to replace it)"); sys.exit(1)
        shutil.rmtree(dst)
    os.makedirs(dst)
    ign = shutil.ignore_patterns("__pycache__", "*.pyc")
    for d in ("panelgen", "tools"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(dst, d), ignore=ign)
    # with --renders= (tools/mk.py) the reports in out/ may still describe an earlier build: only the manifest of this
    # build is frozen; tools/mk.py adds the version's own numbers.json and build log
    lean = any(a.startswith("--renders=") for a in sys.argv)
    files = ("README.md", "VERSIONS.md", "out/manifest.json", "data/rig_fit.json") if lean else             ("README.md", "VERSIONS.md", "out/PARTS.md", "out/MOUNTS.md", "out/ASSEMBLY.md", "out/manifest.json", "data/rig_fit.json", "out/coverage.json", "out/clearance.json")
    for f in files:
        src = os.path.join(ROOT, f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(dst, os.path.basename(f)))
        else:
            print("missing, not copied:", f)
    n = 0
    # --renders=a,b freezes only those render folders (and no mount pictures or teaser files): for a version whose
    # pictures live in their own folder, as tools/mk.py makes them
    keep = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--renders=")), None)
    for d in sorted(glob.glob(os.path.join(ROOT, "out", "renders", "*"))):
        if keep is not None and os.path.basename(d) not in keep:
            continue
        if os.path.isdir(d) and not os.path.basename(d).startswith("_"):
            shutil.copytree(d, os.path.join(dst, "renders", os.path.basename(d)))
            n += len(os.listdir(d))
    for d, name in ((("out/fit", "fit"), ("out/teaser", "teaser")) if keep is None else ()):   # mount pictures; the teaser's mp4 files (not its frames)
        srcd = os.path.join(ROOT, d)
        if os.path.isdir(srcd):
            os.makedirs(os.path.join(dst, name), exist_ok=True)
            for f in glob.glob(os.path.join(srcd, "*.png")) + glob.glob(os.path.join(srcd, "*.mp4")):
                shutil.copy2(f, os.path.join(dst, name, os.path.basename(f)))
    ns = 0
    if "--no-scene" not in sys.argv:
        for f in sorted(glob.glob(os.path.join(ROOT, "out", "scene", "Dropbear_Carapace_*.blend"))):
            os.makedirs(os.path.join(dst, "scene"), exist_ok=True)
            shutil.copy2(f, os.path.join(dst, "scene", os.path.basename(f)))
            ns += 1
    print(f"froze {args[0]} -> {dst} ({n} renders, {ns} scene)")


if __name__ == "__main__":
    main()
