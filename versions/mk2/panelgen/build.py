"""Build every shell + MagSeat, mirror the left side to the right, export assembly meshes, print STLs and a manifest.

Regions are built in priority order (design.ORDER).  A region's shells are trimmed around the finished shells of the
regions before it, swept through the joint motion between them, so shells never meet however the robot moves.
"""
import os, json, time, re
import numpy as np
import trimesh
import fast_simplification
from .hw import Hardware, mirror_world, MIRROR_Y
from .kin import inv
from .panel import Panel
from .mounts import build_seat

OUT = r"H:\dropbear\dropbear_panels\out"
DENSITY = {"PLA": 1.24, "PETG": 1.27, "PLA-CF": 1.29, "ASA": 1.07}
DRAFT = dict(res=1.0, wres=0.5)


def right_body(body):
    """Name of the mirrored rigid body."""
    table = {"torso_RMD_X10__1_Rotor_1": "torso_RMD_X10Rotot_1",
             "PG_RMD_X10_S2_MIR4__2_Rotor_1": "PG_RMD_X10_S2_MIR4__1_Rotor_1",
             "PG_RMD_X10_V3Rotor_1": "PG_RMD_X10_V3__1_Rotor_1"}
    if body in table:
        return table[body]
    if body.startswith("LL_"):
        return "RL_" + body[3:]
    if body.startswith("LH_"):
        return "RH_" + body[3:]
    return body


def simplify(m, max_tris=350000):
    if len(m.faces) <= max_tris:
        return m
    red = 1.0 - max_tris / len(m.faces)
    v, f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=red, agg=5)
    out = trimesh.Trimesh(v, f, process=True)
    return out


def mirror_mesh_world(m):
    v = mirror_world(m.vertices)
    return trimesh.Trimesh(v, m.faces[:, ::-1], process=False)


def print_frame(panel):
    """4x4 transform body-local metres -> print frame (x around, y along, z outward), origin at the panel centre."""
    c = panel.outline.centroid
    dd = np.hypot(panel.X - c.x, panel.Y - c.y)
    i, j = np.unravel_index(np.argmin(dd), dd.shape)
    n = panel.N[i, j]; p = panel.S[i, j]
    tu = panel.S[min(i + 1, panel.S.shape[0] - 1), j] - panel.S[max(i - 1, 0), j]
    tu = tu - (tu @ n) * n; tu /= np.linalg.norm(tu)
    tv = np.cross(n, tu)
    Rm = np.stack([tu, tv, n], axis=0)
    T = np.eye(4); T[:3, :3] = Rm; T[:3, 3] = -Rm @ p
    return T


def export_print(m_local, T, path, mirror=False):
    m = m_local.copy()
    m.apply_transform(T)
    m.apply_scale(1000.0)
    if mirror:
        m.vertices[:, 0] *= -1
        m.faces = m.faces[:, ::-1]
    m.export(path)
    return m


class Shells:
    """Finished shells as point clouds in the frame of the body they are mounted on (read back from out/assembly)."""

    def __init__(self, hw, manifest, n_pts=14000):
        self.hw, self.manifest, self.n = hw, manifest, n_pts
        self.cache = {}
        self.rng = np.random.default_rng(11)

    def drop(self, name):
        self.cache.pop(name, None)

    def __call__(self, patterns):
        out = []
        for name, part in self.manifest["parts"].items():
            if not any(re.search(p, name) for p in patterns):
                continue
            if name not in self.cache:
                f = os.path.join(OUT, "assembly", name + ".ply")
                if not os.path.exists(f):
                    continue
                v = np.asarray(trimesh.load(f, process=False).vertices)
                if len(v) > self.n:
                    v = v[self.rng.choice(len(v), self.n, replace=False)]
                Ti = inv(self.hw.rb.T_rest[part["body"]])
                self.cache[name] = (part["body"], v @ Ti[:3, :3].T + Ti[:3, 3])
            out.append(self.cache[name])
        return out


