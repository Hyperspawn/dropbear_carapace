"""Clearance audit: every panel against all robot hardware and all other panels, at rest and through joint motion.

Distances are point-sampled (panel vertices vs 2 mm hardware surface samples), so they are good to about +-1 mm.
Printed saddles are not part of the audit (they sit on the hardware by design).
usage: python tools/check.py [fast]
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys, os, json, time
import numpy as np
import trimesh
from scipy.spatial import cKDTree
sys.path.insert(0, _ROOT)
from panelgen.hw import Hardware
from panelgen.kin import inv

ROOT = _ROOT
hw = Hardware()
rb = hw.rb
SRC = os.environ.get("CARAPACE_STAGE") or os.path.join(ROOT, "out")     # CARAPACE_STAGE: audit a staged version (out/stage/<tag>)
man = json.load(open(os.path.join(SRC, "manifest.json")))
fast = len(sys.argv) > 1 and sys.argv[1] == "fast"
rng = np.random.default_rng(3)

# ---------------------------------------------------------------- hardware trees (body-local)
t0 = time.time()
trees, radius, centre = {}, {}, {}
for b in rb.order:
    pts = hw.surface_points(b, spacing=0.002)
    if len(pts) == 0:
        continue
    trees[b] = cKDTree(pts)
    centre[b] = pts.mean(0)
    radius[b] = float(np.linalg.norm(pts - centre[b], axis=1).max())
print("hardware trees", len(trees), "%.0fs" % (time.time() - t0), flush=True)

# ---------------------------------------------------------------- panels (body-local samples)
panels = {}
for name, part in man["parts"].items():
    f = os.path.join(SRC, "assembly", name + ".ply")
    m = trimesh.load(f, process=False)
    body = part["body"]
    Ti = inv(rb.T_rest[body])
    v = np.asarray(m.vertices)
    if len(v) > 9000:
        v = v[rng.choice(len(v), 9000, replace=False)]
    loc = v @ Ti[:3, :3].T + Ti[:3, 3]
    c = loc.mean(0)
    # The mount bosses reach down to the frame by design (their tip stops 1 mm above the strut, round the magnet), so
    # they are left out when a shell is measured against the body it is mounted on.
    keep = np.ones(len(v), bool)
    mb = {body}
    for s in part.get("seats", []):
        if "q_world" not in s:
            continue
        q = np.array(s["q_world"]); n = np.array(s["n_world"])
        rel = v - q
        h = rel @ n
        rad = np.linalg.norm(rel - np.outer(h, n), axis=1)
        keep &= ~((rad < 0.0115) & (h > -0.002) & (h < s.get("standoff_mm", 10.0) / 1000.0 + 0.001))
        if s.get("strut_body"):
            mb.add(s["strut_body"])
    panels[name] = dict(body=body, pts=loc, tree=cKDTree(loc), c=c, r=float(np.linalg.norm(loc - c, axis=1).max()),
                        pts_nb=loc[keep], mount_bodies=mb)
print("panels", len(panels), flush=True)


_rest_rel = {}


def rest_rel(b, a):
    k = (b, a)
    if k not in _rest_rel:
        _rest_rel[k] = inv(rb.T_rest[b]) @ rb.T_rest[a]
    return _rest_rel[k]


def limb(b):
    if b.startswith("LL_") or b.startswith(("PG_RMD_X10_S2_MIR4__2", "PG_RMD_X10_V3Rotor")):
        return "legL"
    if b.startswith("RL_") or b.startswith(("PG_RMD_X10_S2_MIR4__1", "PG_RMD_X10_V3__1")):
        return "legR"
    if b.startswith(("LH_", "RH_", "torso_RMD")):
        return "arm"
    return "trunk"


def cross(a, b):
    """Pairs whose distance depends on a second limb's pose, which the single-limb sweeps hold at rest:
    left leg against right leg, and a leg against a hanging arm."""
    la, lb = limb(a), limb(b)
    return {la, lb} == {"legL", "legR"} or (la.startswith("leg") and lb == "arm") or (lb.startswith("leg") and la == "arm")


def audit(T, moved=None, skip_same_body_panels=True):
    """Min distance of each panel to hardware of other bodies / own body and to other panels, for body poses T.
    Returns {panel: (distance, what, cross-limb distance, what)}."""
    out = {}
    for name, p in panels.items():
        A = p["body"]
        TA = T[A]
        best = (1e9, None)
        bestx = (1e9, None)
        cA = TA[:3, :3] @ p["c"] + TA[:3, 3]
        for b, tree in trees.items():
            if moved is not None and b not in moved and A not in moved:
                continue
            if moved is not None and b == A:
                continue
            Tb = T[b]
            cb = Tb[:3, :3] @ centre[b] + Tb[:3, 3]
            if np.linalg.norm(cA - cb) > p["r"] + radius[b] + 0.03:
                continue
            Trel = inv(Tb) @ TA
            if moved is not None and np.allclose(Trel, rest_rel(b, A), atol=1e-6):
                continue                                    # this pair moves as one piece in this pose
            src = p["pts_nb"] if (moved is None and b in p["mount_bodies"]) else p["pts"]
            q = src @ Trel[:3, :3].T + Trel[:3, 3]
            d, _ = tree.query(q, k=1, distance_upper_bound=0.03)
            dm = float(d.min())
            if moved is not None and cross(A, b):
                if dm < bestx[0]:
                    bestx = (dm, "hw:" + b)
            elif dm < best[0]:
                best = (dm, "hw:" + b)
        for other, po in panels.items():
            B = po["body"]
            if other == name or B == A:
                continue
            if moved is not None and B not in moved and A not in moved:
                continue
            Tb = T[B]
            cb = Tb[:3, :3] @ po["c"] + Tb[:3, 3]
            if np.linalg.norm(cA - cb) > p["r"] + po["r"] + 0.03:
                continue
            Trel = inv(Tb) @ TA
            if moved is not None and np.allclose(Trel, rest_rel(B, A), atol=1e-6):
                continue
            q = p["pts"] @ Trel[:3, :3].T + Trel[:3, 3]
            d, _ = po["tree"].query(q, k=1, distance_upper_bound=0.03)
            dm = float(d.min())
            if moved is not None and cross(A, B):
                if dm < bestx[0]:
                    bestx = (dm, "panel:" + other)
            elif dm < best[0]:
                best = (dm, "panel:" + other)
        out[name] = best + bestx
    return out


# ---------------------------------------------------------------- bare-robot feasibility
# A pose only says something about the panels if the bare robot can reach it.  Body pairs that touch at rest (joints,
# linkages) are exempt; any other pair of bodies closer than 1.5 mm means the bare hardware already collides there.
sub = {b: hw.surface_points(b, spacing=0.002)[::9] for b in trees}
rest_touch = set()
names = list(trees)
for ia, a in enumerate(names):
    for b in names[ia + 1:]:
        Trel = inv(rb.T_rest[b]) @ rb.T_rest[a]
        ca = Trel[:3, :3] @ centre[a] + Trel[:3, 3]
        if np.linalg.norm(ca - centre[b]) > radius[a] + radius[b] + 0.004:
            continue
        d, _ = trees[b].query(sub[a] @ Trel[:3, :3].T + Trel[:3, 3], k=1, distance_upper_bound=0.004)
        if d.min() < 0.004:
            rest_touch.add((a, b)); rest_touch.add((b, a))
print("rest-contact body pairs", len(rest_touch) // 2, flush=True)


def feasible(T, moved):
    for a in moved:
        if a not in trees:
            continue
        Ta = T[a]
        ca = Ta[:3, :3] @ centre[a] + Ta[:3, 3]
        for b in names:
            if b == a or (a, b) in rest_touch or (b in moved and b < a):
                continue
            Tb = T[b]
            cb = Tb[:3, :3] @ centre[b] + Tb[:3, 3]
            if np.linalg.norm(ca - cb) > radius[a] + radius[b] + 0.002:
                continue
            Trel = inv(Tb) @ Ta
            if np.allclose(Trel, rest_rel(b, a), atol=1e-6):
                continue
            d, _ = trees[b].query(sub[a] @ Trel[:3, :3].T + Trel[:3, 3], k=1, distance_upper_bound=0.002)
            if d.min() < 0.0015:
                return False
    return True


# ---------------------------------------------------------------- static
rest = {b: rb.T_rest[b] for b in rb.order}
static = audit(rest)
report = {n: dict(static_mm=round(min(v[0], 0.03) * 1000, 1), static_vs=v[1]) for n, v in static.items()}

# ---------------------------------------------------------------- dynamic
motions = ["kneeL", "ankleL", "hipL", "elbowL", "wristL", "shoulderL", "kneeR", "ankleR", "hipR", "elbowR", "wristR", "shoulderR"]
if fast:
    motions = ["kneeL", "ankleL", "elbowL"]
for mname in motions:
    t1 = time.time()
    poses = hw.motion(mname)
    side = mname[-1]
    arm = "LH_" if side == "L" else "RH_"
    used = 0
    for k, T in enumerate(poses):
        moved = {b for b in rb.order if not np.allclose(T[b], rb.T_rest[b], atol=1e-7)}
        if not moved:
            continue
        if not feasible(T, moved):
            continue
        used += 1
        res = audit(T, moved=moved)
        for n, (d, vs, dx, vx) in res.items():
            if vs is not None and d * 1000 < report[n].get("dynamic_mm", 1e9):
                report[n].update(dynamic_mm=round(d * 1000, 1), dynamic_vs=vs, dynamic_motion=mname, dynamic_pose=k)
            if vx is not None and dx * 1000 < report[n].get("cross_mm", 1e9):
                report[n].update(cross_mm=round(dx * 1000, 1), cross_vs=vx, cross_motion=mname, cross_pose=k)
    print(f"{mname}: {used}/{len(poses)} poses  {time.time() - t1:.0f}s", flush=True)

json.dump(report, open(os.path.join(SRC, "clearance.json"), "w"), indent=1)
print(f"{'panel':8s} {'static':>6s}  vs{'':30s} {'moving':>6s}  vs{'':38s} {'cross':>6s}  vs")
for n, r in sorted(report.items()):
    print(f"{n:8s} {r['static_mm']:6.1f}  {str(r['static_vs'])[:32]:32s} {r.get('dynamic_mm', float('nan')):6.1f}  "
          f"{(str(r.get('dynamic_vs', ''))[:28] + ' ' + r.get('dynamic_motion', '')):40s} {r.get('cross_mm', float('nan')):6.1f}  "
          f"{str(r.get('cross_vs', ''))[:30]} {r.get('cross_motion', '')}")
