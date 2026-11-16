"""Master-surface regions.

A Region is a generalised cylinder around an axis fixed in one rigid body, optionally closed all the way round
(periodic in theta) and optionally closed over one end by a spherical cap (a capsule: the torso closes over the
shoulders towards the neck).  The hardware of that body is measured as a radial height field rho_hw(theta, v) by ray
casting; neighbouring bodies are swept through their joint motion into a (theta, v, r) occupancy volume.  A low-order
tensor B-spline is fitted as a tight *upper envelope* of the hardware (asymmetric least squares), giving a fair, taut
master surface that every shell of the region is cut from.

Coordinates: theta around the axis, v along it (metres).  With a cap of radius R, v beyond the cylinder length Lc is
the polar angle on the cap: phi = (v - Lc) / R.
"""
import re
import numpy as np
import trimesh
from scipy import ndimage as ndi
from scipy import sparse
from scipy.interpolate import BSpline
from .kin import inv

MM = 1000.0


def bspline_basis(x, ncp, k=3):
    """Clamped uniform B-spline basis on [0,1]: returns dense (len(x), ncp)."""
    x = np.clip(np.asarray(x, float), 0.0, 1.0)
    inner = np.linspace(0, 1, ncp - k + 1)
    t = np.concatenate([np.zeros(k), inner, np.ones(k)])
    x = np.clip(x, 0, 1 - 1e-12)
    return BSpline.design_matrix(x, t, k).toarray()


def periodic_basis(x, ncp, k=3):
    """Uniform periodic B-spline basis on [0,1): returns dense (len(x), ncp)."""
    x = np.mod(np.asarray(x, float), 1.0)
    x = np.clip(x, 0.0, 1 - 1e-12)
    t = (np.arange(ncp + 2 * k + 1) - k) / ncp
    B = BSpline.design_matrix(x, t, k).toarray()            # (n, ncp + k)
    B[:, :k] += B[:, ncp:]
    return B[:, :ncp]


