# CARAPACE Mk.10 to Mk.13 at a glance

Four design languages on the Mk.9 shell set, built 2026-11-17. Values are the ones in the code
(`panelgen/variants.py`, `panelgen/panel.py`); numbers are from each version's own build (`out/stage/<tag>/numbers.json`).
A longer design-control sheet per version, from a two-specialist review with every finding checked against the code,
is next to this file (`mk10.md` to `mk13.md`) once the review has finished.

| | Mk.9 stealth | Mk.10 GHOST | Mk.11 FORGE | Mk.12 EXO | Mk.13 APEX |
|---|---|---|---|---|---|
| Idea | all black, light accents | minimal consumer | precision industrial | exposed cybernetic | flagship |
| Outline corners | 5 mm radius | 12 mm radius (8 on small shells) | 8 mm chamfer (5 on small shells), eased 1.2 mm | 6 mm radius | 8 mm radius (5 on small shells) |
| Rolled outer edge | 1.6 mm | 2.2 mm | 1.1 mm | 1.4 mm | 1.8 mm |
| Blend between facets | body 3 mm, legs 2.5, hip 4, arms and shoulders 8 | body 7, legs 8, hip 9, arms and shoulders 13 | body 3, legs 2.5; arms, shoulders and hips 2.5 (hard) | as Mk.9 | as Mk.9, shoulders 10, hip 6 |
| Drawn lines | chest line, centre lines on sternum and lumbar blades, thigh chevron, belt line | none | Mk.9's, plus a border line 6 mm inside every shell's edge (1.3 x 0.55 mm) | Mk.9's | border line 5 mm inside the edge on the eight large body shells; centre lines replaced by the raised keel |
| Skin openings | flank vents | flank vents | flank vents | flank vents, plus honeycomb (12 mm pitch, graded from solid at the rim) on thighs front and rear, calves, upper arms, rear flanks, rear belt plate: 11 to 28 % of each of those shells is open | flank vents |
| Accent channels (6 x 0.6 mm) | shoulder, thigh, toe | sternum status bar, shoulder bar, toe | chest line, shoulder, thigh, toe, as orange inlays | chest V, shoulder, thigh, shin keel, toe | chest V, shoulder, upper arm, thigh, upper and lower greave, toe |
| Relief | none | none | none | none | keel raised 2.2 mm along the centre of the sternum, belt and lumbar blades |
| Shell finish | black, two sheens | satin white under clear coat; graphite seconds | tungsten-grey coating; matte black seconds | matte black; gloss black seconds | gloss black under clear coat; satin titanium keel, forearm cuffs and flanks |
| Frame finish | black anodised | graphite anodised | raw aluminium | bronze anodised | black anodised |
| Accent | white light | warm white light | signal orange (paint, not light) | cyan light | ember red light |
| Shells | 38 | 38 | 38 | 38 | 38 |
| Shell mass, PLA-CF | 2228 g | 2268 g | 2194 g | 2069 g | 2216 g |
| Magnet mounts (T-slot + saddle) | 132 (47 + 85) | 134 (47 + 87) | 130 (47 + 83) | 132 (47 + 85) | 132 (47 + 85) |
| Shells that failed to build / under 3 mounts / not watertight | none | none | none | none | none |

The same in all five: 1.0 mm skin on honeycomb ribs with a 5 mm return flange, 1.2 mm shut-lines, the outlines (where
the shells start and stop, set by the frame's struts and the swept joints), magnets on M3 T-nuts in the frame's slots
with printed saddles where there is no extrusion, harness raceways in the rear flank and thigh shells, head and hands
left as they are.

## What is checked and what is not

- Built: all four at full resolution with every mount; the numbers above are from those builds.
- Pictured: path-traced in the garage set, front and rear three-quarter views (`out/renders/<tag>/`,
  `versions/lineup_hero.jpg`, `versions/lineup_back.jpg`).
- The shells are trimmed against swept hardware and against each other by construction, as in Mk.9. The independent
  clearance audit (`tools/check.py`) has been run for a version only if `out/stage/<tag>/clearance.json` exists.
  Mk.13 (run 2026-11-17 16:18): smallest gap at rest 2.0 mm (Mk.9: 1.9); in motion every shell is at or above its
  Mk.9 value except the cases Mk.9 already has: the open right hand against the right chest plate at full elbow
  flexion (0.4 mm), the open hands against the hip caps and thigh shells in some hip poses (0.0 to 0.1 mm), and a
  toe shell against the other foot when the legs cross (0.2 mm). The raised keel changes nothing measurable (sternum
  blade 5.1 mm at rest, 10.7 mm in motion).
  Mk.11 (run 16:24): smallest gap at rest 2.0 mm, and no shell is more than 1 mm tighter than in Mk.9 anywhere under
  4 mm; the same hand cases remain.
  Mk.10 (run 16:29): smallest gap at rest 1.9 mm, nothing more than 1 mm tighter than Mk.9; the two thigh shells
  come within 0.3 mm of each other when the legs cross (Mk.9: 0.7 mm; the audit is good to about 1 mm).
  Mk.12 (run 16:34): smallest gap at rest 1.9 mm; one shell is tighter than in Mk.9: the left thigh shell is 2.4 mm
  from its own bearing strap at rest (Mk.9: 3.9 mm). The same hand cases remain.
  So all four carry Mk.9's known limits (open hands against chest plate, hip caps and thigh shells in a few poses;
  toe shell against the other foot with the legs crossed) and add no new contact.
- Coverage was not re-measured. Outlines are Mk.9's (59 %); EXO's open honeycomb lowers it.
- Nothing is printed. The honeycomb, the 1.1 mm edges, the border lines and the relief are untested on a printer.
- Accent channels are inlay channels: there is no LED, diffuser or wiring design behind them.
- The finishes are render materials. Anodising the frame and coating the shells are real processes, not yet specified.
