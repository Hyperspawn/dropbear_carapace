"""Re-render the teaser animation scenes with the CARAPACE shells on the robot.

usage: python tools/teaser.py                 render every shot (skips frames already on disk), then encode
       python tools/teaser.py <shot regex>    only matching shots
       python tools/teaser.py --test <shot>   one frame of one shot, to check framing and time per frame
       python tools/teaser.py --encode        only encode what is on disk
options: --colorway bone|obsidian   --tag NAME (render into out/teaser_NAME, keeps versions apart)
         --step N (default 2: every second frame, held for two; 1 = every frame)   --res WxH (default 1280x720)
         --samples N (default 6)
Thermal guard: a frame starts only at or below 54 C on the GPU, and a frame that ends at 68 C or more stops the whole run.
Shadows and screen-space GI are off ("light" mode): with them each frame was a 77 W GPU burst and the laptop cut out twice.

Source scenes are opened read-only from the teaser folder and never saved.  Each shot gets the shells parented to
the rig (tools/bl_bind_rig.py), a draft Eevee render with the scene's own camera and frame range, and an mp4.
Output: out/teaser/<shot>/f####.jpg, out/teaser/<shot>.mp4 and out/teaser/Dropbear_Carapace_teaser_footage.mp4.
This is a draft-quality render (Eevee, no shadows, no GI, no ray tracing, no motion blur) of scenes that were lit for Cycles.
"""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os, sys, re, json, subprocess, time, glob

ROOT = _ROOT
SRC = _os.environ.get("DROPBEAR_TEASER_SRC", _os.path.join(_ROOT, "..", "dropbear_blender", "teaser"))
BL = _os.environ.get("BLENDER", "blender")      # the scenes were saved with 5.2
OUT = os.path.join(ROOT, "out", "teaser")
PLANTS = ["Obj_IXzb", "Obj_w3UP", "Obj_wZed"]          # kitchen plants that stand between the camera and the robot
SHOTS = [
    ("01_kitchen_walk_in", r"Kitchen\WalkIn.blend", "cam-01", 1, 120, []),
    ("02_kitchen_pickup", r"Kitchen\PickupOrange.blend", "cam-02", 0, 84, PLANTS),
    ("03_kitchen_put_down", r"Kitchen\PutDownOrange.blend", "cam-04", 18, 44, PLANTS),
    ("04_kitchen_walk_out", r"Kitchen\WalkOut.blend", "cam-03", 1, 60, []),
    ("05_living_room", r"LivingRoom\LivingRoom.blend", "Camera-02", 80, 150, []),
    ("06_living_room_idle", r"LivingRoom\LivingRoom-shot-03.blend", "Camera-03", 150, 220, []),
    ("07_home_cleaner", r"HomeCleaner\HomeCleaner.blend", "Camera-01", 1, 150, []),
    ("08_factory_1", r"Factory\Factory-cam-01.blend", "Camera-01", 1, 148, []),
    ("09_factory_2", r"Factory\Factory-cam-02.blend", "Camera-02", 1, 148, []),
    ("10_factory_3", r"Factory\Factory-cam-03.blend", "Camera-03", 1, 140, []),
    ("11_factory_4", r"Factory\Factory-cam-04.blend", "Camera-04", 1, 36, []),
    ("12_loader", r"manufacturing\manufacturing-sce-01.blend", "Camera-02", 1, 72, []),
    ("13_hospital_1", r"Hospital\Healthcare-sce-01.blend", "Camera-01", 1, 150, []),
    ("14_hospital_2", r"Hospital\Healthcare-sce-02.blend", "Camera-03", 200, 300, []),
    ("15_functions_1", r"Functions\functions.blend", "cam-01", 1, 71, []),
    ("16_functions_2", r"Functions\functions.blend", "cam-02-(72-160)", 72, 160, []),
    ("17_functions_3", r"Functions\functions.blend", "cam-03-(160-336)", 160, 336, []),
    ("18_functions_4", r"Functions\functions.blend", "cam-04-(400-516)", 400, 516, []),
    ("19_functions_5", r"Functions\functions.blend", "cam-05-(520-630)", 520, 630, []),
    ("20_functions_6", r"Functions\functions.blend", "cam-06-(520-630)", 520, 630, []),
]
args = sys.argv[1:]
opt = lambda k, d: args[args.index(k) + 1] if k in args else d
step = int(opt("--step", 2))
res = [int(x) for x in opt("--res", "1280x720").split("x")]
SAMPLES = int(opt("--samples", 6))      # 16 made 8 s frames in the heavy kitchen set and took the GPU to 79 C
test = "--test" in args
only = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in ("--step", "--res", "--samples", "--colorway", "--tag"))]
CW = opt("--colorway", "bone")           # bone (white plates) or obsidian (black plates)
TAG = opt("--tag", "")                   # --tag hd_obsidian renders into out/teaser_hd_obsidian (a separate version of the film)
if TAG:
    OUT = os.path.join(ROOT, "out", "teaser_" + TAG)
os.makedirs(OUT, exist_ok=True)


def cool(target, least):
    """Wait at least `least` seconds and until the GPU is at or below `target` C."""
    time.sleep(least)
    for _ in range(200):
        try:
            t = float(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                                     capture_output=True, text=True, timeout=20).stdout.strip().splitlines()[0].split(",")[0])
        except Exception:
            # no reading is not "cool": stop instead of rendering blind (nvidia-smi 621 prints decimals, found 2026-11-19)
            raise SystemExit("GPU temperature unreadable: stopping")
        if t <= target:
            return
        time.sleep(5)


