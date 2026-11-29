"""Blender (background): join scene-linear EXR tiles into one frame and finish it in the compositor.

usage: blender -b --factory-startup --python tools/bl_post.py -- <view>__tiles.json <out.png> [post.json]

post.json (all optional): {"exposure": 0.0, "look": "AgX - Medium High Contrast", "view_exposure": 0.0, "vignette": 0.2,
                           "glare": {"type": "Fog Glow", "threshold": 0.6, "strength": 0.25, "size": 0.5},
                           "dispersion": 0.0, "distortion": 0.0}

The order is the beauty stack of the blender-skills compositing notes: exposure, glare used sparingly, a trace of lens
dispersion, a subtle vignette, then the view transform.  The joined frame is kept as <out>_linear.exr, so the finish can
be redone in seconds without rendering again.  Compositor calls follow the Blender 5.x API (the node tree is
scene.compositing_node_group, node options are input sockets, the group output is the final image).
"""
import bpy, sys, json, os
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
J = json.load(open(argv[0]))
OUT = argv[1]
P = json.load(open(argv[2])) if len(argv) > 2 else {}
W, H, nx, ny = J["W"], J["H"], J["nx"], J["ny"]

# ---------------------------------------------------------------- join (rows run bottom-up, as Blender stores them)
full = np.zeros((H, W, 4), np.float32)
full[..., 3] = 1.0
for t in J["tiles"]:
    im = bpy.data.images.load(t["file"])
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    xa, xb = t["tx"] * W // nx, (t["tx"] + 1) * W // nx
    ya, yb = t["ty"] * H // ny, (t["ty"] + 1) * H // ny
    sx, sy = xa - t["x0"], ya - t["y0"]
    part = a[sy:sy + (yb - ya), sx:sx + (xb - xa), :3]
    full[ya:ya + part.shape[0], xa:xa + part.shape[1], :3] = part
    bpy.data.images.remove(im)

# ---------------------------------------------------------------- vignette, in linear light
v = float(P.get("vignette", 0.0))
if v > 0:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / np.sqrt(2.0)        # 0 at the centre, 1 in a corner
    full[..., :3] *= (1.0 - v * np.clip((r - 0.35) / 0.65, 0.0, 1.0) ** 2)[..., None]

lin = OUT[:-4] + "_linear.exr"
img = bpy.data.images.new("joined", W, H, alpha=False, float_buffer=True)
img.pixels.foreach_set(full.ravel())
img.filepath_raw = lin
img.file_format = 'OPEN_EXR'
img.save()
src_img = bpy.data.images.load(lin)

# ---------------------------------------------------------------- finish in the compositor
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc.render.engine = 'CYCLES'
sc.cycles.samples = 1
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.use_compositing = True
try:
    sc.render.compositor_device = 'CPU'
except Exception:
    pass
ng = bpy.data.node_groups.new("Finish", "CompositorNodeTree")
sc.compositing_node_group = ng
ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
src = ng.nodes.new("CompositorNodeImage")
src.image = src_img
last = src.outputs["Image"]


def chain(node_type, **vals):
    global last
    n = ng.nodes.new(node_type)
    for k, val in vals.items():
        n.inputs[k].default_value = val
    ng.links.new(last, n.inputs["Image"])
    last = n.outputs["Image"]
    return n


if P.get("exposure"):
    chain("CompositorNodeExposure", Exposure=float(P["exposure"]))
g = P.get("glare")
if g:
    chain("CompositorNodeGlare", Type=g.get("type", "Fog Glow"), Quality="High", Threshold=float(g.get("threshold", 0.6)),
          Strength=float(g.get("strength", 0.25)), Size=float(g.get("size", 0.5)), Saturation=float(g.get("saturation", 1.0)))
if P.get("dispersion") or P.get("distortion"):
    chain("CompositorNodeLensdist", Distortion=float(P.get("distortion", 0.0)), Dispersion=float(P.get("dispersion", 0.0)), Fit=True)
outn = ng.nodes.new("NodeGroupOutput")
ng.links.new(last, outn.inputs[0])

sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = P.get("look", 'AgX - Medium High Contrast')
except Exception:
    pass
sc.view_settings.exposure = float(P.get("view_exposure", 0.0))
try:
    sc.render.image_settings.media_type = 'IMAGE'
except Exception:
    pass
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_depth = '8'
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("POST", OUT, W, H, "tiles", len(J["tiles"]), flush=True)
