"""Freeze the current shell set as a version.

usage: python tools/snapshot.py <tag> [--force]        e.g.  python tools/snapshot.py mk4

Copies to versions/<tag>/: the generator (panelgen/, tools/), README.md, VERSIONS.md, the reports of the current build
(out/PARTS.md, MOUNTS.md, manifest.json, coverage.json, clearance.json) and the renders (out/renders/<colourway>/).
STLs and assembly meshes are not copied (about 1 GB per set): they come back by running the frozen generator.
Take the snapshot BEFORE starting on the next version; never edit a folder under versions/ afterwards.
"""
import os, sys, shutil, glob

ROOT = r"H:\dropbear\dropbear_panels"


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
    for f in ("README.md", "VERSIONS.md", "out/PARTS.md", "out/MOUNTS.md", "out/manifest.json", "out/coverage.json", "out/clearance.json"):
        src = os.path.join(ROOT, f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(dst, os.path.basename(f)))
        else:
            print("missing, not copied:", f)
    n = 0
    for d in sorted(glob.glob(os.path.join(ROOT, "out", "renders", "*"))):
        if os.path.isdir(d) and not os.path.basename(d).startswith("_"):
            shutil.copytree(d, os.path.join(dst, "renders", os.path.basename(d)))
            n += len(os.listdir(d))
    print(f"froze {args[0]} -> {dst} ({n} renders)")


if __name__ == "__main__":
    main()
