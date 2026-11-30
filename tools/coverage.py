"""Coverage: of everything you can see of the robot from outside, how much is shell and how much is bare hardware?

Parallel rays are cast at the standing robot from 36 directions (12 azimuths x 3 elevations).  The first surface each
ray meets is classed as panel, head housing (an enclosure that is already on the robot), hand placeholder, or bare
hardware.  coverage = panel / (panel + bare hardware), per zone and overall.
usage: python tools/coverage.py [pitch_mm]
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import sys, os, json
import numpy as np
import trimesh
import fast_simplification
sys.path.insert(0, _ROOT)
from panelgen.hw import Hardware

ROOT = _ROOT
pitch = (float(sys.argv[1]) if len(sys.argv) > 1 else 4.0) / 1000.0
hw = Hardware()
rb = hw.rb
HEAD = "head_u_joint_center__8__1"


def zone_of(body):
    if body == HEAD:
        return "head"
    if body.startswith("head_"):
        return "neck"
    if "shoulder_ex_al_interface" in body:
        return "hand"
    if body == "world":
        return "torso"
    if body.startswith("PG_"):
        return "pelvis"
    if body.startswith(("LH_", "RH_", "torso_RMD")):
        return "arm"
    if "skateboard_bearing_left" in body:
        return "foot"
    if "double_bracket" in body or "calf_motor" in body or "tie_rod" in body or "basis" in body:
        return "shin"
    if "__3_Stator" in body:
        return "hip"
    return "thigh"


V, F, cat, zone, bid = [], [], [], [], []
bodies = []
zones = ["torso", "pelvis", "hip", "thigh", "shin", "foot", "arm", "hand", "neck", "head"]
nv = 0


def add(m, c, z):
    global nv
    V.append(np.asarray(m.vertices)); F.append(np.asarray(m.faces) + nv); nv += len(m.vertices)
    cat.append(np.full(len(m.faces), c, np.int8)); zone.append(np.full(len(m.faces), zones.index(z), np.int8))
    bid.append(np.full(len(m.faces), len(bodies) - 1, np.int16))


for b in rb.order:
    m = hw.mesh(b)
    if m is None:
        continue
    m = m.copy(); m.apply_transform(rb.T_rest[b])
    bodies.append(b)
    add(m, 0, zone_of(b))
man = json.load(open(os.path.join(ROOT, "out", "manifest.json")))["parts"]
for name, part in man.items():
    f = os.path.join(ROOT, "out", "assembly", name + ".ply")
    if not os.path.exists(f):
        continue
    m = trimesh.load(f, process=False)
    if len(m.faces) > 60000:                      # the ray scene only needs the silhouette of each shell
        v, fc = fast_simplification.simplify(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.int32),
                                             target_reduction=1.0 - 60000 / len(m.faces), agg=5)
        m = trimesh.Trimesh(v, fc, process=False)
    bodies.append(name)
    add(m, 1, zone_of(part["body"]))               # saddles sit under the shells and are left out
scene = trimesh.Trimesh(np.vstack(V).astype(np.float32), np.vstack(F), process=False)
print("scene", len(scene.vertices), "verts", len(scene.faces), "faces", flush=True)
cat = np.concatenate(cat); zone = np.concatenate(zone); bid = np.concatenate(bid)
bhits = np.zeros(len(bodies), np.int64)
lo, hi = scene.bounds
c = 0.5 * (lo + hi); R = float(np.linalg.norm(hi - lo)) * 0.5 + 0.05

hits = np.zeros((len(zones), 2), np.int64)
views = [(az, el) for el in (-15.0, 10.0, 35.0) for az in np.arange(0, 360, 30.0)]
for az, el in views:
    a, e = np.radians(az), np.radians(el)
    d = -np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u)
    w = np.cross(u, d)
    g = np.arange(-R, R, pitch)
    A, B = np.meshgrid(g, g, indexing="ij")
    O = c - d * (R + 0.5) + A.ravel()[:, None] * u + B.ravel()[:, None] * w
    tri = scene.ray.intersects_first(O, np.broadcast_to(d, O.shape))
    tri = tri[tri >= 0]
    np.add.at(hits, (zone[tri], cat[tri]), 1)
    np.add.at(bhits, bid[tri], 1)

res = {}
print(f"{'zone':8s} {'bare':>9s} {'panel':>9s} {'covered':>8s}")
for i, z in enumerate(zones):
    h, p = hits[i]
    cov = p / max(1, h + p)
    res[z] = dict(bare=int(h), panel=int(p), coverage=round(float(cov), 3))
    print(f"{z:8s} {h:9d} {p:9d} {cov * 100:7.1f}%")
body = [z for z in zones if z not in ("head", "hand")]
hb = sum(hits[zones.index(z), 0] for z in body); pb = sum(hits[zones.index(z), 1] for z in body)
head = hits[zones.index("head")].sum(); hand = hits[zones.index("hand")].sum()
res["body_excl_head_hands"] = round(float(pb / (hb + pb)), 3)
res["whole_robot_head_counts_as_shell"] = round(float((pb + head) / (hb + pb + head + hand)), 3)
hh, hp = hits[zones.index("hand")]
res["body_with_servo_forearms"] = round(float((pb + hp) / (hb + pb + hh + hp)), 3)
print(f"body without head, hands included: {res['body_with_servo_forearms'] * 100:.1f}% covered")
print(f"\nbody without head and hands: {res['body_excl_head_hands'] * 100:.1f}% covered")
print(f"whole robot, head housing counted as shell, hands as bare: {res['whole_robot_head_counts_as_shell'] * 100:.1f}%")
json.dump(res, open(os.path.join(ROOT, "out", "coverage.json"), "w"), indent=1)

print()
print("most visible bare bodies (share of all body hits):")
tot = hb + pb
for i in np.argsort(-bhits):
    if bodies[i] in man or zone_of(bodies[i]) in ("head", "hand"):
        continue
    if bhits[i] / tot < 0.004:
        break
    print(f"  {bodies[i]:44s} {bhits[i] / tot * 100:5.1f}%")
