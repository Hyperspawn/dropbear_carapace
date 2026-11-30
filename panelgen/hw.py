"""Hardware access: per-body meshes (body-local metres), part filtering, ray casting, surface sampling, poses."""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os, re, json, itertools
import numpy as np
import trimesh
from .kin import Robot, inv

# CARAPACE_ROBOT_DATA picks another hardware set: data\robot_final has the final actuators (tools/swap_actuators.py)
DATA = os.environ.get("CARAPACE_ROBOT_DATA", _os.path.join(_ROOT, "data", "robot"))
MIRROR_Y = -0.0697          # sagittal plane of the robot in world coordinates (y = const)

# Parts of the CAD that come off the robot before the shells go on (not treated as keep-out hardware): the old
# cosmetic skins the panel system supersedes, and the carry handle on the chest (the breastplate takes its place).
LEGACY_SKINS = [r"^flank", r"^calf_skin", r"^calf_cover", r"^handle"]


class Hardware:
    def __init__(self, data=DATA):
        self.rb = Robot(data)
        self.data = data
        self._raw = {}
        self._mesh = {}
        self._pts = {}

    def signature(self):
        """Changes whenever a hardware mesh file changes (used in cache keys)."""
        if not hasattr(self, "_sig"):
            import hashlib
            d = os.path.join(self.data, "mesh")
            self._sig = hashlib.md5(repr(sorted((f, os.path.getsize(os.path.join(d, f))) for f in os.listdir(d))).encode()).hexdigest()[:8]
        return self._sig

    # ------------------------------------------------------------ meshes
    def raw(self, body):
        if body not in self._raw:
            fn = os.path.join(self.data, "mesh", body + ".npz")
            if not os.path.exists(fn):
                self._raw[body] = None
            else:
                d = np.load(fn)
                self._raw[body] = (d["verts"].astype(np.float64), d["faces"], d["part_id"], [str(p) for p in d["parts"]])
        return self._raw[body]

    def parts(self, body):
        r = self.raw(body)
        return r[3] if r else []

    def mesh(self, body, include=None, exclude=None, legacy=False):
        """Sub-mesh of a body. include/exclude: lists of regex on part names. legacy=False drops superseded skins."""
        key = (body, tuple(include or ()), tuple(exclude or ()), legacy)
        if key in self._mesh:
            return self._mesh[key]
        r = self.raw(body)
        if r is None:
            self._mesh[key] = None
            return None
        V, F, PID, parts = r
        keep = np.ones(len(parts), bool)
        for i, p in enumerate(parts):
            if include is not None and not any(re.search(x, p) for x in include):
                keep[i] = False
            if exclude and any(re.search(x, p) for x in exclude):
                keep[i] = False
            if not legacy and any(re.search(x, p) for x in LEGACY_SKINS):
                keep[i] = False
        fm = keep[PID]
        if not fm.any():
            self._mesh[key] = None
            return None
        m = trimesh.Trimesh(V, F[fm], process=False)
        m.remove_unreferenced_vertices()
        self._mesh[key] = m
        return m

    def ray_first(self, mesh, O, D):
        """Distance along each ray to the first hit (nan if none)."""
        t = np.full(len(O), np.nan)
        if mesh is None:
            return t
        loc, ir, _ = mesh.ray.intersects_location(O, D, multiple_hits=False)
        if len(ir):
            d = np.einsum("ij,ij->i", loc - O[ir], D[ir])
            # multiple entries per ray should not occur with multiple_hits=False, but keep the nearest
            order = np.argsort(-d)
            t[ir[order]] = d[order]
        return t

    def surface_points(self, body, spacing=0.0015, legacy=False):
        key = (body, spacing, legacy)
        if key not in self._pts:
            m = self.mesh(body, legacy=legacy)
            if m is None:
                self._pts[key] = np.zeros((0, 3))
            else:
                n = int(max(2000, m.area / (spacing * spacing)))
                rng = np.random.default_rng(7)
                pts, _ = trimesh.sample.sample_surface(m, n, seed=rng)
                self._pts[key] = np.vstack([pts, m.vertices[:: max(1, len(m.vertices) // 200000)]])
        return self._pts[key]

    # ------------------------------------------------------------- poses
    def motion(self, name):
        """Named joint motions -> list of dict body->T_world. Cached to disk."""
        cache = os.path.join(self.data, "poses_%s.npz" % name)
        if os.path.exists(cache):
            d = np.load(cache, allow_pickle=True)
            names = list(d["bodies"])
            return [dict(zip(names, Ts)) for Ts in d["T"]]
        rb = self.rb
        side = name[-1]                       # L / R
        leg, arm = ("LL_", "LH_") if side == "L" else ("RL_", "RH_")
        pgp = "PG_left_leg_pitch" if side == "L" else "PG_right_leg_pitch"
        pgr = "PG_left_leg_roll" if side == "L" else "PG_right_leg_roll"
        kind = name[:-1]
        poses = []
        rad = np.radians

        def lim(jn, lo=None, hi=None):
            j = rb.joints[jn]
            a = j["lower"] if lo is None else max(lo, j["lower"])
            b = j["upper"] if hi is None else min(hi, j["upper"])
            return a, b

        if kind == "hip":
            # abduction (PG pitch), yaw (PG roll), flexion (hip joint): full authored range
            ga = np.linspace(*lim(pgp), 6); gy = np.linspace(*lim(pgr), 5); gf = np.linspace(*lim(leg + "hip_joint"), 9)
            for a, y, f in itertools.product(ga, gy, gf):
                poses.append(rb.fk({pgp: rad(a), pgr: rad(y), leg + "hip_joint": rad(f)}))
        elif kind == "knee":
            joints = rb.limb_joints([leg])
            pas = [j for j in joints if rb.dof[j] > 0 and j not in (leg + "knee_actuator_joint", leg + "Revolute67", leg + "Revolute81", leg + "hip_joint")]
            q = {}
            for v in np.linspace(0, 30, 13):
                q, T, res = rb.solve({leg + "knee_actuator_joint": rad(v)}, q_init=q, passive=pas)
                assert res < 1.5, ("knee closure", v, res)
                poses.append(T)
        elif kind == "ankle":
            joints = rb.limb_joints([leg])
            pas = [j for j in joints if rb.dof[j] > 0 and j not in (leg + "knee_actuator_joint", leg + "Revolute67", leg + "Revolute81", leg + "hip_joint")]
            a67 = lim(leg + "Revolute67"); a81 = lim(leg + "Revolute81")
            for sa in (1, -1):
                qrow = {}
                for va in np.linspace(0, a67[1] if sa > 0 else a67[0], 5)[(0 if sa > 0 else 1):]:
                    qrow, T, res = rb.solve({leg + "Revolute67": rad(va), leg + "Revolute81": 0.0}, q_init=qrow, passive=pas)
                    for sb in (1, -1):
                        q = dict(qrow)
                        for vb in np.linspace(0, a81[1] if sb > 0 else a81[0], 5)[(0 if sb > 0 else 1):]:
                            q, T, res = rb.solve({leg + "Revolute67": rad(va), leg + "Revolute81": rad(vb)}, q_init=q, passive=pas)
                            if res < 0.5:
                                poses.append(T)
        elif kind == "shoulder":
            # flexion (yaw joint, about Y), abduction (pitch joint, about X), twist (roll joint, about Z)
            # The grid is defined on the LEFT arm's authored limits and mirrored for the right arm: the mirror image
            # of a rotation by q about axis a is a rotation by -q about the reflected axis, so the sign applied to
            # each right joint depends on how its axis was authored relative to the left one.
            j0 = rb.joints["LH_pitch"]
            # Adduction past vertical (up to the joint's +10 deg) is only swept with the arm raised forward: with the arm
            # hanging, it would put the arm inside the torso shell (and, on the bare robot, into the hip).
            gf = np.linspace(-120, 60, 10); gt = np.linspace(-60, 60, 5)
            ga = np.append(np.linspace(max(-110, j0["lower"]), 0.0, 7), j0["upper"])
            sg = {}
            for jn in ("yaw", "pitch", "roll"):
                if side == "L":
                    sg[jn] = 1.0
                else:
                    jl, jr = rb.joints["LH_" + jn], rb.joints["RH_" + jn]
                    aL = (rb.T_rest[jl["body0"]] @ rb.F0["LH_" + jn])[:3, :3] @ rb.axis["LH_" + jn]
                    aR = (rb.T_rest[jr["body0"]] @ rb.F0["RH_" + jn])[:3, :3] @ rb.axis["RH_" + jn]
                    refl = aL * np.array([1.0, -1.0, 1.0])
                    sg[jn] = -1.0 if float(aR @ refl) > 0 else 1.0
            for f, a, t in itertools.product(gf, ga, gt):
                if a > 0 and f > -45:
                    continue
                poses.append(rb.fk({arm + "yaw": rad(f) * sg["yaw"], arm + "pitch": rad(a) * sg["pitch"], arm + "roll": rad(t) * sg["roll"]}))
        elif kind == "elbow":
            joints = rb.limb_joints([arm])
            pas = [j for j in joints if rb.dof[j] > 0 and j not in (arm + "elbow_joint", arm + "pitch", arm + "roll", arm + "wrist_roll")]
            q = {arm + "Revolute41": 0.2, arm + "Revolute42": 0.2}
            for v in np.linspace(0, 30, 13)[1:]:
                q, T, res = rb.solve({arm + "elbow_joint": rad(v)}, q_init=q, passive=pas)
                if res < 1.0:
                    poses.append(T)
            poses.insert(0, rb.fk({}))
        elif kind == "wrist":
            for v in np.linspace(-180, 180, 25):
                poses.append(rb.fk({arm + "wrist_roll": rad(v)}))
        else:
            raise KeyError(name)
        names = list(rb.order)
        arr = np.array([[T[b] for b in names] for T in poses])
        np.savez_compressed(cache, bodies=np.array(names), T=arr)
        return [dict(zip(names, Ts)) for Ts in arr]

    def relative_poses(self, body_a, body_b, motions):
        """Unique transforms of body_b expressed in body_a's frame over the given motions (rest included)."""
        rb = self.rb
        Ts = [inv(rb.T_rest[body_a]) @ rb.T_rest[body_b]]
        for mname in motions:
            for T in self.motion(mname):
                Ts.append(inv(T[body_a]) @ T[body_b])
        Ts = np.array(Ts)
        key = np.round(Ts.reshape(len(Ts), -1) * np.array([200.0] * 16), 0)      # ~0.3 deg / 5 mm buckets on raw entries
        _, idx = np.unique(key, axis=0, return_index=True)
        return Ts[np.sort(idx)]


def mirror_world(P):
    Q = np.array(P, dtype=float).copy()
    Q[..., 1] = 2 * MIRROR_Y - Q[..., 1]
    return Q
