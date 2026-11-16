# CARAPACE Mk.5 parts list

- Coverage: **53 %** of the visible body with head and servo forearms left out (the figure comparable with Mk.4's 57 %, Mk.3's 66 %, Mk.2's 78 % and Mk.1's 37 %); **55 %** with the servo forearms counted, which this set now covers. Ray casting from 36 outside viewpoints (`tools/coverage.py`). Per zone: torso 50 %, pelvis 0 %, arm 75 %, hand 88 %, hip 26 %, thigh 65 %, shin 55 %, foot 39 %.
- Shells: **34**, total **2066 g** in PLA-CF at 1.0 mm skin (about 1136 g in a foaming LW-PLA at roughly 55 % density)
- Mounts: **119** in all. **39** sit on the frame's T-slots (nothing printed: a magnet on a T-nut). **80** sit on printed saddles where there is no extrusion under the shell (235 g of saddles printed solid).
- Hardware: 119 countersunk ring magnets 12 x 3 mm (M3), 119 steel discs 12 x 1 mm, 39 M3 T-nuts for 2020 extrusion with M3 x 6 countersunk screws, 80 M3 x 8 thread-forming screws: about 495 g
- Whole kit on the robot: about **2.80 kg**
- Harness raceway moulded into the shells: **0.69 m**, 14 cable-tie stations

Clearances are the smallest sampled distance (mm) to the robot's hardware or to a shell on another body: *rest* = standing pose, *moving* = worst case over the single-limb joint sweeps in `tools/check.py`. Sampling accuracy is about 1 mm. The mount bosses are left out of the rest figure against the body they sit on (they reach down to the frame by design). Size is the shell's bounding box in its print frame. Standoff is the distance from the frame face (or saddle top) to the shell's outer surface.

| ID | Part | Tone | Mass g | Size mm | Fits 256 bed | T-slot mounts | Saddle mounts | Standoff mm | Raceway mm | Clearance rest | Clearance moving |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AB | Sternum blade | body | 76 | 248 x 192 x 26 | yes | 4 | 0 | 17-24 | 0 | 5.4 | - |
| BK-L | Back plate | body | 31 | 166 x 146 x 40 | yes | 0 | 3 | 5-5 | 0 | 3.4 | 27.1 |
| BK-R | Back plate | body | 31 | 166 x 146 x 40 | yes | 0 | 3 | 5-5 | 0 | 3.5 | 27.4 |
| CH-L | Chest plate | body | 64 | 173 x 168 x 41 | yes | 3 | 0 | 19-29 | 0 | 4.1 | 17.2 |
| CH-R | Chest plate | body | 64 | 173 x 168 x 41 | yes | 3 | 0 | 19-29 | 0 | 4.1 | 17.0 |
| FA-L | Forearm cuff | body | 35 | 105 x 96 x 79 | yes | 0 | 3 | 5-5 | 0 | 1.9 | 7.6 |
| FA-R | Forearm cuff | body | 35 | 105 x 96 x 79 | yes | 0 | 3 | 5-5 | 0 | 2.2 | 7.1 |
| FL-L | Flank, front (wraps the lower front corner of the core) | dark | 58 | 242 x 119 x 77 | yes | 1 | 2 | 5-30 | 0 | 5.2 | - |
| FL-R | Flank, front (wraps the lower front corner of the core) | dark | 58 | 242 x 119 x 77 | yes | 1 | 2 | 5-30 | 0 | 5.1 | - |
| FT-L | Toe shell | body | 37 | 178 x 114 x 49 | yes | 0 | 3 | 5-5 | 0 | 2.7 | 22.1 |
| FT-R | Toe shell | body | 37 | 178 x 114 x 49 | yes | 0 | 3 | 5-5 | 0 | 2.0 | 16.2 |
| GA-L | Gauntlet | dark | 58 | 152 x 86 x 70 | yes | 0 | 4 | 5-5 | 0 | 2.6 | 7.7 |
| GA-R | Gauntlet | dark | 58 | 152 x 86 x 70 | yes | 0 | 4 | 5-5 | 0 | 2.5 | 7.6 |
| HP-L | Hip cap | body | 35 | 128 x 119 x 83 | yes | 0 | 4 | 5-5 | 0 | 4.2 | 8.8 |
| HP-R | Hip cap | body | 35 | 128 x 119 x 83 | yes | 0 | 4 | 5-5 | 0 | 4.0 | 8.8 |
| LB | Lumbar blade | body | 55 | 186 x 128 x 29 | yes | 3 | 0 | 27-28 | 0 | 4.9 | - |
| PB | Belt, rear plate (over the two rear hip motors) | dark | 82 | 183 x 183 x 158 | yes | 0 | 3 | 5-5 | 0 | 1.9 | 6.1 |
| PF | Belt blade (carries the breastplate's V down the pelvis) | body | 33 | 130 x 115 x 23 | yes | 2 | 1 | 5-16 | 0 | 2.0 | 22.4 |
| RL-L | Flank, rear | dark | 58 | 250 x 113 x 56 | yes | 0 | 4 | 5-5 | 150 | 4.2 | 26.1 |
| RL-R | Flank, rear | dark | 58 | 250 x 113 x 56 | yes | 0 | 4 | 5-5 | 150 | 5.2 | 26.2 |
| SFL-L | Greave, lower | body | 29 | 159 x 98 x 48 | yes | 2 | 1 | 5-9 | 0 | 5.2 | 6.2 |
| SFL-R | Greave, lower | body | 29 | 159 x 98 x 48 | yes | 2 | 1 | 5-9 | 0 | 5.2 | 4.4 |
| SFU-L | Greave, upper | body | 47 | 173 x 96 x 50 | yes | 3 | 0 | 8-32 | 0 | 4.6 | 7.5 |
| SFU-R | Greave, upper | body | 47 | 173 x 96 x 50 | yes | 3 | 0 | 8-32 | 0 | 4.5 | 8.0 |
| SH-L | Shoulder shell | body | 83 | 154 x 144 x 105 | yes | 0 | 4 | 5-5 | 0 | 3.2 | 7.0 |
| SH-R | Shoulder shell | body | 83 | 154 x 144 x 105 | yes | 0 | 4 | 5-5 | 0 | 3.0 | 7.1 |
| SR-L | Calf shell | dark | 82 | 247 x 126 x 97 | yes | 0 | 4 | 5-5 | 0 | 5.2 | 4.6 |
| SR-R | Calf shell | dark | 82 | 247 x 126 x 97 | yes | 0 | 4 | 5-5 | 0 | 5.3 | 3.7 |
| TF-L | Thigh shell, front and outboard | body | 152 | 245 x 170 x 127 | yes | 4 | 0 | 16-27 | 194 | 3.7 | 5.8 |
| TF-R | Thigh shell, front and outboard | body | 152 | 245 x 170 x 127 | yes | 4 | 0 | 16-27 | 194 | 2.0 | 5.8 |
| TR-L | Thigh shell, rear | dark | 72 | 187 x 137 x 71 | yes | 2 | 2 | 5-17 | 0 | 3.2 | 6.5 |
| TR-R | Thigh shell, rear | dark | 72 | 187 x 137 x 71 | yes | 2 | 2 | 5-17 | 0 | 3.6 | 6.2 |
| UA-L | Upper-arm shell | body | 69 | 197 x 118 x 84 | yes | 0 | 4 | 5-5 | 0 | 2.8 | 7.6 |
| UA-R | Upper-arm shell | body | 69 | 197 x 118 x 84 | yes | 0 | 4 | 5-5 | 0 | 2.8 | 7.1 |
