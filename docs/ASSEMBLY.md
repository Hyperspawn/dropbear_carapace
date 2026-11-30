# CARAPACE Mk.9: fitting the shells

Nothing here has been printed or fitted yet. This is the intended procedure for the first fit; expect to adjust it.

## 1. Buy

| Item | Needed | Order (10 % spare) |
|---|---|---|
| Countersunk ring magnet, 12 mm diameter x 3 mm, M3 countersink, N42 | 132 | 146 |
| Steel disc, 12 mm diameter x 1 mm (mild steel, not stainless) | 132 | 146 |
| M3 T-nut for 20 x 20 extrusion (slot 6) | 47 | 52 |
| M3 x 6 countersunk screw (magnet to T-nut) | 47 | 52 |
| M3 x 8 countersunk thread-forming screw for plastic (magnet to saddle) | 85 | 94 |
| Cyanoacrylate gel (discs into cups) | 1 tube | |
| Adhesive for the saddles: 5-minute epoxy on printed and aluminium parts; thin double-sided tape (0.25 mm or less) on motor housings you may want to clean off later | | |

**Correction, 2026-11-17 (found in the Mk.10 to Mk.13 review).** The saddle screw above is wrong for 35 of the 85 saddles. A saddle's pilot hole is its height less 0.8 mm (7 mm at most) and the magnet takes 3 mm of the screw, so M3 x 8 needs a saddle 5.8 mm or taller. For this set buy **50 M3 x 8** and **26 M3 x 6** thread-forming screws (plus spares); use M3 x 6 on every saddle under 5.8 mm (heights are in `out/manifest.json`, `height_mm`). **9 saddles are under 3.8 mm and take no screw**: bond the magnet to them or move the mount: HP-L mount 4 (3.4 mm), HP-R mount 4 (3.4 mm), PF mount 3 (3.2 mm), RL-L mount 4 (2.9 mm), RL-R mount 4 (2.9 mm), SR-L mount 1 (3.2 mm), SR-R mount 1 (3.2 mm), UI-L mount 1 (3.4 mm), UI-R mount 1 (3.4 mm). `tools/report.py` now writes the screw per saddle into `out/MOUNTS.md` the next time it runs.

The magnet and disc are catalogue sizes. Check the countersink of the magnets you buy takes an M3 countersunk head flush: a proud screw head stops the disc from seating on the magnet.

## 2. Print the coupon first

`out/print/test/mount_coupon.stl` (`tools/coupon.py`) is a strip of shell skin with three bosses, bores 12.2 / 12.4 / 12.6 mm; the clipped corner marks the 12.2 end. The shells use 12.4.

1. Print it in the material you will use, skin on the bed.
2. Glue a disc into the floor of each cup. It must sit flat, 2 mm below the rim.
3. Screw a magnet to a T-nut on any extrusion and drop each cup over it. The right bore goes on without force and does not rattle.
4. If that is not the 12.4 one, set `CUP_R` in `panelgen/mounts.py` to half the bore that fits and rebuild before printing shells.
5. Pull the coupon straight off with a luggage scale. Write the force down: section 6 uses it.

## 3. Print

Shells: `out/print/panels`, one STL each, already turned to the print orientation; supports off the outer face. Saddles: `out/print/saddles`, flat side down, no supports, 100 % infill. Print one shell and its saddles, fit it (sections 4 and 5), and only then print the rest. Start with `SFU` (small, three frame mounts on the shin extrusion), then `FA` (forearm cuff, three saddles) to try the saddle method.

## 4. Prepare each shell

1. Glue a steel disc into every cup. Press it home on a flat tool so it sits square.
2. Frame mounts (T-slot rows in `out/MOUNTS.md`): put a magnet on a T-nut in the listed slot at the listed distance, screw loose.
3. Saddle mounts: screw a magnet onto each saddle of this shell (M3 x 8, the pilot hole is 2.5 mm). The saddle file name gives the shell and the mount number, for example `TR-L_seat3`; `out/fit/<shell>.png` shows where each numbered saddle sits on the robot.

## 5. Fit: the shell is the jig

