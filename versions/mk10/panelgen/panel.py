"""Implicit panel builder.

A panel is modelled as a signed-distance field over (X, Y, w): X, Y are design coordinates (mm) unrolled from the
region's master surface, w is depth along the surface normal (mm, 0 = outer face, negative towards the hardware).
Skin, rolled edge, perimeter flange, honeycomb stiffening / perforation, magnet bosses, harness raceway and surface
detail are composed with (smooth) booleans, polygonised with marching cubes and wrapped back onto the master surface.
"""
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, MultiLineString, Point
from shapely.ops import unary_union
from scipy import ndimage as ndi
from skimage import measure
import trimesh
from .mounts import strut_sites, seat_probe, BOSS_R, CUP_R, TIP, SEAT, SADDLE_STACK

MM = 1000.0
BIG = 1e3


# ----------------------------------------------------------------- 2-D helpers
def rounded(g, r_convex=3.0, r_concave=None):
    r_concave = r_convex if r_concave is None else r_concave
    if r_convex > 0:
        g = g.buffer(-r_convex, join_style="round", resolution=24).buffer(r_convex, join_style="round", resolution=24)
    if r_concave > 0:
        g = g.buffer(r_concave, join_style="round", resolution=24).buffer(-r_concave, join_style="round", resolution=24)
    return g


def poly(pts, r=3.0, rc=None):
    return rounded(Polygon(pts), r, rc)


def sdf_geom(g, X, Y):
    """Signed distance (mm, negative inside) of a shapely areal geometry at points X, Y."""
    shp = X.shape
    x = X.ravel().astype(float); y = Y.ravel().astype(float)
    if g is None or g.is_empty:
        return np.full(shp, BIG, np.float32)
    minx, miny, maxx, maxy = g.bounds
    out = np.full(x.shape, BIG, np.float64)
    near = (x > minx - 40) & (x < maxx + 40) & (y > miny - 40) & (y < maxy + 40)
    pts = shapely.points(x[near], y[near])
    b = g.boundary
    shapely.prepare(g)
    d = shapely.distance(pts, b)
    inside = shapely.contains_xy(g, x[near], y[near])
    out[near] = np.where(inside, -d, d)
    return out.reshape(shp).astype(np.float32)


def dist_lines(lines, X, Y):
    """Unsigned distance (mm) to a shapely line geometry."""
    shp = X.shape
    if lines is None or lines.is_empty:
        return np.full(shp, BIG, np.float32)
    x = X.ravel().astype(float); y = Y.ravel().astype(float)
    minx, miny, maxx, maxy = lines.bounds
    out = np.full(x.shape, BIG, np.float64)
    near = (x > minx - 30) & (x < maxx + 30) & (y > miny - 30) & (y < maxy + 30)
    out[near] = shapely.distance(shapely.points(x[near], y[near]), lines)
    return out.reshape(shp).astype(np.float32)


def hex_field(X, Y, pitch, angle=0.0, origin=(0.0, 0.0), k=0.5):
    """Hexagonal lattice: returns (hexdist, apothem) where hexdist is the (smooth) apothem distance to the nearest
    cell centre. Cell interior: hexdist < apothem."""
    c, s = np.cos(angle), np.sin(angle)
    x = (X - origin[0]) * c + (Y - origin[1]) * s
    y = -(X - origin[0]) * s + (Y - origin[1]) * c
    a = pitch / 2.0                                    # apothem; centres are `pitch` apart
    # axial coordinates for a pointy-top lattice with centre spacing = pitch
    q = (x * (np.sqrt(3) / 3) - y / 3.0) / (pitch / np.sqrt(3))
    r = (y * 2.0 / 3.0) / (pitch / np.sqrt(3))
    # cube rounding
    cx, cz = q, r
    cy = -cx - cz
    rx, ry, rz = np.round(cx), np.round(cy), np.round(cz)
    dx, dy, dz = np.abs(rx - cx), np.abs(ry - cy), np.abs(rz - cz)
    m1 = (dx > dy) & (dx > dz)
    m2 = (~m1) & (dy > dz)
    rx = np.where(m1, -ry - rz, rx)
    rz = np.where((~m1) & (~m2), -rx - ry, rz)
    size = pitch / np.sqrt(3)
    px = size * np.sqrt(3) * (rx + rz / 2.0)
    py = size * 1.5 * rz
    ux, uy = x - px, y - py
    d0 = np.abs(ux)
    d1 = np.abs(0.5 * ux + (np.sqrt(3) / 2) * uy)
    d2 = np.abs(0.5 * ux - (np.sqrt(3) / 2) * uy)
    if k > 0:
        h = smax(smax(d0, d1, k), d2, k)
    else:
        h = np.maximum(np.maximum(d0, d1), d2)
    return h.astype(np.float32), a


