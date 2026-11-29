"""Blender (background): Cycles hero renders of Dropbear wearing the panel set.
Usage: blender -b out/scene/robot_base.blend --python tools/bl_hero.py -- <spec.json>
spec: {"out": dir, "manifest": path, "assembly": dir, "colorway": "bone"|"obsidian", "samples": 96, "res": [w,h],
       "views": [{"name":..., "target":[x,y,z], "cam":[x,y,z], "lens": 85}], "save_blend": path (optional), "seats": true}
"""
import bpy, sys, json, os, math, re, time, subprocess
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SPEC = json.load(open(argv[0]))
OUT = SPEC["out"]
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene

CW = {
    "bone": dict(A=((0.66, 0.645, 0.60), 0.42, 0.0), B=((0.035, 0.038, 0.043), 0.42, 0.0), C=((0.78, 0.26, 0.05), 0.30, 0.9),
                 S=((0.02, 0.02, 0.022), 0.5, 0.0), bg=(0.012, 0.013, 0.015)),
    "obsidian": dict(A=((0.016, 0.017, 0.019), 0.28, 0.0), B=((0.10, 0.105, 0.11), 0.34, 0.85), C=((0.80, 0.78, 0.73), 0.36, 0.0),
                     S=((0.02, 0.02, 0.022), 0.5, 0.0), bg=(0.035, 0.037, 0.04)),
    # "stealth": everything dark, as a black-anodised frame with satin black shells would look.  Shell tones differ only
    # in sheen; the frame's aluminium and steel are darkened (that is a finish on the real parts: black anodising,
    # black oxide fasteners), and accent parts glow.
    "stealth": dict(A=((0.010, 0.011, 0.012), 0.34, 0.0), B=((0.022, 0.023, 0.026), 0.46, 0.0), C=((0.95, 0.97, 1.0), 0.3, 0.0),
                    S=((0.015, 0.015, 0.017), 0.5, 0.0), bg=(0.030, 0.033, 0.040), floor_rough=0.24, emit=26.0, cyc=True,
                    hw={"HW | aluminium": ((0.020, 0.021, 0.024), 0.36, 1.0), "HW | steel": ((0.16, 0.165, 0.175), 0.30, 1.0),
                        "HW | printed structure": ((0.014, 0.015, 0.017), 0.60, 0.0), "HW | actuator": ((0.010, 0.010, 0.012), 0.36, 0.85),
                        "HW | hand housing": ((0.010, 0.011, 0.014), 0.38, 0.0), "HW | hand fingers": ((0.33, 0.34, 0.36), 0.32, 1.0),
                        "HW | hand accent": ((0.75, 0.52, 0.05), 0.4, 0.0)}),
    # ---- Mk.10 to Mk.13: one finish per design language (panelgen/variants.py)
    # GHOST: satin white ceramic shells on a graphite frame, warm white light
    "ghost": dict(A=((0.70, 0.69, 0.66), 0.32, 0.0), B=((0.040, 0.042, 0.047), 0.50, 0.0), C=((1.0, 0.80, 0.55), 0.3, 0.0),
                  S=((0.02, 0.02, 0.022), 0.5, 0.0), bg=(0.030, 0.033, 0.040), emit=16.0, coat=dict(A=0.5), exposure=-0.4,
                  hw={"HW | aluminium": ((0.060, 0.062, 0.067), 0.40, 1.0), "HW | steel": ((0.30, 0.31, 0.32), 0.30, 1.0),
                      "HW | printed structure": ((0.030, 0.031, 0.034), 0.60, 0.0), "HW | actuator": ((0.014, 0.014, 0.016), 0.40, 0.85),
                      "HW | hand housing": ((0.60, 0.59, 0.57), 0.36, 0.0), "HW | hand fingers": ((0.40, 0.41, 0.43), 0.32, 1.0),
                      "HW | hand accent": ((0.90, 0.55, 0.10), 0.4, 0.0)}),
    # FORGE: tungsten-grey coated shells, matte black seconds, signal-orange inlays (paint, not light), raw frame
    "forge": dict(A=((0.16, 0.165, 0.17), 0.36, 0.55), B=((0.018, 0.019, 0.021), 0.55, 0.0), C=((1.0, 0.27, 0.02), 0.35, 0.0),
                  S=((0.02, 0.02, 0.022), 0.5, 0.0), bg=(0.030, 0.033, 0.040), coat=dict(A=0.0)),
    # EXO: matte black lattice shells over a bronze-anodised frame, cyan light lines
    "exo": dict(A=((0.012, 0.012, 0.014), 0.50, 0.0), B=((0.010, 0.010, 0.012), 0.24, 0.0), C=((0.20, 0.85, 1.0), 0.3, 0.0),
                S=((0.015, 0.015, 0.017), 0.5, 0.0), bg=(0.030, 0.033, 0.040), emit=3.0, coat=dict(A=0.0),   # 30 burnt the cyan out to white
                hw={"HW | aluminium": ((0.50, 0.24, 0.08), 0.30, 1.0), "HW | steel": ((0.20, 0.20, 0.21), 0.30, 1.0),
                    "HW | printed structure": ((0.014, 0.015, 0.017), 0.60, 0.0), "HW | actuator": ((0.020, 0.020, 0.022), 0.34, 0.9),
                    "HW | hand housing": ((0.010, 0.011, 0.014), 0.38, 0.0), "HW | hand fingers": ((0.50, 0.24, 0.08), 0.32, 1.0),
                    "HW | hand accent": ((0.20, 0.85, 1.0), 0.4, 0.0)}),
    # APEX: piano-black body shells under clear coat, satin titanium keel and cuffs, one ember light line
    "apex": dict(A=((0.006, 0.006, 0.007), 0.10, 0.0), B=((0.36, 0.35, 0.34), 0.27, 1.0), C=((1.0, 0.12, 0.02), 0.3, 0.0),
                 S=((0.015, 0.015, 0.017), 0.5, 0.0), bg=(0.030, 0.033, 0.040), emit=2.5, coat=dict(A=1.0),    # low enough to stay red (7 came out salmon)
                 hw={"HW | aluminium": ((0.020, 0.021, 0.024), 0.36, 1.0), "HW | steel": ((0.22, 0.225, 0.235), 0.28, 1.0),
                     "HW | printed structure": ((0.014, 0.015, 0.017), 0.60, 0.0), "HW | actuator": ((0.010, 0.010, 0.012), 0.36, 0.85),
                     "HW | hand housing": ((0.010, 0.011, 0.014), 0.38, 0.0), "HW | hand fingers": ((0.36, 0.35, 0.34), 0.28, 1.0),
                     "HW | hand accent": ((1.0, 0.20, 0.03), 0.4, 0.0)}),
    # APEX again, after the material rules of the blender-skills pack (blender-pbr-materials): metallic is 0 or 1; a
    # metal's base colour is its measured reflectance and never dark (steel 0.56, titanium 0.54/0.50/0.45); a dielectric
    # is never darker than about 0.012 linear (black plastic is sRGB 30 to 45); car paint is a rougher base under a
    # sharp clear coat.  Black anodising is an oxide layer on the metal: a dielectric, not a black metal.
    "apex_pbr": dict(A=((0.020, 0.020, 0.022), 0.38, 0.0), B=((0.542, 0.497, 0.449), 0.34, 1.0), C=((1.0, 0.12, 0.02), 0.3, 0.0),
                     S=((0.02, 0.02, 0.022), 0.5, 0.0), bg=(0.030, 0.033, 0.040), emit=2.5, coat=dict(A=1.0), coat_rough=dict(A=0.03),
                     hw={"HW | aluminium": ((0.030, 0.031, 0.034), 0.42, 0.0), "HW | steel": ((0.560, 0.570, 0.580), 0.30, 1.0),
                         "HW | printed structure": ((0.025, 0.026, 0.028), 0.62, 0.0), "HW | actuator": ((0.021, 0.021, 0.023), 0.40, 0.0),
                         "HW | hand housing": ((0.021, 0.022, 0.025), 0.40, 0.0), "HW | hand fingers": ((0.542, 0.497, 0.449), 0.34, 1.0),
                         "HW | hand accent": ((1.0, 0.12, 0.02), 0.4, 0.0)}),
    # APEX, the finish adopted after the A/B test (2026-11-19).  From the pack: metallic is 0 or 1, black anodising and
    # painted housings are dielectrics, steel and titanium carry measured reflectance.  Not from the pack: the shells
    # stay a deep gloss black (0.008, roughness 0.11 under a sharp clear coat); the pack's car-paint recipe (0.02 base,
    # roughness 0.38 under the coat) turned them satin grey, and its titanium value read as white under the strip lights.
    "apex_hybrid": dict(A=((0.008, 0.008, 0.009), 0.11, 0.0), B=((0.450, 0.440, 0.420), 0.36, 1.0), C=((1.0, 0.12, 0.02), 0.3, 0.0),
                        S=((0.02, 0.02, 0.022), 0.5, 0.0), bg=(0.030, 0.033, 0.040), emit=2.5, coat=dict(A=1.0), coat_rough=dict(A=0.05),
                        hw={"HW | aluminium": ((0.014, 0.015, 0.017), 0.38, 0.0), "HW | steel": ((0.560, 0.570, 0.580), 0.30, 1.0),
                            "HW | printed structure": ((0.020, 0.021, 0.023), 0.60, 0.0), "HW | actuator": ((0.012, 0.012, 0.014), 0.38, 0.0),
                            "HW | hand housing": ((0.012, 0.013, 0.016), 0.40, 0.0), "HW | hand fingers": ((0.450, 0.440, 0.420), 0.34, 1.0),
                            "HW | hand accent": ((1.0, 0.12, 0.02), 0.4, 0.0)}),
}[SPEC.get("colorway", "bone")]
LD = SPEC.get("lookdev") or {}          # look-development pass after the blender-skills rules; empty = pictures as before
for _name, (_c, _r, _m) in CW.get("hw", {}).items():
    _mm = bpy.data.materials.get(_name)
    if _mm and _mm.node_tree:
        _p = _mm.node_tree.nodes.get("Principled BSDF")
        if _p:
            _p.inputs["Base Color"].default_value = (*_c, 1); _p.inputs["Roughness"].default_value = _r; _p.inputs["Metallic"].default_value = _m


