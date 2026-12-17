# DROPBEAR / CARAPACE Mk.9

A body shell for the Dropbear humanoid, designed on top of its structure: 38 magnetic, 3D-printable shells made of
flat, taut facets that sit a few millimetres off the frame, held by magnets screwed into the T-slots of the robot's
own 20 x 20 extrusions. Every shell is generated from the robot's real geometry (`dropbear_teleop/assets/dropbear.usd`).

Numbers for the current build (coverage, masses, sizes, clearances) are in [`out/PARTS.md`](out/PARTS.md); where every
magnet goes on the frame is in [`out/MOUNTS.md`](out/MOUNTS.md); how to fit the set, with the buy list and the hold test, is
in [`out/ASSEMBLY.md`](out/ASSEMBLY.md).

**Mk.10 to Mk.13 (2026-11-17) are four design languages on the Mk.9 shell set**: GHOST (soft, line-free, satin
white), FORGE (chamfered, hard-faceted, border-lined, tungsten grey with orange inlays), EXO (graded honeycomb over a
bronze frame, cyan light lines) and APEX (gloss black with a raised titanium keel and one light line from shoulder to
toe). Their rules are in [`panelgen/variants.py`](panelgen/variants.py); `tools/mk.py` builds, pictures and freezes
one; a design-control sheet for each is in `docs/versions/`; their shells are kept in `out/stage/<tag>/`. The live
build in `out/` is the last one built. `out/PARTS.md`, `out/MOUNTS.md` and `out/ASSEMBLY.md` describe Mk.9 until
`tools/report.py` (with `tools/coverage.py` and `tools/check.py`) is run again for the live build. Magnet positions
are chosen afresh in every build (Mk.10 has 134 mounts where Mk.9 has 132), so each version's list is in its own
manifest: `out/stage/<tag>/manifest.json`.

**Mk.14 (2026-11-29) is the APEX design regenerated around the robot's final actuators** (X8-120, X10-200 and X6-60 in
place of the CAD's motors; dropbear-wbc `docs/ACTUATORS.md`). `tools/actuator_fit.py` checks every motor's fit in the CAD,
`tools/swap_actuators.py` writes that robot to `data/robot_final`, and the generator builds on it through
`CARAPACE_ROBOT_DATA` (set automatically for Mk.14). `tools/export_web_glb.py` makes the web model for the Hyperspawn
actuators page; `tools/render_final_bare.py` renders the robot without shells, new motors coloured by type.