def spec_for(sid, cam, f0, f1, hide, frames=None):
    d = os.path.join(OUT, sid if not test else "_test")
    return dict(manifest=os.path.join(ROOT, "out", "manifest.json"), shells=os.path.join(ROOT, "out", "assembly_anim"),
                fit=os.path.join(ROOT, "data", "rig_fit.json"), colorway=CW,
                render=dict(out=d, frames=frames or [f0, f1], step=step if not frames else 1, camera=cam, res=res, engine="BLENDER_EEVEE",
                            samples=SAMPLES, light=True, pause=1.0, rest=15, gpu_start_c=54, gpu_stop_c=68, hide=hide, threads=6))


def encode(sid):
    d = os.path.join(OUT, sid)
    fr = sorted(glob.glob(os.path.join(d, "f*.jpg")))
    if not fr:
        return None
    nums = [int(os.path.basename(f)[1:-4]) for f in fr]
    lst = os.path.join(d, "frames.txt")
    with open(lst, "w") as fh:
        for i, f in enumerate(fr):
            hold = (nums[i + 1] - nums[i]) if i + 1 < len(fr) else (nums[i] - nums[i - 1] if i else 1)
            fh.write("file '%s'\nduration %.5f\n" % (f.replace("\\", "/"), max(1, hold) / 24.0))
        fh.write("file '%s'\n" % fr[-1].replace("\\", "/"))
    mp4 = os.path.join(OUT, sid + ".mp4")
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=24,scale=%d:%d:flags=lanczos,format=yuv420p" % tuple(res),
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium", mp4], capture_output=True, text=True)
    if r.returncode:
        print("ffmpeg failed", sid, r.stderr[-400:])
        return None
    return mp4


if "--encode" not in args:
    for sid, rel, cam, f0, f1, hide in SHOTS:
        if only and not any(re.search(o, sid) for o in only):
            continue
        frames = [(f0 + f1) // 2, (f0 + f1) // 2] if test else None
        sp = os.path.join(OUT, "_spec_%s.json" % sid)
        json.dump(spec_for(sid, cam, f0, f1, hide, frames), open(sp, "w"), indent=1)
        t0 = time.time()
        log = os.path.join(OUT, "_log_%s.txt" % sid)
        want = 1 if test else len(range(f0, f1 + 1, step))
        d = os.path.join(OUT, sid if not test else "_test")
        fell_back = False
        for attempt in range(5):             # the NVIDIA GL driver crashes now and then in background renders: resume
            have = len(glob.glob(os.path.join(d, "f*.jpg")))
            if not test and have >= want:
                break
            with open(log, "a" if attempt else "w", encoding="utf-8", errors="replace") as fh:
                p = subprocess.run([BL, "--background", "--factory-startup", "--disable-autoexec", "--threads", "6", os.path.join(SRC, rel),
                                    "--python", os.path.join(ROOT, "tools", "bl_bind_rig.py"), "--", sp], stdout=fh, stderr=subprocess.STDOUT,
                                   creationflags=0x00004000)          # below-normal priority
            if p.returncode == 3:                # the renderer stopped itself: the GPU got too hot on one frame
                if res[0] > 1280 and not fell_back:
                    # this shot is too heavy at the asked resolution: set its frames aside, cool, redo it at 1280 x 720
                    fell_back = True
                    os.makedirs(os.path.join(OUT, "_old"), exist_ok=True)
                    if os.path.isdir(d):
                        os.replace(d, os.path.join(OUT, "_old", "%s_%dp_%d" % (sid, res[1], int(time.time()))))
                    spec = spec_for(sid, cam, f0, f1, hide, frames); spec["render"]["res"] = [1280, 720]
                    json.dump(spec, open(sp, "w"), indent=1)
                    print("%s: too heavy at %dx%d, redoing it at 1280x720" % (sid, res[0], res[1]), flush=True)
                    cool(50, 90)
                    continue
                print("%s: stopped by the temperature guard. Nothing further was started." % sid, flush=True)
                sys.exit(3)
            if test or p.returncode == 0:
                break
            time.sleep(30)
        n = len(glob.glob(os.path.join(d, "f*.jpg")))
        print("%s: %d of %d frames on disk, %.0f s, %d attempt(s)" % (sid, n, want, time.time() - t0, attempt + 1), flush=True)
        if test:
            break
        cool(52, 60)                         # let the machine cool between shots
if not test:
    done = []
    for sid, *_ in SHOTS:
        if only and not any(re.search(o, sid) for o in only):
            m = os.path.join(OUT, sid + ".mp4")
            if os.path.exists(m):
                done.append(m)
            continue
        m = encode(sid)
        if m:
            done.append(m)
    if done:
        lst = os.path.join(OUT, "reel.txt")
        open(lst, "w").write("".join("file '%s'\n" % m.replace("\\", "/") for m in done))
        reel = os.path.join(OUT, "Dropbear_Carapace_teaser_footage%s.mp4" % ("_" + TAG if TAG else ""))
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", reel], capture_output=True, text=True)
        print("reel:", reel if r.returncode == 0 else r.stderr[-300:], "(%d shots)" % len(done))
