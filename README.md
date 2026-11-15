# DROPBEAR / CARAPACE Mk.2

A full body shell for the Dropbear humanoid: 54 magnetic, 3D-printable shells that close the robot in the way a
production humanoid is closed, with the joints left dark between them. Every shell is generated from the robot's real
geometry (`dropbear_teleop/assets/dropbear.usd`): a closed surface is fitted round each link's hardware, cut into
printable tiles, trimmed by the swept motion of the neighbouring links and of their finished shells, stiffened with a
honeycomb on the inside, and held on by cone-seated magnet pairs whose hardware-side seats are moulded to the exact
part they sit on.

**Coverage: 78 % of the visible body** (head housing and placeholder hands left out; the blade set this replaces
measured 37 %). Numbers for the current build (masses, magnets, sizes, clearances) are in [`out/PARTS.md`](out/PARTS.md).

Mk.1 (34 small blades on a visible skeleton) is retired; its renders are kept in `out/renders/_mk1_blades` for comparison.

## Design

- **A closed body, dark joints.** Torso, upper arms, forearms, thighs, shins and feet are wrapped all the way round.
  Knees, elbows, ankles, hips and the neck stay open and read as dark joints between the shells.
- **One surface per link.** Each link gets a single smooth closed surface (a tube, or a capsule where it has to close
  over an end: shoulders, shoulder caps, hip pods, toes, heels). Shells are tiles of that surface, so neighbours on
  the same link line up exactly and meet on a 2 mm shut-line.
- **Three tones.** Body colour everywhere; a dark waist band that runs down the flanks to the hips; dark inner arm,
  rear thigh and heel.
- **What stays open on purpose.** The carry handle stands proud of the chest (the shell passes behind it). The rear
  voltage meter, buttons and kill switch sit in an open window. The collar leaves the neck linkage free.

## Parts (54 shells, 27 designs)

| Zone | Shells (each left and right) |
|---|---|
| Torso (22) | `PVF`, `PVR` pelvis front / rear; `ABF`, `ABS`, `ABR` waist front / side (runs down to the hip) / rear; `CHF`, `CHS`, `CHR` chest front / side / rear; `YKF`, `YKS`, `YKR` shoulder yoke |
| Arm (10) | `SH` shoulder cap; `UAO`, `UAI` upper arm outer / inner; `FAO`, `FAI` forearm outer / inner |
| Leg (22) | `HPF`, `HPR` hip pod; `THFU`, `THFL` thigh front upper / lower; `THRL` thigh rear; `SHFU`, `SHFL` shin front; `SHRU`, `SHRL` calf; `FT` foot (closed toe); `HL` heel cup |

The left side is designed; the right side is its mirror image about the robot's sagittal plane. Every shell fits a
256 mm bed. Shells wrap about half-way round their link so they lift off their magnets; a few wrap slightly more
(the upper thigh shell 207 degrees, the shoulder cap and foot shells a little over 180) and have to flex to come off.

## How a shell is made

1. **Surface.** The link's hardware is measured by ray casting into a height field round an axis; a smooth spline is
   fitted as a tight upper envelope, with local blisters where a part stands proud, so nothing pokes through.
2. **Motion.** Neighbouring links are swept through their joint range (the knee, ankle and elbow linkages are solved
   as closed loops). Where a neighbour passes through the surface the shell is cut back with a running gap; where an
   internal linkage moves under it the surface is raised to enclose it; where something passes outside it (the
   forearm and hand swinging past the waist and hip) the surface dips under it.
3. **Priority.** Regions are built in order (shoulder cap, torso, arm, thigh, hip pod, shin, foot). Each region is
   also trimmed round the *finished* shells of the regions before it, swept through the joint between them.
4. **Shell.** 1.0 mm skin with a rolled edge, a perimeter lip, honeycomb ribs, magnet bosses, harness raceways.

The thigh is a special case: its two bars scissor when the knee bends, so the front shells ride the front bar and the
rear shell rides the rear bar (the knee crank), both cut from the same surface.

## MagLatch mount

Each shell carries 3 or 4 bosses on its inner face (208 in total). A boss ends in a 45 degree male cone with a disc
magnet recessed 0.1 mm. Its partner is a **MagSeat**: a printed tower with the matching female cone and a second
magnet, whose underside is a moulded negative of the hardware beneath it, so it keys onto that exact spot.

- Magnets: N52 discs, D8 x 3 mm, 416 in total. One in the boss, one in the seat, opposite poles facing. Press in and
  bond with CA or epoxy: the magnets pull *out* of their pockets on removal, so do not rely on press fit alone.
- Shear is taken by the cones; the magnets only hold the cones shut. Air gap between magnets is about 0.3 mm.
- Fixing a seat: adhesive on the conformal base (VHB or CA/epoxy), plus a cable tie through the waist groove on taller
  seats. The 3.2 mm centre bore takes an optional M3 screw into printed parts and lets a magnet be pushed back out.
- Seats are per-site parts: `out/print/magseats/<shell>_seat<N>.stl` belongs to boss N of that shell. Because the
  shells stand off the hardware, many seats are tall (up to 56 mm): print them with two walls and light infill.

## Wire harness

