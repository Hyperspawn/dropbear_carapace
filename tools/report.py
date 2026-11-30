"""Write out/PARTS.md (parts list, masses, mounts, bed fit, clearances, coverage) and out/MOUNTS.md (where every
magnet nut goes on the frame) from the manifest and the audits."""
import os as _os  # noqa: E402
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # this repository
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process
import os, sys, json

ROOT = _ROOT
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

def saddle_screw(h):
    """Screw that holds a magnet on a saddle h mm tall.  The pilot hole is min(h - 0.8, 7) mm deep (panelgen/mounts.py)
    and the 3 mm magnet takes 3 mm of the screw, so M3 x 8 needs 5.8 mm of saddle and M3 x 6 needs 3.8 mm."""
    return "M3 x 8" if h >= 5.8 else ("M3 x 6" if h >= 3.8 else "no screw fits")


rows, mrows = [], []
n_s8 = n_s6 = 0
no_screw = []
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
            scr = saddle_screw(s.get("height_mm", 0))
            n_s8 += scr == "M3 x 8"; n_s6 += scr == "M3 x 6"
            if scr == "no screw fits":
                no_screw.append(f"{name} mount {k + 1} ({s.get('height_mm', 0):.1f} mm)")
            mrows.append(f"| {name} | {k + 1} | saddle | `{s.get('file', '(draft)')}.stl` | glued where it keys onto the hardware, {s.get('height_mm', 0):.1f} mm tall, magnet screw: {scr} | {s.get('standoff_mm', 0):.0f} |")

n_m = n_t + n_s
hw_g = n_m * (MAG_G + DISC_G) + n_t * TNUT_G + n_s * 0.5
out = [f"# CARAPACE {VERSION} parts list\n"]
if cov:
    out.append(f"- Coverage: **{cov['body_excl_head_hands'] * 100:.0f} %** of the visible body with head and hands left out "
               f"(the figure comparable with Mk.7's 60 %, Mk.6's 56 %, Mk.5's 53 %, Mk.4's 57 %, Mk.3's 66 %, Mk.2's 78 % and Mk.1's 37 %). "
               f"From Mk.8 the hands are real hands and carry no shell. Ray casting from 36 outside viewpoints (`tools/coverage.py`). Per zone: "
               + ", ".join(f"{z} {cov[z]['coverage'] * 100:.0f} %" for z in ("torso", "pelvis", "arm", "hip", "thigh", "shin", "foot")) + ".")
out.append(f"- Shells: **{len(man)}**, total **{tot_mass:.0f} g** in {list(man.values())[0]['material']} at 1.0 mm skin "
           f"(about {tot_mass * 0.55:.0f} g in a foaming LW-PLA at roughly 55 % density)")
out.append(f"- Mounts: **{n_m}** in all. **{n_t}** sit on the frame's T-slots (nothing printed: a magnet on a T-nut). "
           f"**{n_s}** sit on printed saddles where there is no extrusion under the shell ({tot_saddle * 1.29:.0f} g of saddles printed solid).")
out.append(f"- Hardware: {n_m} countersunk ring magnets 12 x 3 mm (M3), {n_m} steel discs 12 x 1 mm, {n_t} M3 T-nuts for 2020 "
           f"extrusion with M3 x 6 countersunk screws, {n_s8} M3 x 8 and {n_s6} M3 x 6 thread-forming screws for the saddles: about {hw_g:.0f} g")
if no_screw:
    out.append(f"- **{len(no_screw)} saddles are under 3.8 mm tall and take no screw**: bond the magnet to them or move the mount: " + ", ".join(no_screw))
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

# ---------------------------------------------------------------------------------------------- out/ASSEMBLY.md
SPARE = 1.1
G_TEST = 10.0          # design target: a shell must stay on under ten times its own weight, pulling straight off
ORDER = [("Torso core", ["FL", "RL"]), ("Torso plates", ["AB", "CH", "LB", "BK", "BU"]), ("Belt", ["PF", "PB"]),
         ("Hips", ["HP"]), ("Thighs", ["TR", "TF"]), ("Shins", ["SR", "SFU", "SFL"]), ("Feet", ["FT"]),
         ("Shoulders", ["SH"]), ("Upper arms", ["UA", "UI"]), ("Forearms", ["FA", "FI"])]
