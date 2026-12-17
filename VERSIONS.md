# CARAPACE versions

One entry per redo of the shell set, newest first. The live generator (`panelgen/`, `tools/`) always builds the newest
version; its name is `panelgen.VERSION` and is printed at the top of `out/PARTS.md` and `out/MOUNTS.md`.

## How versions are kept

1. A version gets a new Mk number whenever shells change shape, count or mounting. Renders or documentation alone do
   not bump it.
2. Before work starts on the next version, freeze the current one: `.venv\Scripts\python tools\snapshot.py mk<N>`.
   That copies the generator, README, this file, the reports of that build and its renders to `versions/mk<N>/`.
   A frozen folder is never edited afterwards (the tool refuses to overwrite one).
3. From Mk.6 on the Blender scene of the robot wearing the set is frozen too (`versions/mk<N>/scene/`, about 0.5 GB).
   Earlier versions have their renders (and, from Mk.2, their generator) but no scene. `tools\gallery.py` rebuilds
   `versions/index.html` (every render of every version) and `versions/timeline_*.png` (all versions side by side).
   STLs and assembly meshes are not frozen (about 1 GB per set). To get an old set back, copy that version's
   `panelgen/` and `tools/` over the live ones (freeze the live version first), then run `tools\build.py`.
4. Every entry below records what it is, the measured numbers, and the feedback that led to the next one.

Coverage is always the same measurement: share of the visible body that is shell, head and hands (the servo forearms
until Mk.7, the real hands from Mk.8) left out,
ray-cast from 36 outside viewpoints (`tools/coverage.py`).

| Version | Date | Shells | Coverage | Shell mass (PLA-CF) | Kit on robot | Frozen at |
|---|---|---|---|---|---|---|
| **Mk.16 "APEX / ankle B out"** (current) | 2026-11-30 | 38 | not re-measured | 2286 g | about 3.11 kg | `versions/mk16/` |
| Mk.15 "APEX / final hardware" | 2026-11-29 | 38 | not re-measured | 2323 g | about 3.14 kg | `versions/mk15/` |
| Mk.14 "APEX / final actuators" | 2026-11-29 | 38 | not re-measured | 2184 g | about 2.99 kg | `versions/mk14/` |
| Mk.13 "APEX" | 2026-11-17 | 38 | not re-measured | 2216 g | about 3.03 kg | `versions/mk13/` |
| Mk.12 "EXO" | 2026-11-17 | 38 | not re-measured | 2069 g | about 2.88 kg | `versions/mk12/` |
| Mk.11 "FORGE" | 2026-11-17 | 38 | not re-measured | 2194 g | about 3.01 kg | `versions/mk11/` |
| Mk.10 "GHOST" | 2026-11-17 | 38 | not re-measured | 2268 g | about 3.08 kg | `versions/mk10/` |
| Mk.9 "stealth" | 2026-11-17 | 38 | 59 % | 2228 g | 3.04 kg | `versions/mk9/` |
| Mk.8 "hands" | 2026-11-16 | 38 | 59 % | 2209 g | 3.02 kg | `versions/mk8/` |
| Mk.7 "yoke" | 2026-11-16 | 40 | 60 % | 2371 g | 3.23 kg | `versions/mk7/` |
| Mk.6 "collar" | 2026-11-16 | 38 | 56 % | 2254 g | 3.09 kg | `versions/mk6/` |
| Mk.5 "shield" | 2026-11-16 | 34 | 53 % | 2066 g | 2.80 kg | `versions/mk5/` |
| Mk.4 "cuirass" | 2026-11-16 | 34 | 57 % | 2231 g | 2.99 kg | `versions/mk4/` |
| Mk.3 "facet" | 2026-11-16 | 34 | 66 % | 2659 g | 3.48 kg | `versions/mk3/` |
| Mk.2 "wrap" | 2026-11-15 | 54 | 78 % | 3193 g | about 4.2 kg | `versions/mk2/` |
| Mk.1 "blades" | 2026-11-14 | 34 | 37 % | not recorded | not recorded | `versions/mk1/` (renders only) |

## Mk.16 "APEX / ankle B out" (2026-11-30)