1. Snap every saddle of the shell, magnet first, into its cup on the shell. Its moulded underside now faces the robot.
2. Put adhesive on the saddle undersides.
3. Offer the shell up to the robot. Where it has frame mounts, let those magnets find their cups first: they locate the shell. Where it has only saddles, each underside is a negative of the part below and settles into one position: rock the shell until all of them seat.
4. Hold until the adhesive grabs, then leave the shell in place for the full cure.
5. Lift the shell off, tighten the T-nut screws, snap it back on.

Order on the robot (inner layers first), and the reverse to strip it:

- **Torso core:** `FL`, `RL`
- **Torso plates:** `AB`, `CH`, `LB`, `BK`, `BU`
- **Belt:** `PF`, `PB`
- **Hips:** `HP`
- **Thighs:** `TR`, `TF`
- **Shins:** `SR`, `SFU`, `SFL`
- **Feet:** `FT`
- **Shoulders:** `SH`
- **Upper arms:** `UA`, `UI`
- **Forearms:** `FA`, `FI`

## 6. Hold test

Design target: every shell stays on when pulled straight off with 10 times its own weight. That is a target chosen here, not a measured load from the robot. Hang the test weight from the fitted shell with tape and string; if it comes off, add a mount or use a stronger magnet grade before walking the robot.

| Shell | Mass g | Mounts | Test weight g | Needed per mount N |
|---|---|---|---|---|
| AB | 76 | 4 | 759 | 1.9 |
| BK-L | 32 | 3 | 317 | 1.0 |
| BK-R | 32 | 3 | 317 | 1.0 |
| BU-L | 39 | 3 | 392 | 1.3 |
| BU-R | 39 | 3 | 392 | 1.3 |
| CH-L | 99 | 4 | 993 | 2.4 |
| CH-R | 99 | 4 | 993 | 2.4 |
| FA-L | 26 | 3 | 261 | 0.9 |
| FA-R | 26 | 3 | 261 | 0.9 |
| FI-L | 13 | 3 | 131 | 0.4 |
| FI-R | 13 | 3 | 131 | 0.4 |
| FL-L | 64 | 3 | 641 | 2.1 |
| FL-R | 64 | 3 | 641 | 2.1 |
| FT-L | 36 | 3 | 363 | 1.2 |
| FT-R | 36 | 3 | 363 | 1.2 |
| HP-L | 30 | 4 | 301 | 0.7 |
| HP-R | 30 | 4 | 301 | 0.7 |
| LB | 59 | 3 | 589 | 1.9 |
| PB | 78 | 4 | 781 | 1.9 |
| PF | 33 | 3 | 332 | 1.1 |
| RL-L | 63 | 4 | 629 | 1.5 |
| RL-R | 63 | 4 | 629 | 1.5 |
| SFL-L | 38 | 3 | 384 | 1.3 |
| SFL-R | 38 | 3 | 384 | 1.3 |
| SFU-L | 47 | 3 | 467 | 1.5 |
| SFU-R | 47 | 3 | 467 | 1.5 |
| SH-L | 83 | 4 | 832 | 2.0 |
| SH-R | 83 | 4 | 832 | 2.0 |
| SR-L | 82 | 4 | 816 | 2.0 |
| SR-R | 82 | 4 | 816 | 2.0 |
| TF-L | 151 | 4 | 1512 | 3.7 |
| TF-R | 151 | 4 | 1512 | 3.7 |
| TR-L | 72 | 4 | 720 | 1.8 |
| TR-R | 72 | 4 | 720 | 1.8 |
| UA-L | 72 | 4 | 719 | 1.8 |
| UA-R | 72 | 4 | 719 | 1.8 |
| UI-L | 42 | 3 | 423 | 1.4 |
| UI-R | 42 | 3 | 423 | 1.4 |

The most loaded mount needs 3.7 N (378 g-force). Compare that with the pull you measured on the coupon in section 2.

## 7. Before the robot moves

- The carry handle is gone: lift the robot by its frame, never by a shell.
- Turn the head through its full travel by hand and watch the top edges of the chest and upper back plates: that travel is not in the clearance audit.
- Move each arm and leg through its range slowly once with the shells on.
- For the first walks, tie each leg shell to the frame with a short lanyard through a rib.
- The hip and knee motors on the real robot differ from this CAD: check `HP`, `TF`, `TR`, `PF`, `PB` against the hardware before gluing their saddles.
