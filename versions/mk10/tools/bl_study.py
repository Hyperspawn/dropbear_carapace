"""Blender (background): fast Workbench study renders of the scene.
Usage: blender -b <scene.blend> --python tools/bl_study.py -- <outdir> <spec.json>
spec: {"res":[w,h], "views":[{"name":..., "target":[x,y,z], "dir":[x,y,z], "scale":ortho_scale, "show":[regex,...] (optional), "hide":[regex,...]}],
       "ply": [ {"path":..., "color":[r,g,b], "name":...}, ...]  (optional extra meshes in world coords) }
"""
import bpy, sys, json, os, re
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, SPEC = argv[0], json.load(open(argv[1]))
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene

for item in SPEC.get("ply", []):
    before = set(bpy.data.objects)
    ext = os.path.splitext(item["path"])[1].lower()
    if ext == ".ply":
        bpy.ops.wm.ply_import(filepath=item["path"])
    else:
        bpy.ops.wm.stl_import(filepath=item["path"])
    for ob in set(bpy.data.objects) - before:
        ob.name = item.get("name", os.path.basename(item["path"]))
        ob.color = (*item.get("color", [0.8, 0.8, 0.8]), 1)
        ob["extra"] = 1
        m = bpy.data.materials.new(ob.name)
        m.diffuse_color = (*item.get("color", [0.8, 0.8, 0.8]), 1)
        ob.data.materials.clear(); ob.data.materials.append(m)
        if item.get("smooth", True):
            try:
                ob.data.shade_auto_smooth(angle=0.7)
            except Exception:
                pass

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.color_type = 'MATERIAL'
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.cavity_ridge_factor = 1.0
sh.cavity_valley_factor = 1.2
sh.curvature_ridge_factor = 1.0
sh.curvature_valley_factor = 1.2
sh.show_shadows = SPEC.get("shadows", False)
sh.show_object_outline = True
sh.show_specular_highlight = True
scene.display.render_aa = '8'
scene.render.film_transparent = False
if scene.world is None:
    scene.world = bpy.data.worlds.new("W")
scene.world.color = SPEC.get("bg", (0.5, 0.52, 0.55))
scene.view_settings.view_transform = 'Standard'
cam_data = bpy.data.cameras.new("studycam")
cam = bpy.data.objects.new("studycam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.type = 'ORTHO'
cam_data.clip_start = 0.01
cam_data.clip_end = 50
W, H = SPEC.get("res", [1000, 1400])
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'

for v in SPEC["views"]:
    show = [re.compile(r) for r in v.get("show", [])]
    hide = [re.compile(r) for r in v.get("hide", [])]
    for ob in scene.objects:
        if ob.type != 'MESH':
            continue
        vis = True
        if show:
            vis = any(r.search(ob.name) for r in show)
        if any(r.search(ob.name) for r in hide):
            vis = False
        ob.hide_render = not vis
    if "res" in v:
        scene.render.resolution_x, scene.render.resolution_y = v["res"]
    else:
        scene.render.resolution_x, scene.render.resolution_y = W, H
    t = Vector(v["target"]); d = Vector(v["dir"]).normalized()
    cam.location = t + d * 8.0
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler() if abs(d.z) < 0.99 else (-d).to_track_quat('-Z', 'X').to_euler()
    cam_data.ortho_scale = v["scale"]
    scene.render.filepath = os.path.join(OUT, v["name"] + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", v["name"], flush=True)
