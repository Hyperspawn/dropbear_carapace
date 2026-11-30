"""Closed-loop kinematics for Dropbear from the USD joint data.

Tree joints (excludeFromArticulation = False) define forward kinematics from the root body 'world';
excluded joints are loop closures enforced numerically (least squares) on the passive joint coordinates.
Rest pose (USD authored transforms) is reproduced exactly at q = q_rest.
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import json, os
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R

AX = {"X": np.array([1.0, 0, 0]), "Y": np.array([0, 1.0, 0]), "Z": np.array([0, 0, 1.0])}


def frame(pos, quat_wxyz):
    T = np.eye(4)
    w, x, y, z = quat_wxyz
    T[:3, :3] = R.from_quat([x, y, z, w]).as_matrix()
    T[:3, 3] = pos
    return T


def rot_axis(axis, ang):
    T = np.eye(4)
    T[:3, :3] = R.from_rotvec(axis * ang).as_matrix()
    return T


def inv(T):
    Ti = np.eye(4)
    Ti[:3, :3] = T[:3, :3].T
    Ti[:3, 3] = -T[:3, :3].T @ T[:3, 3]
    return Ti


class Robot:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.bodies = json.load(open(os.path.join(data_dir, "bodies.json")))
        self.joints = {j["name"]: j for j in json.load(open(os.path.join(data_dir, "joints.json")))}
        self.T_rest = {n: np.array(b["T_world"]) for n, b in self.bodies.items()}
        # strip scale check
        for n, T in self.T_rest.items():
            s = np.linalg.norm(T[:3, :3], axis=0)
            assert np.allclose(s, 1.0, atol=1e-4), (n, s)
        self._build_tree()

    # ------------------------------------------------------------------ tree
    def _build_tree(self):
        adj = {}
        for j in self.joints.values():
            if j["exclude"] or j["body0"] is None or j["body1"] is None:
                continue
            adj.setdefault(j["body0"], []).append((j["name"], j["body1"], False))
            adj.setdefault(j["body1"], []).append((j["name"], j["body0"], True))
        self.parent = {"world": None}   # body -> (joint name, parent body, reversed)
        self.order = ["world"]
        queue = ["world"]
        used = set()
        while queue:
            b = queue.pop(0)
            for jn, other, rev in adj.get(b, []):
                if jn in used:
                    continue
                if other in self.parent:
                    # a second non-excluded joint onto an already placed body: treat as closure
                    self.joints[jn]["exclude"] = True
                    used.add(jn)
                    continue
                used.add(jn)
                self.parent[other] = (jn, b, rev)
                self.order.append(other)
                queue.append(other)
        self.closures = [j["name"] for j in self.joints.values()
                         if j["exclude"] and j["body0"] is not None and j["body1"] is not None]
        # joint frames, rest coordinates
        self.F0, self.F1, self.axis, self.dof = {}, {}, {}, {}
        for jn, j in self.joints.items():
            self.F0[jn] = frame(j["pos0"], j["rot0"])
            self.F1[jn] = frame(j["pos1"], j["rot1"])
            self.axis[jn] = AX.get(j.get("axis") or "X", AX["X"])
            self.dof[jn] = {"revolute": 1, "prismatic": 1, "spherical": 3, "fixed": 0}[j["type"]]
        # rest residual D so that T_b1 = T_b0 F0 D M(q) F1^-1 with q=0 at rest
        self.D = {}
        for b in self.order[1:]:
            jn, pb, rev = self.parent[b]
            j = self.joints[jn]
            A = self.T_rest[j["body0"]] @ self.F0[jn]
            B = self.T_rest[j["body1"]] @ self.F1[jn]
            self.D[jn] = inv(A) @ B
        self.C0 = {}
        for jn in self.closures:
            j = self.joints[jn]
            A = self.T_rest[j["body0"]] @ self.F0[jn]
            B = self.T_rest[j["body1"]] @ self.F1[jn]
            self.C0[jn] = inv(A) @ B
        self.tree_joint_of = {b: self.parent[b][0] for b in self.order[1:]}

    def rest_offset(self, jn):
        """Angle (deg) or distance of the joint at the authored rest pose, measured about its axis."""
        D = self.D.get(jn)
        if D is None:
            return 0.0
        if self.joints[jn]["type"] == "revolute":
            rv = R.from_matrix(D[:3, :3]).as_rotvec()
            return float(np.degrees(rv @ self.axis[jn]))
        if self.joints[jn]["type"] == "prismatic":
            return float(D[:3, 3] @ self.axis[jn])
        return 0.0

    def motion(self, jn, q):
        t = self.joints[jn]["type"]
        if t == "revolute":
            return rot_axis(self.axis[jn], q)
        if t == "prismatic":
            T = np.eye(4); T[:3, 3] = self.axis[jn] * q
            return T
        if t == "spherical":
            T = np.eye(4); T[:3, :3] = R.from_rotvec(q).as_matrix()
            return T
        return np.eye(4)

    def fk(self, q):
        """q: dict joint name -> value (rad / m / rotvec) relative to rest. Missing = 0."""
        T = {"world": self.T_rest["world"].copy()}
        for b in self.order[1:]:
            jn, pb, rev = self.parent[b]
            M = self.motion(jn, q.get(jn, np.zeros(3) if self.dof[jn] == 3 else 0.0))
            rel = self.F0[jn] @ self.D[jn] @ M @ inv(self.F1[jn])     # T_b1 = T_b0 rel
            T[b] = T[pb] @ (inv(rel) if rev else rel)
        return T

    def closure_residual(self, T):
        res = []
        for jn in self.closures:
            j = self.joints[jn]
            A = T[j["body0"]] @ self.F0[jn]
            B = T[j["body1"]] @ self.F1[jn]
            C = inv(A) @ B
            C0 = self.C0[jn]
            res.append((C[:3, 3] - C0[:3, 3]) * 1000.0)          # mm
            t = j["type"]
            # Revolute closures are enforced as point coincidences only (as the sim's training plant does):
            # the authored closure axes are not all consistent (e.g. LL_Revolute121 is authored about X), and the
            # tree joints already keep each planar linkage in its plane.
            if t == "fixed":
                res.append(R.from_matrix(C[:3, :3] @ C0[:3, :3].T).as_rotvec() * 100.0)
        return np.concatenate(res) if res else np.zeros(0)

    # ------------------------------------------------------------- solving
    def group_of(self, bodies_prefix):
        return [b for b in self.order if b.startswith(bodies_prefix)]

    def solve(self, actuated, q_init=None, passive=None):
        """actuated: dict joint->value. Solves passive tree joints so closures hold. Returns (q, T, max_res_mm)."""
        q = dict(q_init) if q_init else {}
        q.update(actuated)
        if passive is None:
            passive = [jn for jn in self.tree_joint_of.values() if jn not in actuated and self.dof[jn] > 0]
        sizes = [self.dof[jn] for jn in passive]
        idx = np.cumsum([0] + sizes)
        x0 = np.concatenate([np.atleast_1d(q.get(jn, np.zeros(3) if self.dof[jn] == 3 else 0.0)).astype(float)
                             for jn in passive]) if passive else np.zeros(0)

        def unpack(x):
            qq = dict(q)
            for k, jn in enumerate(passive):
                v = x[idx[k]:idx[k + 1]]
                qq[jn] = v.copy() if self.dof[jn] == 3 else float(v[0])
            return qq

        def fun(x):
            return self.closure_residual(self.fk(unpack(x)))

        if len(x0):
            sol = least_squares(fun, x0, method="trf", xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=200)
            qq = unpack(sol.x)
            r = sol.fun
        else:
            qq = q; r = fun(x0)
        T = self.fk(qq)
        return qq, T, float(np.abs(r).max()) if len(r) else 0.0

    def limb_joints(self, prefixes):
        """Tree joints whose child body name starts with any prefix."""
        return [jn for b, jn in self.tree_joint_of.items() if any(b.startswith(p) for p in prefixes)]


if __name__ == "__main__":
    rb = Robot(_os.path.join(_ROOT, "data", "robot"))
    T = rb.fk({})
    err = max(np.abs(T[b] - rb.T_rest[b]).max() for b in rb.order)
    print("bodies in tree", len(rb.order), "of", len(rb.bodies), "rest FK err", err)
    print("closures", len(rb.closures), rb.closures)
    print("rest closure residual", np.abs(rb.closure_residual(T)).max())
    # world axis of actuated joints
    for jn in ["LH_yaw", "LH_pitch", "LH_roll", "LH_elbow_joint", "LH_wrist_roll", "PG_left_leg_pitch",
               "PG_left_leg_roll", "LL_hip_joint", "LL_knee_actuator_joint", "LL_Revolute67", "LL_Revolute81",
               "LL_Revolute87", "LL_Revolute88", "LL_Revolute33"]:
        j = rb.joints[jn]
        A = rb.T_rest[j["body0"]] @ rb.F0[jn]
        ax = A[:3, :3] @ rb.axis[jn]
        print(f"{jn:26s} axis_world={np.round(ax, 3)} origin={np.round(A[:3, 3], 3)} lim=[{j.get('lower')},{j.get('upper')}] rest_off={rb.rest_offset(jn):.3f} parent={j['body0']} child={j['body1']} rev={rb.parent[j['body1']][2] if rb.parent.get(j['body1'], [None])[0] == jn else 'n/a'}")
