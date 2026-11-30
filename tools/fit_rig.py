"""Find where each CAD body sits in the rigged Blender robot (both in their rest pose) and which bone carries it.

usage: python tools/fit_rig.py <rest_dump.npz> [out.json]

rest_dump.npz comes from tools/bl_export_rest.py (every mesh of the rig in rest pose, grouped by bone).
The arms, hips and torso of the rig rest in the CAD's zero pose; the legs do not (the knees rest a few degrees
differently), so every body that carries a shell gets its own rigid fit:  x_rig = R @ x_cad + t.
Writes data/rig_fit.json: the torso fit, and per body the bone, R, t and how well it fits.
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import sys, os, json
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, _ROOT)
from panelgen.hw import Hardware

ROOT = _ROOT
dump = sys.argv[1]
out_fn = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "data", "rig_fit.json")
d = np.load(dump)
P = d["pts"].astype(np.float64)
meta = json.loads(str(d["meta"]))
pts, gid, keys = [], [], []
for r in meta["recs"]:
    if max(np.abs(r["lo"]).max(), np.abs(r["hi"]).max()) > 3 or r["how"] == "object" or r["rig"] in ("Head_Rig", "Hand_Rig"):
        continue
    k = (r["rig"], r["bone"])
    if k not in keys:
        keys.append(k)
    p = P[r["start"]:r["start"] + r["count"]]
    pts.append(p); gid.append(np.full(len(p), keys.index(k)))
T_pts = np.vstack(pts); T_gid = np.concatenate(gid)
tree = cKDTree(T_pts)
hw = Hardware()
bodies = json.load(open(os.path.join(hw.data, "bodies.json")))
rng = np.random.default_rng(0)


def wcloud(body, n=40000):
    m = hw.mesh(body)
    V = np.asarray(m.vertices)
    V = V[np.unique(np.asarray(m.faces))]
    if len(V) > n:
        V = V[rng.choice(len(V), n, replace=False)]
    T = np.array(bodies[body]["T_world"])
    return V @ T[:3, :3].T + T[:3, 3]


def kabsch(A, B):
    ca, cb = A.mean(0), B.mean(0)
    U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb))
    D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ D @ U.T
    return R, cb - R @ ca


def fit(C, R, t, scales=(0.06, 0.04, 0.025, 0.015, 0.008, 0.004, 0.002), iters=12):
    for dmax in scales:
        for _ in range(iters):
            X = C @ R.T + t
            dist, idx = tree.query(X, distance_upper_bound=dmax)
            m = np.isfinite(dist)
            if m.sum() < 200:
                break
            lim = np.quantile(dist[m], 0.85)
            m &= dist <= lim
            R, t = kabsch(C[m], T_pts[idx[m]])
    X = C @ R.T + t
    dist, idx = tree.query(X)
    return R, t, dist, idx


# torso first (many starts along z and y: the two models stand at different heights)
R0 = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.0]])
W = wcloud("world", 60000)
best = None
for dz in np.arange(-0.25, 0.26, 0.05):
    R, t, dist, idx = fit(W, R0, np.array([0.0697, 0.0, dz]), scales=(0.04, 0.02, 0.008, 0.003), iters=8)
    sc = float(np.mean(dist < 0.002))
    if best is None or sc > best[0]:
        best = (sc, R, t)
_, RT, tT = best
RT, tT, dist, idx = fit(W, RT, tT, scales=(0.004, 0.002, 0.001), iters=15)
print("torso: %.0f %% of the CAD within 1 mm of the rig, median %.2f mm; t = %s" % (100 * np.mean(dist < 0.001), np.median(dist) * 1e3, np.round(tT, 4)))
out = dict(torso=dict(R=RT.tolist(), t=tT.tolist()), bodies={})
out["bodies"]["world"] = dict(rig="Torso_Rig", bone="Bone", R=RT.tolist(), t=tT.tolist(), within1=float(np.mean(dist < 0.001)), dangle=0.0, shift_mm=0.0)
YC = -0.0697
MB, MC, CC = np.diag([-1.0, 1, 1]), np.diag([1.0, -1, 1]), np.array([0, 2 * YC, 0])


def mirrored(R, t):
    """The same fit for the body on the other side: the rig mirrors about x = 0, the CAD about y = YC."""
    return MB @ R @ MC, MB @ (R @ CC + t)


def side_tree(sign, rigs):
    m = (np.sign(T_pts[:, 0]) == sign) & np.isin(T_gid, [i for i, k in enumerate(keys) if k[0] in rigs])
    return np.nonzero(m)[0]


def fit_on(C, sel, R, t, scales):
    global tree, T_pts
    full_tree, full_pts = tree, T_pts
    tree, T_pts = cKDTree(full_pts[sel]), full_pts[sel]
    try:
        R, t, dd, idx = fit(C, R, t, scales=scales, iters=10)
        R, t, dd, idx = fit(C, R, t, scales=(0.003, 0.0015, 0.001), iters=12)
    finally:
        tree, T_pts = full_tree, full_pts
    return R, t, dd, sel[idx]


# order: arms, then down each leg, so a link can start from its neighbour's fit and from its mirror twin
CHAIN = ["%s_RMD_X8_Pro_MIR8_MIR1__1__1", "%s_RMD_X8_Pro_MIR8_MIR1__3__1", "%s_6mm_bearing__4__1"]
LEG = ["%s_RMD_X10_S2_MIR4__3_Stator_1", "%s_double_bracket_10deg_MIR_MIR_MIR_1", "%s_RMD_X10_S2_MIR4Rotor_1", "%s_bearingstrap_1",
       "%s_skateboard_bearing_left_2"]
done = {}
for rnd in (0, 1):                      # second round: every body can also start from its twin's final fit
    for pre_a, pre_l, sign in (("LH", "LL", 1.0), ("RH", "RL", -1.0)):
        for tmpl in CHAIN + LEG:
            leg = tmpl in LEG
            b = tmpl % (pre_l if leg else pre_a)
            twin = tmpl % ({"LL": "RL", "RL": "LL"}[pre_l] if leg else {"LH": "RH", "RH": "LH"}[pre_a])
            C = wcloud(b)
            sel = side_tree(sign, ("Legs_Rig",) if leg else ("Arms_Rig",))
            starts = [(RT, tT)] + [done[x][:2] for x in done if x.startswith(pre_l if leg else pre_a) and x != b]
            if twin in done:
                starts.append(mirrored(*done[twin][:2]))
            if b in done:
                starts.append(done[b][:2])
            best = None
            for R0_, t0_ in starts:
                R, t, dd, idx = fit_on(C, sel, R0_, t0_, (0.03, 0.02, 0.012, 0.006))
                sc = float(np.mean(dd < 0.001))
                if best is None or sc > best[0]:
                    best = (sc, R, t, dd, idx)
            sc, R, t, dd, idx = best
            done[b] = (R, t, dd, idx)
# each leg of the rig turns out to rest as one rigid piece (swung about 3 degrees at the hip, knee and ankle as in
# the CAD), so all five leg bodies share one fit: more robust than the thin thigh links on their own
for pre_l, sign in (("LL", 1.0), ("RL", -1.0)):
    names = [t % pre_l for t in LEG]
    C = np.vstack([wcloud(b, 25000) for b in names])
    sel = side_tree(sign, ("Legs_Rig",))
    R, t, dd, idx = fit_on(C, sel, *done[names[0]][:2], (0.006, 0.003))
    print("%s leg as one piece: %.0f %% within 1 mm, median %.2f mm" % (pre_l, 100 * np.mean(dd < 0.001), np.median(dd) * 1e3))
    for b in names:
        own = done[b]
        c = wcloud(b, 2000).mean(0)
        print("   %-40s own fit differs by %.1f mm" % (b, np.linalg.norm((c @ R.T + t) - (c @ own[0].T + own[1])) * 1e3))
        Cb = wcloud(b)
        full_tree, full_pts = tree, T_pts
        d2, i2 = cKDTree(full_pts[sel]).query(Cb @ R.T + t)
        done[b] = (R, t, d2, sel[i2])
for b, (R, t, dd, idx) in done.items():
    near = dd < 0.0015
    cnt = np.bincount(T_gid[idx[near]], minlength=len(keys))
    k = keys[int(cnt.argmax())]
    dR = R @ RT.T
    ang = float(np.degrees(np.arccos(np.clip((np.trace(dR) - 1) / 2, -1, 1))))
    c = wcloud(b, 2000).mean(0)
    shift = float(np.linalg.norm((c @ R.T + t) - (c @ RT.T + tT)) * 1e3)
    second = np.sort(cnt)[-2] / max(1, cnt.sum())
    print("%-42s -> %-10s %-14s  %3.0f %% within 1 mm, median %.2f mm | vs torso fit: %5.2f deg, %5.1f mm | bone share %.2f (next %.2f)"
          % (b, k[0], k[1], 100 * np.mean(dd < 0.001), np.median(dd) * 1e3, ang, shift, cnt.max() / max(1, cnt.sum()), second))
    out["bodies"][b] = dict(rig=k[0], bone=k[1], R=R.tolist(), t=t.tolist(), within1=float(np.mean(dd < 0.001)), median_mm=float(np.median(dd) * 1e3),
                            dangle=ang, shift_mm=shift, bones={"%s|%s" % keys[i]: int(n) for i, n in enumerate(cnt) if n > 0.03 * cnt.sum()})
# which bone carries each shell: the bone whose parts lie under the shell's mounts
out["shells"] = {}
man = json.load(open(os.path.join(ROOT, "out", "manifest.json")))["parts"]
for pid, v in man.items():
    body = v["body"]
    fb = out["bodies"].get(body)
    if fb is None:
        continue
    R, t = np.array(fb["R"]), np.array(fb["t"])
    q = np.array([s_["q_world"] for s_ in v.get("seats", []) if "q_world" in s_])
    rig, bone = fb["rig"], fb["bone"]
    if len(q) and body != "world":          # torso and pelvis shells stay with the torso bone
        near = tree.query_ball_point(q @ R.T + t, 0.03)
        ids = np.concatenate([T_gid[n] for n in near if len(n)]) if any(len(n) for n in near) else np.array([], int)
        if len(ids):
            cnt = np.bincount(ids, minlength=len(keys))
            rig, bone = keys[int(cnt.argmax())]
    out["shells"][pid] = dict(body=body, rig=rig, bone=bone, R=fb["R"], t=fb["t"])
    if (rig, bone) != (fb["rig"], fb["bone"]):
        print("shell %s rides %s|%s (its body's main bone is %s)" % (pid, rig, bone, fb["bone"]))
out["rig_world"] = {k: v["world"] for k, v in meta["rigs"].items()}
json.dump(out, open(out_fn, "w"), indent=1)
print("wrote", out_fn)
