<p align="center"><img src="versions/lineup_hero.jpg" alt="Mk.10 GHOST, Mk.11 FORGE, Mk.12 EXO and Mk.13 APEX side by side" width="100%"></p>

# dropbear_carapace

Generative body panels for Dropbear: four design languages, sixteen versions.

[Dropbear](https://github.com/Hyperspawn/Dropbear) › [Hardware](https://github.com/Hyperspawn/dropbear_hardware) › **dropbear_carapace**

[![code: PolyForm Noncommercial](https://img.shields.io/badge/code-PolyForm%20Noncommercial%201.0-1f6feb)](LICENSE) [![assets: CC BY-NC-SA 4.0](https://img.shields.io/badge/assets-CC%20BY--NC--SA%204.0-8250df)](LICENSE-ASSETS)

CARAPACE is the body shell of the Dropbear humanoid, designed on top of its structure. It is a set of 38 3D-printable
shells made of flat, taut facets that sit a few millimetres off the frame, held by magnets in the T-slots of the
robot's own 20 x 20 extrusions. No shell is drawn by hand. The generator here builds every one from the robot's real
geometry: it finds the surface to cover, keeps clear of every moving part through recorded motions, places the
magnets, and writes print-ready STLs.

Sixteen versions in sixteen days, and four design languages on one shell set. **The git history is the design
history**: each version is a dated, tagged commit with its generator, its numbers and its pictures.

<p align="center"><img src="versions/timeline_hero_34.jpg" alt="Mk.1 to Mk.9 side by side" width="100%"></p>

```bash
git log --oneline --reverse                  # Mk.1 "blades" (2026-11-14) ... Mk.16 "APEX / ankle B out" (2026-11-30)
git diff mk9 mk13 -- panelgen/variants.py    # a design language is a rule set: GHOST, FORGE, EXO, APEX
git checkout mk7                             # the generator exactly as it built Mk.7
```

## Current: Mk.16 "APEX" on Dropbear v2

<table><tr>
<td width="50%"><img src="docs/images/mk16_hero.jpg" alt="Mk.16 APEX, front three-quarter"></td>
<td width="50%"><img src="docs/images/mk16_back.jpg" alt="Mk.16 APEX, back"></td>
</tr></table>

The APEX language is gloss black with a raised titanium keel and one light line from shoulder to toe. It is regenerated
on the final hardware from [dropbear_cad](https://github.com/Hyperspawn/dropbear_cad), with the new motors, the re-made
brackets and ankle motor B moved 10 mm out. The set is 38 shells, 2286 g of PLA-CF and 126 magnet mounts. Clearance
is 0.5 mm at rest, 0.8 mm moving and 0.1 mm between shells. The mount list is in [out/manifest.json](out/manifest.json),
and how to fit the set, with the buy list and the hold test, is in [docs/ASSEMBLY.md](docs/ASSEMBLY.md).

## Every version

| Version | Date | Shells | Coverage | Shell mass (PLA-CF) | What changed |
|---|---|---|---|---|---|
| [Mk.16 "APEX / ankle B out"](../../tree/mk16) | 2026-11-30 | 38 | - | 2286 g | regenerated after ankle motor B moved 10 mm out |
| [Mk.15 "APEX / final hardware"](../../tree/mk15) | 2026-11-29 | 38 | - | 2323 g | on the re-made brackets (dropbear_cad) |
| [Mk.14 "APEX / final actuators"](../../tree/mk14) | 2026-11-29 | 38 | - | 2184 g | around the final motors |
| [Mk.13 "APEX"](../../tree/mk13) | 2026-11-17 | 38 | - | 2216 g | gloss black, titanium keel, one light line |
| [Mk.12 "EXO"](../../tree/mk12) | 2026-11-17 | 38 | - | 2069 g | graded honeycomb over a bronze frame, cyan lines |
| [Mk.11 "FORGE"](../../tree/mk11) | 2026-11-17 | 38 | - | 2194 g | chamfered hard facets, tungsten grey, orange inlays |
| [Mk.10 "GHOST"](../../tree/mk10) | 2026-11-17 | 38 | - | 2268 g | soft, line-free, satin white |
| [Mk.9 "stealth"](../../tree/mk9) | 2026-11-17 | 38 | 59 % | 2228 g | all black, light lines, belt ring, shoe shells |
| [Mk.8 "hands"](../../tree/mk8) | 2026-11-16 | 38 | 59 % | 2209 g | real hands, a complete magnet fitting system, the teaser re-rendered |
| [Mk.7 "yoke"](../../tree/mk7) | 2026-11-16 | 40 | 60 % | 2371 g | chest plates over the collar struts; versioning starts |
| [Mk.6 "collar"](../../tree/mk6) | 2026-11-16 | 38 | 56 % | 2254 g | breastplate up to the collar struts; Blender scene frozen from here on |
| [Mk.5 "shield"](../../tree/mk5) | 2026-11-16 | 34 | 53 % | 2066 g | torso as three surfaces: a power core with V trusses |
| [Mk.4 "cuirass"](../../tree/mk4) | 2026-11-16 | 34 | 57 % | 2231 g | torso redone with a lower top line |
| [Mk.3 "facet"](../../tree/mk3) | 2026-11-16 | 34 | 66 % | 2659 g | flat-faced shells tight to the frame; magnets on T-nuts in the slots |
| [Mk.2 "wrap"](../../tree/mk2) | 2026-11-15 | 54 | 78 % | 3193 g | wrap shells on a free-form envelope, glued magnet towers |
| [Mk.1 "blades"](../../tree/mk1) | 2026-11-14 | 34 | 37 % | - | the first set (renders only) |

Coverage is the share of the visible body that is shell, with the head and hands left out, ray-cast from 36 outside
viewpoints (`tools/coverage.py`). What each version was, its numbers and the feedback that led to the next one are in
[VERSIONS.md](VERSIONS.md). [versions/index.html](versions/index.html) shows every render of every version, and the
design-control sheets of the four languages are in [docs/versions/](docs/versions).

## Quick start

```bash
git clone https://github.com/Hyperspawn/dropbear_carapace && cd dropbear_carapace
pip install -r requirements.txt               # numpy 1.x + embreex: see the comments in the file
python tools/fetch_data.py                    # the robot the shells are built on (~350 MB, SHA-256 checked)
python tools/build.py                         # build the current set (Mk.16) -> out/print/panels/*.stl, out/manifest.json
CARAPACE_MK=Mk.12 python tools/build.py       # another design language on the same shell set
python tools/fetch_data.py --groups print     # or take the finished Mk.16 STLs
```

A new version: write its rules in `panelgen/variants.py`, then `python tools/mk.py mk17` builds it, renders it in the
garage (Blender) and freezes it under `versions/mk17/`.

`tools/fetch_data.py --groups scenes,teaser` also fetches the Blender scenes frozen with Mk.9 and its teaser clips
(1.8 GB). Each version picks its hardware itself (Mk.14 on: Dropbear v2); `CARAPACE_ROBOT_DATA` overrides it (`data/robot` =
the CAD as designed, `data/robot_final2` = Dropbear v2), and `BLENDER` points at Blender 5.x for the renders.

## How it works

| Stage | Where | What it does |
|---|---|---|
| Hardware | `panelgen/hw.py`, `panelgen/kin.py` | the robot's bodies, joints and frames, posed from the CAD or from recorded motions |
| Regions | `panelgen/region.py`, `panelgen/frame.py` | the surface to cover on each limb segment, and the extrusions under it |
| Shells | `panelgen/panel.py`, `panelgen/panels.py`, `panelgen/design.py` | taut faceted shells a few mm off the frame, split where joints move |
| Mounts | `panelgen/mounts.py` | magnets on T-nuts in the slots; printed saddles where no extrusion runs |
| Languages | `panelgen/variants.py` | GHOST, FORGE, EXO and APEX as rule sets (forms, lines, colourways) |
| Checks | `tools/check.py`, `tools/coverage.py`, `tools/limbgap.py` | clearance at rest and through motions, coverage, gaps between limbs |
| Pictures | `tools/mk.py`, `tools/hero.py` + `bl_hero.py`, `tools/study.py`, `tools/lineup.py`, `tools/gallery.py` | Cycles renders, study sheets, line-ups, the version gallery |
| Versions | `tools/snapshot.py` | freezes a version (generator, reports, renders) under `versions/mk<N>/` |

## What this does not prove

- No shell has been printed or fitted on the robot yet. The clearances are measured in the CAD, at rest and through
  simulator motions, so expect to adjust the first fit.
- Masses assume PLA-CF at a 1.0 mm skin. The magnet hold is a design value, not a test result. The hold test to run
  is in [docs/ASSEMBLY.md](docs/ASSEMBLY.md).
- Coverage was not re-measured after Mk.9. The design languages kept Mk.9's shell set.

## How it fits

Part of **Hardware** (CAD, printed parts, BOM, electronics and firmware). Hub: [dropbear_hardware](https://github.com/Hyperspawn/dropbear_hardware). Neighbours: [dropbear_hardware](https://github.com/Hyperspawn/dropbear_hardware), [dropbear_cad](https://github.com/Hyperspawn/dropbear_cad), [dropbear_printables](https://github.com/Hyperspawn/dropbear_printables), [dropbear_bom](https://github.com/Hyperspawn/dropbear_bom), [dropbear_electronics](https://github.com/Hyperspawn/dropbear_electronics), [dropbear_firmware](https://github.com/Hyperspawn/dropbear_firmware), [Dropbear-Neck-Assembly](https://github.com/Hyperspawn/Dropbear-Neck-Assembly), [dropbear-feet](https://github.com/Hyperspawn/dropbear-feet).
The whole ecosystem: [Dropbear](https://github.com/Hyperspawn/Dropbear) (start there) · docs: [dropbear_docs](https://github.com/Hyperspawn/dropbear_docs).

## Credits

CARAPACE was designed for Dropbear's own CAD (Hyperspawn) and generated by the code here. Built on trimesh, shapely, embreex, manifold3d and scikit-image; rendered in Blender.

## Licence

Code: [PolyForm Noncommercial 1.0.0](LICENSE). Everything else (CAD, models, docs, images, video, data, weights): [CC BY-NC-SA 4.0](LICENSE-ASSETS). Noncommercial use, sharing and remixing are welcome; commercial use needs a license from [Hyperspawn](https://hyperspawn.co) (priyanshu@hyperspawn.co). "Dropbear" and "Hyperspawn" are trademarks: see [TRADEMARKS.md](TRADEMARKS.md).
