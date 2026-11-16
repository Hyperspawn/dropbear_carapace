"""Write out/PARTS.md (parts list, masses, mounts, bed fit, clearances, coverage) and out/MOUNTS.md (where every
magnet nut goes on the frame) from the manifest and the audits."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import os, sys, json

ROOT = r"H:\dropbear\dropbear_panels"
sys.path.insert(0, ROOT)
from panelgen import VERSION
man = json.load(open(os.path.join(ROOT, "out", "manifest.json")))["parts"]


def load(name):
    p = os.path.join(ROOT, "out", name)
    return json.load(open(p)) if os.path.exists(p) else {}


cl, cov = load("clearance.json"), load("coverage.json")
BED = 256.0
MAG_G = 2.4                       # one countersunk N42 ring magnet, 12 x 3 mm
DISC_G = 0.9                      # one steel strike disc, 12 x 1 mm
TNUT_G = 1.6                      # M3 T-nut + M3 x 6 countersunk screw
TONE = {"A": "body", "B": "dark", "C": "accent"}

rows, mrows = [], []
tot_mass = tot_saddle = 0.0
n_t = n_s = race = ties = 0
short = []
for name in sorted(man):
    p = man[name]
    bb = sorted(p["bbox_mm"])
    fit = "yes" if bb[2] <= BED else "NO"
    ts = [s for s in p["seats"] if s.get("kind") == "tslot"]
    sd = [s for s in p["seats"] if s.get("kind") == "saddle" and s.get("ok")]
    c = cl.get(name, {})
    tot_mass += p["mass_g"]; n_t += len(ts); n_s += len(sd); tot_saddle += sum(s.get("volume_cm3", 0) for s in sd)
    race += p.get("raceway_mm", 0); ties += p.get("tie_points", 0)
    if len(ts) + len(sd) < 3:
        short.append(f"{name} ({len(ts) + len(sd)})")
    so = [s["standoff_mm"] for s in ts + sd if "standoff_mm" in s]
    hs = f"{min(so):.0f}-{max(so):.0f}" if so else "-"
    rows.append(f"| {name} | {p['name']} | {TONE[p['tone']]} | {p['mass_g']:.0f} | {bb[2]:.0f} x {bb[1]:.0f} x {bb[0]:.0f} | {fit} | "
                f"{len(ts)} | {len(sd)} | {hs} | {p.get('raceway_mm', 0):.0f} | {c.get('static_mm', '-')} | {c.get('dynamic_mm', '-')} |")
    for k, s in enumerate(p["seats"]):
        if s.get("kind") == "tslot":
            mrows.append(f"| {name} | {k + 1} | T-slot | `{s['strut']}` | {s['along_mm']:.0f} mm from the strut's end, face {s['face'] + 1} | {s['standoff_mm']:.0f} |")
        elif s.get("ok"):
            mrows.append(f"| {name} | {k + 1} | saddle | `{s.get('file', '(draft)')}.stl` | glued where it keys onto the hardware, {s.get('height_mm', 0):.0f} mm tall | {s.get('standoff_mm', 0):.0f} |")

n_m = n_t + n_s
hw_g = n_m * (MAG_G + DISC_G) + n_t * TNUT_G + n_s * 0.5
out = [f"# CARAPACE {VERSION} parts list\n"]
if cov:
    out.append(f"- Coverage: **{cov['body_excl_head_hands'] * 100:.0f} %** of the visible body with head and servo forearms left out "
               f"(the figure comparable with Mk.6's 56 %, Mk.5's 53 %, Mk.4's 57 %, Mk.3's 66 %, Mk.2's 78 % and Mk.1's 37 %); **{cov.get('body_with_servo_forearms', 0) * 100:.0f} %** with the "
               f"servo forearms counted, which this set now covers. Ray casting from 36 outside viewpoints (`tools/coverage.py`). Per zone: "
               + ", ".join(f"{z} {cov[z]['coverage'] * 100:.0f} %" for z in ("torso", "pelvis", "arm", "hand", "hip", "thigh", "shin", "foot")) + ".")
out.append(f"- Shells: **{len(man)}**, total **{tot_mass:.0f} g** in {list(man.values())[0]['material']} at 1.0 mm skin "
           f"(about {tot_mass * 0.55:.0f} g in a foaming LW-PLA at roughly 55 % density)")
out.append(f"- Mounts: **{n_m}** in all. **{n_t}** sit on the frame's T-slots (nothing printed: a magnet on a T-nut). "
           f"**{n_s}** sit on printed saddles where there is no extrusion under the shell ({tot_saddle * 1.29:.0f} g of saddles printed solid).")
out.append(f"- Hardware: {n_m} countersunk ring magnets 12 x 3 mm (M3), {n_m} steel discs 12 x 1 mm, {n_t} M3 T-nuts for 2020 "
           f"extrusion with M3 x 6 countersunk screws, {n_s} M3 x 8 thread-forming screws: about {hw_g:.0f} g")
lo = tot_mass + tot_saddle * 1.29 + hw_g
out.append(f"- Whole kit on the robot: about **{lo / 1000:.2f} kg**")
out.append(f"- Harness raceway moulded into the shells: **{race / 1000:.2f} m**, {ties} cable-tie stations")
if short:
    out.append(f"- Shells with fewer than three mounts: {', '.join(short)}")
out.append("\nClearances are the smallest sampled distance (mm) to the robot's hardware or to a shell on another body: *rest* = "
           "standing pose, *moving* = worst case over the single-limb joint sweeps in `tools/check.py`. Sampling accuracy is about "
           "1 mm. The mount bosses are left out of the rest figure against the body they sit on (they reach down to the frame by "
           "design). Size is the shell's bounding box in its print frame. Standoff is the distance from the frame face (or saddle "
           "top) to the shell's outer surface.\n")
out.append("| ID | Part | Tone | Mass g | Size mm | Fits 256 bed | T-slot mounts | Saddle mounts | Standoff mm | Raceway mm | Clearance rest | Clearance moving |")
out.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
out += rows
open(os.path.join(ROOT, "out", "PARTS.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
mo = [f"# CARAPACE {VERSION} mount map\n",
      "Left-side and centre shells are listed with the strut names of the CAD; a right-side shell (-R) uses the mirrored strut.",
      "Positions are measured along the slot from the end of the strut; they only need to be within a few millimetres, because",
      "the magnet nut slides in the slot: put the shell on, let each magnet find its cup, then tighten the screw.\n",
      "| Shell | Mount | Kind | Strut / saddle | Where | Standoff mm |", "|---|---|---|---|---|---|"] + mrows
open(os.path.join(ROOT, "out", "MOUNTS.md"), "w", encoding="utf-8").write("\n".join(mo) + "\n")
print("\n".join(out[:9]))
print(f"{len(rows)} rows, {len(mrows)} mounts")