def mat(name, color, rough, metal, coat=0.0, coat_rough=0.12):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if "Coat Weight" in p.inputs:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = coat_rough
    return m


def enrich(m, var, scale, bevel=0.0, coat_var=0.0):
    """Look-development pass (blender-pbr-materials rule 3): one roughness value over a whole surface reads as computer
    graphics, so it is broken up by plus or minus `var` with a noise in object space; `bevel` (metres) rounds the
    part's knife-sharp CAD edges at render time through the Bevel node so that edges catch light."""
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)       # by type: node names are localised
    if p is None:
        return
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 9.0; nz.inputs["Roughness"].default_value = 0.68
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    for sock, v in (("Roughness", var), ("Coat Roughness", coat_var)):
        if v <= 0 or sock not in p.inputs:
            continue
        r0 = p.inputs[sock].default_value
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.28; mr.inputs["From Max"].default_value = 0.72
        mr.inputs["To Min"].default_value = max(0.015, r0 - v); mr.inputs["To Max"].default_value = min(1.0, r0 + v)
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], p.inputs[sock])
    if bevel > 0:
        bv = nt.nodes.new("ShaderNodeBevel")
        bv.samples = 4; bv.inputs["Radius"].default_value = bevel
        nt.links.new(bv.outputs["Normal"], p.inputs["Normal"])


