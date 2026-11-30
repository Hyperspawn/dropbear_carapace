# Dropbear in Blender: how the rig is built, what is off, and how to make more footage

Written 2026-11-17 from the rigged model (`dropbear-blender/dropbear_Animation-CloseMicrowave (1).blend`), the twenty
teaser shots (`dropbear-blender/DropbearTeaserAnimation_tries`) and the studio project (hyperspawn-studio).
Numbers come from `tools/motion_audit.py` (`out/motion/REPORT.md`, per shot) and the rig dump used by
`tools/fit_rig.py`. Nothing in the source files was changed.

## How the hand-animated rig is put together

- **One control armature** (`Robo_Rig_ctrl`, 46 bones; some scenes carry up to three unused copies of it). It is a
  forward chain: root, torso, three hip motor bones, thigh, shin, foot, toe per leg; shoulder, arm, elbow, forearm per
  arm; head. Eight bones have rotation limits. The only solvers are four IK constraints that close the knee and
  shin four-bar linkages.
- **There are no foot controls.** No foot IK target, no floor constraint, no pole targets on the legs (the arms have
  them). A foot goes wherever the hip, knee and ankle rotations put it, and the body's travel is keyed on the root.
- **Helper armatures** (`Legs_Rig`, `Arms_Rig`, `Torso_Rig`, `Head_Rig`, six `Shaft_Rig` for the neck screws,
  `Hand_Rig`) copy the control bones through bone-level Armature constraints and carry the meshes.
- **Meshes: 4,253 objects, 3.1 million vertices.** 2,804 objects are the head alone and 610 the hands (the hands are
  62 % of all vertices). The robot's right side (the rig's `.L`) is skinned with armature modifiers, the left side
  (`.R`) is bone-parented: same result, two mechanisms. The rig's `.L` / `.R` names are mirrored against the robot's
  real left and right.
- **Hands:** 57 bones, 20 Damped Track + 20 Stretch To pairs that make the finger tendons and springs follow.
  The hand armature hangs on the arm through a Child Of constraint; its rest pose is 19 mm off the arm.
- **Neck:** each of the six lead screws is a small armature with Locked Track, Stretch To and Damped Track, so the
  screws telescope as the head moves. That part behaves like the real mechanism.
- **Ankle tie rods** are not constrained to stay rigid.
- **Left over in the files:** the eight MG995 servos, their straps and two extrusions per arm are parked in
  millimetre-scale junk transforms inside a hidden collection; the old thigh and calf skins and the carry handle are
  still there (the shell tools hide them).
- The rig's rest pose matches the CAD in the arms and hips to about 0.1 mm; each leg rests swung 3.1 degrees at the hip.

## What the motion does, measured

A sole counts as planted when it is within 20 mm of the ground under it and nearly still vertically. Balance uses the
CAD's 56 kg carried by the rig's bones.

| What | Walking shots (kitchen in/out, factory 1 and 2, hospital 1) | Standing and manipulation shots |
|---|---|---|
| Planted foot sliding over the floor | 720 to 790 mm for every second a foot is down, peaks over 2 m/s. The body travels at 0.75 to 0.84 m/s, so the feet skate at about the speed of travel | 0 to 45 mm per second |
| Lower foot against the floor | floats up to 89 mm, sinks about 40 mm | within 10 mm (two shots sink 9 and 20 mm) |
| Balance point outside the feet | 27 to 47 % of frames, by up to 0.4 to 0.5 m | none, except the function close-ups: 56 to 100 % of frames, by 56 to 103 mm (the pose leans past its feet) |
| Ankle tie rod would have to change length by | 28 mm | 0 to 34 mm |
| Fastest joint | about 200 to 215 degrees per second (foot) | up to 248 degrees per second (arm) |
| Shells touching | none | thigh front and rear shells meet in the deep-knee poses (factory 3, hospital 2, three function shots): the rig's knee linkage goes where the CAD's cannot |

Caveats on the measurement: the "sinks 450 to 500 mm" figures for factory 2 and hospital 1, and the 243 mm for the
put-down close-up, are the ground ray landing on something above the feet (a kerb, a counter), not the robot under the
floor. Factory 3 and hospital 2 have the robot off the ground (carried or seated), so the foot figures do not apply.

In short: the upper-body acting is usable; anything that walks is a walk cycle slid along the floor, with no weight
transfer. That cannot be repaired by adjusting constraints, because the rig has nothing that knows where the floor is.

## What makes it physically proper

Use the simulator for anything that moves the whole body. That pipeline already exists in the studio project:

- `hyperspawn-studio/forge/blender/wbc_bind2.py` builds a Blender model in which every simulated body has an empty
  (`drv_<body>`) keyed with that body's pose from an Isaac Lab rollout: gravity, contact and friction are whatever the
  simulator computed. Feet, ankle rods and the knee linkages come from the physics. Two such models exist:
  `assets/dropbear_hands_t2m.blend` (1,751 frames at 25 fps: walk, squat, turn) and `dropbear_hands_wbc2.blend`
  (501 frames, walk).
- `tools/bl_bind_rig.py` now puts the shells on those models ("sim" binding): each shell is parented to the empty of
  the body it mounts on. The simulator's body frames and this project's CAD frames agree to 0.00 mm and 0.03 degrees
  across 45 bodies, so there is no fitting and no drift. `out/scene/Dropbear_Carapace_sim_t2m.blend` is that model
  wearing Mk.9.
- About sixty more simulated clips sit un-exported in `dropbear-wbc/logs` (walks, squats, lunges, dance, kick,
  jumping jacks, one-foot balance). Each becomes a Blender model through `tools/export_web_rollout.py` and
  `wbc_bind2.py`.

What stays hand-made in those models: fingers (a relaxed curl), the head's look-around, and the hands' mass.
Known from the studio's own notes: the tracking policy plants its feet, so the "jump" and "kick" clips do not leave
the ground, and the squat barely bends.

## Making it lighter to render

- **Join meshes per bone.** 4,253 objects for about 60 rigid groups means 4,253 transforms to evaluate every frame;
  the head's 2,804 objects move as one. Joining per bone (keeping materials) would cut evaluation and draw cost by
  roughly the object count. Not done yet: it needs a derived file per scene and a check that nothing animated is
  merged.
- **Thin the hands.** 1.9 million vertices for two hands that are a few hundred pixels tall.
- **Shadows are the expensive part on this laptop.** With 23 lights casting shadows over the robot each frame was a
  77 W burst and the machine cut out twice. One shadow-casting light over the robot alone at 1920 x 1080 is 36 W and
  55 C (`tools/bl_bind_rig.py`, studio set).

## Making many videos and variants

- Shots: `tools/teaser.py` re-renders the twenty teaser shots (`--colorway bone|obsidian|stealth`, `--res`, `--tag`
  to keep versions apart). Good for the kitchen, hospital and close-up acting; not for walking.
- Physics shots: any simulator-driven model plus the studio set in `tools/bl_bind_rig.py` (follow camera, floor at the
  feet's contact height, ground squares so travel is visible).
- The studio's own shot engine (`hyperspawn-studio/forge/shot.py`) takes a `"blend"` path in its shot specs, with
  worlds, camera moves, treatments and variant sets already built. Pointing it at
  `Dropbear_Carapace_sim_t2m.blend` gives all of those with the shells on. Not run yet from here; its shadow and
  sample settings need the same temperature gate before it is safe on this machine.
