# DROPBEAR / CARAPACE Mk.3

A body shell for the Dropbear humanoid, designed on top of its structure: 34 magnetic, 3D-printable shells made of
flat, taut facets that sit a few millimetres off the frame, held by magnets screwed into the T-slots of the robot's
own 20 x 20 extrusions. Every shell is generated from the robot's real geometry (`dropbear_teleop/assets/dropbear.usd`).

Numbers for the current build (coverage, masses, sizes, clearances) are in [`out/PARTS.md`](out/PARTS.md); where every
magnet goes on the frame is in [`out/MOUNTS.md`](out/MOUNTS.md).

Earlier sets are retired and kept for comparison: Mk.1 (34 small blades, renders in `out/renders/_mk1_blades`) and Mk.2
(54 inflated wrap shells on tall glued towers, generator and renders in `_mk2/` and `out/renders/_mk2_wrap`).

## What changed from Mk.2

- **Flat faces instead of balloons.** Each link's surface is a handful of planes, each parallel to a face of that link's
  structure (an extrusion face, a motor face) and pushed out only until it clears the hardware it encloses, with the
  edges between them blended to a small radius. No fitted free-form envelope, so no bulges: the rear of the pelvis is a
  flat plate, the thigh is a flat front that tapers from hip to knee, the torso is a keeled wedge.
- **Mechanism stays outside.** The ankle tie rods, the calf motor cranks and their encoders, the elbow linkage and the
  knee linkage are not wrapped. The shin is a slim keel on the extrusion with a pod round the two calf motors; the rods
  run outside it.
- **Mounted on the structure.** Wherever a shell passes over an extrusion it is held by a magnet nut in that
  extrusion's slot (see below). Short printed saddles remain only where there is no extrusion under the shell (motor
  stacks: arm, shoulder, hip, calf, flank). The counts of each are in `out/PARTS.md`.
- **Fewer parts.** 34 shells instead of 54, with seams on facet edges.
- **Tight seams.** 1.2 mm shut-lines instead of 2 mm.

## Parts (34 shells, 18 designs)

| Zone | Shells |
|---|---|
| Torso (10) | `CHU` chest (wraps over the shoulder line to the collar), `CHL` abdomen, `FL` flank (dark, vented), `BKU` upper back (wraps over to the collar, vented), `BKL` lower back: each left and right |
| Belt (2) | `PF` front plate, `PB` rear plate over the two rear hip motors (single centre parts, dark) |
| Arm (8) | `SH` shoulder, `UA` upper arm, `FA` forearm cuff, `GA` gauntlet over the servo forearm (dark): each left and right |
| Leg (14) | `HP` hip cap, `TF` thigh front and outboard, `TR` thigh rear (dark), `SFU` / `SFL` greave upper / lower, `SR` calf (dark), `FT` toe: each left and right |

The left side is designed; the right side is its mirror image about the robot's sagittal plane. Every shell fits a
256 mm cube; the print frame of each STL is already turned to the orientation with the smallest longest side (the
shells that wrap over an edge, `CHU` and `BKU`, only fit that way). If the bed is larger, `SFU` + `SFL` can be one part.

## MagNut mount

The frame is 20 x 20 T-slot extrusion, so the shells hang straight off it.

- **On the frame:** a countersunk ring magnet (12 mm diameter x 3 mm) screwed to an M3 T-nut in the slot with an
  M3 x 6 countersunk screw. Nothing is printed and nothing is glued to the robot.
- **In the shell:** a low round boss whose tip is a cup that drops 2 mm over the magnet, with a steel disc
  (12 x 1 mm) glued in its floor. The magnet clamps the disc; the cup takes the shear.
- **Fitting:** leave the screws loose, put the shell on, let each magnet slide along its slot into its cup, lift the
  shell off and tighten. `out/MOUNTS.md` gives the strut and the distance along it for every mount; it only has to be
  within a few millimetres.
- The stack is 4 mm tall, so a shell can sit as close as 5 mm to the frame.
- **Saddles:** where a shell has no extrusion under it, the same magnet is screwed (M3 x 8 thread-forming screw, 2.5 mm
  pilot) to a short printed saddle whose underside is a moulded negative of the part it sits on. Glue the saddle (VHB
  or CA / epoxy); the taller ones have a waist for a cable tie. STLs in `out/print/saddles`, one per site.

The magnet and disc sizes are catalogue parts, not something tested here: check the pull of the magnets you buy on one
shell before fitting the rest (see the limits below).

## How a shell is made

1. **Frame.** `panelgen/frame.py` finds every extrusion in the CAD with its axis and its four slotted faces.
2. **Surface.** `panelgen/design.py` gives each link a few plane directions. Each plane is pushed out until it clears
   the link's hardware by the clearance (2.5 to 4 mm) plus the 1 mm skin; the planes are blended along their edges.
   Hardware that is listed as exposed, or that belongs to a neighbouring link, is not enclosed: it cuts an aperture.
3. **Motion.** Neighbouring links (and the finished shells of the regions built before) are swept through their joint
   range; the knee, ankle and elbow linkages are solved as closed loops. Wherever anything passes through the surface,
   the shell is cut back with a running gap.
