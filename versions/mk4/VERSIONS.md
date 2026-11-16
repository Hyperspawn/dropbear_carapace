# CARAPACE versions

One entry per redo of the shell set, newest first. The live generator (`panelgen/`, `tools/`) always builds the newest
version; its name is `panelgen.VERSION` and is printed at the top of `out/PARTS.md` and `out/MOUNTS.md`.

## How versions are kept

1. A version gets a new Mk number whenever shells change shape, count or mounting. Renders or documentation alone do
   not bump it.
2. Before work starts on the next version, freeze the current one: `.venv\Scripts\python tools\snapshot.py mk<N>`.
   That copies the generator, README, this file, the reports of that build and its renders to `versions/mk<N>/`.
   A frozen folder is never edited afterwards (the tool refuses to overwrite one).
3. STLs and assembly meshes are not frozen (about 1 GB per set). To get an old set back, copy that version's
   `panelgen/` and `tools/` over the live ones (freeze the live version first), then run `tools\build.py`.
4. Every entry below records what it is, the measured numbers, and the feedback that led to the next one.

Coverage is always the same measurement: share of the visible body that is shell, head and servo forearms left out,
ray-cast from 36 outside viewpoints (`tools/coverage.py`).

| Version | Date | Shells | Coverage | Shell mass (PLA-CF) | Kit on robot | Frozen at |
|---|---|---|---|---|---|---|
| **Mk.4 "cuirass"** (current) | 2026-11-16 | 34 | 57 % | 2231 g | 2.99 kg | `versions/mk4/` |
| Mk.3 "facet" | 2026-11-16 | 34 | 66 % | 2659 g | 3.48 kg | `versions/mk3/` |
| Mk.2 "wrap" | 2026-11-15 | 54 | 78 % | 3193 g | about 4.2 kg | `versions/mk2/` |
| Mk.1 "blades" | 2026-11-14 | 34 | 37 % | not recorded | not recorded | `versions/mk1/` (renders only) |

## Mk.4 "cuirass" (2026-11-16, current)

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

Feedback: none yet.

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