MATS = {k: mat("PANEL | " + k, *CW[k], coat=CW.get("coat", {}).get(k, 0.25 if k == "A" else 0.0),
               coat_rough=CW.get("coat_rough", {}).get(k, 0.12)) for k in ("A", "B", "C", "S")}
if CW.get("emit"):                       # light accents: the accent tone glows
    _p = MATS["C"].node_tree.nodes["Principled BSDF"]
    _p.inputs["Emission Color"].default_value = (*CW["C"][0], 1)
    _p.inputs["Emission Strength"].default_value = CW["emit"]
MATS["M"] = mat("MAGNET", (0.62, 0.62, 0.64), 0.22, 1.0)

man = json.load(open(SPEC["manifest"]))
col = bpy.data.collections.new("PANELS")
scene.collection.children.link(col)
seat_col = bpy.data.collections.new("MAGSEATS")
scene.collection.children.link(seat_col)


def load(path, name, m, c):
    before = set(bpy.data.objects)
    bpy.ops.wm.ply_import(filepath=path)
    for ob in set(bpy.data.objects) - before:
        ob.name = name
        ob.data.materials.clear(); ob.data.materials.append(m)
        try:
            ob.data.shade_auto_smooth(angle=math.radians(38))
        except Exception:
            for p in ob.data.polygons:
                p.use_smooth = True
        for cc in list(ob.users_collection):
            cc.objects.unlink(ob)
        c.objects.link(ob)


