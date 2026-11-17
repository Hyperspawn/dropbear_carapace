"""Blender (background): build the base robot scene from extracted per-body meshes.
Usage: blender -b --python tools/bl_build_base.py -- <data/robot> <out.blend>
"""
import bpy, sys, json, os
import numpy as np
from mathutils import Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
DATA, OUT = argv[0], argv[1]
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


def classify(part):
    p = part.lower()
    if p.startswith("aero_"):
        tone = p.rsplit("_", 1)[-1]
        return {"navy": 4, "dark": 4, "light": 5, "mid": 5, "accent": 6, "steel": 3}.get(tone, 5)
    if "rmd" in p or "rotor" in p or "stator" in p or "nema" in p or "mg99" in p:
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
    try:
        me.shade_auto_smooth(angle=0.6)
    except Exception:
        me.polygons.foreach_set("use_smooth", np.ones(len(F), dtype=bool))
    ob = bpy.data.objects.new(name, me)
    ob.matrix_world = Matrix(np.array(b["T_world"]).tolist())
    ob["body"] = name
    col.objects.link(ob)
print("objects", len(col.objects))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
