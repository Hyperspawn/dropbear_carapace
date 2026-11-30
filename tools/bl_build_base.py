"""Blender (background): build the base robot scene from extracted per-body meshes.
Usage: blender -b --python tools/bl_build_base.py -- <data/robot> <out.blend> [review]
"review" colours the swapped-in final actuators (ACT_* parts, tools/swap_actuators.py) by motor type, in the colours of
the Hyperspawn actuators page, and the X8 Pros that stay in violet: a fit-review scene, not the hero look.
"""
import bpy, sys, json, os
import numpy as np
from mathutils import Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
DATA, OUT = argv[0], argv[1]
REVIEW = len(argv) > 2 and argv[2] == "review"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
bodies = json.load(open(os.path.join(DATA, "bodies.json")))


def mat(name, color, rough, metal):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*color, 1)
    return m


M_PRINT = mat("HW | printed structure", (0.045, 0.048, 0.052), 0.62, 0.0)
M_ALU = mat("HW | aluminium", (0.42, 0.43, 0.45), 0.38, 1.0)
M_MOTOR = mat("HW | actuator", (0.018, 0.019, 0.021), 0.33, 0.85)
M_STEEL = mat("HW | steel", (0.55, 0.56, 0.58), 0.28, 1.0)
# the hand (from the rigged model, see tools/fit_hand.py): dark palm housing, light fingers, a few yellow details
M_HAND_DARK = mat("HW | hand housing", (0.012, 0.018, 0.045), 0.38, 0.0)
M_HAND_LIGHT = mat("HW | hand fingers", (0.62, 0.64, 0.66), 0.45, 0.0)
M_HAND_ACCENT = mat("HW | hand accent", (0.70, 0.50, 0.06), 0.45, 0.0)
MATERIALS = (M_PRINT, M_ALU, M_MOTOR, M_STEEL, M_HAND_DARK, M_HAND_LIGHT, M_HAND_ACCENT)
# review scene only (indices 7-10): the final actuators by type, the kept X8 Pros
M_X8_120 = mat("ACT | X8-120", (0.030, 0.190, 0.660), 0.35, 0.3)
M_X10_200 = mat("ACT | X10-200", (0.830, 0.140, 0.035), 0.35, 0.3)
M_X6_60 = mat("ACT | X6-60", (0.012, 0.430, 0.200), 0.35, 0.3)
M_X8_PRO = mat("ACT | X8 Pro (kept)", (0.120, 0.080, 0.680), 0.35, 0.3)
MATERIALS = MATERIALS + (M_X8_120, M_X10_200, M_X6_60, M_X8_PRO)
# review scene (indices 11-12): the parts tools/cad_redesign.py changed: printed brackets re-made, aluminium re-machined
M_CHANGED = mat("CAD | re-designed printed part", (0.95, 0.52, 0.12), 0.5, 0.0)
M_REMACH = mat("CAD | re-machined aluminium", (0.80, 0.70, 0.35), 0.35, 1.0)
MATERIALS = MATERIALS + (M_CHANGED, M_REMACH)
CHANGED = set()
_red = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(DATA))), "out", "cad", "redesign.json")
if REVIEW and os.path.exists(_red) and os.path.basename(os.path.normpath(DATA)) == "robot_final2":
    _rj = json.load(open(_red))
    CHANGED = {k.split("/", 1)[1] for k in _rj["parts"] if "/ACT_" not in k}
    METAL = {(s.get("output_part") or {}).get("part") for s in _rj["slots"] if (s.get("output_part") or {}).get("material")}
else:
    METAL = set()


def classify(part):
    p = part.lower()
    if REVIEW:
        if p.startswith("act_x8-120"):
            return 7
        if p.startswith("act_x10-200"):
            return 8
        if p.startswith("act_x6-60"):
            return 9
        if "rmd" in p:                                     # in data/robot_final only the kept X8 Pros are still RMD parts
            return 10
        if part in CHANGED:
            metal = part in METAL or "2020" in p or "_al_" in p or "aluminum" in p or "aluminium" in p or "100m" in p
            return 12 if metal else 11
    if p.startswith("aero_"):
        tone = p.rsplit("_", 1)[-1]
        return {"navy": 4, "dark": 4, "light": 5, "mid": 5, "accent": 6, "steel": 3}.get(tone, 5)
    if "rmd" in p or "rotor" in p or "stator" in p or "nema" in p or "mg99" in p or p.startswith("act_"):
        return 2
    if "2020" in p or "_al_" in p or "aluminum" in p or "aluminium" in p or "100m" in p:
        return 1
    if "bearing" in p or "rod" in p or "screw" in p or "shaft" in p or "ujoint" in p or "u_joint" in p:
        return 3
    return 0


col = bpy.data.collections.new("HARDWARE")
scene.collection.children.link(col)
for name, b in bodies.items():
    fn = os.path.join(DATA, "mesh", name + ".npz")
    hi = os.path.join(DATA, "mesh_hi", name + ".npz")       # full-resolution copy for display, where one exists
    if os.path.exists(hi):
        fn = hi
    if not os.path.exists(fn):
        continue
    d = np.load(fn)
    V, F, PID, parts = d["verts"], d["faces"], d["part_id"], list(d["parts"])
    # cosmetic skins superseded by the panel system are left out of the scene
    import re as _re
    legacy = np.array([bool(_re.search(r"^(flank|calf_skin|calf_cover|handle)", p)) for p in parts])
    keepf = ~legacy[PID]
    F = F[keepf]; PID = PID[keepf]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.loops.add(len(F) * 3); me.polygons.add(len(F))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 3, 3, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(F), 3, dtype=np.int32))
    for m in MATERIALS:
        me.materials.append(m)
    cls = np.array([classify(p) for p in parts], dtype=np.int32)
    me.polygons.foreach_set("material_index", cls[PID])
    me.update()
    me.validate()
    # smooth, with sharp edges above 34 deg: machined faces stay flat and crisp. (Mesh.shade_auto_smooth does not exist
    # in Blender 4.1+; the old fallback smoothed every edge, which streaked flat faces next to sharp ones in renders.)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=0.6)
    ob = bpy.data.objects.new(name, me)
    ob.matrix_world = Matrix(np.array(b["T_world"]).tolist())
    ob["body"] = name
    col.objects.link(ob)
print("objects", len(col.objects))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
