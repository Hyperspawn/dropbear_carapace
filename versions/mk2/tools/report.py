"""Write out/PARTS.md (parts list, masses, magnets, bed fit, clearances, coverage) from the manifest and the audits."""
import os, json

ROOT = r"H:\dropbear\dropbear_panels"
man = json.load(open(os.path.join(ROOT, "out", "manifest.json")))["parts"]


def load(name):
    p = os.path.join(ROOT, "out", name)
    return json.load(open(p)) if os.path.exists(p) else {}


cl, cov = load("clearance.json"), load("coverage.json")
BED = 256.0
MAG_G = 1.13                      # one N52 disc, 8 x 3 mm
TONE = {"A": "body", "B": "dark", "C": "accent"}

rows = []
tot_mass = tot_seat = 0.0
n_seats = race = ties = 0
short = []
for name in sorted(man):
    p = man[name]
    bb = sorted(p["bbox_mm"])
    fit = "yes" if bb[2] <= BED else ("diagonal" if bb[2] <= BED * 1.38 and bb[1] <= 150 else "NO")
    seats = [s for s in p["seats"] if s.get("file")]
    h = [s.get("height_mm", 0) for s in seats]
    c = cl.get(name, {})
    tot_mass += p["mass_g"]; n_seats += len(seats); tot_seat += sum(s.get("volume_cm3", 0) for s in seats)
    race += p.get("raceway_mm", 0); ties += p.get("tie_points", 0)
    if len(seats) < 3:
        short.append(f"{name} ({len(seats)})")
    hs = f"{min(h):.0f}-{max(h):.0f}" if seats else "-"
    rows.append(f"| {name} | {p['name']} | {TONE[p['tone']]} | {p['mass_g']:.0f} | {bb[2]:.0f} x {bb[1]:.0f} x {bb[0]:.0f} | {fit} | "
                f"{len(seats)} | {hs} | {p.get('raceway_mm', 0):.0f} | {c.get('static_mm', '-')} | {c.get('dynamic_mm', '-')} |")

mag_g = 2 * n_seats * MAG_G
out = ["# CARAPACE Mk.2 parts list\n"]
if cov:
    out.append(f"- Coverage: **{cov['body_excl_head_hands'] * 100:.0f} %** of the visible body (head and hands left out), "
               f"measured by ray casting from 36 outside viewpoints (`tools/coverage.py`). Per zone: "
               + ", ".join(f"{z} {cov[z]['coverage'] * 100:.0f} %" for z in ("torso", "arm", "hip", "thigh", "shin", "foot")) + ".")
out.append(f"- Shells: **{len(man)}**, total **{tot_mass:.0f} g** in {list(man.values())[0]['material']} at 1.0 mm skin "
           f"(about {tot_mass * 0.55:.0f} g in a foaming LW-PLA at roughly 55 % density)")
out.append(f"- MagSeats: **{n_seats}**, {tot_seat * 1.29:.0f} g if printed solid; they are towers, so roughly "
           f"{tot_seat * 1.29 * 0.35:.0f} g with two walls and 15 % infill (not sliced yet)")
out.append(f"- Magnets: **{2 * n_seats} x D8x3** N52 discs, about {mag_g:.0f} g")
lo = tot_mass + tot_seat * 1.29 * 0.35 + mag_g
out.append(f"- Whole kit on the robot: about **{lo / 1000:.1f} kg** (shells + hollow seats + magnets)")
out.append(f"- Harness raceway moulded into the shells: **{race / 1000:.2f} m**, {ties} cable-tie stations")
if short:
    out.append(f"- Shells with fewer than three magnet seats: {', '.join(short)}")
out.append("\nClearances are the smallest sampled distance (mm) to any other rigid body's hardware or any shell on another "
           "body: *rest* = standing pose, *moving* = worst case over the joint sweeps in `tools/check.py`. Sampling accuracy "
           "is about 1 mm. Size is the shell's bounding box in its print frame.\n")
out.append("| ID | Part | Tone | Mass g | Size mm | Fits 256 bed | Magnet pairs | Seat height mm | Raceway mm | Clearance rest | Clearance moving |")
out.append("|---|---|---|---|---|---|---|---|---|---|---|")
out += rows
open(os.path.join(ROOT, "out", "PARTS.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out[:9]))
print(f"{len(rows)} rows")