class Region:
    def __init__(self, hw, name, body, p0, p1, ref, theta, r_nom, r_far=0.35, cell=0.001, world=True,
                 expose=None, clearance=0.003, skin=0.0010, sweeps=None, fit=None, extra_core=None, ignore=None,
                 cap=None, shells=None, window=None, window_margin=0.006, symmetric=False, form=None, r_min=0.012,
                 rigid=None, window_depth=None):
        """p0,p1: axis end points (world rest coords if world=True); ref: direction of theta=0; theta: (deg0,deg1).
        cap: dict(R=metres, phi=degrees) closes the p1 end.  shells: sweeps of other regions' finished shells.
        form: faceted master surface, dict(blocks=[dict(planes=[...], box=..., mirror=bool, both=bool)], k=metres).
        Planes are (azimuth, tilt) in degrees in the robot's rest frame (azimuth 0 = front, 90 = left; tilt up), each
        pushed out until it clears the hardware; (azimuth, tilt, d_mm) fixes a plane at n.x = d instead."""
        self.hw, self.name, self.body = hw, name, body
        self.form = form
        self.r_min = r_min
        self.void = None
        self._normals = None
        self._strut_sites = None
        self.rigid = rigid or []              # bodies that move as one with this one: their frame struts can carry mounts
        T = hw.rb.T_rest[body]
        self.T_rest = T
        if world:
            Ti = inv(T)
            p0 = Ti[:3, :3] @ np.asarray(p0, float) + Ti[:3, 3]
            p1 = Ti[:3, :3] @ np.asarray(p1, float) + Ti[:3, 3]
            ref = Ti[:3, :3] @ np.asarray(ref, float)
        self.p0 = np.asarray(p0, float)
        self.Lc = float(np.linalg.norm(p1 - p0))              # cylinder length
        self.ev = (p1 - p0) / self.Lc
        e1 = ref - (ref @ self.ev) * self.ev
        self.e1 = e1 / np.linalg.norm(e1)
        self.e2 = np.cross(self.ev, self.e1)
        self.th0, self.th1 = np.radians(theta[0]), np.radians(theta[1])
        self.periodic = (theta[1] - theta[0]) >= 359.9
        self.cap = cap
        self.capR = cap["R"] if cap else 1.0
        self.L = self.Lc + (self.capR * np.radians(cap["phi"]) if cap else 0.0)     # total parameter length
        self.r_nom, self.r_far, self.cell = r_nom, r_far, cell
        self.nt = int(max(16, round((self.th1 - self.th0) * r_nom / cell)))
        self.nv = int(max(16, round(self.L / cell)))
        self.th = self.th0 + (np.arange(self.nt) + 0.5) * (self.th1 - self.th0) / self.nt
        self.v = (np.arange(self.nv) + 0.5) * self.L / self.nv
        self.expose = expose or []
        self.ignore = ignore or []
        self.window = window or []            # parts that must stay visible / reachable: always an aperture
        self.window_margin = window_margin
        # the region is unwrapped radially, so a window part that reaches deep inside throws a wide shadow on the
        # skin: with window_depth only what lies within that depth of the skin opens the window
        self.window_depth = window_depth
        self.symmetric = symmetric            # shells are mirrored left/right: clear the hardware of both sides
        self.clearance, self.skin = clearance, skin
        self.sweeps = sweeps or []            # hardware: dict(motions=[...], bodies=[regex], mode='cut'|'cover', wide=bool)
        self.shells = shells or []            # finished shells: dict(motions=[...], parts=[regex on part ids])
        self.fit_opts = dict(ncp=(7, 6), lam=3e-4, p=0.995, iters=30, lift_cap=0.003, floor=None, max_rise=None)
        self.fit_opts.update(fit or {})
        self.extra_core = extra_core or []    # other bodies rigidly attached (same motion) to include as own hardware
        self.occ_shell = None

    # ----------------------------------------------------------- geometry
    def _od(self, th, v):
        th, v = np.broadcast_arrays(np.asarray(th, float), np.asarray(v, float))
        rad = np.cos(th)[..., None] * self.e1 + np.sin(th)[..., None] * self.e2
        if self.cap is None:
            return self.p0 + v[..., None] * self.ev, rad
        vc = np.minimum(v, self.Lc)
        phi = np.maximum(v - self.Lc, 0.0) / self.capR
        return self.p0 + vc[..., None] * self.ev, np.cos(phi)[..., None] * rad + np.sin(phi)[..., None] * self.ev

    def dirs(self, th, v=0.0):
        return self._od(th, v)[1]

    def point(self, th, v, rho):
        o, d = self._od(th, v)
        return o + np.asarray(rho)[..., None] * d

    def coords(self, P):
        """Body-local points -> (theta, v, r) with theta unwrapped around the region centre."""
        rel = P - self.p0
        h = rel @ self.ev
        x = rel @ self.e1; y = rel @ self.e2
        rr = np.hypot(x, y)
        thc = 0.5 * (self.th0 + self.th1)
        th = (np.arctan2(y, x) - thc + np.pi) % (2 * np.pi) - np.pi + thc
        if self.cap is None:
            return th, h, rr
        over = h > self.Lc
        phi = np.arctan2(h - self.Lc, rr)
        return th, np.where(over, self.Lc + phi * self.capR, h), np.where(over, np.hypot(rr, h - self.Lc), rr)

    # -------------------------------------------------- periodic helpers
    def _wrapped(self, a, pad, fn):
        """Apply fn to a (theta, v) grid with theta wrapped when the region is closed all the way round."""
        if not self.periodic:
            return fn(a)
        pad = int(min(max(pad, 1), a.shape[0]))
        b = np.concatenate([a[-pad:], a, a[:pad]], axis=0)
        return fn(b)[pad:-pad]

    def _dil(self, a, fp):
        return self._wrapped(a, fp.shape[0], lambda b: ndi.grey_dilation(b, footprint=fp))

    def _bdil(self, a, fp):
        return self._wrapped(a, fp.shape[0], lambda b: ndi.binary_dilation(b, structure=fp))

    def _tscale(self, rho=None):
        """Physical width of a theta cell relative to the nominal cell, per v column (cells shrink towards a cap's
        pole and where the surface is closer to the axis than r_nom)."""
        if rho is None:
            c = np.where(np.isfinite(self.rho_core) & (self.rho_core > 0.01), self.rho_core, np.nan)
            with np.errstate(all="ignore"):
                r = np.nanpercentile(c, 25, axis=0)
            r = np.where(np.isfinite(r), r, self.r_nom)
        else:
            # columns where the form is absent on part of the circle (rho = 0 there) take the radius of what exists
            r = np.where(rho > self.r_min, rho, np.inf).min(axis=0)
            r = np.where(np.isfinite(r), r, self.r_nom)
        phi = np.maximum(self.v - self.Lc, 0.0) / self.capR if self.cap else np.zeros(self.nv)
        return np.clip(r * np.cos(phi) / self.r_nom, 0.05, 4.0)

    def _grow(self, a, r_m, scale=None):
        """Grow a (theta, v) field by r_m metres on the surface (maximum filter, box-shaped, so slightly generous)."""
        f = self._tscale() if scale is None else scale
        rv = max(1, int(round(r_m / self.cell)))
        out = ndi.maximum_filter1d(a, 2 * rv + 1, axis=1, mode="nearest")
        rt = np.clip(np.ceil(r_m / (self.cell * f)).astype(int), 1, max(1, self.nt // 2 - 1))
        res = np.empty_like(out)
        for r in np.unique(rt):
            cols = rt == r
            res[:, cols] = ndi.maximum_filter1d(out[:, cols], 2 * int(r) + 1, axis=0, mode="wrap" if self.periodic else "nearest")
        return res

    def _gauss(self, a, s):
        return self._wrapped(a, int(4 * s) + 1, lambda b: ndi.gaussian_filter(b, s))

    # -------------------------------------------------------------- probe
    def _cast(self, mesh):
        TH, V = np.meshgrid(self.th, self.v, indexing="ij")
        o, D = self._od(TH.ravel(), V.ravel())
        O = o + self.r_far * D
        t = self.hw.ray_first(mesh, O, -D)
        return (self.r_far - t).reshape(self.nt, self.nv)

    def _cache_file(self):
        import hashlib, json, os
        key = json.dumps([self.body, self.p0.round(6).tolist(), self.ev.round(6).tolist(), self.e1.round(6).tolist(),
                          self.L, self.th0, self.th1, self.nt, self.nv, self.r_far, self.expose, self.ignore,
                          self.extra_core, self.cap, self.window, self.symmetric, "v7", self.hw.signature(),
                          [[s["motions"], s["bodies"], s.get("mode", "cut"), s.get("feasible_only", False),
                            s.get("spacing", 0.0015), s.get("wide", False), s.get("fill", None)] for s in self.sweeps]],
                         sort_keys=True, default=str)
        h = hashlib.md5(key.encode()).hexdigest()[:10]
        d = os.path.join(os.path.dirname(self.hw.data), "cache")
        os.makedirs(d, exist_ok=True)
        return os.path.join(d, f"region_{self.name}_{h}.npz")

    def probe(self):
        import os
        fn = self._cache_file()
        self.dr = max(0.001, self.cell)
        self.nr = int(round(self.r_far / self.dr))
        self.sweep_clear = max([s.get("clearance", 0.004) for s in self.sweeps] + [0.004])
        self.wide_clear = 0.012
        if os.path.exists(fn):
            d = np.load(fn)
            self.rho_core = d["rho_core"]
            self.rho_expose = d["rho_expose"] if "rho_expose" in d.files else None
            self.rho_window = d["rho_window"] if "rho_window" in d.files else None
            shp = (self.nt, self.nv, self.nr)
            self.occ_cut = np.unpackbits(d["occ_cut"])[: np.prod(shp)].reshape(shp).astype(bool)
            self.occ_cover = np.unpackbits(d["occ_cover"])[: np.prod(shp)].reshape(shp).astype(bool)
            self.occ_wide = np.unpackbits(d["occ_wide"])[: np.prod(shp)].reshape(shp).astype(bool)
            self.occ_ceil = np.unpackbits(d["occ_ceil"])[: np.prod(shp)].reshape(shp).astype(bool)
            return self
        self._probe()
        kw = dict(rho_core=self.rho_core, occ_cut=np.packbits(self.occ_cut), occ_cover=np.packbits(self.occ_cover),
                  occ_wide=np.packbits(self.occ_wide), occ_ceil=np.packbits(self.occ_ceil))
        if self.rho_expose is not None:
            kw["rho_expose"] = self.rho_expose
        if self.rho_window is not None:
            kw["rho_window"] = self.rho_window
        np.savez_compressed(fn, **kw)
        return self

    def _mark(self, occ, P, core_in=None, feasible_only=False, fill=False):
        """Mark the cells the points P fall in.  fill=True treats the points as the surface of one solid and marks
        everything between its innermost and outermost point on each ray, so a thick part crossing the skin cuts it
        over its whole section and not only along its outline."""
        th, v, r = self.coords(P)
        ok = (v >= 0) & (v < self.L) & (r < self.r_far - 1e-6)
        if not self.periodic:
            ok &= (th >= self.th0) & (th < self.th1)
        if not ok.any():
            return False
        ti = np.clip(((th[ok] - self.th0) / (self.th1 - self.th0) * self.nt).astype(np.int32), 0, self.nt - 1)
        vi = (v[ok] / self.L * self.nv).astype(np.int32)
        if feasible_only:
            # poses in which the neighbour is buried in this body's own hardware are unreachable: skip them
            deep = r[ok] < core_in[ti, vi] - 0.006
            if deep.mean() > 0.01 and deep.sum() > 30:
                return False
        ri = np.minimum((r[ok] / self.dr).astype(np.int32), self.nr - 1)
        if not fill:
            occ[ti, vi, ri] = True
            return True
        col = ti.astype(np.int64) * self.nv + vi
        order = np.argsort(col, kind="stable")
        col = col[order]; rs = ri[order]
        u, start = np.unique(col, return_index=True)
        lo = np.minimum.reduceat(rs, start); hi = np.maximum.reduceat(rs, start)
        ar = np.arange(self.nr, dtype=np.int32)
        flat = occ.reshape(-1, self.nr)
        for a in range(0, len(u), 20000):
            s = slice(a, a + 20000)
            flat[u[s]] |= (ar[None, :] >= lo[s, None]) & (ar[None, :] <= hi[s, None])
        return True

    def _probe(self):
        hw = self.hw
        core = hw.mesh(self.body, exclude=self.expose + self.ignore)
        self.rho_core = self._cast(core)                                   # nan where no hardware
        self.rho_expose = None
        self.rho_window = self._cast(hw.mesh(self.body, include=self.window)) if self.window else None
        left_out = []                         # parts of attached bodies kept out of the envelope: they cut it instead
        for item in self.extra_core:
            b, excl = (item, None) if isinstance(item, str) else item
            Trel = inv(self.T_rest) @ hw.rb.T_rest[b]
            m = hw.mesh(b, exclude=excl)
            if m is not None:
                m2 = m.copy(); m2.apply_transform(Trel)
                self.rho_core = np.fmax(self.rho_core, self._cast(m2))
            for part in (hw.parts(b) if excl else []):
                if any(re.search(x, part) for x in excl):
                    mx = hw.mesh(b, include=["^" + re.escape(part) + "$"])
                    if mx is not None:
                        pts, _ = trimesh.sample.sample_surface(mx, int(max(2000, mx.area / 0.0012 ** 2)), seed=np.random.default_rng(5))
                        left_out.append(np.asarray(pts) @ Trel[:3, :3].T + Trel[:3, 3])
        # swept neighbours -> occupancy volumes
        self.occ_cut = np.zeros((self.nt, self.nv, self.nr), dtype=bool)
        self.occ_cover = np.zeros((self.nt, self.nv, self.nr), dtype=bool)
        self.occ_wide = np.zeros((self.nt, self.nv, self.nr), dtype=bool)     # neighbours that carry shells themselves
        self.occ_ceil = np.zeros((self.nt, self.nv, self.nr), dtype=bool)     # things passing outside: the skin stays under them
        if self.symmetric:
            self.rho_core = np.fmax(self.rho_core, self.rho_core[::-1])
            if self.rho_window is not None:
                self.rho_window = np.fmax(self.rho_window, self.rho_window[::-1])
        core_in = np.where(np.isfinite(self.rho_core), self.rho_core, -1.0)
        self.sweep_stats = []
        for P in left_out:
            self._mark(self.occ_cut, P, fill=True)
        if self.expose:
            # exposed parts are left out of the envelope; the skin is cut only where they actually pass through it
            for part in hw.parts(self.body):
                if not any(re.search(x, part) for x in self.expose):
                    continue
                m = hw.mesh(self.body, include=["^" + re.escape(part) + "$"])
                if m is None:
                    continue
                pts, _ = trimesh.sample.sample_surface(m, int(max(2000, m.area / 0.0012 ** 2)), seed=np.random.default_rng(5))
                self._mark(self.occ_cut, np.asarray(pts), fill=True)
        for sw in self.sweeps:
            mode = sw.get("mode", "cut")
            occ = (self.occ_cover if mode == "cover" else self.occ_ceil if mode == "ceiling"
                   else self.occ_wide if sw.get("wide") else self.occ_cut)
            bodies = [b for b in hw.rb.order if b != self.body and any(re.search(p, b) for p in sw["bodies"])]
            for b in bodies:
                pts = hw.surface_points(b, spacing=sw.get("spacing", 0.0015))
                if not len(pts):
                    continue
                Ts = hw.relative_poses(self.body, b, sw["motions"])
                used = 0
                for Trel in Ts:
                    P = pts @ Trel[:3, :3].T + Trel[:3, 3]
                    used += bool(self._mark(occ, P, core_in, sw.get("feasible_only", False),
                                            fill=sw.get("fill", False)))
                self.sweep_stats.append((b, len(Ts), used))
        if self.symmetric:
            for occ in (self.occ_cut, self.occ_cover, self.occ_wide, self.occ_ceil):
                occ |= occ[::-1]
        return self

    def add_shells(self, shell_pts):
        """shell_pts: callable(part_regex_list) -> list of (body, points in that body's frame).  Marks the volume the
        finished shells of higher-priority regions sweep through, so this region's shells are trimmed around them."""
        self.occ_shell = None
        if not self.shells:
            return self
        occ = np.zeros((self.nt, self.nv, self.nr), dtype=bool)
        n = 0
        for sw in self.shells:
            for body, pts in shell_pts(sw["parts"]):
                if body == self.body:
                    continue
                for Trel in self.hw.relative_poses(self.body, body, sw["motions"]):
                    n += bool(self._mark(occ, pts @ Trel[:3, :3].T + Trel[:3, 3]))
        self.occ_shell = occ if n else None
        return self

    # ---------------------------------------------------------------- fit
    def fit(self):
        o = self.fit_opts
        self._normals = None
        self._strut_sites = None
        c = self.clearance + self.skin
        rad = max(1, int(round(self.clearance / self.cell)))
        fp = ndi.generate_binary_structure(2, 1)
        fp = ndi.iterate_structure(fp, rad)
        core = self.rho_core.copy()
        valid = np.isfinite(core)
        core_f = np.where(valid, core, -1.0)
        req = self._grow(core_f, self.clearance)                         # lateral clearance
        cover_top = self._occ_top(self.occ_cover)
        if cover_top is not None:
            req = np.maximum(req, self._grow(cover_top, self.clearance) + (self.sweep_clear - self.clearance))
        valid = req > 0
        req = np.where(valid, req + c, np.nan)
        if o["floor"] is not None:
            req = np.where(valid, np.maximum(req, o["floor"]), o["floor"])
            valid = np.ones_like(valid)
        if o["max_rise"] is not None:
            # cap what the envelope has to cover: anything higher becomes an aperture instead of a bulge
            med = np.nanmedian(req)
            cap = med + o["max_rise"]
            self.capped = req > cap
            req_fit = np.where(self.capped, np.nan, req)
        else:
            self.capped = np.zeros_like(valid)
            req_fit = req
        self.req = req
        vfit = np.isfinite(req_fit)
        if self.form is not None:
            self._fit_form(req_fit, vfit)
        else:
            self._fit_spline(req_fit, vfit)
        self._finish(req, core_f)
        return self

    # ------------------------------------------------- faceted master surface
    def _blocks(self):
        """Expand the form spec into blocks of planes in body-local coordinates."""
        from .hw import MIRROR_Y
        R = self.T_rest[:3, :3]; t = self.T_rest[:3, 3]
        out = []
        for spec in self.form["blocks"]:
            variants = [(spec, False)] + ([(spec, True)] if spec.get("both") else [])
            for sp, flip in variants:
                rows = []
                for pl in sp["planes"]:
                    if isinstance(pl, dict):
                        az, tilt, d, pad = pl["az"], pl.get("tilt", 0.0), pl.get("d"), pl.get("pad", 0.0)
                    else:
                        az, tilt = pl[0], pl[1]
                        d = pl[2] if len(pl) > 2 else None
                        pad = 0.0
                    cand = [(az, tilt, d, pad)]
                    if sp.get("mirror") and abs(((az + 180) % 360) - 180) not in (0, 180):
                        cand.append((-az, tilt, d, pad))
                    for (a_, t_, d_, p_) in cand:
                        if flip:
                            a_ = -a_
                        a, tt = np.radians(a_), np.radians(t_)
                        n = np.array([np.cos(tt) * np.cos(a), np.cos(tt) * np.sin(a), np.sin(tt)])
                        if d_ is not None:
                            dw = d_ / MM
                            # an explicit offset is given for the plane as written (left / centre); its mirror image
                            # about the sagittal plane has d' = d - 2 n_y y0 with the written normal's n_y
                            if a_ != az:
                                nw = np.array([n[0], -n[1], n[2]])          # the written normal
                                dw = dw - 2.0 * nw[1] * MIRROR_Y
                        else:
                            dw = None
                        rows.append((n, dw, p_ / MM))
                box = sp.get("box")
                if box is not None and flip:
                    box = dict(box)
                    if "y" in box:
                        box["y"] = (2 * MIRROR_Y - box["y"][1], 2 * MIRROR_Y - box["y"][0])
                Nw = np.array([r[0] for r in rows])
                out.append(dict(N=Nw @ R, Nw=Nw, auto=np.array([r[1] is None for r in rows]),
                                d=np.array([0.0 if r[1] is None else r[1] - r[0] @ t for r in rows]),
                                pad=np.array([r[2] for r in rows]), box=box))
        return out

    def _in_box(self, Pw, box):
        ok = np.ones(len(Pw), bool)
        if box:
            for k, ax in (("x", 0), ("y", 1), ("z", 2)):
                if k in box:
                    ok &= (Pw[:, ax] >= box[k][0]) & (Pw[:, ax] <= box[k][1])
        return ok

    def _form_F(self, X, D):
        """Smooth implicit function of the faceted form at points X (negative inside) and its slope along D."""
        k = self.form.get("k", 0.0025); k2 = self.form.get("k_union", 0.004)
        fs, dfs = [], []
        for b in self.blocks:
            g = (X @ b["N"].T - b["d"]) / k
            m = g.max(axis=1, keepdims=True)
            e = np.exp(g - m)
            s = e.sum(axis=1)
            fs.append(k * (m[:, 0] + np.log(s)))
            dfs.append((e * (D @ b["N"].T)).sum(axis=1) / s)
        if len(fs) == 1:
            return fs[0], dfs[0]
        f = np.stack(fs, axis=1); df = np.stack(dfs, axis=1)
        g = -f / k2
        m = g.max(axis=1, keepdims=True)
        e = np.exp(g - m); s = e.sum(axis=1)
        return -k2 * (m[:, 0] + np.log(s)), (e * df).sum(axis=1) / s

    def _form_eval(self, O, D):
        """Outermost radius of the form along rays O + rho D (0 where the ray misses it)."""
        out = np.zeros(len(O))
        rmax = self.r_far - 0.004
        for a in range(0, len(O), 150000):
            o = O[a:a + 150000]; d = D[a:a + 150000]
            hard = np.full(len(o), -np.inf)
            for b in self.blocks:
                A = d @ b["N"].T
                B = b["d"] - o @ b["N"].T
                with np.errstate(divide="ignore", invalid="ignore"):
                    tt = B / A
                t_out = np.where(A > 1e-6, tt, np.inf).min(axis=1)
                t_in = np.where(A < -1e-6, tt, -np.inf).max(axis=1)
                miss = ((np.abs(A) <= 1e-6) & (B < 0)).any(axis=1)
                hit = (t_out > np.maximum(t_in, 0.0)) & ~miss
                hard = np.maximum(hard, np.where(hit, np.minimum(t_out, rmax), -np.inf))
            ok = np.isfinite(hard)
            rho = np.where(ok, hard, 0.0)
            for _ in range(7):
                F, dF = self._form_F(o + rho[:, None] * d, d)
                step = np.where(dF > 0.08, -F / np.maximum(dF, 0.08), 0.0)
                rho = np.where(ok, np.clip(rho + np.clip(step, -0.004, 0.004), 0.0, rmax), 0.0)
            out[a:a + 150000] = rho
        return out

    def _fit_form(self, req_fit, vfit):
        R = self.T_rest[:3, :3]; t = self.T_rest[:3, 3]
        TH, V = np.meshgrid(self.th, self.v, indexing="ij")
        o, D = self._od(TH.ravel(), V.ravel())
        okc = vfit.ravel()
        rq = np.where(okc, req_fit.ravel(), 0.0)
        P = o + rq[:, None] * D
        Pw = P @ R.T + t
        self.blocks = self._blocks()
        for b in self.blocks:
            b["sel"] = okc & self._in_box(Pw, b["box"])
            if b["auto"].any():
                if not b["sel"].any():
                    raise ValueError(f"[{self.name}] a form block has no hardware inside its box")
                sup = (P[b["sel"]] @ b["N"].T).max(axis=0)
                b["d"] = np.where(b["auto"], sup + b["pad"], b["d"])
        rho = None
        for it in range(16):
            rho = self._form_eval(o, D)
            e = np.where(okc, rq - rho, -1.0)
            viol = e > 3e-4
            if not viol.any():
                break
            moved = False
            for b in self.blocks:
                cells = viol & b["sel"]
                if not cells.any():
                    continue
                G = P[cells] @ b["N"].T - b["d"]
                j = G.argmax(axis=1)
                need = np.maximum(G.max(axis=1), 0.0) + 0.6 * np.minimum(e[cells], 0.002) + 1e-4
                for q in np.unique(j):
                    if b["auto"][q]:
                        b["d"][q] += float(need[j == q].max())
                        moved = True
            if not moved:
                break
        self.form_iters = it
        self.rho_m = rho.reshape(self.nt, self.nv)
        self.void = self.rho_m < self.r_min
        self.lift = 0.0
        self.bump = np.zeros((self.nt, self.nv))

    def _fit_spline(self, req_fit, vfit):
        o = self.fit_opts
        # fill no-data with a blurred extension so the spline bridges gaps gracefully
        s_fill = max(3.0, 0.012 / self.cell)
        w0 = vfit.astype(float)
        num = self._gauss(np.where(vfit, req_fit, 0.0), s_fill); den = self._gauss(w0, s_fill)
        fill = np.where(den > 1e-3, num / np.maximum(den, 1e-3), np.nanmedian(req_fit))
        tgt = np.where(vfit, req_fit, fill)
        ut = (np.arange(self.nt) + 0.5) / self.nt
        uv = (np.arange(self.nv) + 0.5) / self.nv
        self.ncp = o["ncp"]
        Bt = (periodic_basis if self.periodic else bspline_basis)(ut, self.ncp[0])
        Bv = bspline_basis(uv, self.ncp[1])
        K = sparse.kron(sparse.csr_matrix(Bt), sparse.csr_matrix(Bv)).tocsr()      # rows: (ti, vi) C-order; cols (ct, cv)
        y = tgt.ravel()
        vf = vfit.ravel()

        # smoothness penalty on the control net
        def d2(n, circ=False):
            if circ:
                D = np.eye(n) * -2 + np.roll(np.eye(n), 1, axis=1) + np.roll(np.eye(n), -1, axis=1)
            else:
                D = np.diff(np.eye(n), 2, axis=0)
            return D.T @ D
        Pm = np.kron(d2(self.ncp[0], self.periodic), np.eye(self.ncp[1])) + np.kron(np.eye(self.ncp[0]), d2(self.ncp[1]))
        lam = o["lam"] * len(y)
        w = np.where(vf, 1.0, 0.02)
        cvec = None
        for it in range(o["iters"]):
            KW = K.multiply(w[:, None])
            A = (K.T @ KW).toarray() + lam * Pm
            b = K.T @ (w * y)
            cvec = np.linalg.solve(A, b)
            fitv = K @ cvec
            viol = y > fitv
            w = np.where(vf, np.where(viol, o["p"], 1 - o["p"]), 0.004)
        self.C = cvec.reshape(self.ncp)
        fitg = (K @ cvec).reshape(self.nt, self.nv)
        exc = np.where(vfit, req_fit - fitg, -1.0)
        # a small uniform lift, then smooth local blisters over whatever still stands proud of the spline, so the
        # surface is a true envelope of the hardware without inflating the whole shell
        need = float(np.percentile(exc[vfit], o.get("lift_q", 97.0))) if vfit.any() else 0.0
        self.lift = float(min(max(need, 0.0), o["lift_cap"]))
        self.bump = np.zeros((self.nt, self.nv))
        if o.get("bump", True):
            sg = o.get("bump_sigma", 0.012) / self.cell
            rr = int(round(2 * sg))
            for _ in range(4):
                e = np.where(vfit, np.maximum(req_fit - fitg - self.lift - self.bump, 0.0), 0.0)
                if e.max() < 2e-4:
                    break
                plateau = self._wrapped(e, rr + 1, lambda b: ndi.maximum_filter(b, size=2 * rr + 1))
                self.bump += self._gauss(plateau, sg)
            e = np.where(vfit, np.maximum(req_fit - fitg - self.lift - self.bump, 0.0), 0.0)
            self.lift += float(min(e.max(), 0.001))
        self.rho_m = fitg + self.lift + self.bump

    def _finish(self, req, core_f):
        o = self.fit_opts
        # things that pass outside the shell (a hanging hand swinging past the hip): dip the surface smoothly under them
        if self.occ_ceil.any():
            anyo = self.occ_ceil.any(axis=2)
            r_in = np.argmax(self.occ_ceil, axis=2) * self.dr
            ceil = np.where(anyo, r_in - (self.sweep_clear + 0.003), np.inf)
            sg = o.get("dip_sigma", 0.010) / self.cell
            rr = int(round(2 * sg))
            dip = np.zeros_like(self.rho_m)
            for _ in range(5):
                e = np.where(anyo, np.maximum(self.rho_m - dip - ceil, 0.0), 0.0)
                if e.max() < 2e-4:
                    break
                plateau = self._wrapped(e, rr + 1, lambda b: ndi.maximum_filter(b, size=2 * rr + 1))
                dip += self._gauss(plateau, sg)
            self.bump = self.bump - dip
            self.rho_m = self.rho_m - dip
        # --- cut masks: where things must come through the skin
        cut = np.zeros((self.nt, self.nv), bool)
        cut |= np.where(np.isfinite(req), req - self.rho_m > 4e-4, False)           # residual pierce / capped bulges
        if self.void is not None:
            cut |= self.void                                                        # the form ends here
        if self.rho_window is not None:
            w = np.nan_to_num(self.rho_window, nan=-1.0)
            near = w > 0.03
            if self.window_depth is not None:
                near &= w > self.rho_m - self.window_depth
            cut |= self._grow(near, self.window_margin)
        self.cut_hw = cut
        # swept neighbours: anything inside the band [rho_m - skin - clr, rho_m + clr] cuts.  Neighbours that wear
        # shells of their own get a wider running gap; finished shells of other regions are avoided exactly.
        rc = (np.arange(self.nr) + 0.5) * self.dr
        clr = self.sweep_clear
        self.cut_sweep = np.zeros((self.nt, self.nv), bool)
        self.nb_under = np.full((self.nt, self.nv), -1.0)
        groups = [(self.occ_cut | self.occ_cover | self.occ_ceil, clr), (self.occ_wide, self.wide_clear)]
        if self.occ_shell is not None:
            groups.append((self.occ_shell, o.get("shell_clear", 0.004)))
        for occ, c_s in groups:
            if not occ.any():
                continue
            cut_s = np.zeros((self.nt, self.nv), bool)
            nb_u = np.full((self.nt, self.nv), -1.0)
            lo = self.rho_m - self.skin - c_s; hi = self.rho_m + c_s
            for i in range(self.nt):
                o_i = occ[i]
                band = o_i & (rc[None, :] >= lo[i][:, None]) & (rc[None, :] <= hi[i][:, None])
                cut_s[i] = band.any(axis=1)
                under = o_i & (rc[None, :] < lo[i][:, None])
                idx = np.where(under.any(axis=1), self.nr - 1 - np.argmax(under[:, ::-1], axis=1), -1)
                nb_u[i] = np.where(idx >= 0, (idx + 1) * self.dr, -1.0)
            ts = self._tscale(self.rho_m)
            self.cut_sweep |= self._grow(cut_s, c_s, ts)
            self.nb_under = np.maximum(self.nb_under, self._grow(nb_u, c_s, ts) + (c_s - clr))
        # depth available under the outer surface for ribs / bosses / raceways (metres)
        own = self._grow(core_f, self.clearance, self._tscale(self.rho_m))
        under = np.maximum(own, self.nb_under + (clr - self.clearance))
        self.depth_max = np.where(under > 0, self.rho_m - under - self.clearance, 0.06)
        self.gap_own = np.where(np.isfinite(self.rho_core), self.rho_m - self.rho_core, np.nan)
        # signed distance (mm) to everything that has to come through the skin: > 0 where the shell may exist
        cut = (self.cut_hw | self.cut_sweep)
        if cut.any():
            cell_mm = self.cell * MM

            # tidy apertures: grow them by 3 mm on the surface, close slivers of skin between neighbours and round the
            # edge.  The shell edge then runs about 4 mm outside the raw cut; as a backstop it is never allowed inside it.
            def disk(r_m):
                return ndi.iterate_structure(ndi.generate_binary_structure(2, 1), max(1, int(round(r_m / self.cell))))
            sg = max(1.0, o.get("cut_smooth", 0.003) / self.cell)

            def sdf(b):
                return (ndi.distance_transform_edt(~b) - ndi.distance_transform_edt(b)) * cell_mm

            def tidy(g):
                g = ndi.binary_closing(g, structure=disk(o.get("cut_close", 0.006))) | g
                return ndi.gaussian_filter(sdf(g), sg)
            grown = self._grow(cut, o.get("cut_grow", 0.003), self._tscale(self.rho_m))
            self.cut_sd = np.minimum(self._wrapped(grown, 100, tidy), self._wrapped(cut, 100, sdf) + 1.0)
        else:
            self.cut_sd = None
        return self

    def _occ_top(self, occ):
        if not occ.any():
            return None
        anyo = occ.any(axis=2)
        idx = self.nr - 1 - np.argmax(occ[:, :, ::-1], axis=2)
        return np.where(anyo, (idx + 1) * self.dr, -1.0)

    # ----------------------------------------------------- evaluation
    def rho(self, th, v):
        """Master radius at arbitrary (theta, v) arrays given as 1-D vectors -> grid (len(th), len(v))."""
        if self.form is not None:
            TH, V = np.meshgrid(np.asarray(th, float), np.asarray(v, float), indexing="ij")
            o, D = self._od(TH.ravel(), V.ravel())
            out = np.maximum(self._form_eval(o, D).reshape(TH.shape), 0.004)
            if self.bump.any():
                out = out + self.sample_grid(self.bump, th, v, order=3)
            return out
        ut = (np.asarray(th) - self.th0) / (self.th1 - self.th0)
        uv = np.asarray(v) / self.L
        Bt = (periodic_basis if self.periodic else bspline_basis)(ut, self.ncp[0])
        out = Bt @ self.C @ bspline_basis(uv, self.ncp[1]).T + self.lift
        if self.bump.any():
            out = out + self.sample_grid(self.bump, th, v, order=3)
        return out

    def sample_grid(self, field, th, v, order=1, cval=0.0):
        """Interpolate a coarse-grid field at fine (th, v) vectors."""
        fi = (np.asarray(th) - self.th0) / (self.th1 - self.th0) * self.nt - 0.5
        fj = np.asarray(v) / self.L * self.nv - 0.5
        f = field.astype(np.float32)
        if self.periodic:
            f = np.concatenate([f[-2:], f, f[:2]], axis=0)
            fi = np.mod(fi + 0.5, self.nt) - 0.5 + 2.0
        I, J = np.meshgrid(fi, fj, indexing="ij")
        return ndi.map_coordinates(f, [I, J], order=order, mode="nearest", cval=cval)

    def sample_pts(self, field, th, v, order=1):
        """Interpolate a coarse-grid field at scattered (th, v) points."""
        fi = (np.asarray(th) - self.th0) / (self.th1 - self.th0) * self.nt - 0.5
        fj = np.asarray(v) / self.L * self.nv - 0.5
        f = field.astype(np.float32)
        if self.periodic:
            f = np.concatenate([f[-2:], f, f[:2]], axis=0)
            fi = np.mod(fi + 0.5, self.nt) - 0.5 + 2.0
        return ndi.map_coordinates(f, [fi, fj], order=order, mode="nearest")

    def normals(self):
        """Outward unit normals of the master surface on the coarse grid (body-local)."""
        if getattr(self, "_normals", None) is None:
            TH, V = np.meshgrid(self.th, self.v, indexing="ij")
            S = self.point(TH, V, self.rho_m)
            if self.periodic:
                St = np.roll(S, -1, axis=0) - np.roll(S, 1, axis=0)
            else:
                St = np.gradient(S, axis=0)
            N = np.cross(St, np.gradient(S, axis=1))
            N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
            D = self.dirs(TH, V)
            self._normals = N * np.where((N * D).sum(axis=2, keepdims=True) < 0, -1.0, 1.0)
        return self._normals

    def occupied(self, P):
        """True for body-local points that lie in the swept volume of any neighbour or of another region's shell."""
        th, v, r = self.coords(P)
        ok = (v >= 0) & (v < self.L) & (r < self.r_far - 1e-6)
        if not self.periodic:
            ok &= (th >= self.th0) & (th < self.th1)
        out = np.zeros(len(P), bool)
        if not ok.any():
            return out
        ti = np.clip(((th[ok] - self.th0) / (self.th1 - self.th0) * self.nt).astype(np.int32), 0, self.nt - 1)
        vi = (v[ok] / self.L * self.nv).astype(np.int32)
        ri = np.minimum((r[ok] / self.dr).astype(np.int32), self.nr - 1)
        hit = self.occ_cut[ti, vi, ri] | self.occ_wide[ti, vi, ri] | self.occ_cover[ti, vi, ri] | self.occ_ceil[ti, vi, ri]
        if self.occ_shell is not None:
            hit |= self.occ_shell[ti, vi, ri]
        out[ok] = hit
        return out

    def report(self):
        v = np.isfinite(self.rho_core)
        g = self.gap_own[v] * MM
        return dict(name=self.name, grid=(self.nt, self.nv), coverage=float(v.mean()), lift_mm=self.lift * MM,
                    gap_mm=dict(min=float(g.min()), p10=float(np.percentile(g, 10)), med=float(np.median(g)),
                                p90=float(np.percentile(g, 90))),
                    cut_hw=float(self.cut_hw.mean()), cut_sweep=float(self.cut_sweep.mean()))