**What it is.** Mk.15 regenerated after two hardware changes in the CAD
([docs/CAD_FINAL_HARDWARE.md](https://github.com/Hyperspawn/dropbear_cad/blob/main/docs/CAD_FINAL_HARDWARE.md)): ankle motor B (the X6-60 at Revolute81), its 7075 crank,
the sensor arm on its axis and the 210 mm tie rod's top end moved 10 mm outboard (`tools/ankle_b_offset.py`; the
290 mm rod ran into the X6-60's back while walking), and the elbow cuff's leftover fins trimmed
(`tools/trim_fins.py`). Audited against the moved hardware, Mk.15's shin shells kept no overlap but came within
0.2-0.3 mm of the new standoff and the 210 mm rod (they had 4-6 mm), under the generator's own minimum: so the set is
regenerated. Robot data: `data/robot_final2` (after both steps); base scene `out/scene/robot_final2b_base.blend`.

**How.** No shell design rule changed: `panelgen/variants.py` INFO `mk16` is Mk.15's entry with the new base scene.

**Numbers.** 38 shells, 2286 g (Mk.15: 2323 g), 126 mounts (Mk.15: 126). Clearance
audit: 0.5 mm at rest, 0.8 mm moving, 0.1 mm between shells. Under three mounts: FI-L, FI-R, UI-L, UI-R.
Built in 517 s.

**Pictures.** `out/renders/mk16/` (hero, back), re-rendered 2026-11-30 after a scene-builder fix: `tools/bl_build_base.py` had smoothed every edge of the hardware (a Blender 4.1 API change), which streaked flat faces. The frozen copies in `versions/mk16/renders/` keep the old shading.

## Mk.15 "APEX / final hardware" (2026-11-29)

**What it is.** Mk.13's APEX design on the final hardware as it is now modelled in the CAD
([docs/CAD_FINAL_HARDWARE.md](https://github.com/Hyperspawn/dropbear_cad/blob/main/docs/CAD_FINAL_HARDWARE.md)): MyActuator's own 3D models of the X8-120, X10-200 and X6-60,
the brackets around them re-made as solids, the elbow an X8-120 (the X10-200 does not fit the upper arm), and each arm
15.7 mm further out with the shoulder-pitch X10-200. Robot data: `data/robot_final2`.

**How.** No shell design rule changed: `panelgen/variants.py` INFO `mk15` points the generator at `data/robot_final2`
and its base scene (`out/scene/robot_final2_base.blend`), the same way Mk.14 used `data/robot_final`.

**Numbers.** 38 shells, 2323 g (Mk.14: 2184 g), 126 mounts (Mk.14: 124). Clearance
audit: 0.5 mm at rest, 0.8 mm moving, 0.1 mm between shells, no contact. FI-L/R and UI-L/R (the dark inner arm shells)
keep two mounts each (Mk.13 had three). Built in 441 s.

**Build note.** The first Mk.15 build failed with memory errors: the generator's new environment (`.venv-panels`,
numpy 1.26) had no `embreex`, so trimesh cast rays with its numpy fallback (49 GB for one region). With `embreex`
installed the build takes minutes again.

**Pictures.** `out/renders/mk15/` (hero, back); the bare hardware close up: `out/renders/cad_closeups/`.

## Mk.14 "APEX / final actuators" (2026-11-29)

**What it is.** The Mk.13 APEX design, regenerated around the robot's final actuators instead of the CAD's motors. The
user agreed to the final motor plan (dropbear-wbc `docs/ACTUATORS.md` section 1): X8-120 at hip roll, hip yaw, hip pitch
and shoulder roll; X10-200 at knee, shoulder pitch and elbow; X6-60 at the four ankle motors; X8 Pro kept at the arm
twist and wrist. Those motors are bigger in places, and the Mk.13 shells, fitted to the old hardware, would have
clipped them (shoulder cap 18 mm, upper-arm sleeve 17 mm, shins 6-7 mm).

**How.**
- `tools/actuator_fit.py` finds every CAD motor on its joint axis and tries each candidate motor there as a cylinder of
  its datasheet diameter x length (`out/actuators/fit.json`). It also decided two picks: the X10-200 at shoulder
  pitch (an X8-120 would run 24 mm into the neck stepper mount) and keeping the X8 Pro at the twist.
- `tools/swap_actuators.py` writes `data/robot_final`: the CAD motors removed, the final motors added as turned
  profiles from the drawings (`ACT_<model>_<joint>` parts).
- The generator reads it through `CARAPACE_ROBOT_DATA` (`panelgen/hw.py`); `panelgen/variants.py` INFO `mk14` carries
  the data folder and the base scene (`out/scene/robot_final_base.blend`), and `tools/mk.py` passes both on.
- No shell design rule changed.

**Numbers.** 38 shells, 2184 g (Mk.13: 2216 g), 124 mounts (Mk.13: 132). Clearance audit: 0.9 mm at rest, 0.4 mm
moving, 0.1 mm between shells. FI-L/R and UI-L/R (the dark inner arm shells) now get two mounts each instead of three,
because the X10-200 elbow takes the room where the third one went.

**Pictures.** `out/renders/mk14/` (hero, back). The bare robot with the new actuators coloured by type:
`out/renders/final_bare/` (`tools/render_final_bare.py`, review scene from `tools/bl_build_base.py ... review`).

**Not done.** The brackets the new motors run into are not redesigned: shoulder pitch 13 mm (shoulder bracket, neck
stepper mount), elbow 12.5 mm (arm-cuff bracket, elbow hanger, fan mount), ankle 5 mm (bearing-sensor adapter), hip
pitch 2 mm (knee motor bracket). The shells are fitted to the motors, not to new brackets.

## Mk.10 to Mk.13: four design languages (2026-11-17)

The feedback on Mk.9, with a brief listing twenty disciplines of humanoid exterior design
(`docs/reference/humanoid_design_disciplines.md`): "no dont lock yet. i want you to make 4 more versions of super high
quality production level dropbears. You are your own. Any choice any decisions. Any shapes, and cuts, any and all."

Mk.9 settled where shells can sit: the frame's struts carry the magnets and the swept joints set the cut lines. These
four keep that and each apply one design language to every shell, so nothing on the robot is an exception. The rules
live in `panelgen/variants.py` (one function per version); `tools/mk.py` builds, pictures and freezes a version in one
go and keeps its shells in `out/stage/<tag>/` so more pictures can be made later without rebuilding. A design-control
sheet per version, written from a two-specialist review with every finding checked against the code, is in
`docs/versions/<tag>.md`.

- **Mk.10 "GHOST", minimal consumer.** One soft radius family: 12 mm outline corners (8 on small shells), 2.2 mm
  rolled edges, 7 to 13 mm blends between the facets of every region. No drawn lines at all: every groove is gone,
  only real shut-lines remain. Light is information: a status bar on the sternum, a bar on each shoulder, one across
  each toe. Finish: satin white shells with clear coat on a graphite frame, warm white light.
- **Mk.11 "FORGE", precision industrial.** Chamfers, not radii: every convex outline corner is cut by an 8 mm flat
  (5 on small shells) and eased 1.2 mm (`corner="chamfer"`, new in `panel.py`), edges roll 1.1 mm, the facets of
  shoulders, arms and hips meet hard (2.5 mm blend). Every shell carries a border line 6 mm inside its own edge
  (`inset_groove`, new; dropped wherever a trimmed edge comes closer than the line). Colour is function: orange
  inlays at the shoulder, thigh and toe and along the chest's datum line. Finish: tungsten-grey coated shells, matte
  black seconds, raw aluminium frame.
- **Mk.12 "EXO", exposed cybernetic.** Closed skin only where something needs it (chest, shoulders, greaves, toes,
  and round every magnet, raceway, line and edge). Thighs, calves, upper arms, rear flanks and the rear belt plate
  open into a honeycomb graded from solid at the rim (11 to 28 % of each of those shells is open, 56 % in the middle
  of a field; the "80 %" in the rule is the hole's share of its cell width), so the mechanism reads through. Light lines
  on the chest V, thigh, shin keel and toe. Finish: matte black lattice over a bronze-anodised frame, cyan light.
- **Mk.13 "APEX", flagship.** Two materials with one job each: gloss black shells are the body; satin titanium is
  the keel (sternum blade, belt blade, lumbar blade), the forearm cuffs and the flanks. The keel is raised 2.2 mm
  along the centre line front and back (`relief`). A light strip on shoulder, upper arm, thigh, upper and lower
  greave and toe on each side, plus the chest V: meant as one line, built as 14 separate strips. 8 mm corners, a fine
  border line on eight of the larger shells. As built the second tone is also on the inner upper arms, rear thighs and
  calf pods (17 shells in all), which was not intended: see the review below.

Not done for these four: nothing printed; coverage not re-measured (outlines are Mk.9's, so it is close to 59 %, lower
for EXO where the skin is open); lights are still inlay channels without wiring; the head and hands are untouched.

**Clearance** (`tools/check.py`, run for each after its freeze; `versions/<tag>/clearance.json`): all four carry Mk.9's
known near-contacts and add none. Smallest gap at rest 1.9 to 2.0 mm. Open hands against the right chest plate, the
hip caps and a thigh shell in a few poses (0.0 to 0.4 mm), a toe shell against the other foot with the legs crossed
(0.2 to 0.5 mm). GHOST's thigh shells come within 0.3 mm of each other with the legs crossed (Mk.9: 0.7 mm); EXO's left
thigh shell is 2.4 mm from its own bearing strap at rest (Mk.9: 3.9 mm).

**What the review found** (two specialists per version, every finding checked against the code by a third, sheets in
`docs/versions/mk10.md` to `mk13.md`; the ones below were checked again on the built meshes):

- *All versions since Mk.9: the accent channels are not in the exported shells.* `snap_outer` in `panelgen/build.py`
  puts outer-face vertices within 0.7 mm of the master surface back on it and exempts grooves only, so the 0.6 mm
  channel floor ends flush (measured on Mk.13: flush on TF, UA, SFU, SH, FT; pitted on CH). The pictures show the
  separate strip, drawn 0.2 mm proud. Fix: keep `d_light` in `Panel.build` and exempt it in `snap_outer`.
- *All versions since Mk.8: the fitting kit names one screw for every saddle and it is too long for 35 of 85.* A
  saddle needs 5.8 mm for M3 x 8 and 3.8 mm for M3 x 6; Mk.9 has 50, 26 and 9 saddles that take M3 x 8, M3 x 6 and no
  screw. `tools/report.py` now lists the screw per saddle; `out/ASSEMBLY.md` carries a correction.
- *All versions (found 2026-11-19 with the QA script of the blender-skills pack, confirmed with trimesh): the print
  files are not clean manifolds.* The manifest's `watertight` flag is measured on the mesh before it is reduced. After
  reduction to 350k triangles and the outer-face snap, 26 of the 38 Mk.13 print STLs have 1 to 26 edges shared by
  more than two faces and 4 have a few degenerate faces (none has an open edge). A slicer will usually repair that,
  but the flag was wrong for every version that reported it. Fix: clean the reduced mesh in `panelgen/build.py`
  (merge duplicate vertices, drop degenerate faces, remove the fins at non-manifold edges and refill), then record
  the watertightness of the mesh that is actually exported.
- *GHOST:* the 7 mm blend on the torso plates opens holes at the collar, front and back (a slot across the chest's
  centre seam, a notch under each wing tip, a wedge out of each upper back plate), in the area closed after the Mk.5
  and Mk.6 feedback. Fix: `FORM_K["mk10"]["plate"]` back to 0.003. The white finish exists as a render material only.
- *FORGE:* "hard facets" was not built: the blend value is a length, not a radius, and 2.5 mm gives creases of about
  16 mm radius on shoulder and hip and far softer on the twelve-sided arms. Both shoulder shells got 3 of the 4
  mounts asked for. The chamfer reaches drawn corners only, not the edges cut by joint sweeps.
- *EXO:* "about 80 % open" is 56 % in the middle of a field and 11 to 28 % of each shell. Openings are up to 9 mm
  wide over parts that move (the rear belt plate covers the hip motors' encoder arms): not checked for reach-through.
  The lattice is untested as a printed part.
- *APEX:* titanium is on 17 shells and 40 % of the shell mass, not on the keel and cuffs alone, because the shells
  Mk.9 made dark (inner upper arms, rear thighs, calf pods) take the second tone too. "One light line" is 14 strips
  with gaps at shoulder, knee and greave seam, and the strip on each lower greave lies 2.5 to 18.5 mm off the shell
  (the shell is trimmed back there). The keel ends about 1 mm proud at the sternum junction. The lower greave hangs
  on three magnets in one line (as in Mk.9). Gloss black on a 1.0 mm printed skin is untested.

`tools/mk.py` now audits a version before freezing it and keeps the audit in the frozen folder. None of the shell
fixes above is built: they change shell shape, so they belong to the next version.

## Mk.9 "stealth" (2026-11-17)

The feedback on Mk.8 was a reference picture: the same robot all in black, satin shells on a dark frame, white light
lines on shoulder, thigh and toe, a belt ring, full shin and shoe shells, a dark studio with a reflecting floor. Mk.9
takes from it what the real hardware allows and says what it does not.

- **All-black finish** (`stealth` colourway in `tools/bl_hero.py` and `tools/bl_bind_rig.py`): both shell tones black,
  differing only in sheen, and the frame darkened: aluminium as black-anodised, steel as black oxide. That is a finish
  on the real parts (anodising the extrusions, black fasteners, black filament), not new geometry. `bone` and
  `obsidian` remain.
- **Light accents.** A shell spec can carry `lights=lines(...)`: a 6 mm wide, 0.6 mm deep channel in the outer face
  and a strip that sits in it (`out/assembly/<id>_lit.ply`). On the shoulder caps, the outboard face of the thighs
  and across the toes. As drawn they are white inlay strips; lighting them from behind needs a deeper channel and
  wiring that are not designed.
- **Belt line.** The core sleeve's hem comes down 23 mm (`FL`, `RL`; z = 1.278 m, was 1.301 m), with the old hem kept
  as a panel line.
- **Studio.** The floor fades into the background a few metres out, so there is no horizon; stills use 56 samples and
  start only at or below 58 C.
- **Drafted and dropped: a helmet.** The head's own housing is already a faceted black helmet with the depth camera
  behind a face plate (236 x 170 x 218 mm). The robot is 1.861 m tall, so it stands 8.5 heads high; a human of that
  height has a head of about 245 mm (7.5 heads), so the head is human-sized, a little on the small side, which is what
  the reference shows too. A shell over the housing added 15 mm all round and hid it.
- **Drafted and dropped: a belt band.** Between the core's hem and the hip blocks the pelvis frame is surrounded by 50
  to 60 mm of air; a band there has nothing to mount on (no extrusion within reach, no hardware under it).
- Not attempted: full shoe and full shin wraps as in the reference (the ankle rods, the heel linkage and the knee
  linkage run where those surfaces would be), covers over the hip blocks (they turn).
- Measured: 38 shells (21 designs), all watertight; shells 2228 g, kit 3.04 kg; coverage 59 %; 132 mounts. Clearances
  as Mk.8 (the accent channels are in the outer face only).

Feedback: none yet.

## Mk.8 "hands" (2026-11-16)

The feedback on Mk.7 asked for three things: a complete magnet fitting system, real hands in place of the hand
covers, and the teaser animation re-rendered with the panelled robot. The torso, leg and upper-arm shells are the
Mk.7 shapes.

- **Real hands, no gauntlets.** The CAD ended each arm in a bank of eight MG995 servos; `GA` covered it. The rigged
  Blender model (`dropbear-blender/dropbear_Animation-CloseMicrowave (1).blend`) has the hand that replaces it. The
  hand is taken from the rig posed on the arm with open fingers (`tools/bl_export_hand.py`), carried into the CAD
  through a geometric fit of the rig to the CAD (`tools/fit_rig.py`: arms and hips agree to about 0.1 mm, each leg as
  one piece to 0.3 mm with the rig's legs resting 3.1 degrees swung at the hip), and written as the wrist-roll body
  (`tools/fit_hand.py`). The servo-bank meshes are kept in `data/robot/mesh_servo/`. `GA-L`, `GA-R` and the
  `gauntlet` region are removed.
- **What the hand changed elsewhere.** The forearm cuffs stop where the hand's wrist flange turns: `FA` is 26 g (was
  36 g), `FI` 13 g (was 18 g). The hip cap `HP` is cut back a little further where the open thumb swings past (30 g,
  was 35 g). The rear belt plate `PB` sits about 4 mm closer in under the hand's path; it needed a lower contact
  threshold for its saddles (`saddle_contact=0.30`, a new per-shell option) and now has four mounts (was three).
- **Fitting kit.** `out/ASSEMBLY.md` (written by `tools/report.py`): buy list with spares, coupon test, shell
  preparation, the fitting method (the shell is the jig for its saddles), order on the robot, and a hold test with a
  test weight per shell. `tools/coupon.py` writes `out/print/test/mount_coupon.stl` (three cups, 12.2 / 12.4 / 12.6 mm).
  `tools/bl_fitsheet.py` writes `out/fit/<shell>.png`: where each numbered mount sits on the body.
- **On the rig.** `tools/bl_bind_rig.py` parents each shell to the rig bone that carries its hardware, hides the old
  cosmetic skins and the handle, and gives the structure the dark hardware materials of the stills.
  `out/scene/Dropbear_Carapace_rigged.blend` is the rigged robot wearing the set. `tools/teaser.py` re-renders the
  twenty shots of `dropbear-blender/DropbearTeaserAnimation_tries` with it (draft Eevee, `out/teaser/`). The source
  scenes are opened read-only.
- The region cache key now includes a signature of the hardware meshes, so changing a body re-probes.
- Measured: 38 shells (21 designs), all watertight, largest print dimension 250 mm. Coverage 59 % with head and hands
  left out (arm 81 %, was 84 %: shorter cuffs; hip 23 %, was 27 %). 132 mounts, 47 on T-slots. Shells 2209 g, kit
  3.02 kg. Clearance at rest at least 1.9 mm (`PF`); through single-limb sweeps at least 4.1 mm, with one exception:
  at the last feasible step of elbow flexion with the upper arm hanging, the open right hand comes within 0.1 mm of
  the chest plate `CH-R` (the bare robot's hand passes 20 to 30 mm from the frame there; on the left that pose is
  already blocked by the robot's own hardware). Two limbs at once: the open thumb meets the hip cap and the thigh
  shell in some hip poses (0.0 to 0.1 mm), as the gauntlet did in Mk.7.
- Not checked, as before: the neck, anything on real hardware. New: the hand is only as real as the rigged model; how
  it bolts to the wrist motor is not modelled.

Feedback (verbatim, 2026-11-17, three messages): "pc keeps getting shut down. pls do it properly." / "lets try to see
the black panel one. and we gotta use high resolution. can we make the dropbear in the blender seen actually proper.
like right now its no physics or gravity or contact surface and friction or whatever with and I want you to analyize
the it as video of dropbear moving around and what seems off in the blender itself like modifiers, damp track
constraints or etc. or robo ctrl rig etc.. and deeply understand how it is, and how can we optimize it and make many
more videos of dropbear. showreels etc. with proper panelling. many variants potentially also." / (with the reference
picture) "Can we refine our paneling for our robot more so that it can look as polished as this. Do whatever it takes
in terms of analyzing designing, coming up with ideas, logic, existing design refinement, new things, polished. With
the right proportions of the head from human sizing proportions and everything perfect to be able to attract people.
with real."

## Mk.7 "yoke" (2026-11-16)

Three refinements to Mk.6, one per point of the feedback, plus the versioning the feedback asked for.

- **Chest plates over the collar struts.** The collar facet of `CH` now stands 22 mm off the front collar struts'
  faces (it was 7.5 mm), far enough to clear the strut clamps and the sternum strap, and the plate ends in one
  straight V along the struts' upper edge, from the sternum (z = 1.62 m) out to the top of the shoulder bracket
  (z = 1.71 m). Struts, clamps and strap are all under the plate; Mk.6 stopped 13 mm short of the struts and was
  notched round the strap. `CH` is 99 g (was 82 g), prints at 227 mm.
- **Upper back plate.** New `BU`, left and right: from the top of the back plate (z = 1.592 m) over the rear yoke to
  the upper edge of the rear collar struts (z = 1.68 m at the spine, 1.74 m at the shoulders), breaking forward onto
  the plane those struts lie in. Two T-slot mounts on the rear collar strut and one saddle each. The notch `BK` had on
  the spine is gone.
- **Rounder arms.** The upper arm, forearm and gauntlet sleeves are twelve-sided with an 8 mm blend (they were
  eight-sided with a 3 mm blend); the shoulder cap has the same blend. The sleeves grow by 3 to 12 mm in their
  outside dimensions for it (shoulder cap 164 mm, was 154 mm; forearm cuff 90 mm deep, was 78 mm).
- **Versioning.** `tools/snapshot.py` now also freezes the Blender scene (kept for Mk.6 and Mk.7). New
  `tools/gallery.py` writes `versions/index.html` and the side-by-side `versions/timeline_*.png` from the renders,
  which exist for every version since Mk.1.
- Measured: 40 shells (21 designs), all watertight, largest print dimension 250 mm. Coverage 60 % (torso zone 62 %,
  was 52 %; arm 84 %). Torso shells 708 g. 139 mounts, 47 on T-slots. Clearance at rest at least 1.8 mm (torso
  shells 2.2 mm, on `BU`); through single-limb sweeps at least 3.8 mm (torso shells 15.4 mm).
- Not checked: the neck. The head moves on its own linkage, which the clearance audit does not sweep, and the two
  plates now stand close to the neck rods at the sternum and the spine.

Feedback (verbatim): "okay, nice. I like it. Is it all ready? with magnets to be snapped on with the right system of
attaching them. Complete full. The covers on the hands are not need there needs to be a proper hand there. instead of
mg996 motors that we have now. There are hands and fingers here. And the whole model is rigged, here.
[dropbear_Animation-CloseMicrowave (1).blend] And we have this too [DropbearTeaserAnimation_tries] so it'd be nice
to see the entire footage with proper newly panelled robot too."

## Mk.6 "collar" (2026-11-16)

Three refinements to Mk.5, one per point of the feedback. Everything else is the Mk.5 set, rebuilt.

- **Breastplate up to the collar struts.** The chest plates `CH` carry on past the old rim (z = 1.592 m). Above
  z = 1.58 m they break back 26 degrees onto the plane the two collar struts lie in, 7.5 mm off the struts' front
  faces, and end in a V neckline 13 mm under the struts, notched round the sternum bracket and level under the two
  shoulder brackets (top edge at z = 1.62 to 1.65 m). Each plate now has four T-slot mounts and weighs 82 g (was 64 g).
- **The carry handle comes off the robot.** It sat where the plates now are; it is on the list of removed parts
  (`hw.LEGACY_SKINS`) and is out of the render scene.
- **Inside of the arms.** New dark inboard shells `UI` (upper arm) and `FI` (forearm cuff), left and right, close both
  segments all round. The elbow opening in `UA` and `FA` is cut down to the path of the elbow linkage and the
  folding forearm. The gauntlet gets no inboard shell: that face already meets the thigh shell in two-limb poses.
- **Greave down to the ankle.** The shin surface gets a second, wider block round the ankle block (fixed to the
  shin); the lower greave `SFL` ends in a tongue with a flared cuff over it, about 42 mm lower than before, and stops
  where the foot starts to move. `SFL` now has three T-slot mounts.
- Measured: 38 shells (21 designs), all watertight, largest print dimension 250 mm. Coverage 56 % (arm zone 83 %,
  was 75 %; torso 52 %, was 50 %; shin 58 %, was 55 %). Torso shells 589 g. 133 mounts, 43 on T-slots. Clearance at
  rest at least 1.7 mm (inboard arm shells 1.8 and 2.6 mm); through single-limb sweeps at least 3.7 mm (inboard arm
  shells 5.1 mm, against each other at full elbow flexion). With the arm hanging the inboard shells are about 40 mm
  from the torso sleeve.
- Generator: a shell spec can set `saddle_spacing` (used on `FI`, which is too small for three mounts 30 mm apart).

Feedback (2026-11-16, with two renders marked up): "I really like it. lets keep iterating more. Also, when I said
versioning. I was thinking of having renders/scenes/etc. for all versions 1-6...10 etc. wouldve been great - but if you
have not saved any previous now thats okay dw. Anyway, the back plate needs to go up more as marked in img attached.
and chest also a bit more up to sit flush with the diagonal exals - as marked in img attached. and the arms cover
looks great but a bit too boxy." Marked: a box over the rear yoke above the back plate, and a line along the top of the
front collar struts and round the shoulder brackets.

## Mk.5 "shield" (2026-11-16)

Torso and front belt plate redone; arms, legs and the rear belt plate are the Mk.3 designs, rebuilt.

- **Three surfaces instead of one tub.** The torso is a battery / power core with a V truss in front and another
  behind. Mk.4 wrapped all three in one convex block. Mk.5 gives the trusses their own plates (generator region
  `plate`) and the core its own tight sleeve (region `torso`), 35 to 50 mm behind the plates.
- **Breastplate.** A white shield on the front truss: one straight V from the navel out to the sides, 15 mm outside
  the lower V struts, split along the two cross struts into chest plates `CH` (left, right) and a one-piece sternum
  blade `AB`. 330 mm wide at the chest, about 95 mm at the navel. All ten of its mounts are magnet nuts in the truss.
- **Back plate.** `BK` (left, right) round the instrument recess and a one-piece lumbar blade `LB` under it.
- **Core sleeve.** Four dark flank shells, `FL` (front, vented over the power modules) and `RL` (rear, with the harness
  raceway). The sleeve is 290 mm wide and 209 mm deep. The lower front corners of the Mk.4 box are gone; the lower V
  strut shows between breastplate and sleeve.
- **Belt blade.** `PF` is now a narrow white blade (115 mm wide and 33 g; the Mk.4 plate was 241 mm round its wrap and 73 g, dark) that carries the V down the
  pelvis; the hip rocker links either side are open.
- Same top line as Mk.4 (z = 1.592 m).
- Measured: 34 shells (18 designs), all watertight, largest print dimension 250 mm. Torso shells 554 g (Mk.4: 685 g).
  33 torso mounts, 15 on T-slots. Coverage 53 % (torso zone 50 %, was 60 %): the drop is the truss depth left open
  between plates and core, the rear lower corners and the narrower belt. Clearance at rest at least 1.9 mm (torso
  shells 3.4 mm); through single-limb sweeps at least 3.7 mm (torso shells 17 mm).
- What did not change: the outer size. The set is still 330 mm wide at the chest and 315 mm deep plate to plate
  (Mk.4: 330 x 322), and the core is as wide at the waist as before, because the hardware is. What changed is what
  fills that outline.
- Generator: `Region._tscale` no longer inflates cuts on a surface that covers only part of the circle.

Feedback (2026-11-16, on the obsidian render with four areas circled): "yes, this is much better. lets refine more. the
breastplate is nice. was thinking it can go up till the exal and handle (handle can go). why no inside of arms
covering. the shin plat can extend a bit down till there is ankle movement." Circled: the two triangles between the
breastplate rim and the collar struts, the elbow opening on the front of the arm, and the shin block above the ankle.

## Mk.4 "cuirass" (2026-11-16)

Only the torso changed; arms, legs and belt are the Mk.3 designs, rebuilt.

- **Lower top line.** The torso shell stops at z = 1.592 m, under the carry handle and the collar struts, about
  17 cm lower than Mk.3. The shoulder yoke, the two shoulder motors and the neck are open above it.
- **Tighter.** The surface now encloses only the battery core and the front and rear V frames, not the shoulder motors:
  sides 4 degrees off vertical, a shallow keel down the front, and bevels that tuck the lower corners in to the waist.
  The shell set is 330 mm wide, 322 mm deep and 295 mm tall.
- **Two tones.** White chest plates and back plates over a dark abdomen, flanks and lumbar. The chest / abdomen seam is
  an arch that peaks on the sternum.
- **Rim notched for the frame.** The rim dips on the sternum, at the corner struts, under the shoulder motors and on
  the spine, where the frame comes up through it.
- **Instrument recess.** The back plates wrap the meter, buttons and kill switch on three sides with straight edges;
  the opening is sized from the parts near the skin instead of from everything behind them.
- Torso shells: `CH` chest, `AB` abdomen, `FL` flank, `BK` back, `LB` lumbar, left and right (10, as before).
  Torso shell mass 685 g (Mk.3: 1124 g). 16 of the 32 torso mounts are magnet nuts in the frame's T-slots.
- Measured: 34 shells, all watertight, largest print dimension 247 mm. Coverage 57 % (torso zone 60 %, was 84 %):
  the drop is the yoke and shoulders that are now left open. Clearance at rest at least 1.9 mm (torso shells 3.3 mm);
  through single-limb sweeps at least 3.7 mm (torso shells 10.8 mm).
- New in the tooling: `panelgen.VERSION`, `tools/snapshot.py`, this file, `versions/`.

Feedback (2026-11-16): "Umm, not upto the mark. More. Next."

## Mk.3 "facet" (2026-11-16)

34 flat-faced shells tight to the frame; tie rods, calf cranks and linkages left outside; magnets on M3 T-nuts in the
extrusion slots (MagNut), printed saddles only where there is no extrusion. 127 mounts (48 T-slot, 79 saddles).
Torso was one keeled block from the waist to the collar, enclosing the shoulder motors.

Feedback (2026-11-16): "okay the legs and arms look okay. but the torso looks very bulky. we need to make it more
tight sleek and sexy and not upto neck high. and please keep making versioning properly."

## Mk.2 "wrap" (2026-11-15)

54 wrap shells on a fitted free-form envelope round every link, on tall glued magnet towers (208 seats, 416 disc
magnets).

Feedback (2026-11-16): "The butt has big curves not looking great. the calf ankles tie rods can be out of the shelling
cuz rn it looks bell bottm bad. parts too big and bulky. too big gaps. and not feeling sleek and cleverly designed
panels on top of structures. could even be t-nut magnet in the exal link. usage needs proper of the underlying assembly
for panels. 80% shouldnt feel like overly covered without thoughtfulness in design. Would be great if it fits in places
effortlessly designed used efficiently properly with as less parts as possible and as sleek form factor as possible.
with sleeker-than-humans ref design. Please redo with great craftsmanship and attention to detail like a Million dollar
team of engineers and modeler."

## Mk.1 "blades" (2026-11-14)

34 small blade panels standing off the frame. Only the renders were kept; the generator of this version was
overwritten by Mk.2 before versions were frozen.

Feedback (2026-11-15): "I do not like it much. and its still naked. not covered as I want. I want roughly 80% covered.
like a real robot. tesla/figure/asimov etc. Please redo."