LOAD = [re.compile(r) for r in SPEC.get("load_only", [])]
for name, part in man["parts"].items():
    if LOAD and not any(r.search(name) for r in LOAD):
        continue
    f = os.path.join(SPEC.get("assembly_lod", SPEC["assembly"]), name + ".ply")
    if not os.path.exists(f):
        f = os.path.join(SPEC["assembly"], name + ".ply")
    if os.path.exists(f):
        load(f, name, MATS[part.get("tone", "A")], col)
    fa = os.path.join(SPEC["assembly"], name + "_lit.ply")          # inlay strips in the accent channels
    if os.path.exists(fa):
        load(fa, name + "_lit", MATS["C"], col)
    if SPEC.get("seats", True):
        for s in part.get("seats", []):
            for key, mk in (("file", "S"), ("mag_file", "M")):
                if s.get(key):
                    f2 = os.path.join(SPEC["assembly"], s[key] + ".ply")
                    if os.path.exists(f2):
                        load(f2, s[key], MATS[mk], seat_col)

# ------------------------------------------------------------------ studio
world = bpy.data.worlds.new("Studio")
scene.world = world
world.use_nodes = True
bgn = world.node_tree.nodes["Background"]
bgn.inputs[0].default_value = (*CW["bg"], 1)
bgn.inputs[1].default_value = 1.0

bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0.128))
floor = bpy.context.object
floor.name = "Studio floor"
fm = mat("Studio floor", tuple(min(1.0, c * 1.6) for c in CW["bg"]), CW.get("floor_rough", 0.42), 0.0)
floor.data.materials.append(fm)
if CW.get("cyc"):
    # no horizon: beyond a few metres the floor fades into the background colour
    nt = fm.node_tree
    pr = nt.nodes["Principled BSDF"]; outn = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    tc = nt.nodes.new("ShaderNodeTexCoord"); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 2.2; mr.inputs["From Max"].default_value = 6.5
    mr.interpolation_type = 'SMOOTHSTEP'
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*CW["bg"], 1); em.inputs["Strength"].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["Object"], ln.inputs[0]); nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mx.inputs["Fac"]); nt.links.new(pr.outputs["BSDF"], mx.inputs[1]); nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], outn.inputs["Surface"])


def area(name, loc, target, size, power, color=(1, 1, 1), shape='RECTANGLE', size_y=None):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = power; d.color = color; d.shape = shape; d.size = size
    if size_y:
        d.size_y = size_y
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(o)
    return o


YC = -0.0697
area("key", (3.2, 2.2 + YC, 3.4), (0, YC, 1.1), 2.6, 230, (1.0, 0.97, 0.93), size_y=3.4)
area("fill", (3.0, -3.0 + YC, 1.2), (0, YC, 0.9), 3.0, 40, (0.86, 0.92, 1.0), size_y=3.0)
area("rim_l", (-2.8, 2.6 + YC, 2.6), (0, YC, 1.2), 1.2, 300, (0.80, 0.90, 1.0), size_y=3.2)
area("rim_r", (-2.8, -2.6 + YC, 2.6), (0, YC, 1.2), 1.2, 240, (1.0, 0.90, 0.80), size_y=3.2)
area("top", (0.2, YC, 4.2), (0, YC, 1.0), 2.2, 70, (1, 1, 1), size_y=2.2)

