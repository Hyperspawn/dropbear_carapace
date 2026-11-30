"""Maintainer tool: hash the large files into data_manifest.json (committed) and upload the carapace's own ones to
the Hugging Face dataset. The robot meshes are not uploaded again: their entries point at Hyperspawn/dropbear-cad-data
(copied from dropbear_cad's data_manifest.json).

    python tools/publish_data.py --manifest-only --src <dropbear_panels working copy>
    python tools/publish_data.py --src <dropbear_panels working copy>          (needs a Hugging Face login)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HF_REPO = "Hyperspawn/dropbear-carapace-data"
CAD_REPO = "Hyperspawn/dropbear-cad-data"
GROUPS = {
    "robot": "the robot the shells are built on (data/robot, data/robot_final, data/robot_final2, data/hand), from "
             "Hyperspawn/dropbear-cad-data",
    "print": "the current set (Mk.16 APEX) ready for a slicer: 38 shells (print/mk16/panels) and the printed magnet "
             "saddles (print/mk16/saddles), mm",
    "scenes": "the Blender scenes of Mk.9 'stealth' frozen with the version: stealth and bone looks, the rigged "
              "robot wearing the set, the simulator-driven clip scene",
    "teaser": "the teaser clips rendered with Mk.9 on the rigged robot (versions/mk9/teaser)",
}
DEFAULT = ["robot"]
# (group, source folder relative to --src, glob, destination prefix in this repo / on the Hub)
SOURCES = [
    ("print", "out/print/panels", "*.stl", "print/mk16/panels"),
    ("print", "out/print/saddles", "*.stl", "print/mk16/saddles"),
    ("scenes", "versions/mk9/scene", "*.blend", "scenes/mk9"),
    ("teaser", "versions/mk9/teaser", "*.mp4", "versions/mk9/teaser"),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while b := fh.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--src", required=True, help="the working copy that holds out/print and versions/mk9/scene")
    ap.add_argument("--cad-manifest", default=str(ROOT.parent / "dropbear_cad" / "data_manifest.json"))
    ap.add_argument("--manifest-only", action="store_true")
    a = ap.parse_args()
    src = Path(a.src)
    cad = json.loads(Path(a.cad_manifest).read_text(encoding="utf-8"))
    files = []
    for f in cad["files"]:
        if f["group"] == "robot":
            files.append({"group": "robot", "url": f"https://huggingface.co/datasets/{CAD_REPO}/resolve/main/"
                          f"{urllib.parse.quote(f['hf'])}", "dst": f["dst"], "bytes": f["bytes"], "sha256": f["sha256"]})
    up = []
    for g, folder, pat, prefix in SOURCES:
        for p in sorted((src / folder).glob(pat)):
            rel = f"{prefix}/{p.name}"
            files.append({"group": g, "hf": rel, "dst": rel, "bytes": p.stat().st_size, "sha256": sha256(p)})
            up.append((rel, p))
    man = {"schema": "dropbear-data-v1", "hf_repo": HF_REPO, "hf_repo_type": "dataset",
           "default_groups": DEFAULT, "groups": GROUPS, "files": files}
    (ROOT / "data_manifest.json").write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8")
    by: dict[str, list[float]] = {}
    for f in files:
        by.setdefault(f["group"], [0, 0])
        by[f["group"]][0] += 1
        by[f["group"]][1] += f["bytes"]
    print({g: f"{n} files, {b / 2**20:.0f} MB" for g, (n, b) in by.items()})
    if a.manifest_only:
        return 0
    from huggingface_hub import CommitOperationAdd, HfApi

    api = HfApi()
    api.create_repo(HF_REPO, repo_type="dataset", exist_ok=True)
    ops = [CommitOperationAdd(path_in_repo=rel, path_or_fileobj=str(p)) for rel, p in up]
    ops.append(CommitOperationAdd(path_in_repo="README.md", path_or_fileobj=str(ROOT / "docs/HF_DATASET_CARD.md")))
    ops.append(CommitOperationAdd(path_in_repo="data_manifest.json", path_or_fileobj=str(ROOT / "data_manifest.json")))
    api.create_commit(HF_REPO, repo_type="dataset", operations=ops, commit_message="dropbear_carapace data")
    print(f"uploaded {len(ops)} files to https://huggingface.co/datasets/{HF_REPO}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