4. **Shell.** 1.0 mm skin with a rolled edge, a perimeter lip, honeycomb ribs, mount bosses along the mount axis,
   harness raceways, vents and panel lines. Mesh reduction is followed by putting the outer face back exactly on the
   designed surface, so the flat faces stay flat.

The thigh is a special case: its two bars turn about 27 degrees against the hip motors when the knee bends, so the front
shell rides the front A-frame and the rear shell rides the knee crank, both cut from one surface.

## Wire harness

Raceways (twin rails for a 9 mm bundle, a tie-down window every ~42 mm) are moulded into the inner face of the back
shells either side of the spine (`BKU`, `BKL`) and down the outboard side of the thigh (`TF`). Shells stop short of
every joint, leaving the service loop at the joint free.

## Printing

- Material: PLA-CF or PETG (masses in `PARTS.md` assume PLA-CF, 1.29 g/cm3). ASA for heat or sunlight.
- 0.4 mm nozzle, 0.2 mm layers. The skin is 1.0 mm (two to three perimeters); infill only matters in bosses and the
  edge lip.
- STLs in `out/print/panels` are in millimetres. Keep supports off the outer face.
- Saddles print flat side down, no supports.

## Files

```
panelgen/frame.py    the robot's extrusions (axis, slotted faces)
panelgen/region.py   faceted surface per link, motion sweeps, cuts
panelgen/design.py   regions: axis, plane directions, what is enclosed / exposed, sweeps, build order
panelgen/panels.py   the shell set: outlines in (degrees round the link, mm along it), raceways, vents, panel lines
panelgen/panel.py    implicit shell builder        panelgen/mounts.py   MagNut sites, bosses, saddles
tools/build.py       rebuild everything (`--draft` for a fast look, or ids such as "^SH" for a subset)
tools/forms.py       preview the bare surfaces     tools/maps.py   unwrapped design maps (facets, cuts, mount sites)
tools/coverage.py    how much of the visible robot is shell (36 outside viewpoints)
tools/check.py       clearance audit at rest and through joint motion
tools/report.py      writes out/PARTS.md and out/MOUNTS.md
tools/study.py       fast preview renders          tools/hero.py   Cycles renders (thermally throttled)
out/print/           STLs to print                 out/assembly/   meshes in robot coordinates
out/renders/         images                        out/scene/      Blender scene
```

Rebuild: `.venv\Scripts\python tools\build.py`, then `tools\coverage.py`, `tools\check.py`, `tools\report.py`,
`tools\make_lod.py`, `tools\hero.py bone`. A subset rebuild also needs the regions after it in the build order.

## What this is validated against, and what it is not

- **Coverage is lower than Mk.2, on purpose and by measurement.** See `out/PARTS.md` for the figure. Mk.2 measured 78 %
  by wrapping everything, including the rods and linkages; this set leaves the joints and the rod mechanisms open and
  sits tight. What is still bare: the hips and pelvis blocks, the knee linkage, the sides of the calf motors where the
  cranks turn, the ankle and heel, the neck. Covering more of that means shells over moving mechanism, which is where
  the bulk in Mk.2 came from.
- **Fit is to the CAD in the USD (plant 45586414), not to the physical robot.** Nothing here has been printed or
  test-fitted. Print one shell with its mounts first (`SFU` is small and sits on the shin extrusion).
- **The installed actuators differ from the CAD** at hip pitch and knee (CEM-60 fitted, X10-S2 modelled) and the
  hip-roll motor is not installed. `HP`, `TF`, `TR`, `PF` and `PB` sit round those motors: re-run the build against
  updated geometry before printing them.
- **Clearances (CAD, point-sampled to about 1 mm)** are listed per shell in `out/PARTS.md`, at rest and through each
  single-limb sweep (poses the bare robot cannot reach are skipped). Cable slack, backlash, frame flex and print
  tolerance are not modelled.
- **Two limbs at once.** The audit moves one limb and holds the others at rest. In that test the gauntlet on the
  hanging arm and the thigh / hip shells meet in some hip abduction poses, and the two toe shells meet in some adducted
  poses. The bare robot clears those poses by a few millimetres; the shelled one needs the limits tightened or the arm
  moved first.
- **Magnets.** Holding force, the glue bond of the strike discs and of the saddles are untested. A 12 x 3 mm ring
  magnet on a 1 mm disc holds much less than its catalogue pull. Add a lanyard on the leg shells for the first walks.
- **Heat.** The torso shells enclose the electronics, with vent slots on the flanks and upper back only; no thermal
  analysis has been done. Motors are mostly left open in this set, which is better than Mk.2 in that respect.
- **Mass.** The kit's weight is in `out/PARTS.md`. None of it is in the simulation plant yet, so walking policies
  trained on the bare robot have not seen it.
- **Bed size** is assumed to be 256 x 256 x 256 mm.
- The servo block below the wrist is treated as the forearm and gets the gauntlet; there is no hand shell. The head
  keeps its own housing.
- The CAD's old thigh and calf pods (`flank*`, `calf_skin*`, `calf_cover*`, 18 parts) are replaced by this set
  (confirmed 2026-11-15) and come off the robot before fitting.
- Removal paths were not checked: whether each shell can be pulled off past the hardware and its neighbours is judged
  from its wrap angle only (`UA`, `FA`, `GA` wrap about 235 degrees and open on the inboard side).