if SPEC.get("set") == "garage":
    # the garage bay replaces the plain studio: drop the studio's floor and lights, keep the robot
    for _n in ("key", "fill", "rim_l", "rim_r", "top", "Studio floor"):
        _o = bpy.data.objects.get(_n)
        if _o is not None:
            bpy.data.objects.remove(_o, do_unlink=True)
    bgn.inputs[0].default_value = (0.004, 0.004, 0.005, 1)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from bl_garage import build_garage
    floor = build_garage(scene, origin=(0.0, YC, 0.1305), yaw=0.0, platform=True, shadows=("*",), power=SPEC.get("set_power", 1.0))

SKILL_CAM = None
if SPEC.get("set") == "skill_studio":
    # The blender-skills pack's own one-call presentation scene (blender-lighting-lookdev/scripts/turntable.py): a
    # camera framed to the asset, key / fill / rim area lights scaled to it and an 18 % grey cyclorama.  Run as the
    # pack ships it; only the rendering (tiles, temperature guard) is this project's.
    for _n in ("key", "fill", "rim_l", "rim_r", "top", "Studio floor"):
        _o = bpy.data.objects.get(_n)
        if _o is not None:
            bpy.data.objects.remove(_o, do_unlink=True)
    floor = bpy.data.objects.new("no floor", None)
    scene.collection.objects.link(floor)
    scene.render.resolution_x, scene.render.resolution_y = SPEC["views"][0].get("res", SPEC.get("res", [1440, 2560]))
    sys.path.insert(0, os.path.join(SPEC["skills_dir"], "blender-lighting-lookdev", "scripts"))
    import turntable
    _res = turntable.run(objects=[o.name for o in list(bpy.data.collections["HARDWARE"].objects) + list(col.objects)],
                         rig="studio", backdrop=True, frames=1, lens=float(SPEC.get("skill_lens", 85.0)),
                         elevation=float(SPEC.get("skill_elevation", 15.0)))
    print("TURNTABLE", json.dumps(_res, default=str)[:900], flush=True)
    SKILL_CAM = next((o for o in bpy.data.objects if o.type == 'CAMERA' and o.name.startswith("LD_")), None)
    # the script puts its camera on the asset's -Y side; this robot faces +X, so the whole rig (camera, lights and
    # backdrop hang on one pivot for exactly this) is turned to a front three-quarter view
    _pv = bpy.data.objects.get("LD_Pivot")
    if _pv is not None:
        _pv.rotation_euler = (0.0, 0.0, math.radians(float(SPEC.get("skill_azimuth", 0.0))))
    scene.frame_set(1)

if LD.get("materials"):
    # roughness break-up on every surface, edge rounding on the CAD hardware (the shells have real rolled edges)
    _M = LD["materials"] if isinstance(LD["materials"], dict) else {}
    _a = _M.get("A", [0.06, 26.0, 0.022]); _b = _M.get("B", [0.07, 34.0])       # [plus or minus, noise scale per metre, coat]
    enrich(MATS["A"], _a[0], _a[1], coat_var=_a[2])
    enrich(MATS["B"], _b[0], _b[1])
    for _name, (_var, _scale, _bev) in {"HW | aluminium": (0.06, 40.0, 0.0005), "HW | steel": (0.06, 60.0, 0.0004),
                                        "HW | actuator": (0.05, 40.0, 0.0006), "HW | printed structure": (0.05, 30.0, 0.0005),
                                        "HW | hand housing": (0.05, 40.0, 0.0003), "HW | hand fingers": (0.05, 60.0, 0.0003)}.items():
        _mm = bpy.data.materials.get(_name)
        if _mm and _mm.node_tree:
            enrich(_mm, _var, _scale, bevel=_bev)
