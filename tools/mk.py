"""Build, render and freeze versions one after another (one heavy job at a time on this machine).

usage: python tools/mk.py mk10 mk11 mk12 mk13            build, picture and freeze each in turn
       python tools/mk.py --render mk10 hero4k,back      more pictures of a version already built (from out/stage)

For each tag, in order: wait for out/stage/<tag>.go (make that file when the version's rules in panelgen/variants.py
are ready), clean rebuild of every shell, copy the shells to out/stage/<tag>/ (so the version can be pictured again
later without rebuilding), numbers from the manifest, path-traced stills in the garage (small tiles, temperature
guard), freeze to versions/<tag>/.  Log: out/stage/mk.log
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os, sys, time, json, glob, re, shutil, subprocess

ROOT = _ROOT
# CARAPACE_PY: another interpreter (the generator needs numpy 1.x for shapely 2.0.4; see .venv-panels)
PY = os.environ.get("CARAPACE_PY") or sys.executable
BL = _os.environ.get("BLENDER", "blender")
YC = -0.0697
STAGE = os.path.join(ROOT, "out", "stage")
os.makedirs(STAGE, exist_ok=True)
sys.path.insert(0, ROOT)
from panelgen.variants import INFO

VIEWS = {
    "hero": dict(name="hero", cam=[3.9, 2.3 + YC, 1.35], target=[0, YC, 1.00], lens=60, res=[1440, 2560], tiles=[4, 5]),
    "back": dict(name="back", cam=[-4.2, 2.5 + YC, 1.45], target=[0, YC, 1.00], lens=60, res=[1440, 2560], tiles=[4, 5]),
    "torso": dict(name="torso", cam=[1.7, 0.9 + YC, 1.62], target=[0.05, YC, 1.42], lens=70, res=[2560, 1440], tiles=[5, 4]),
    "leg": dict(name="leg", cam=[1.9, 1.35, 0.78], target=[0.04, 0.0, 0.62], lens=70, res=[1440, 2560], tiles=[4, 5]),
    "hero4k": dict(name="hero4k", cam=[3.9, 2.3 + YC, 1.35], target=[0, YC, 1.00], lens=60, res=[2160, 3840], tiles=[5, 8]),
}


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(os.path.join(STAGE, "mk.log"), "a") as f:
        f.write(s + "\n")


def mk_name(tag):
    return "Mk." + tag[2:]


def set_live(tag):
    p = os.path.join(ROOT, "panelgen", "__init__.py")
    s = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8", newline="\n").write(re.sub(r'or "Mk\.\d+"', 'or "%s"' % mk_name(tag), s))


def build(tag, env):
    lf = os.path.join(ROOT, "out", "build_%s.log" % tag)
    with open(lf, "w") as f:
        subprocess.run([PY, os.path.join(ROOT, "tools", "build.py")], stdout=f, stderr=subprocess.STDOUT, env=env, cwd=ROOT)
    txt = open(lf, errors="replace").read()
    failed = re.findall(r"^(\S+)\s+FAILED: (.*)$", txt, re.M)
    return txt, failed


def stage(tag):
    d = os.path.join(STAGE, tag)
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(os.path.join(d, "assembly"))
    man = json.load(open(os.path.join(ROOT, "out", "manifest.json")))
    for name in man["parts"]:
        for suf in ("", "_lit"):
            f = os.path.join(ROOT, "out", "assembly", name + suf + ".ply")
            if os.path.exists(f):
                shutil.copy2(f, os.path.join(d, "assembly", name + suf + ".ply"))
    shutil.copy2(os.path.join(ROOT, "out", "manifest.json"), os.path.join(d, "manifest.json"))
    P = man["parts"]
    num = dict(tag=tag, name=INFO[tag]["name"], shells=len(P), mass_g=round(sum(p["mass_g"] for p in P.values())),
               mounts=sum(p["magnets"] for p in P.values()), tslot=sum(p["tslot"] for p in P.values()),
               saddles=sum(p["saddles"] for p in P.values()),
               under3=sorted(n for n, p in P.items() if p["magnets"] < 3),
               fewer_than_asked=sorted("%s %d of %d" % (n, p["magnets"], p["mounts_requested"]) for n, p in P.items()
                                       if p["magnets"] < p["mounts_requested"]),
               not_watertight=sorted(n for n, p in P.items() if not p["watertight"]),
               open_area={n: p["open_area"] for n, p in P.items() if p.get("open_area")},
               lit=sorted(n for n in P if os.path.exists(os.path.join(d, "assembly", n + "_lit.ply"))))
    json.dump(num, open(os.path.join(d, "numbers.json"), "w"), indent=1)
    return num


def stills(tag, views, samples=60):
    from PIL import Image
    out = os.path.join(ROOT, "out", "renders", tag)
    os.makedirs(out, exist_ok=True)
    d = os.path.join(STAGE, tag)
    spec = dict(out=out, manifest=os.path.join(d, "manifest.json"), assembly=os.path.join(d, "assembly"), seats=False,
                colorway=INFO[tag]["colorway"], set="garage", samples=samples, res=[1440, 2560],
                views=[VIEWS[v] for v in views], rest_s=3, gpu_resume_c=56, tile_rest_s=4, save_blend=None)
    sp = os.path.join(out, "_spec.json")
    json.dump(spec, open(sp, "w"), indent=1)
    for attempt in range(3):
        r = subprocess.run([BL, "-b", os.path.join(ROOT, "out", "scene", INFO[tag].get("base", "robot_base.blend")), "--python",
                            os.path.join(ROOT, "tools", "bl_hero.py"), "--", sp], capture_output=True, text=True)
        hot = [int(m) for m in re.findall(r"^TILE .* gpu (\d+) C", r.stdout, re.M)]
        log(tag, "render pass", attempt + 1, "exit", r.returncode, "tiles", len(hot), "hottest", max(hot) if hot else "-")
        if r.returncode == 0:
            break
        if r.returncode != 3:
            log(tag, "render error:", r.stderr[-600:].replace("\n", " | "))
        time.sleep(45)                                   # too hot, or the GL driver fell over: tiles on disk are reused
    done = []
    for jf in glob.glob(os.path.join(out, "*__tiles.json")):
        m = json.load(open(jf))
        W, H, nx, ny = m["W"], m["H"], m["nx"], m["ny"]
        full = Image.new("RGB", (W, H))
        for t in m["tiles"]:
            im = Image.open(t["file"]).convert("RGB")
            xa, xb = t["tx"] * W // nx, (t["tx"] + 1) * W // nx
            ya, yb = t["ty"] * H // ny, (t["ty"] + 1) * H // ny             # measured from the bottom, as Blender does
            left, top = xa - t["x0"], t["y1"] - yb
            full.paste(im.crop((left, top, left + (xb - xa), top + (yb - ya))), (xa, H - yb))
        full.save(m["out"])
        full.save(m["out"][:-4] + ".jpg", quality=93)
        for t in m["tiles"]:
            os.remove(t["file"])
        os.remove(jf)
        done.append(os.path.basename(m["out"]))
    return done


def main():
    args = sys.argv[1:]
    if args and args[0] == "--render":
        tag, views = args[1], args[2].split(",")
        log(tag, "more pictures:", views, "->", stills(tag, views, samples=72 if "hero4k" in views else 60))
        return
    for tag in args:
        go = os.path.join(STAGE, tag + ".go")
        if not os.path.exists(go):
            log(tag, "waiting for", go)
            while not os.path.exists(go):
                time.sleep(2)
        t0 = time.time()
        env = dict(os.environ, CARAPACE_MK=mk_name(tag))
        if INFO[tag].get("data"):                         # a version on another hardware set (Mk.14)
            env["CARAPACE_ROBOT_DATA"] = INFO[tag]["data"]
        set_live(tag)
        log(tag, INFO[tag]["name"], "build starts")
        txt, failed = build(tag, env)
        num = stage(tag)
        num["failed"] = failed
        num["build_s"] = round(time.time() - t0)
        reg = re.findall(r"^\[(\w+)\] grid=.*?lift=([\d.]+)mm.*?cut_hw=(\d+)%", txt, re.M)
        num["regions"] = {r[0]: dict(lift_mm=float(r[1]), cut_hw_pct=int(r[2])) for r in reg}
        json.dump(num, open(os.path.join(STAGE, tag, "numbers.json"), "w"), indent=1)
        log(tag, "built in %ds:" % num["build_s"], num["shells"], "shells", num["mass_g"], "g", num["mounts"], "mounts;",
            "failed:", failed or "none", "under 3 mounts:", num["under3"] or "none")
        # clearance audit of this build, before anything is frozen (about 5 minutes; added after the first four
        # versions were frozen without one and audited by hand afterwards)
        t2 = time.time()
        with open(os.path.join(STAGE, tag, "check.log"), "w") as f:
            subprocess.run([PY, os.path.join(ROOT, "tools", "check.py")], stdout=f, stderr=subprocess.STDOUT,
                           env=dict(env, CARAPACE_STAGE=os.path.join(STAGE, tag)), cwd=ROOT)
        cj = os.path.join(STAGE, tag, "clearance.json")
        if os.path.exists(cj):
            C = json.load(open(cj))
            lo = lambda k: round(min([d[k] for d in C.values() if d.get(k) is not None and d[k] == d[k]] or [float("nan")]), 1)
            num["audit"] = dict(rest_min_mm=lo("static_mm"), moving_min_mm=lo("dynamic_mm"), cross_min_mm=lo("cross_mm"))
            json.dump(num, open(os.path.join(STAGE, tag, "numbers.json"), "w"), indent=1)
        log(tag, "clearance audit in %ds:" % (time.time() - t2), num.get("audit", "FAILED, see check.log"))
        t1 = time.time()
        done = stills(tag, ["hero", "back"])
        log(tag, "pictures in %ds:" % (time.time() - t1), done)
        r = subprocess.run([PY, os.path.join(ROOT, "tools", "snapshot.py"), tag, "--no-scene", "--renders=" + tag],
                           capture_output=True, text=True, cwd=ROOT)
        dst = os.path.join(ROOT, "versions", tag)
        if os.path.isdir(dst):
            shutil.copy2(os.path.join(STAGE, tag, "numbers.json"), os.path.join(dst, "numbers.json"))
            shutil.copy2(os.path.join(ROOT, "out", "build_%s.log" % tag), os.path.join(dst, "build.log"))
            for f in ("clearance.json", "check.log"):
                if os.path.exists(os.path.join(STAGE, tag, f)):
                    shutil.copy2(os.path.join(STAGE, tag, f), os.path.join(dst, f))
        log(tag, "frozen:", (r.stdout.strip() or r.stderr.strip())[-200:], "total %ds" % (time.time() - t0))
    log("queue done")


if __name__ == "__main__":
    main()