def smax(a, b, k):
    if k <= 0:
        return np.maximum(a, b)
    h = np.clip(0.5 - 0.5 * (a - b) / k, 0.0, 1.0)
    return a * (1 - h) + b * h + k * h * (1 - h)


def smin(a, b, k):
    return -smax(-a, -b, k)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------- builder
DEFAULTS = dict(
    res=0.5, wres=0.4,
    skin=1.0, edge_r=1.6,
    flange_w=2.0, flange_h=5.0,
    hex_pitch=14.0, hex_web=1.0, rib_h=2.0, hex_angle=0.0,
    hole_margin=7.0, hole_min=1.2,
    site_margin=13.0, site_spacing=45.0,
    race_w=9.0, race_wall=1.4, race_h=6.0, tie_pitch=42.0,
    groove_w=0.9, groove_d=0.55,
    light_w=6.0, light_d=0.6,            # accent channel: a 6 mm inlay strip sits in it
    inner_clear=2.0, gap=1.2, cut_gap=1.0, corner_r=5.0,
)


class Panel:
    def __init__(self, region, pid, outline, windows=None, grooves=None, lights=None, raceway=None,
                 mounts=None, n_mounts=None, relief=None, slots=None, keep_solid=None, mount_hint=None, **opts):
        """All 2-D geometry is given in region coordinates: x = theta in degrees, y = v in millimetres along the
        axis (so neighbouring shells of one region share their edges exactly).  It is mapped to design millimetres
        (X around, Y along, origin at the outline's centre) with the mean radius of the patch.
        outline: shapely polygon.  windows: list of (geometry, strength 0..1 or callable(X,Y)->0..1) perforation zones.
        grooves: lines (outer-face panel lines).  raceway: LineString (harness path, inner face).
        relief: callable(cv) -> f(X, Y) in mm outward offset of the outer face; cv maps region geometry to design mm.
        slots: list of (line, width_mm) cut right through (vents).  mounts: explicit [(x, y), ...] design mm."""
        self.rg, self.id = region, pid
        self.o = dict(DEFAULTS); self.o.update(opts)
        self.outline_rg = outline
        self.windows_rg = windows or []
        self.grooves_rg = grooves
        self.lights_rg = lights
        self.raceway_rg = raceway
        self.mounts = mounts
        self.n_mounts = n_mounts
        self.relief_fn = relief
        self.slots_rg = slots
        self.keep_solid_rg = keep_solid
        self.mount_hint_rg = mount_hint
        self.info = {}

    # ------------------------------------------------------------ grid
    def cv(self, g):
        """Region coordinates (deg, mm) -> design millimetres."""
        from shapely import affinity
        return affinity.affine_transform(g, [self.kd, 0.0, 0.0, 1.0, -self.thc_deg * self.kd, -self.vc_mm])

    def _grid(self):
        rg, o = self.rg, self.o
        d0, m0, d1, m1 = self.outline_rg.bounds
        self.thc_deg = 0.5 * (d0 + d1); self.vc_mm = 0.5 * (m0 + m1)
        pad = 0.006
        t0 = np.radians(d0) - pad / rg.r_nom; t1 = np.radians(d1) + pad / rg.r_nom
        if not rg.periodic:
            t0 = max(t0, rg.th0); t1 = min(t1, rg.th1)
        v0 = max(m0 / MM - pad, 0.0); v1 = min(m1 / MM + pad, rg.L)
        rq = rg.rho(np.linspace(t0, t1, 40), np.linspace(v0, v1, 40))
        self.k = float(rq.mean())                                  # metres of arc per radian, patch average
        self.kd = self.k * MM * np.pi / 180.0                      # mm per degree
        nt = int(np.ceil((t1 - t0) * float(rq.max()) * MM / o["res"]))
        nv = int(np.ceil((v1 - v0) * MM / o["res"]))
        self.th = t0 + (np.arange(nt) + 0.5) * (t1 - t0) / nt
        self.v = v0 + (np.arange(nv) + 0.5) * (v1 - v0) / nv
        self.rho = rg.rho(self.th, self.v)
        self.S = rg.point(self.th[:, None], self.v[None, :], self.rho)
        self.X = np.broadcast_to(((np.degrees(self.th) - self.thc_deg) * self.kd)[:, None], self.rho.shape).astype(np.float32)
        self.Y = np.broadcast_to((self.v * MM - self.vc_mm)[None, :], self.rho.shape).astype(np.float32)
        # normals of the master surface
        St = np.gradient(self.S, axis=0); Sv = np.gradient(self.S, axis=1)
        N = np.cross(St, Sv)
        N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
        D = rg.dirs(self.th[:, None], self.v[None, :])
        sgn = np.sign((N * D).sum(axis=2, keepdims=True))
        self.N = N * np.where(sgn == 0, 1, sgn)
        # tightest radius of curvature (mm): inner features may not reach deeper than the surface can fold
        kap = np.zeros(self.rho.shape)
        for ax in (0, 1):
            kap = np.maximum(kap, np.linalg.norm(np.gradient(self.N, axis=ax), axis=2) /
                             (np.linalg.norm(np.gradient(self.S, axis=ax), axis=2) + 1e-12))
        self.rcurv = (MM / np.maximum(kap, 1e-3)).astype(np.float32)
        # geometry in design millimetres
        g0 = self.cv(self.outline_rg).buffer(-o["gap"] / 2, join_style="mitre")
        if o.get("corner") == "chamfer":
            # chamfer language (Mk.11): every convex corner is cut by a flat of corner_r, then eased by 1.2 mm
            c = o["corner_r"]
            g1 = g0.buffer(-c, join_style="mitre").buffer(c, join_style="bevel")
            self.outline = rounded(g1 if (not g1.is_empty and g1.geom_type == "Polygon") else g0, 1.2)
        else:
            self.outline = rounded(g0, o["corner_r"])
        # border line: a groove a fixed distance inside the shell's own edge (cut in build(), where it is dropped
        # wherever a trimmed edge comes closer than the line's inset)
        self.inset_ring = None
        if o.get("inset_groove"):
            ring = self.outline.buffer(-o["inset_groove"], join_style="mitre" if o.get("corner") == "chamfer" else "round")
            if not ring.is_empty:
                self.inset_ring = ring.boundary
        self.windows = [(self.cv(g), st) for g, st in self.windows_rg]
        self.grooves = self.cv(self.grooves_rg) if self.grooves_rg is not None else None
        self.lights = self.cv(self.lights_rg) if self.lights_rg is not None else None
        self.raceway = self.cv(self.raceway_rg) if self.raceway_rg is not None else None
        self.keep_solid = self.cv(self.keep_solid_rg) if self.keep_solid_rg is not None else None
        self.mount_hint = self.cv(self.mount_hint_rg) if self.mount_hint_rg is not None else None
        self.slots = None
        if self.slots_rg:
            self.slots = unary_union([self.cv(l).buffer(w / 2, cap_style="round", join_style="round", resolution=12)
                                      for l, w in self.slots_rg])
        self.relief = self.relief_fn(self.cv) if self.relief_fn is not None else None

    def _dist3(self, i, j):
        """True distance (mm) on the surface from grid node (i, j): keeps bosses round whatever the mapping does."""
        return (np.linalg.norm(self.S - self.S[i, j], axis=2) * MM).astype(np.float32)

    # ----------------------------------------------------------- fields
    def _fields(self):
        rg, o = self.rg, self.o
        X, Y = self.X, self.Y
        d_out = sdf_geom(self.outline, X, Y)
        # automatic cuts (exposed parts, piercing hardware, swept neighbours and their shells) from the region
        if rg.cut_sd is not None:
            d_cut = rg.sample_grid(rg.cut_sd, self.th, self.v) - o["cut_gap"]     # > 0 where the shell may exist
            self.d_cut = d_cut
            d2 = np.maximum(d_out, -d_cut)
        else:
            self.d_cut = np.full(X.shape, BIG, np.float32)
            d2 = d_out
        if self.slots is not None:
            d2 = np.maximum(d2, -sdf_geom(self.slots, X, Y))
        self.d2 = d2
        dm = rg.sample_grid(rg.depth_max, self.th, self.v) * MM
        self.depth_max = np.maximum(np.minimum(dm - o["inner_clear"], 0.7 * self.rcurv), 0.0).astype(np.float32)
        self.gap_own = rg.sample_grid(np.where(np.isfinite(rg.gap_own), rg.gap_own, -1.0), self.th, self.v, order=0) * MM
        self.relief_f = (self.relief(X, Y).astype(np.float32) if self.relief is not None else np.zeros(X.shape, np.float32))
        self.relief_f = self.relief_f + np.float32(o.get("lift", 0.0))
        # relief moves the outer face outwards, so there is that much more room underneath
        self.depth_max = self.depth_max + self.relief_f
        self.gap_own = np.where(self.gap_own > 0, self.gap_own + self.relief_f, self.gap_own)

    # ------------------------------------------------------------ mounts
    def accent_mesh(self, step=1.5):
        """The inlay strips lying in the accent channels, as a ribbon mesh in the shell's own frame (for pictures)."""
        if self.lights is None:
            return None
        o = self.o
        V, F = [], []
        for ln in getattr(self.lights, "geoms", [self.lights]):
            n = max(2, int(ln.length / step) + 1)
            pts = [ln.interpolate(t, normalized=True) for t in np.linspace(0, 1, n)]
            fr = [self._frame_at(*self._nearest(p.x, p.y)) for p in pts]
            # the strip stands 0.2 mm proud of the outer face (it also has to show on the thinned render meshes, where
            # the shallow channel is smoothed away)
            P = np.array([f_["p"] + f_["n"] * (0.2 / MM) for f_ in fr])
            N = np.array([f_["n"] for f_ in fr])
            T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True).clip(1e-12)
            Bn = np.cross(N, T); Bn /= np.linalg.norm(Bn, axis=1, keepdims=True).clip(1e-12)
            w = (o["light_w"] / 2 - 0.2) / MM
            b = len(V)
            for i in range(n):
                V.append(P[i] - Bn[i] * w); V.append(P[i] + Bn[i] * w)
            for i in range(n - 1):
                a = b + 2 * i
                F += [(a, a + 1, a + 3), (a, a + 3, a + 2), (a, a + 3, a + 1), (a, a + 2, a + 3)]
        return trimesh.Trimesh(np.array(V), np.array(F), process=False) if V else None

    def _frame_at(self, i, j):
        n = self.N[i, j]
        p = self.S[i, j] + n * (float(self.relief_f[i, j]) / MM)
        tu = self.S[min(i + 1, self.S.shape[0] - 1), j] - self.S[max(i - 1, 0), j]
        tu = tu - (tu @ n) * n; tu /= np.linalg.norm(tu)
        tv = np.cross(n, tu)
        return dict(p=p, n=n, tu=tu, tv=tv)

    def _nearest(self, sx, sy):
        dd = np.hypot(self.X - sx, self.Y - sy)
        return np.unravel_index(np.argmin(dd), dd.shape)

    def _choose_mounts(self):
        """Pick the mounts: MagNuts on the frame's T-slots first (candidates come from the region), spread as far
        apart as the shell allows; printed saddles on other hardware only where the frame offers too few."""
        o, rg = self.o, self.rg
        self.mounts3 = []
        n_want = self.n_mounts or int(np.clip(round(self.outline.area / 16000.0) + 2, 3, 4))
        d_race = dist_lines(self.raceway, self.X, self.Y) if self.raceway is not None else None
        thc = np.radians(self.thc_deg)
        cands = []
        for c in strut_sites(rg):
            if not c["ok"]:
                continue
            th = (c["th"] - thc + np.pi) % (2 * np.pi) - np.pi + thc
            if not (self.th[0] <= th <= self.th[-1] and self.v[0] <= c["v"] <= self.v[-1]):
                continue
            i = int(np.argmin(np.abs(self.th - th))); j = int(np.argmin(np.abs(self.v - c["v"])))
            if self.d2[i, j] > -o["site_margin"]:
                continue
            if d_race is not None and d_race[i, j] < o["race_w"] / 2 + o["race_wall"] + BOSS_R + 2.0:
                continue
            cands.append(dict(c, kind="tslot", i=i, j=j))
        c0 = self.outline.centroid
        ic, jc = self._nearest(c0.x, c0.y)
        centre = self.S[ic, jc]
        chosen = []
        if cands:
            P = np.array([self.S[c["i"], c["j"]] for c in cands]) * MM
            dmin = np.linalg.norm(P - centre * MM, axis=1)             # start with the one furthest from the centre
            while len(chosen) < n_want:
                k = int(np.argmax(dmin))
                if chosen and dmin[k] < o["site_spacing"]:
                    break
                chosen.append(cands[k])
                d = np.linalg.norm(P - P[k], axis=1)
                dmin = d if len(chosen) == 1 else np.minimum(dmin, d)
        if len(chosen) < n_want and self.n_mounts != 0:
            chosen += self._saddles(n_want - len(chosen), chosen, d_race)
        for c in chosen:
            c["X"] = float(self.X[c["i"], c["j"]]); c["Y"] = float(self.Y[c["i"], c["j"]])
        self.mounts3 = chosen
        self.sites = [(c["X"], c["Y"]) for c in chosen]

    def _saddles(self, n, chosen, d_race):
        """Saddle sites: over own hardware that is close and flat enough, away from the mounts already chosen."""
        o, rg = self.o, self.rg
        sp_min = o.get("saddle_spacing", 30.0)          # smallest distance between two mounts, mm
        gap = self.gap_own
        ok = (self.d2 < -o["site_margin"]) & (gap > SADDLE_STACK + 3.0) & (gap < SADDLE_STACK + 30.0)
        if d_race is not None:
            ok &= d_race > o["race_w"] / 2 + o["race_wall"] + BOSS_R + 2.0
        if self.mount_hint is not None:
            ok &= sdf_geom(self.mount_hint, self.X, self.Y) < 0
        idx = np.argwhere(ok)
        step = max(1, int(round(2.0 / o["res"])))
        idx = idx[(idx[:, 0] % step == 0) & (idx[:, 1] % step == 0)] if len(idx) else idx
        if len(idx) == 0:
            return []
        P = self.S[idx[:, 0], idx[:, 1]] * MM
        g = gap[idx[:, 0], idx[:, 1]]
        qual = -np.abs(g - (SADDLE_STACK + 7.0)) * 1.2
        c0 = self.outline.centroid
        ic, jc = self._nearest(c0.x, c0.y)
        dmin = None
        for c in chosen:
            d = np.linalg.norm(P - self.S[c["i"], c["j"]] * MM, axis=1)
            dmin = d if dmin is None else np.minimum(dmin, d)
        alive = np.ones(len(P), bool)
        if dmin is not None:
            alive &= dmin > sp_min
        mesh = rg.hw.mesh(rg.body)
        out, tries = [], 0
        while len(out) < n and alive.any() and tries < 150:
            base = np.linalg.norm(P - self.S[ic, jc] * MM, axis=1) * 0.6 if dmin is None else np.minimum(dmin, 90.0)
            score = np.where(alive, base + qual * 2, -1e9)
            k = int(np.argmax(score))
            if dmin is not None and dmin[k] < sp_min:
                break
            tries += 1
            i0, j0 = idx[k]
            fr = self._frame_at(i0, j0)
            fr["q"] = fr["p"] - fr["n"] * (SADDLE_STACK / MM)
            pr = seat_probe(rg.hw, mesh, fr)
            col = fr["q"] + np.outer(np.arange(-min(pr["H"], 30.0), SADDLE_STACK, 2.0) / MM, fr["n"])
            ring = [col + (BOSS_R + 2.5) / MM * (np.cos(a) * fr["tu"] + np.sin(a) * fr["tv"]) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
            if pr["contact"] >= o.get("saddle_contact", 0.45) and 2.8 <= pr["H"] <= 30.0 and not pr["above"] and not rg.occupied(np.vstack(ring)).any():
                out.append(dict(kind="saddle", q=fr["q"], n=fr["n"], tu=fr["tu"], tv=fr["tv"], s=SADDLE_STACK, i=int(i0), j=int(j0),
                                height=float(pr["H"])))
                d = np.linalg.norm(P - P[k], axis=1)
                dmin = d if dmin is None else np.minimum(dmin, d)
                alive &= d > sp_min
            else:
                alive &= np.linalg.norm(P - P[k], axis=1) > 8.0
        return out

    # ------------------------------------------------------------- build
    def build(self):
        o = self.o
        self._grid(); self._fields(); self._choose_mounts()
        X, Y, d2 = self.X, self.Y, self.d2
        t = o["skin"]
        deep = [(m["s"] - TIP) + BOSS_R * 0.7 for m in self.mounts3]
        wmin = -(max(deep + [t + o["flange_h"], t + o["race_h"]]) + 1.6)
        wmax = float(self.relief_f.max()) + 1.2
        # the depth grid is offset by an odd amount so that no feature plane coincides with a grid plane
        w = (np.arange(wmin, wmax + 1e-6, o["wres"]) + 0.1373).astype(np.float32)
        self.w = w
        wl = w[None, None, :] - self.relief_f[:, :, None]          # local depth below the outer face
        d2e = d2[:, :, None]
        dmax = self.depth_max[:, :, None]

        # --- skin with rolled outer edge
        f = smax(np.broadcast_to(d2e, wl.shape), wl, o["edge_r"])
        f = np.maximum(f, -(wl + t))

        top_in = wl + (t - 0.3)                                  # inner features start just inside the skin
        # --- perimeter flange (return lip) with a gusseted root, trimmed where hardware is close
        fl_depth = np.minimum(t + o["flange_h"], np.maximum(dmax, t))
        root = np.clip(1.6 + (wl + t), 0.0, 1.6)                 # lip widens into the skin (45 deg gusset)
        band = np.maximum(d2e, -(d2e + o["flange_w"] + root))
        ff = np.maximum(band, np.maximum(top_in, -(wl + fl_depth)))
        f = np.minimum(f, ff)
        del ff, band, root

        # --- protected (solid) zones for the perforation
        d_site = np.full(X.shape, BIG, np.float32)
        for (sx, sy) in self.sites:
            d_site = np.minimum(d_site, self._dist3(*self._nearest(sx, sy)))
        d_race = dist_lines(self.raceway, X, Y) if self.raceway is not None else np.full(X.shape, BIG, np.float32)
        d_groove = dist_lines(self.grooves, X, Y) if self.grooves is not None else np.full(X.shape, BIG, np.float32)
        if self.inset_ring is not None:
            d_ring = dist_lines(self.inset_ring, X, Y)
            d_ring = np.where(d2 > -(o["inset_groove"] - 2.0), BIG, d_ring).astype(np.float32)
            d_groove = np.minimum(d_groove, d_ring)
        self.d_groove = d_groove
        d_light = dist_lines(self.lights, X, Y) if self.lights is not None else np.full(X.shape, BIG, np.float32)

        # --- honeycomb: ribs everywhere inside, open cells inside windows
        hd, ap = hex_field(X, Y, o["hex_pitch"], o["hex_angle"], k=0.7)
        cell_in = ap - o["hex_web"] / 2.0
        web2 = (cell_in - hd)                                   # >0 inside cell, <0 in web
        rib_depth = np.minimum(t + o["rib_h"], np.maximum(dmax, t))
        fr = np.maximum(np.maximum(web2[:, :, None], d2e + 1.2), np.maximum(top_in, -(wl + rib_depth)))
        f = smin(f, fr, 0.7)
        del fr

        # --- harness raceway: twin rails with tie-down windows
        if self.raceway is not None:
            rr = o["race_w"] / 2 + o["race_wall"] / 2
            rail = np.abs(d_race - rr) - o["race_wall"] / 2
            r_depth = np.minimum(t + o["race_h"], np.maximum(dmax, t))
            fr = np.maximum(np.maximum(rail[:, :, None], d2e + 2.5), np.maximum(top_in, -(wl + r_depth)))
            f = smin(f, fr, 0.6)
            del fr
            # tie-down windows through both rails at regular stations (cable tie runs under the bundle)
            L = self.raceway.length
            n = max(1, int(L // o["tie_pitch"]))
            st = [self.raceway.interpolate((k + 0.5) * L / n) for k in range(n)]
            d_st = np.full(X.shape, BIG, np.float32)
            for p in st:
                d_st = np.minimum(d_st, np.hypot(X - p.x, Y - p.y))
            along = np.sqrt(np.maximum(d_st ** 2 - d_race ** 2, 0.0))
            win2 = np.maximum(along - 2.3, np.abs(d_race - rr) - (o["race_wall"] / 2 + 1.0))
            win = np.maximum(win2[:, :, None], np.maximum(wl + t + 0.1, -(wl + t + 2.3)))
            f = np.maximum(f, -win)
            del win
            self.tie_stations = [(p.x, p.y) for p in st]

        # --- honeycomb perforation windows
        if self.windows:
            g = np.zeros(X.shape, np.float32)
            for geom, strength in self.windows:
                dw = sdf_geom(geom, X, Y)
                s = strength(X, Y) if callable(strength) else strength
                g = np.maximum(g, smoothstep(0.0, 14.0, -dw) * s)
            prot = np.minimum.reduce([-d2 - o["hole_margin"], d_site - (BOSS_R + 3.0), d_race - (o["race_w"] / 2 + o["race_wall"] + 2.0), d_groove - 3.0, d_light - 4.0])
            if self.keep_solid is not None:
                prot = np.minimum(prot, sdf_geom(self.keep_solid, X, Y))
            g = g * smoothstep(0.0, 6.0, prot)
            hole_r = cell_in * g
            h2 = np.where(hole_r > o["hole_min"], hd - hole_r, BIG).astype(np.float32)
            f = smax(f, -np.broadcast_to(h2[:, :, None], f.shape), 0.35)
            self.open_area = float((h2 < 0).mean())

        # --- outer-face grooves (panel lines)
        if self.grooves is not None or self.inset_ring is not None:
            g2 = d_groove - o["groove_w"] / 2
            fg = np.maximum(g2[:, :, None], -(wl + o["groove_d"]))
            f = smax(f, -fg, 0.25)
            del fg
        # --- accent channels: a wider, flat-bottomed groove that takes a 3 mm inlay strip (see accent_mesh)
        if self.lights is not None:
            g2 = d_light - o["light_w"] / 2
            fg = np.maximum(g2[:, :, None], -(wl + o["light_d"]))
            f = smax(f, -fg, 0.2)
            del fg

        # --- never go deeper than the hardware allows
        f = np.maximum(f, -(wl + np.maximum(dmax, t + 0.01)))

        # --- MagNut bosses: a round post along the mount axis, its tip a cup that drops over the pot magnet on the
        # frame and holds the steel strike disc.  Built in true 3-D, so the post is straight whatever the skin does.
        for m in self.mounts3:
            q, n, s = m["q"], m["n"], m["s"]
            tip3 = q + n * (TIP / MM)
            reach = (np.linalg.norm(self.S - (q + n * (s / MM)), axis=2) * MM) < (BOSS_R + 8.0 + 0.8 * s)
            ii, jj = np.nonzero(reach)
            if len(ii) == 0:
                continue
            sl = (slice(ii.min(), ii.max() + 1), slice(jj.min(), jj.max() + 1))
            P3 = self.S[sl][:, :, None, :] + self.N[sl][:, :, None, :] * (w[None, None, :, None] / MM)
            rel = P3 - q
            h = (rel @ n) * MM
            rad = np.sqrt(np.maximum((rel * rel).sum(axis=3) * MM * MM - h * h, 0.0))
            del P3, rel
            wl_s = wl[sl]
            # the post, flaring into the skin over the last few millimetres
            flare = np.clip(3.0 + wl_s + t, 0.0, 3.0) * 0.8
            fb = np.maximum(np.maximum(rad - BOSS_R - flare, TIP - h), wl_s + (t - 0.3))
            fs = smin(f[sl], fb.astype(np.float32), 0.5)
            cup = np.maximum(rad - CUP_R - np.clip((TIP + 0.8) - h, 0.0, 0.8), h - SEAT)
            f[sl] = np.maximum(fs, -cup.astype(np.float32))
            del fb, cup, h, rad
        self._mesh(f)
        return self

    # ------------------------------------------------------------- mesh
    def _mesh(self, f):
        o = self.o
        f = np.where(np.abs(f) < 2e-4, 2e-4, f)                  # no exact zero crossings on grid nodes
        f = np.pad(f, 1, constant_values=BIG)
        verts, faces, _, _ = measure.marching_cubes(f, level=0.0)
        verts -= 1.0
        nt, nv = self.X.shape
        I = np.clip(verts[:, 0], 0, nt - 1); J = np.clip(verts[:, 1], 0, nv - 1)
        K = verts[:, 2]
        wv = self.w[0] + K * o["wres"]
        S = np.stack([ndi.map_coordinates(self.S[:, :, c], [I, J], order=1, mode="nearest") for c in range(3)], axis=1)
        N = np.stack([ndi.map_coordinates(self.N[:, :, c], [I, J], order=1, mode="nearest") for c in range(3)], axis=1)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        P = S + N * (wv[:, None] / MM)
        m = trimesh.Trimesh(P, faces, process=True)
        if m.volume < 0:
            m.invert()
        # drop specks
        comps = m.split(only_watertight=False)
        if len(comps) > 1:
            comps = sorted(comps, key=lambda c: -abs(c.volume))
            keep = [c for c in comps if abs(c.volume) > 0.02 * abs(comps[0].volume)]
            m = trimesh.util.concatenate(keep) if len(keep) > 1 else keep[0]
        self.mesh = m
        self.info.update(volume_cm3=float(abs(m.volume) * 1e6), area_cm2=float(self.outline.area / 100.0),
                         watertight=bool(m.is_watertight), tris=int(len(m.faces)),
                         bbox_mm=[float(x) for x in (m.bounds[1] - m.bounds[0]) * MM],
                         sites=self.sites)

    # ------------------------------------------------- mounts (3-D)
    def site_frames(self):
        """The mounts of this shell: kind ('tslot' | 'saddle'), face point q and axis n (body-local metres), s = distance
        from that face to the outer skin (mm), plus the strut it sits on or the saddle's tangent frame."""
        return self.mounts3