if LD.get("softboxes"):
    # blender-lighting-lookdev, reflective product: shape the reflections with large strip lights, fill at about a
    # third of the key and lower.  A tall strip on the shadow side and a broad soft top.
    _k = 1.0 if LD["softboxes"] is True else float(LD["softboxes"])
    area("soft_strip", (3.6, -2.4 + YC, 1.55), (0, YC, 1.1), 0.7, 70 * _k, (0.96, 0.98, 1.0), size_y=3.2)
    area("soft_top", (1.5, YC, 3.9), (0.1, YC, 1.2), 2.6, 60 * _k, (1.0, 0.99, 0.97), size_y=2.6)

# ------------------------------------------------------------------ render settings
scene.render.engine = 'CYCLES'
cy = scene.cycles
cy.samples = SPEC.get("samples", 96)
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.03
cy.use_denoising = True
cy.max_bounces = 6
cy.glossy_bounces = 4
cy.diffuse_bounces = 3
if LD:
    # blender-rendering, "Cycles quality levers": adaptive threshold 0.01 for finals, product light paths (12 total,
    # 4 glossy), clamp indirect 5 to 10 against fireflies; denoising uses the albedo and normal passes (the default)
    cy.adaptive_threshold = LD.get("threshold", 0.01)
    cy.max_bounces = 12; cy.glossy_bounces = 4; cy.diffuse_bounces = 4
    cy.sample_clamp_indirect = LD.get("clamp_indirect", 8.0)
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type != 'CPU'
    cy.device = 'GPU'
except Exception as e:
    print("GPU setup failed", e)
scene.render.threads_mode = 'FIXED'
scene.render.threads = 10
scene.view_settings.view_transform = 'AgX'
scene.view_settings.exposure = CW.get("exposure", 0.0)       # light shells need less exposure than black ones
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
W, H = SPEC.get("res", [1400, 1900])
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
cam_data = bpy.data.cameras.new("hero")
cam = bpy.data.objects.new("hero", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.clip_start = 0.05
cam_data.clip_end = 100

if SPEC.get("save_blend"):
    bpy.ops.wm.save_as_mainfile(filepath=SPEC["save_blend"], compress=True)

def gpu_temp():
    """GPU temperature in C.  The run stops (exit code 4) when it cannot be read: a guard that cannot see must not
    let the render go on blind.  nvidia-smi printed "54" on older drivers and prints "54.32" from 621 on; on
    2026-11-19 that decimal made int() fail and every check below was skipped without a word."""
    for _ in range(3):
        try:
            out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                                 capture_output=True, text=True, timeout=20).stdout
            return float(out.strip().splitlines()[0].split(",")[0])
        except Exception:
            time.sleep(2)
    print("TEMPERATURE UNREADABLE: stopping, nvidia-smi gave no number", flush=True)
    sys.stdout.flush()
    os._exit(4)


def cool():
    """This laptop cuts power under sustained GPU load: wait for a cool GPU before every frame and every tile."""
    for _ in range(60):
        if gpu_temp() < SPEC.get("gpu_resume_c", 66):
            return
        time.sleep(6)


