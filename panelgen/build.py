"""Build every shell + MagSeat, mirror the left side to the right, export assembly meshes, print STLs and a manifest.

Regions are built in priority order (design.ORDER).  A region's shells are trimmed around the finished shells of the
regions before it, swept through the joint motion between them, so shells never meet however the robot moves.
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os, json, time, re, gc
import numpy as np
import trimesh
import fast_simplification
from .hw import Hardware, mirror_world, MIRROR_Y
from .kin import inv
from .panel import Panel
from .mounts import build_saddle, POT_D, POT_H

OUT = os.environ.get("CARAPACE_OUT") or _os.path.join(_ROOT, "out")     # CARAPACE_OUT: a scratch folder for trial builds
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


def snap_outer(p, m):
    """Mesh reduction nudges vertices by a few tenths of a millimetre, which shows as pitting on the flat outer faces.
    Vertices of the outer face are put back exactly on the master surface (away from edges, grooves and slots, where
    the face leaves that surface on purpose)."""
    from scipy import ndimage as ndi
    rg = p.rg
    V = np.asarray(m.vertices).copy()
    th, v, r = rg.coords(V)
    thc = np.radians(p.thc_deg)
    th = (th - thc + np.pi) % (2 * np.pi) - np.pi + thc
    fi = (th - p.th[0]) / (p.th[1] - p.th[0]); fj = (v - p.v[0]) / (p.v[1] - p.v[0])
    inside = (fi > 2) & (fi < len(p.th) - 3) & (fj > 2) & (fj < len(p.v) - 3)
    rho = ndi.map_coordinates(p.rho + p.relief_f / 1000.0, [fi, fj], order=1, mode="nearest")
    d2 = ndi.map_coordinates(p.d2, [fi, fj], order=1, mode="nearest")
    dg = ndi.map_coordinates(p.d_groove, [fi, fj], order=1, mode="nearest")
    o, D = rg._od(th, v)
    N = np.asarray(m.vertex_normals)
    Ns = ndi.map_coordinates(p.N[:, :, 0], [fi, fj], order=1, mode="nearest")[:, None] * [1.0, 0, 0]
    for c in (1, 2):
        Ns[:, c] = ndi.map_coordinates(p.N[:, :, c], [fi, fj], order=1, mode="nearest")
    cosr = np.abs((Ns * D).sum(axis=1))                     # how square the rays meet the surface
    off = (r - rho) * 1000.0 * cosr                        # offset from the master surface along its normal, mm
    sel = inside & ((N * Ns).sum(axis=1) > 0.6) & (np.abs(off) < 0.7) & (d2 < -3.0) & (dg > 2.5) & (cosr > 0.2)
    V[sel] = o[sel] + rho[sel, None] * D[sel]
    out = trimesh.Trimesh(V, m.faces, process=False)
    return out, int(sel.sum())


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


def best_frame(m_local, T):
    """The print frame, or the same turned so the shell's longest dimension is as short as possible (shells that wrap
    over an edge are much smaller in one orientation than another)."""
    v = np.asarray(m_local.vertices)
    v = v[:: max(1, len(v) // 20000)]
    p0 = v @ T[:3, :3].T
    if (p0.max(0) - p0.min(0)).max() <= 0.250:
        return T                                  # lies flat as designed and fits: leave it alone
    best, bt = None, T
    cands = [np.eye(3)]
    for ax in (0, 1, 2):
        for ang in (25, 45, 65, 90, 115, 135, 155):
            c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
            R = np.eye(3)
            i, j = [(1, 2), (0, 2), (0, 1)][ax]
            R[i, i] = c; R[i, j] = -s; R[j, i] = s; R[j, j] = c
            cands.append(R)
    for R in cands:
        T2 = np.eye(4); T2[:3, :3] = R
        T2 = T2 @ T
        p = v @ T2[:3, :3].T
        ext = np.sort(p.max(0) - p.min(0))
        key = (round(ext[2], 3), ext[1])
        if best is None or key < best:
            best, bt = key, T2
    return bt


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
    os.makedirs(os.path.join(OUT, "print", "saddles"), exist_ok=True)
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
            for old in fitted:                                   # earlier regions are finished: release their volumes
                for a in ("occ_cut", "occ_cover", "occ_wide", "occ_ceil", "occ_shell"):
                    setattr(regions[old], a, None)
            gc.collect()
            rg.probe(); hw._pts.clear(); gc.collect(); rg.add_shells(shells); rg.fit(); fitted[rg.name] = True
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
        m, n_snap = snap_outer(p, m)
        Tw = rg.T_rest
        sides = [("L" if sp.get("mirror") else "C", False)] + ([("R", True)] if sp.get("mirror") else [])
        T_print = best_frame(m, print_frame(p))
        seats = []
        for k, fr in enumerate(p.site_frames()):
            if fr["kind"] == "tslot":
                # nothing to print: a pot magnet on a T-nut in this slot
                info = dict(kind="tslot", ok=True, strut=fr["part"], strut_body=fr["body"], along_mm=round(fr["along"], 1),
                            face=int(fr["face"]), standoff_mm=round(fr["s"], 1))
                seats.append((None, info, None))
                continue
            if draft:
                seats.append((None, dict(kind="saddle", ok=True, height_mm=round(fr["height"], 1), draft=True), None))
                continue
            sm, info = build_saddle(hw, rg.body, fr, exclude=sp.get("seat_exclude"), min_contact=min(0.35, sp.get("saddle_contact", 0.35)))
            loc = info.pop("_local", None)
            if sm is not None:
                sm = simplify(sm, 40000); loc = simplify(loc, 40000)
            seats.append((sm, info, loc))
        for k, (sm, info, loc) in enumerate(seats):
            info["site"] = [float(x) for x in p.sites[k]]
            fr = p.site_frames()[k]
            info["standoff_mm"] = round(float(fr["s"]), 1)
            Tw_ = rg.T_rest
            info["q_world"] = [float(x) for x in (Tw_[:3, :3] @ fr["q"] + Tw_[:3, 3])]
            info["n_world"] = [float(x) for x in (Tw_[:3, :3] @ fr["n"])]
        for side, mir in sides:
            name = pid.replace("*", side) if "*" in pid else pid
            mw = m.copy(); mw.apply_transform(Tw)
            if mir:
                mw = mirror_mesh_world(mw)
            mw.export(os.path.join(OUT, "assembly", name + ".ply"))
            lit = os.path.join(OUT, "assembly", name + "_lit.ply")
            if os.path.exists(lit):
                os.remove(lit)
            acc = p.accent_mesh() if not draft else None
            if acc is not None:                                  # the inlay strips in the accent channels
                aw = acc.copy(); aw.apply_transform(Tw)
                if mir:
                    aw = mirror_mesh_world(aw)
                aw.export(lit)
            shells.drop(name)
            mp = export_print(m, T_print, os.path.join(OUT, "print", "panels", name + ".stl"), mirror=mir)
            print_bbox = [round(float(x), 1) for x in (mp.bounds[1] - mp.bounds[0])]
            seat_rows = []
            for k, (sm, info, loc) in enumerate(seats):
                row = dict(info)
                if mir:
                    qw = mirror_world(np.array(row["q_world"])); nw = np.array(row["n_world"]) * [1, -1, 1]
                    row["q_world"] = [float(x) for x in qw]; row["n_world"] = [float(x) for x in nw]
                    if row.get("strut_body"):
                        row["strut_body"] = right_body(row["strut_body"])
                if sm is not None:
                    sname = f"{name}_seat{k + 1}"
                    sw = sm.copy(); sw.apply_transform(Tw)
                    if mir:
                        sw = mirror_mesh_world(sw)
                    sw.export(os.path.join(OUT, "assembly", sname + ".ply"))
                    lp = loc.copy()
                    if mir:
                        lp.vertices[:, 0] *= -1; lp.faces = lp.faces[:, ::-1]
                    lp.export(os.path.join(OUT, "print", "saddles", sname + ".stl"))
                    row["file"] = sname
                # the magnet itself (12 x 3 mm), for pictures and for checking the stack
                mg = trimesh.creation.cylinder(radius=POT_D / 2000.0, height=POT_H / 1000.0, sections=40)
                mg.apply_translation([0, 0, POT_H / 2000.0])
                mg.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], row["n_world"]))
                mg.apply_translation(row["q_world"])
                mname = f"{name}_mag{k + 1}"
                mg.export(os.path.join(OUT, "assembly", mname + ".ply"))
                row["mag_file"] = mname
                seat_rows.append(row)
            body = right_body(rg.body) if mir else rg.body
            vol = p.info["volume_cm3"]
            manifest["parts"][name] = dict(
                id=name, name=sp.get("name", pid), region=rg.name, body=body, tone=sp.get("tone", "A"),
                volume_cm3=round(vol, 1), mass_g=round(vol * rho, 1), material=material,
                bbox_mm=print_bbox, watertight=p.info["watertight"],
                tris=int(len(m.faces)), magnets=len([s for s in seats if s[1].get("ok")]),
                tslot=len([s for s in seats if s[1]["kind"] == "tslot"]),
                saddles=len([s for s in seats if s[1]["kind"] == "saddle" and s[1].get("ok")]),
                mounts_requested=len(p.sites), seats=seat_rows, draft=bool(draft),
                open_area=round(getattr(p, "open_area", 0.0), 3),
                raceway_mm=round(p.raceway.length, 0) if p.raceway is not None else 0,
                tie_points=len(getattr(p, "tie_stations", [])))
        print(f"{pid:14s} {time.time() - t0:5.0f}s vol={p.info['volume_cm3']:.1f}cm3 mass={p.info['volume_cm3'] * rho:.0f}g "
              f"tris={len(m.faces)} wt={p.info['watertight']} mounts: {sum(s[1]['kind'] == 'tslot' for s in seats)} T-slot + "
              f"{sum(s[1]['kind'] == 'saddle' and bool(s[1].get('ok')) for s in seats)} saddle  "
              f"print bbox={[round(x) for x in print_bbox]} " + " ".join(s[1].get('why', '') for s in seats if not s[1].get('ok')), flush=True)
        json.dump(manifest, open(mf_path, "w"), indent=1)
    return manifest