**Mk.15 (2026-11-29) is the same design on the final hardware done properly in the CAD**
([`docs/CAD_FINAL_HARDWARE.md`](https://github.com/Hyperspawn/dropbear_cad/blob/main/docs/CAD_FINAL_HARDWARE.md)): MyActuator's official 3D models of the motors
(`tools/vendor_motors.py`, `data/vendor/myactuator/`), every bracket they touch re-made as a solid
(`tools/cad_redesign.py` -> `data/robot_final2`, printable STLs in `out/cad/parts/`), the printed parts checked with
finite elements (`tools/fea_parts.py`), the moving robot checked through 17 recorded motions (`tools/cad_sweep.py`),
every catalogue motor test-fitted in every joint (`tools/fit_catalog.py`), all summed up in `out/cad/REPORT.md`
(`tools/cad_report.py`). Close-up renders: `tools/render_cad_closeups.py`. The Actuator Lab's web model:
`tools/prep_lab_meshes.py` + `tools/bl_export_lab.py`; its hardware data: `tools/export_lab_hardware.py`.
Two environments: the generator needs numpy 1.x (shapely 2.0.4 comes from the system Python) and runs in
`.venv-panels` (numpy 1.26.4, system site-packages, plus `embreex`); the CAD tools (`cad_redesign`, `fea_parts`,
`cad_sweep`, `bearing_check`) run in `.venv`, which the FEA packages moved to numpy 2. Build panels with
`set CARAPACE_PY=.venv-panels\Scripts\python.exe` before `tools/mk.py`. The generator's interpreter must have `embreex`:
without it trimesh falls back to a numpy ray caster that needs tens of GB per region and the build fails.

The history of the set (Mk.1 to Mk.14: what each one was, its numbers, the feedback that led to the next) is in
[`VERSIONS.md`](VERSIONS.md). Each version is frozen under `versions/mk<N>/` with its generator, reports and renders
(and its Blender scene from Mk.6 on). `versions/index.html` shows every render of every version, and
`versions/timeline_*.png` puts all versions side by side.

## What changed in Mk.9

- **All-black finish** (`tools/hero.py stealth`): satin black shells on a frame shown black-anodised, with white
  accent strips in channels on the shoulder caps, thighs and toes, and the core sleeve's hem lowered as a belt line.
  The geometry is otherwise Mk.8. See `VERSIONS.md` for what was tried and dropped (helmet, belt band) and why.
- **Motion.** `tools/motion_audit.py` measures each animated shot against physics (`out/MOTION.md`); the shells can
  also ride the studio's simulator-driven models (`tools/bl_bind_rig.py`, "sim" binding).

## What changed in Mk.8

- **Real hands, no hand covers.** The servo bank that ended each arm in the CAD is replaced by the hand from the
  rigged Blender model (`dropbear-blender/dropbear_Animation-CloseMicrowave (1).blend`), carried into the CAD frame
  through a fit of the rig to the CAD (`tools/bl_export_hand.py`, `tools/fit_rig.py`, `tools/fit_hand.py`). The
  gauntlets (`GA`) are gone: nothing covers the hand. The forearm cuffs now stop where the hand's wrist flange turns,
  so they are 25 mm shorter.
- **The set on the rig.** `tools/bl_bind_rig.py` parents every shell to the rig bone that carries the hardware it
  mounts on, so the shells move with any animation of the rigged robot. `out/scene/Dropbear_Carapace_rigged.blend`
  is the rigged robot wearing the set; `tools/teaser.py` re-renders the teaser scenes with it (`out/teaser/`).
- **Fitting kit.** `out/ASSEMBLY.md` (buy list, order of fitting, hold test), a mount test coupon
  (`out/print/test/mount_coupon.stl`) and one picture per shell of where its mounts sit (`out/fit/`).

## What changed in Mk.6 and Mk.7

Refinements to the Mk.5 design, each from a marked-up render.

- **Breastplate over the collar.** The chest plates run up past the old rim, break back about 26 degrees onto the
  plane the two front collar struts lie in, and end in one straight V along the upper edge of those struts, from the
  sternum out to the top of the shoulder brackets. Struts, clamps and sternum strap are all under the plate (Mk.6
  stopped 13 mm short of the struts). The carry handle that sat there comes off the robot.
- **Upper back plate (Mk.7).** A new pair of plates carries the back plate up over the rear yoke to the upper edge of
  the rear collar struts, with the same V as the chest.
- **Inside of the arms.** The upper arm and the forearm each have a dark inboard shell (`UI`, `FI`), so both are closed
  all round. The opening that is left on the front of the elbow is the path of the elbow linkage and of the forearm
  folding up, cut to that path.
- **Rounder arms (Mk.7).** The arm sleeves are twelve-sided with a broad blend between the flats (they were
  eight-sided with sharp edges), and the shoulder cap has the same blend.
- **Greave down to the ankle.** The lower greave ends in a tongue with a flared cuff over the ankle block, which is
  fixed to the shin, and stops where the foot starts to move.

## The torso since Mk.5

Mk.4 still wrapped the whole torso in one tub. The torso is really three things: a battery and power core about 28 cm
wide and 19 cm deep, a V-shaped truss in front of it and another behind it. Mk.5 dresses each one separately.

- **Breastplate on the front truss.** A white shield that follows the truss itself: one straight V from the navel out
  to the sides, split along the two cross struts into two chest plates and a one-piece sternum blade. It is only as
  wide as the truss at each height, so the chest is broad and the waist comes to a point.
- **Back plate on the rear truss.** Two back plates round the instrument recess and a lumbar blade under it.
- **A slim dark core between them.** Four flank shells sit tight on the core, 35 to 50 mm behind the plates. The lower
  corners of the old box are gone, and the V struts show as a line between plate and core.
- **Belt blade.** The wide front belt plate is replaced by a narrow white blade that carries the V down the pelvis.
  The hip rocker links either side of it are left open.
- The core sleeve stops at z = 1.592 m; the shoulder motors stay open, and the neck is open from above and the sides.

## Design rules (since Mk.3)

- **Flat faces instead of balloons.** Each link's surface is a handful of planes, each parallel to a face of that link's
  structure (an extrusion face, a motor face) and pushed out only until it clears the hardware it encloses, with the
  edges between them blended to a small radius. No fitted free-form envelope, so no bulges: the rear of the pelvis is a
  flat plate, the thigh is a flat front that tapers from hip to knee.
- **Mechanism stays outside.** The ankle tie rods, the calf motor cranks and their encoders, the elbow linkage and the
  knee linkage are not wrapped. The shin is a slim keel on the extrusion with a pod round the two calf motors; the rods
  run outside it.
- **Mounted on the structure.** Wherever a shell passes over an extrusion it is held by a magnet nut in that
  extrusion's slot (see below). Short printed saddles remain only where there is no extrusion under the shell (motor
  stacks: arm, shoulder, hip, calf, flank). The counts of each are in `out/PARTS.md`.
- **Few parts.** 40 shells (Mk.2 had 54), with seams on facet edges.
- **Tight seams.** 1.2 mm shut-lines.

## Parts (38 shells, 21 designs)

| Zone | Shells |
|---|---|
| Torso (12) | Breastplate: `CH` chest plate (left, right), `AB` sternum blade (one piece). Back: `BU` upper back plate and `BK` back plate (left, right), `LB` lumbar blade (one piece). Core, dark: `FL` front flank (vented), `RL` rear flank (harness raceway), each left and right |
| Belt (2) | `PF` belt blade (white), `PB` rear plate over the two rear hip motors (dark): single centre parts |
| Arm (10) | `SH` shoulder, `UA` upper arm, `UI` upper arm inboard (dark), `FA` forearm cuff, `FI` forearm cuff inboard (dark): each left and right. The hand is bare. |
| Leg (14) | `HP` hip cap, `TF` thigh front and outboard, `TR` thigh rear (dark), `SFU` / `SFL` greave upper / lower, `SR` calf (dark), `FT` toe: each left and right |

The left side is designed; the right side is its mirror image about the robot's sagittal plane. Every shell fits a
256 mm cube; the print frame of each STL is already turned to the orientation with the smallest longest side. If the
bed is larger, `SFU` + `SFL` can be one part.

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

Raceways (twin rails for a 9 mm bundle, a tie-down window every ~42 mm) are moulded into the inner face of the two
rear flank shells (`RL`), up each side of the core, and down the outboard side of each thigh (`TF`). Shells stop short
of every joint, leaving the service loop at the joint free.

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
                     (the torso is two regions: `plate` on the trusses, `torso` round the core)
panelgen/panels.py   the shell set: outlines in (degrees round the link, mm along it), raceways, vents, panel lines
panelgen/panel.py    implicit shell builder        panelgen/mounts.py   MagNut sites, bosses, saddles
tools/build.py       rebuild everything (`--draft` for a fast look, or ids such as "^SH" for a subset)
tools/forms.py       preview the bare surfaces     tools/maps.py   unwrapped design maps (facets, cuts, mount sites)
tools/coverage.py    how much of the visible robot is shell (36 outside viewpoints)
tools/check.py       clearance audit at rest and through joint motion
tools/report.py      writes out/PARTS.md, out/MOUNTS.md and out/ASSEMBLY.md
tools/coupon.py      mount test coupon             tools/bl_fitsheet.py   out/fit/: where each shell's mounts sit
tools/bl_export_hand.py, tools/fit_rig.py, tools/fit_hand.py
                     the hand from the rigged model into the CAD; where each CAD body sits in the rig (data/rig_fit.json)
tools/bl_bind_rig.py parent the shells to the rig's bones (any scene that holds the rigged robot)
tools/teaser.py      re-render the teaser scenes with the shells on the robot (draft Eevee, out/teaser/)
tools/study.py       fast preview renders          tools/hero.py   Cycles renders (thermally throttled)
tools/snapshot.py    freeze the current set as versions/mk<N>/ (see VERSIONS.md)
tools/mk.py          build, audit, picture and freeze a version in one go; --render <tag> <views> pictures a staged one again
tools/lineup.py      several versions side by side in one picture
tools/ab_skills.py   the same robot rendered three ways: as before (A), by the blender-skills rules (B), adopted look (H)
tools/bl_post.py     joins scene-linear EXR tiles and finishes the frame in the compositor (glare, vignette, view transform)
tools/gallery.py     versions/index.html and the side-by-side timeline images of all versions
out/print/           STLs to print                 out/assembly/   meshes in robot coordinates
out/renders/         images                        out/scene/      Blender scene
VERSIONS.md          version history               versions/       frozen earlier versions
```

Rebuild: `.venv-panels\Scripts\python tools\build.py`, then `tools\coverage.py`, `tools\check.py`, `tools\report.py`,
`tools\make_lod.py`, `tools\hero.py bone`. A subset rebuild also needs the regions after it in the build order.
Before starting a new version, freeze this one: `tools\snapshot.py mk<N>`, then `tools\gallery.py`.

## What this is validated against, and what it is not

- **Coverage is the lowest since Mk.1, on purpose and by measurement.** See `out/PARTS.md` for the figure. Mk.2
  measured 78 % by wrapping everything, Mk.3 66 %, Mk.4 57 %. This set leaves open: the joints and rod mechanisms,
  everything above the chest rim (shoulder yoke, shoulder motors, neck), the truss depth between the plates and the
  core, the lower rear corners of the core, the sides of the instrument recess, and the pelvis either side of the belt
  blade. Covering more of that means a fuller, boxier torso, which is what the last three rounds of feedback rejected.
- **The outer size of the torso has not shrunk.** It is still 330 mm wide at the chest and 315 mm plate to plate, and
  the core is 290 mm wide at the waist, because the hardware is that size. The slimmer look comes from carving the
  corners out and narrowing the white to a point, not from a smaller envelope.
- **Fit is to the CAD in the USD (plant 45586414), not to the physical robot.** Nothing here has been printed or
  test-fitted. Print one shell with its mounts first (`SFU` is small and sits on the shin extrusion).
- **The installed actuators differ from the CAD** at hip pitch and knee (CEM-60 fitted, X10-S2 modelled) and the
  hip-roll motor is not installed. `HP`, `TF`, `TR`, `PF` and `PB` sit round those motors: re-run the build against
  updated geometry before printing them.
- **Clearances (CAD, point-sampled to about 1 mm)** are listed per shell in `out/PARTS.md`, at rest and through each
  single-limb sweep (poses the bare robot cannot reach are skipped). Cable slack, backlash, frame flex and print
  tolerance are not modelled.
- **Two limbs at once.** The audit moves one limb and holds the others at rest. In that test the gauntlet on the
  hanging arm and the thigh / hip shells met in some hip abduction poses (Mk.7; from Mk.8 it is the bare hand that
  hangs there, see `out/clearance.json`), and the two toe shells meet in some adducted poses. The bare robot clears those poses by a few millimetres; the shelled one needs the limits tightened or the arm
  moved first.
- **Magnets.** Holding force, the glue bond of the strike discs and of the saddles are untested. A 12 x 3 mm ring
  magnet on a 1 mm disc holds much less than its catalogue pull. Add a lanyard on the leg shells for the first walks.
- **Heat.** The core sleeve covers the two sides of the battery and power electronics, with vent slots over the front
  power modules; front and back are plates standing off the core with open gaps round them, and the top is open. That
  is more open than Mk.4, but no thermal analysis has been done. Motors are mostly left open in this set.
- **Open top and open gaps.** The plates now screen the neck drivers from the front and the back, but they are open
  from above and the sides, and fingers, dust and loose cables can reach the truss and the power modules
  through the gaps between plates and core.
- **The neck is not swept.** The head moves on its own linkage, which the clearance audit does not move. The chest
  and upper back plates now stand close to the neck rods at the sternum and the spine: check head travel on the
  robot before fitting them.
- **The carry handle is gone.** The chest plates occupy its place, so the robot needs another lifting point. The
  plates hang on magnets: do not lift the robot by them.
- **Belt blade.** `PF` no longer covers the hip rocker links and the front hip bearings; they are pinch points again.
- **Mass.** The kit's weight is in `out/PARTS.md`. None of it is in the simulation plant yet, so walking policies
  trained on the bare robot have not seen it.
- **Bed size** is assumed to be 256 x 256 x 256 mm.
- **The hand is the one in the rigged Blender model**, placed on the CAD through a geometric fit (arms agree to about
  0.1 mm). It is posed open, thumb out, wrist at zero: the leg shells are cut to let that pose swing past. Whether that
  is the hand that will be built, and how it bolts to the wrist motor, is not something this model knows. The hand has
  no shell. The head keeps its own housing.
- The CAD's old thigh and calf pods (`flank*`, `calf_skin*`, `calf_cover*`, 18 parts) are replaced by this set
  (confirmed 2026-11-15) and come off the robot before fitting.
- Removal paths were not checked: whether each shell can be pulled off past the hardware and its neighbours is judged
  from its wrap angle only. `UA` and `FA` wrap about 235 degrees; the inboard shells `UI` and `FI` close the
  upper arm and the forearm and have to come off first. With the arm hanging there is about 40 mm between an inboard
  shell and the torso sleeve, so the arm is raised to fit or remove them.
- **The rig binding is a picture, not a check.** On the rigged model the shells follow the bones, but the rig's own
  joints are animator controls, not the robot's kinematics: nothing stops an animated pose from passing a shell
  through a neighbour. The clearance audit runs on the CAD kinematics only.
