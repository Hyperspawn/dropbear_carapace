---
license: cc-by-nc-sa-4.0
tags:
  - robotics
  - humanoid
  - 3d-printing
  - generative-design
  - blender
pretty_name: Dropbear CARAPACE data
---

# Dropbear CARAPACE data

The large files behind [**Hyperspawn/dropbear_carapace**](https://github.com/Hyperspawn/dropbear_carapace): the
generative body shells of **Dropbear**, an open 3D-printed humanoid. They are 38 magnetic shells, generated from the
robot's real geometry and held by magnets in the T-slots of its own 20 x 20 extrusions. Fetch them with the
repository's `python tools/fetch_data.py --groups print,scenes,teaser`, which checks each file's SHA-256 against
`data_manifest.json`.

| folder | contents |
|---|---|
| `print/mk16/panels/` | the current set (Mk.16 "APEX"): 38 shells as STL, millimetres, ready for a slicer |
| `print/mk16/saddles/` | the printed saddles that hold a magnet where no extrusion runs under a shell |
| `scenes/mk9/` | the Blender scenes frozen with Mk.9 "stealth": the stealth and bone looks, the rigged robot wearing the set, the simulator-driven clip scene |
| `versions/mk9/teaser/` | teaser clips rendered with Mk.9 on the rigged robot |

The robot meshes the shells are built on are in [Hyperspawn/dropbear-cad-data](https://huggingface.co/datasets/Hyperspawn/dropbear-cad-data).

Nothing here has been printed or fitted on the robot yet. The clearances are measured in the CAD, at rest and through
recorded motions.

Licence: CC BY-NC-SA 4.0, noncommercial use only. Sharing and remixing are welcome, with credit and under the same
terms. For commercial use, contact [Hyperspawn](https://hyperspawn.co) (priyanshu@hyperspawn.co). "Dropbear" and
"Hyperspawn" are trademarks.
