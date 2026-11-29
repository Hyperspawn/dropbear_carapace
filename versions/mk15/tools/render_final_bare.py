"""Path-traced stills of the robot with the final actuators and no shells, each new motor coloured by type (the review
scene out/scene/robot_final_review.blend from `tools/bl_build_base.py ... review`). Same garage, cameras and tile/heat
guard as tools/mk.py, so the pictures line up with the Mk.14 ones.

    .venv\\Scripts\\python tools\\render_final_bare.py [hero,back]      -> out/renders/final_bare/
"""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import mk  # noqa: E402  (tools/mk.py: cameras, Blender path, tile stitching)

views = (sys.argv[1] if len(sys.argv) > 1 else "hero,back").split(",")
out = os.path.join(mk.ROOT, "out", "renders", "final_bare")
os.makedirs(out, exist_ok=True)
d = os.path.join(mk.STAGE, "mk14")
spec = dict(out=out, manifest=os.path.join(d, "manifest.json"), assembly=os.path.join(d, "assembly"), seats=False,
            load_only=["^__no_shells__$"], colorway="apex", set="garage", samples=60, res=[1440, 2560],
            views=[mk.VIEWS[v] for v in views], rest_s=3, gpu_resume_c=56, tile_rest_s=4, save_blend=None)
sp = os.path.join(out, "_spec.json")
json.dump(spec, open(sp, "w"), indent=1)
scene = os.path.join(mk.ROOT, "out", "scene", "robot_final_review.blend")
for attempt in range(3):
    r = subprocess.run([mk.BL, "-b", scene, "--python", os.path.join(mk.ROOT, "tools", "bl_hero.py"), "--", sp],
                       capture_output=True, text=True)
    print("render pass", attempt + 1, "exit", r.returncode, flush=True)
    if r.returncode == 0:
        break
    if r.returncode != 3:
        print(r.stderr[-800:])
    time.sleep(45)
# stitch the tiles exactly as tools/mk.py does
from PIL import Image  # noqa: E402
import glob  # noqa: E402

for jf in glob.glob(os.path.join(out, "*__tiles.json")):
    m = json.load(open(jf))
    W, H, nx, ny = m["W"], m["H"], m["nx"], m["ny"]
    full = Image.new("RGB", (W, H))
    for t in m["tiles"]:
        im = Image.open(t["file"]).convert("RGB")
        xa, xb = t["tx"] * W // nx, (t["tx"] + 1) * W // nx
        ya, yb = t["ty"] * H // ny, (t["ty"] + 1) * H // ny
        left, top = xa - t["x0"], t["y1"] - yb
        full.paste(im.crop((left, top, left + (xb - xa), top + (yb - ya))), (xa, H - yb))
    full.save(m["out"])
    full.save(m["out"][:-4] + ".jpg", quality=93)
    for t in m["tiles"]:
        os.remove(t["file"])
    os.remove(jf)
    print("wrote", m["out"])