- **Raceways** (twin rails for a 9 mm bundle, a tie-down window every ~42 mm) are moulded into the inner face of the
  rear torso shells either side of the spine (`PVR`, `ABR`, `CHR`), the outer upper arm, the front of the thigh and
  the back of the calf: 2.25 m and 46 tie stations in total. Rails are trimmed where the hardware underneath is close.
- Shells stop short of every joint, leaving the service loop at the joint free.

## Printing

- Material: PLA-CF or PETG (masses in `PARTS.md` assume PLA-CF, 1.29 g/cm3). A foaming LW-PLA would roughly halve
  the shell mass; ASA for heat or sunlight.
- 0.4 mm nozzle, 0.2 mm layers. The skin is 1.0 mm (two to three perimeters); infill only matters in bosses and the
  edge lip.
- STLs in `out/print/panels` are in millimetres in a per-part frame: X around the limb, Y along it, Z out of the
  outer face. Stand a shell on a long edge or print inner-face-up on tree supports; keep supports off the outer face.
- MagSeats print base-down as exported (Z is the mount axis), no supports.

## Files

```
panelgen/            generator (kinematics, hardware probing, surface fit, implicit shell builder, MagSeats)
panelgen/design.py   regions: axis, hardware, joint sweeps, build order
panelgen/panels.py   the shell set: outlines in (degrees round the link, mm along it), raceways, vents
tools/build.py       rebuild everything (`--draft` for a fast look, or ids such as "^SH" for a subset)
tools/coverage.py    how much of the visible robot is shell (36 outside viewpoints)
tools/check.py       clearance audit at rest and through joint motion;  tools/limbgap.py  limb-to-limb gaps
tools/make_maps.py   unwrapped maps of a region (surface, cuts);  tools/study.py  fast views
tools/make_lod.py + tools/hero.py   Cycles renders (render-weight shells, thermally throttled)
out/print/           STLs to print          out/assembly/   meshes in robot coordinates
out/scene/           Blender scene          out/renders/    images
out/PARTS.md         parts list             out/clearance.json, out/coverage.json   audit data
```

Rebuild: `.venv\Scripts\python tools\build.py`, then `tools\coverage.py`, `tools\check.py`, `tools\report.py`,
`tools\make_lod.py`, `tools\hero.py bone`. A subset rebuild also needs the regions after it in the build order.

## What this is validated against, and what it is not

- **Fit is to the CAD in the USD (plant 45586414), not to the physical robot.** Nothing here has been printed or
  test-fitted. Print one shell with its seats first (a forearm shell is the cheapest) before committing filament.
- **The installed actuators differ from the CAD** at hip pitch and knee (CEM-60 fitted, X10-S2 modelled) and the
  hip-roll motor is not installed. The hip pods, thigh shells and pelvis shells sit round those motors: re-run the
  build against updated geometry before printing them.
- **Clearances (CAD, point-sampled to about 1 mm).** Every shell keeps at least 2.4 mm to hardware at rest and at
  least 3.2 mm to everything else while any *single* limb is swept through its range (knee, ankle, hip, elbow, wrist,
  shoulder; poses the bare robot cannot reach are skipped). Cable slack, backlash, frame flex and print tolerance
  are not modelled.
- **A shelled robot has less room between limbs than a bare one.** Standing gaps, bare / shelled: thigh to thigh
  69 / 28 mm, shin to shin 44 / 14 mm, foot to foot 67 / 34 mm (the hip motors already sit 13 mm apart). Leg to
  hanging hand and forearm: 41 / 9 mm. The audit holds the other limbs at rest, and in that test the shells of the
  two legs meet in some hip poses with the legs adducted and scissored, and the hip pod and upper thigh shell reach
  the hanging placeholder hand in some hip abduction poses. The bare robot clears those poses; the shelled one needs
  the limits tightened or the arm moved first.
- **Arm adduction.** The flank shells are cut for the arm swinging and lifting, but not for the arm adducted past
  vertical (the joint's last 10 degrees inward) while it hangs below 45 degrees of flexion.
- **Heat.** The shells enclose the torso electronics and most actuators. There are vent slots at the upper back and
  the waist sides only, and no thermal analysis has been done. Run instrumented before trusting long sessions.
- **Mass.** About 3.2 kg of shells in PLA-CF, plus about 0.5 kg of seats (hollow) and 0.5 kg of magnets: roughly
  4.2 kg, of which about 0.34 kg of shell sits on each shin and 0.08 kg on each foot. None of this is in the
  simulation plant yet, so walking policies trained on the bare robot have not seen it.
- **Hands** in the USD are servo placeholders, so there is no hand or wrist shell; the head keeps its own housing.
- The CAD's old thigh and calf pods (`flank*`, `calf_skin*`, `calf_cover*`, 18 parts) are replaced by this set
  (confirmed 2026-11-15) and come off the robot before fitting.
- The right side is a mirror of the left. Torso shells are fitted to the larger of the left and right hardware, so
  they clear both; limb shells assume the right limb is a mirror of the left (the audit checks both sides).
- Removal paths were not checked: whether each shell can be pulled off past the hardware and its neighbours is
  judged from its wrap angle only.
- Magnet holding force and seat adhesion are untested. Add a lanyard on the leg shells for the first walks.