for v in SPEC["views"]:
    scene.camera = SKILL_CAM if (v.get("scene_camera") and SKILL_CAM is not None) else cam
    cam.location = v.get("cam", (4.0, 2.0, 1.4))
    cam.rotation_euler = (Vector(v.get("target", (0, 0, 1))) - Vector(v.get("cam", (4.0, 2.0, 1.4)))).to_track_quat('-Z', 'Y').to_euler()
    cam_data.lens = v.get("lens", 85)
    # depth of field (blender-lighting-lookdev: f/2.8 to 5.6 for products at real scale), focused on the target
    cam_data.dof.use_dof = bool(v.get("fstop"))
    if v.get("fstop"):
        cam_data.dof.focus_distance = (Vector(v.get("focus", v["target"])) - Vector(v["cam"])).length
        cam_data.dof.aperture_fstop = v["fstop"]
    if "res" in v:
        scene.render.resolution_x, scene.render.resolution_y = v["res"]
    else:
        scene.render.resolution_x, scene.render.resolution_y = W, H
    hide_hw = v.get("panels_only", False)
    for ob in bpy.data.collections["HARDWARE"].objects:
        ob.hide_render = hide_hw
    only = [re.compile(r) for r in v.get("only", [])]
    for c in (col, seat_col):
        for ob in c.objects:
            ob.hide_render = bool(only) and not any(r.search(ob.name) for r in only)
    floor.hide_render = v.get("no_floor", False)
    # thermal governor: this laptop cuts power under sustained GPU load, so cool down between frames
    for _ in range(40):
        if gpu_temp() < SPEC.get("gpu_resume_c", 66):
            break
        time.sleep(8)
    scene.render.filepath = os.path.join(OUT, v["name"] + ".png")
    # an image viewer holding the previous file open makes the save fail: clear the old file first, wait if it is held
    for _ in range(6):
        try:
            if os.path.exists(scene.render.filepath):
                os.remove(scene.render.filepath)
            break
        except OSError:
            time.sleep(5)
    tl = v.get("tiles") or SPEC.get("tiles")
    if tl:
        # a big frame as several small ones: each tile is a short GPU burst with a cool-down before it; tools/hero.py
        # (or tools/garage_stills.py) joins them.  Tiles overlap so the denoiser's edges are thrown away.
        nx, ny = tl
        ov = 32
        ext = ".png"
        if SPEC.get("tile_format") == "EXR":
            # scene-linear tiles, so the frame can be joined and finished in the compositor (tools/bl_post.py)
            try:
                scene.render.image_settings.media_type = 'IMAGE'
            except Exception:
                pass
            scene.render.image_settings.file_format = 'OPEN_EXR'
            scene.render.image_settings.color_depth = '16'
            ext = ".exr"
        Wv, Hv = scene.render.resolution_x, scene.render.resolution_y
        scene.render.use_border = True; scene.render.use_crop_to_border = True
        meta = []
        for ty in range(ny):
            for tx in range(nx):
                x0 = max(0, tx * Wv // nx - ov); x1 = min(Wv, (tx + 1) * Wv // nx + ov)
                y0 = max(0, ty * Hv // ny - ov); y1 = min(Hv, (ty + 1) * Hv // ny + ov)
                scene.render.border_min_x = x0 / Wv; scene.render.border_max_x = x1 / Wv
                scene.render.border_min_y = y0 / Hv; scene.render.border_max_y = y1 / Hv
                fn = os.path.join(OUT, "%s__t%d_%d%s" % (v["name"], tx, ty, ext))
                meta.append(dict(file=fn, x0=x0, x1=x1, y0=y0, y1=y1, tx=tx, ty=ty))
                if os.path.exists(fn) and os.path.getsize(fn) > 2000:
                    continue                                   # resuming: this tile is already on disk
                cool()
                scene.render.filepath = fn
                bpy.ops.render.render(write_still=True)
                t_now = int(round(gpu_temp()))
                print("TILE", v["name"], tx, ty, "gpu", t_now, "C", flush=True)
                if t_now >= SPEC.get("gpu_stop_c", 73):
                    # one tile took the GPU this hot: stop here (the tiles stay on disk; run again with more, smaller tiles)
                    print("TOO HOT: %d C after one tile. Stopping." % t_now, flush=True)
                    sys.stdout.flush()
                    os._exit(3)
                time.sleep(SPEC.get("tile_rest_s", 6))
        json.dump(dict(W=Wv, H=Hv, nx=nx, ny=ny, tiles=meta, out=os.path.join(OUT, v["name"] + ".png")),
                  open(os.path.join(OUT, v["name"] + "__tiles.json"), "w"))
        scene.render.use_border = False
    else:
        bpy.ops.render.render(write_still=True)
    print("RENDERED", v["name"], flush=True)
    time.sleep(SPEC.get("rest_s", 20))
