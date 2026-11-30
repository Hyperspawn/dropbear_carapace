"""Side-by-side view of every frozen version.

usage: python tools/gallery.py

Reads versions/mk<N>/renders and the table in VERSIONS.md and writes
  versions/timeline_<view>.png   one strip per view (hero_34, hero_back34, detail_torso), all versions left to right
  versions/index.html            every render of every version, newest first (open it in a browser)
Run it after tools/snapshot.py.
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os, re, glob, html
from PIL import Image, ImageDraw, ImageFont

ROOT = _ROOT
VDIR = os.path.join(ROOT, "versions")
STRIPS = [("hero_34", 620), ("hero_back34", 620), ("detail_torso", 520)]


def versions():
    out = []
    for d in glob.glob(os.path.join(VDIR, "mk*")):
        m = re.fullmatch(r"mk(\d+)", os.path.basename(d))
        if m and os.path.isdir(os.path.join(d, "renders")):
            out.append((int(m.group(1)), d))
    return sorted(out)


def table():
    """Rows of the table in VERSIONS.md, keyed by version number."""
    rows = {}
    for line in open(os.path.join(ROOT, "VERSIONS.md"), encoding="utf-8"):
        m = re.match(r"\|\s*\**Mk\.(\d+)\s+\"([^\"]+)\"\**[^|]*\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|", line)
        if m:
            rows[int(m.group(1))] = dict(name=m.group(2), date=m.group(3).strip(), shells=m.group(4).strip(),
                                         coverage=m.group(5).strip(), mass=m.group(6).strip(), kit=m.group(7).strip())
    return rows


def font(size):
    for f in ("segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def strip(view, height, vs, rows):
    tiles = []
    for n, d in vs:
        f = os.path.join(d, "renders", "bone", view + ".png")
        if not os.path.exists(f):
            continue
        im = Image.open(f).convert("RGB")
        im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
        r = rows.get(n, {})
        tiles.append((im, f"Mk.{n}  {r.get('name', '')}", f"{r.get('shells', '?')} shells, {r.get('coverage', '?')} covered"))
    if not tiles:
        return None
    pad, band = 10, 64
    W = sum(t[0].width for t in tiles) + pad * (len(tiles) + 1)
    out = Image.new("RGB", (W, height + band + 2 * pad), (14, 15, 17))
    dr = ImageDraw.Draw(out)
    f1, f2 = font(24), font(17)
    x = pad
    for im, a, b in tiles:
        out.paste(im, (x, pad))
        dr.text((x + 4, height + pad + 6), a, fill=(235, 235, 230), font=f1)
        dr.text((x + 4, height + pad + 36), b, fill=(150, 152, 156), font=f2)
        x += im.width + pad
    fn = os.path.join(VDIR, f"timeline_{view}.png")
    out.save(fn)
    return fn


def page(vs, rows):
    css = ("body{background:#0e0f11;color:#e6e6e1;font:15px/1.5 'Segoe UI',Arial,sans-serif;margin:24px;max-width:1500px}"
           "h1{font-size:22px}h2{font-size:18px;margin:34px 0 4px}p{color:#9a9ca0;margin:0 0 10px}"
           ".g{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px}"
           ".g a{display:block;color:#9a9ca0;text-decoration:none;font-size:12px}.g img{width:100%;display:block;border-radius:4px}"
           ".s img{max-width:100%;border-radius:4px;margin:6px 0 14px}@media(max-width:600px){body{margin:16px}}")
    h = ["<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
         "<title>CARAPACE versions</title><style>" + css + "</style></head><body>",
         "<h1>CARAPACE versions</h1><p>Every frozen version of the Dropbear shell set, newest first. Numbers are from VERSIONS.md. "
         "Click a render for the full image.</p><div class='s'>"]
    for view, _ in STRIPS:
        if os.path.exists(os.path.join(VDIR, f"timeline_{view}.png")):
            h.append(f"<img src='timeline_{view}.png' alt='{view}, all versions'>")
    h.append("</div>")
    for n, d in reversed(vs):
        r = rows.get(n, {})
        extra = [x for x in ("scene", "panelgen", "PARTS.md") if os.path.exists(os.path.join(d, x))]
        kept = {"scene": "Blender scene", "panelgen": "generator", "PARTS.md": "parts list"}
        h.append(f"<h2>Mk.{n} &ldquo;{html.escape(r.get('name', ''))}&rdquo;</h2>")
        h.append("<p>" + html.escape(", ".join(x for x in (r.get("date"), f"{r.get('shells', '?')} shells", f"{r.get('coverage', '?')} covered",
                                                              f"shells {r.get('mass', '?')}", f"kit {r.get('kit', '?')}") if x))
                 + ". Kept: renders" + "".join(", " + kept[x] for x in extra) + ".</p><div class='g'>")
        for cw in sorted(os.listdir(os.path.join(d, "renders"))):
            for f in sorted(glob.glob(os.path.join(d, "renders", cw, "*.png"))):
                rel = os.path.relpath(f, VDIR).replace("\\", "/")
                h.append(f"<a href='{rel}'><img loading='lazy' src='{rel}' alt='Mk.{n} {cw} {os.path.basename(f)[:-4]}'>{cw} / {os.path.basename(f)[:-4]}</a>")
        h.append("</div>")
    h.append("</body></html>")
    fn = os.path.join(VDIR, "index.html")
    open(fn, "w", encoding="utf-8").write("\n".join(h))
    return fn


def main():
    vs, rows = versions(), table()
    for view, height in STRIPS:
        print(strip(view, height, vs, rows))
    print(page(vs, rows))


if __name__ == "__main__":
    main()