have_fit = os.path.isdir(os.path.join(ROOT, "out", "fit"))
a = [f"# CARAPACE {VERSION}: fitting the shells\n",
     "Nothing here has been printed or fitted yet. This is the intended procedure for the first fit; expect to adjust it.\n",
     "## 1. Buy\n",
     "| Item | Needed | Order (10 % spare) |", "|---|---|---|",
     f"| Countersunk ring magnet, 12 mm diameter x 3 mm, M3 countersink, N42 | {n_m} | {int(n_m * SPARE + 0.99)} |",
     f"| Steel disc, 12 mm diameter x 1 mm (mild steel, not stainless) | {n_m} | {int(n_m * SPARE + 0.99)} |",
     f"| M3 T-nut for 20 x 20 extrusion (slot 6) | {n_t} | {int(n_t * SPARE + 0.99)} |",
     f"| M3 x 6 countersunk screw (magnet to T-nut) | {n_t} | {int(n_t * SPARE + 0.99)} |",
     f"| M3 x 8 countersunk thread-forming screw for plastic (magnet to a saddle 5.8 mm or taller) | {n_s8} | {int(n_s8 * SPARE + 0.99)} |",
     f"| M3 x 6 countersunk thread-forming screw for plastic (magnet to a saddle 3.8 to 5.8 mm tall) | {n_s6} | {int(n_s6 * SPARE + 0.99)} |",
     "| Cyanoacrylate gel (discs into cups) | 1 tube | |",
     "| Adhesive for the saddles: 5-minute epoxy on printed and aluminium parts; thin double-sided tape (0.25 mm or less) on motor housings you may want to clean off later | | |",
     "",
     "The magnet and disc are catalogue sizes. Check the countersink of the magnets you buy takes an M3 countersunk head flush: "
     "a proud screw head stops the disc from seating on the magnet.\n",
     "## 2. Print the coupon first\n",
     "`out/print/test/mount_coupon.stl` (`tools/coupon.py`) is a strip of shell skin with three bosses, bores 12.2 / 12.4 / 12.6 mm; "
     "the clipped corner marks the 12.2 end. The shells use 12.4.\n",
     "1. Print it in the material you will use, skin on the bed.",
     "2. Glue a disc into the floor of each cup. It must sit flat, 2 mm below the rim.",
     "3. Screw a magnet to a T-nut on any extrusion and drop each cup over it. The right bore goes on without force and does not rattle.",
     "4. If that is not the 12.4 one, set `CUP_R` in `panelgen/mounts.py` to half the bore that fits and rebuild before printing shells.",
     "5. Pull the coupon straight off with a luggage scale. Write the force down: section 6 uses it.\n",
     "## 3. Print\n",
     "Shells: `out/print/panels`, one STL each, already turned to the print orientation; supports off the outer face. "
     "Saddles: `out/print/saddles`, flat side down, no supports, 100 % infill. Print one shell and its saddles, fit it "
     "(sections 4 and 5), and only then print the rest. Start with `SFU` (small, three frame mounts on the shin extrusion), then `FA` "
     "(forearm cuff, three saddles) to try the saddle method.\n",
     "## 4. Prepare each shell\n",
     "1. Glue a steel disc into every cup. Press it home on a flat tool so it sits square.",
     "2. Frame mounts (T-slot rows in `out/MOUNTS.md`): put a magnet on a T-nut in the listed slot at the listed distance, screw loose.",
     "3. Saddle mounts: screw a magnet onto each saddle of this shell with the screw `out/MOUNTS.md` lists for it (M3 x 8 or M3 x 6 by the "
     "saddle's height; the pilot hole is 2.5 mm; a saddle under 3.8 mm takes no screw: bond the magnet). The saddle file name gives the "
     "shell and the mount number, for example `TR-L_seat3`"
     + (f"; `out/fit/<shell>.png` shows where each numbered saddle sits on the robot.\n" if have_fit else ".\n"),
     "## 5. Fit: the shell is the jig\n",
     "1. Snap every saddle of the shell, magnet first, into its cup on the shell. Its moulded underside now faces the robot.",
     "2. Put adhesive on the saddle undersides.",
     "3. Offer the shell up to the robot. Where it has frame mounts, let those magnets find their cups first: they locate the shell. "
     "Where it has only saddles, each underside is a negative of the part below and settles into one position: rock the shell until all of them seat.",
     "4. Hold until the adhesive grabs, then leave the shell in place for the full cure.",
     "5. Lift the shell off, tighten the T-nut screws, snap it back on.\n",
     "Order on the robot (inner layers first), and the reverse to strip it:\n"]
for title, ids in ORDER:
    present = [i for i in ids if any(n == i or n.startswith(i + "-") for n in man)]
    if present:
        a.append(f"- **{title}:** " + ", ".join(f"`{i}`" for i in present))
a += ["", "## 6. Hold test\n",
      f"Design target: every shell stays on when pulled straight off with {G_TEST:.0f} times its own weight. That is a target chosen "
      "here, not a measured load from the robot. Hang the test weight from the fitted shell with tape and string; if it comes off, "
      "add a mount or use a stronger magnet grade before walking the robot.\n",
      "| Shell | Mass g | Mounts | Test weight g | Needed per mount N |", "|---|---|---|---|---|"]
worst = 0.0
for name in sorted(man):
    p = man[name]
    n = len([s for s in p["seats"] if s.get("kind") == "tslot" or (s.get("kind") == "saddle" and s.get("ok"))])
    need = p["mass_g"] / 1000 * 9.81 * G_TEST / max(1, n)
    worst = max(worst, need)
    a.append(f"| {name} | {p['mass_g']:.0f} | {n} | {p['mass_g'] * G_TEST:.0f} | {need:.1f} |")
a += ["", f"The most loaded mount needs {worst:.1f} N ({worst / 9.81 * 1000:.0f} g-force). Compare that with the pull you measured on the coupon in section 2.\n",
      "## 7. Before the robot moves\n",
      "- The carry handle is gone: lift the robot by its frame, never by a shell.",
      "- Turn the head through its full travel by hand and watch the top edges of the chest and upper back plates: that travel is not in the clearance audit.",
      "- Move each arm and leg through its range slowly once with the shells on.",
      "- For the first walks, tie each leg shell to the frame with a short lanyard through a rib.",
      "- The hip and knee motors on the real robot differ from this CAD: check `HP`, `TF`, `TR`, `PF`, `PB` against the hardware before gluing their saddles."]
open(os.path.join(ROOT, "out", "ASSEMBLY.md"), "w", encoding="utf-8").write("\n".join(a) + "\n")
print("ASSEMBLY.md written")
