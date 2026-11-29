"""Blender (background): one picture per shell showing where its mounts sit on the robot.

usage: blender -b out/scene/robot_base.blend --python tools/bl_fitsheet.py -- <manifest.json> <assembly dir> <out dir>

For each left-side and centre shell: the body it mounts on (grey), its printed saddles (orange) and frame magnets
(blue) with their mount numbers as in MOUNTS.md, and the shell itself as a faint ghost.  The right side mirrors it.
"""
import bpy, sys, json, os, math
import numpy as np
from mathutils import Vector, Matrix

man_fn, asm, out = [os.path.abspath(a) for a in sys.argv[sys.argv.index("--") + 1:][:3]]      # Blender resolves a relative render path its own way
man = json.load(open(man_fn))["parts"]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'OBJECT'
sh.show_cavity = True
sh.show_object_outline = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1300, 1300, 100
sc.render.film_transparent = False
ims = sc.render.image_settings
if hasattr(ims, 'media_type'):
    ims.media_type = 'IMAGE'
ims.file_format = 'PNG'
world = bpy.data.worlds.new("fit"); sc.world = world
world.color = (0.93, 0.93, 0.92)
cam_d = bpy.data.cameras.new("fit"); cam_d.type = 'ORTHO'
cam = bpy.data.objects.new("fit", cam_d); sc.collection.objects.link(cam); sc.camera = cam
hw = {o.get("body", o.name): o for o in bpy.data.collections["HARDWARE"].objects}
for o in hw.values():
    o.color = (0.34, 0.35, 0.37, 1.0)
tmp = bpy.data.collections.new("fit tmp"); sc.collection.children.link(tmp)


def load(path, color):
    before = set(bpy.data.objects)
    bpy.ops.wm.ply_import(filepath=path)
    ob = (set(bpy.data.objects) - before).pop()
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    tmp.objects.link(ob)
    ob.color = color
    return ob


def label(text, pos, rot, size):
    cu = bpy.data.curves.new("n", 'FONT')
    cu.body = text; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0004
    ob = bpy.data.objects.new("n", cu)
    tmp.objects.link(ob)
    ob.location = pos; ob.rotation_euler = rot
    ob.color = (0.02, 0.02, 0.02, 1)
    return ob


done = 0
for pid in sorted(man):
    if pid.endswith("-R"):
        continue
    part = man[pid]
    seats = [s for s in part.get("seats", []) if "q_world" in s and (s.get("kind") == "tslot" or s.get("ok"))]
    if not seats:
        continue
    for o in list(tmp.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for b, o in hw.items():
        o.hide_render = (b != part["body"])
    f = os.path.join(asm, pid + ".ply")
    shell = load(f, (0.75, 0.80, 0.90, 0.16)) if os.path.exists(f) else None
    q = np.array([s["q_world"] for s in seats]); n = np.array([s["n_world"] for s in seats])
    nm = n.mean(0)
    if np.linalg.norm(nm) < 0.25:                   # mounts all round a limb: look from the outboard side
        nm = np.array([0.0, 1.0, 0.15])
    nm /= np.linalg.norm(nm)
    c = q.mean(0)
    if shell is not None:
        bb = np.array([shell.matrix_world @ Vector(v) for v in shell.bound_box])
        c = 0.5 * (bb.min(0) + bb.max(0)); ext = float(np.linalg.norm(bb.max(0) - bb.min(0)))
    else:
        ext = 0.3
    cam.location = Vector(c + nm * 1.5)
    cam.rotation_euler = (Vector(c) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam_d.ortho_scale = ext * 1.08
    cam_d.clip_start, cam_d.clip_end = 0.01, 10
    k_all = {id(s): i + 1 for i, s in enumerate(part["seats"])}
    for s in seats:
        k = k_all[id(s)]
        tsl = s.get("kind") == "tslot"
        for key, colr in (("file", (0.95, 0.42, 0.05, 1)), ("mag_file", (0.10, 0.35, 0.95, 1) if tsl else (0.75, 0.75, 0.78, 1))):
            if s.get(key) and os.path.exists(os.path.join(asm, s[key] + ".ply")):
                load(os.path.join(asm, s[key] + ".ply"), colr)
        p = np.array(s["q_world"]) + nm * 0.06 + np.array(cam.matrix_world.col[0][:3]) * 0.0
        label(str(k), Vector(p), cam.rotation_euler, ext * 0.045)
    sc.render.filepath = os.path.join(out, pid.replace("-L", "") + ".png")
    bpy.ops.render.render(write_still=True)
    done += 1
    print("FIT", pid, len(seats), flush=True)
print("FITSHEETS", done)
