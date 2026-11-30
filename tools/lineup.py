"""Several versions side by side in one picture, each labelled with its name and measured numbers.

usage: python tools/lineup.py [view] [tag ...]      default: view "hero", tags mk10 mk11 mk12 mk13
Reads out/renders/<tag>/<view>.png and out/stage/<tag>/numbers.json, writes versions/lineup_<view>.jpg
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

ROOT = _ROOT
args = sys.argv[1:]
view = args[0] if args else "hero"
tags = args[1:] or ["mk10", "mk11", "mk12", "mk13"]
H = 1800


def font(size, bold=False):
    for f in (("segoeuib.ttf" if bold else "segoeui.ttf"), "arial.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


cols = []
for t in tags:
    f = os.path.join(ROOT, "out", "renders", t, view + ".png")
    if not os.path.exists(f):
        continue
    im = Image.open(f).convert("RGB")
    im = im.resize((round(im.width * H / im.height), H), getattr(Image, "Resampling", Image).LANCZOS)
    nf = os.path.join(ROOT, "out", "stage", t, "numbers.json")
    num = json.load(open(nf)) if os.path.exists(nf) else {}
    d = ImageDraw.Draw(im)
    d.rectangle([0, H - 150, im.width, H], fill=(8, 9, 11))
    d.text((36, H - 136), "Mk.%s  %s" % (t[2:], num.get("name", "")), font=font(54, True), fill=(240, 240, 236))
    if num:
        d.text((38, H - 62), "%d shells   %d g   %d magnet mounts" % (num["shells"], num["mass_g"], num["mounts"]),
               font=font(30), fill=(170, 172, 176))
    cols.append(im)
if not cols:
    print("no pictures yet"); sys.exit(1)
gap = 6
W = sum(c.width for c in cols) + gap * (len(cols) - 1)
out = Image.new("RGB", (W, H), (8, 9, 11))
x = 0
for c in cols:
    out.paste(c, (x, 0)); x += c.width + gap
dst = os.path.join(ROOT, "versions", "lineup_%s.jpg" % view)
out.save(dst, quality=92)
print("wrote", dst, out.size, "versions:", len(cols))
