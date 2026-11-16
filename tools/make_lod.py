"""Render-weight copies of the shells (out/assembly_lod): same shape, at most 360k triangles each, so the whole robot
fits in laptop GPU memory.  The print STLs are untouched.  usage: python tools/make_lod.py"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import os, json, glob
import numpy as np
import trimesh
import fast_simplification

ROOT = "H:/dropbear/dropbear_panels"
man = json.load(open(ROOT + "/out/manifest.json"))["parts"]
dst = ROOT + "/out/assembly_lod"
os.makedirs(dst, exist_ok=True)
for f in glob.glob(dst + "/*.ply"):
    os.remove(f)
for name in man:
    m = trimesh.load(f"{ROOT}/out/assembly/{name}.ply", process=False)
    n = 360000
    if len(m.faces) > n:
        v, fc = fast_simplification.simplify(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.int32),
                                             target_reduction=1.0 - n / len(m.faces), agg=4)
        m = trimesh.Trimesh(v, fc, process=False)
    m.export(f"{dst}/{name}.ply")
print(len(man), "shells")
