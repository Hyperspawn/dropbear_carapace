import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys
import numpy as np
sys.path.insert(0, _ROOT)
from panelgen.hw import Hardware
from panelgen.design import regions
from panelgen.panels import specs
from panelgen import panel as P
import trimesh
from skimage import measure

hw = Hardware()
R = regions(hw)
pid = sys.argv[1] if len(sys.argv) > 1 else "CUFF-*"
sp = [s for s in specs() if s["id"] == pid][0]
rg = R[sp["region"]]; rg.probe(); rg.fit()
kw = {k: v for k, v in sp.items() if k not in ("id", "region", "mirror", "tone", "name", "seat_exclude")}
p = P.Panel(rg, pid, **kw)
orig = p._mesh


def spy(f):
    print("f shape", f.shape, "nan", int(np.isnan(f).sum()), "min", float(np.nanmin(f)), "max", float(np.nanmax(f)))
    from scipy import ndimage as ndi
    lab, n = ndi.label(f < 0)
    sizes = ndi.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    print("voxel comps", n, "sizes top", np.sort(sizes)[-5:], "n small", int((sizes < 50).sum()))
    small = np.where(sizes < 50)[0][:2000] + 1
    com = np.array(ndi.center_of_mass(np.ones_like(lab), lab, small))
    if len(com):
        print("small comps: i range", com[:, 0].min(), com[:, 0].max(), "j", com[:, 1].min(), com[:, 1].max(), "k hist", np.histogram(com[:, 2], bins=10, range=(0, f.shape[2]))[0])
        print("w at k:", p.w[[0, f.shape[2] // 2, -1]], "examples", com[:5])
        for c in com[:3]:
            i, j, k = [int(round(x)) for x in c]
            print("  f col", np.round(f[i, j, max(0, k - 3):k + 4], 3), "d2", p.d2[i, j], "dmax", p.depth_max[i, j])
    fp = np.pad(f, 1, constant_values=P.BIG)
    v, faces, _, _ = measure.marching_cubes(fp, level=0.0)
    m0 = trimesh.Trimesh(v, faces, process=True)
    print("index-space mesh: watertight", m0.is_watertight, "volume(vox)", m0.volume, "euler", m0.euler_number, "comps", len(m0.split(only_watertight=False)))
    cs = m0.split(only_watertight=False)
    cs = sorted(cs, key=lambda c: len(c.faces))
    print("comp face counts: smallest", [len(c.faces) for c in cs[:8]], "largest", [len(c.faces) for c in cs[-3:]])
    for c in cs[:4] + cs[len(cs) // 2: len(cs) // 2 + 2]:
        lo = c.bounds[0] - 1; hi = c.bounds[1] - 1
        i, j, k = [int(x) for x in np.floor(lo)]
        print("  comp faces", len(c.faces), "bounds", np.round(lo, 2), np.round(hi, 2), "wt", c.is_watertight)
        print(np.round(f[max(i, 0):i + 3, max(j, 0):j + 3, max(k, 0):k + 3], 3))
    print("vox volume est mm3:", m0.volume * p.o["res"] ** 2 * p.o["wres"], " | sum(f<0) est:", float((f < 0).sum()) * p.o["res"] ** 2 * p.o["wres"])
    print("X nan", int(np.isnan(p.X).sum()), "S nan", int(np.isnan(p.S).sum()), "N nan", int(np.isnan(p.N).sum()))
    orig(f)
    m = p.mesh
    print("mapped: watertight", m.is_watertight, "vol cm3", m.volume * 1e6, "faces", len(m.faces))
    e = m.edges_sorted
    import collections
    u, c = np.unique(e, axis=0, return_counts=True)
    print("edge use counts:", dict(collections.Counter(c.tolist())))
    bad = u[c != 2]
    if len(bad):
        pts = m.vertices[bad.ravel()]
        print("bad edge bbox", pts.min(0), pts.max(0), "mesh bbox", m.bounds)


p._mesh = spy
p.build()
print(p.info)