def build_all(specs, regions, order, hw=None, only=None, material="PLA-CF", draft=False):
    hw = hw or Hardware()
    os.makedirs(os.path.join(OUT, "assembly"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "print", "panels"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "print", "magseats"), exist_ok=True)
    mf_path = os.path.join(OUT, "manifest.json")
    manifest = json.load(open(mf_path)) if os.path.exists(mf_path) else {"parts": {}}
    rho = DENSITY[material]
    shells = Shells(hw, manifest)
    specs = sorted(specs, key=lambda sp: order.index(sp["region"]))
    fitted = {}
    for sp in specs:
        pid = sp["id"]
        if only and not any(re.search(o, pid) for o in only):
            continue
        t0 = time.time()
        rg = regions[sp["region"]]
        if rg.name not in fitted:
            rg.probe(); rg.add_shells(shells); rg.fit(); fitted[rg.name] = True
            rep = rg.report()
            print(f"[{rg.name}] grid={rep['grid']} lift={rep['lift_mm']:.1f}mm gap med={rep['gap_mm']['med']:.0f} p90={rep['gap_mm']['p90']:.0f} "
                  f"cut_hw={rep['cut_hw'] * 100:.0f}% cut_sweep={rep['cut_sweep'] * 100:.0f}%", flush=True)
        kw = {k: v for k, v in sp.items() if k not in ("id", "region", "mirror", "tone", "name", "seat_exclude")}
        if draft:
            kw.update(DRAFT)
        try:
            p = Panel(rg, pid, **kw).build()
        except Exception as e:                                   # a shell that was trimmed away entirely
            print(f"{pid:14s} FAILED: {type(e).__name__}: {e}", flush=True)
            continue
        m = simplify(p.mesh)
        Tw = rg.T_rest
        sides = [("L" if sp.get("mirror") else "C", False)] + ([("R", True)] if sp.get("mirror") else [])
        T_print = print_frame(p)
        seats = []
        for k, fr in enumerate(p.site_frames()):
            if draft:
                break
            sm, info = build_seat(hw, rg.body, fr, p.o, exclude=sp.get("seat_exclude"))
            loc = info.pop("_local", None)
            if sm is not None:
                sm = simplify(sm, 60000); loc = simplify(loc, 60000)
            info["site"] = [float(x) for x in p.sites[k]]
            seats.append((sm, info, loc))
        for side, mir in sides:
            name = pid.replace("*", side) if "*" in pid else pid
            mw = m.copy(); mw.apply_transform(Tw)
            if mir:
                mw = mirror_mesh_world(mw)
            mw.export(os.path.join(OUT, "assembly", name + ".ply"))
            shells.drop(name)
            mp = export_print(m, T_print, os.path.join(OUT, "print", "panels", name + ".stl"), mirror=mir)
            print_bbox = [round(float(x), 1) for x in (mp.bounds[1] - mp.bounds[0])]
            seat_rows = []
            for k, (sm, info, loc) in enumerate(seats):
                row = dict(info)
                if sm is not None:
                    sname = f"{name}_seat{k + 1}"
                    sw = sm.copy(); sw.apply_transform(Tw)
                    if mir:
                        sw = mirror_mesh_world(sw)
                    sw.export(os.path.join(OUT, "assembly", sname + ".ply"))
                    lp = loc.copy()
                    if mir:
                        lp.vertices[:, 0] *= -1; lp.faces = lp.faces[:, ::-1]
                    lp.export(os.path.join(OUT, "print", "magseats", sname + ".stl"))
                    row["file"] = sname
                seat_rows.append(row)
            body = right_body(rg.body) if mir else rg.body
            vol = p.info["volume_cm3"]
            manifest["parts"][name] = dict(
                id=name, name=sp.get("name", pid), region=rg.name, body=body, tone=sp.get("tone", "A"),
                volume_cm3=round(vol, 1), mass_g=round(vol * rho, 1), material=material,
                bbox_mm=print_bbox, watertight=p.info["watertight"],
                tris=int(len(m.faces)), magnets=len([s for s in seats if s[0] is not None]),
                mounts_requested=len(p.sites), seats=seat_rows, draft=bool(draft),
                open_area=round(getattr(p, "open_area", 0.0), 3),
                raceway_mm=round(p.raceway.length, 0) if p.raceway is not None else 0,
                tie_points=len(getattr(p, "tie_stations", [])))
        print(f"{pid:14s} {time.time() - t0:5.0f}s vol={p.info['volume_cm3']:.1f}cm3 mass={p.info['volume_cm3'] * rho:.0f}g "
              f"tris={len(m.faces)} wt={p.info['watertight']} mounts={len(p.sites)} seats_ok={sum(s[0] is not None for s in seats)} "
              f"print bbox={[round(x) for x in print_bbox]} " + " ".join(s[1].get('why', '') for s in seats if s[0] is None), flush=True)
        json.dump(manifest, open(mf_path, "w"), indent=1)
    return manifest
