# CARAPACE Mk.7 parts list

- Coverage: **60 %** of the visible body with head and servo forearms left out (the figure comparable with Mk.6's 56 %, Mk.5's 53 %, Mk.4's 57 %, Mk.3's 66 %, Mk.2's 78 % and Mk.1's 37 %); **61 %** with the servo forearms counted, which this set now covers. Ray casting from 36 outside viewpoints (`tools/coverage.py`). Per zone: torso 62 %, pelvis 0 %, arm 84 %, hand 89 %, hip 27 %, thigh 65 %, shin 58 %, foot 39 %.
- Shells: **40**, total **2371 g** in PLA-CF at 1.0 mm skin (about 1304 g in a foaming LW-PLA at roughly 55 % density)
- Mounts: **139** in all. **47** sit on the frame's T-slots (nothing printed: a magnet on a T-nut). **92** sit on printed saddles where there is no extrusion under the shell (277 g of saddles printed solid).
- Hardware: 139 countersunk ring magnets 12 x 3 mm (M3), 139 steel discs 12 x 1 mm, 47 M3 T-nuts for 2020 extrusion with M3 x 6 countersunk screws, 92 M3 x 8 thread-forming screws: about 580 g
- Whole kit on the robot: about **3.23 kg**
- Harness raceway moulded into the shells: **0.69 m**, 14 cable-tie stations

Clearances are the smallest sampled distance (mm) to the robot's hardware or to a shell on another body: *rest* = standing pose, *moving* = worst case over the single-limb joint sweeps in `tools/check.py`. Sampling accuracy is about 1 mm. The mount bosses are left out of the rest figure against the body they sit on (they reach down to the frame by design). Size is the shell's bounding box in its print frame. Standoff is the distance from the frame face (or saddle top) to the shell's outer surface.

| ID | Part | Tone | Mass g | Size mm | Fits 256 bed | T-slot mounts | Saddle mounts | Standoff mm | Raceway mm | Clearance rest | Clearance moving |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AB | Sternum blade | body | 76 | 249 x 192 x 26 | yes | 4 | 0 | 17-24 | 0 | 5.1 | - |
| BK-L | Back plate | body | 32 | 166 x 146 x 42 | yes | 0 | 3 | 5-5 | 0 | 3.4 | 24.1 |
| BK-R | Back plate | body | 32 | 166 x 146 x 42 | yes | 0 | 3 | 5-5 | 0 | 3.4 | 24.4 |
| BU-L | Upper back plate | body | 39 | 144 x 123 x 35 | yes | 2 | 1 | 5-18 | 0 | 2.2 | - |
| BU-R | Upper back plate | body | 39 | 144 x 123 x 35 | yes | 2 | 1 | 5-18 | 0 | 2.4 | - |
| CH-L | Chest plate | body | 99 | 227 x 184 x 182 | yes | 4 | 0 | 20-30 | 0 | 3.9 | 15.4 |
| CH-R | Chest plate | body | 99 | 227 x 184 x 182 | yes | 4 | 0 | 20-30 | 0 | 3.8 | 15.6 |
| FA-L | Forearm cuff | body | 36 | 108 x 95 x 90 | yes | 0 | 3 | 5-5 | 0 | 2.2 | 6.5 |
| FA-R | Forearm cuff | body | 36 | 108 x 95 x 90 | yes | 0 | 3 | 5-5 | 0 | 2.0 | 5.0 |
| FI-L | Forearm cuff, inboard | dark | 18 | 94 x 91 x 30 | yes | 0 | 3 | 5-5 | 0 | 1.8 | 5.1 |
| FI-R | Forearm cuff, inboard | dark | 18 | 94 x 91 x 30 | yes | 0 | 3 | 5-5 | 0 | 1.8 | 4.6 |
| FL-L | Flank, front (wraps the lower front corner of the core) | dark | 58 | 242 x 119 x 77 | yes | 1 | 2 | 5-30 | 0 | 5.1 | - |
| FL-R | Flank, front (wraps the lower front corner of the core) | dark | 58 | 242 x 119 x 77 | yes | 1 | 2 | 5-30 | 0 | 5.0 | - |
| FT-L | Toe shell | body | 37 | 178 x 114 x 49 | yes | 0 | 3 | 5-5 | 0 | 2.1 | 22.2 |
| FT-R | Toe shell | body | 37 | 178 x 114 x 49 | yes | 0 | 3 | 5-5 | 0 | 2.9 | 16.4 |
| GA-L | Gauntlet | dark | 59 | 152 x 90 x 73 | yes | 0 | 4 | 5-5 | 0 | 2.7 | 7.6 |
| GA-R | Gauntlet | dark | 59 | 152 x 90 x 73 | yes | 0 | 4 | 5-5 | 0 | 2.7 | 7.6 |
| HP-L | Hip cap | body | 35 | 128 x 119 x 83 | yes | 0 | 4 | 5-5 | 0 | 4.1 | 9.1 |
| HP-R | Hip cap | body | 35 | 128 x 119 x 83 | yes | 0 | 4 | 5-5 | 0 | 4.1 | 8.9 |
| LB | Lumbar blade | body | 59 | 188 x 128 x 32 | yes | 3 | 0 | 30-31 | 0 | 5.1 | - |
| PB | Belt, rear plate (over the two rear hip motors) | dark | 82 | 183 x 183 x 158 | yes | 0 | 3 | 5-5 | 0 | 2.0 | 6.2 |
| PF | Belt blade (carries the breastplate's V down the pelvis) | body | 33 | 130 x 115 x 23 | yes | 2 | 1 | 5-16 | 0 | 2.0 | 22.4 |
| RL-L | Flank, rear | dark | 58 | 250 x 113 x 56 | yes | 0 | 4 | 5-5 | 150 | 4.2 | 23.0 |
| RL-R | Flank, rear | dark | 58 | 250 x 113 x 56 | yes | 0 | 4 | 5-5 | 150 | 5.2 | 23.6 |
| SFL-L | Greave, lower | body | 38 | 206 x 96 x 71 | yes | 3 | 0 | 8-10 | 0 | 4.7 | 6.2 |
| SFL-R | Greave, lower | body | 38 | 206 x 96 x 71 | yes | 3 | 0 | 8-10 | 0 | 4.2 | 4.5 |
| SFU-L | Greave, upper | body | 47 | 173 x 96 x 50 | yes | 3 | 0 | 8-32 | 0 | 4.6 | 7.5 |
| SFU-R | Greave, upper | body | 47 | 173 x 96 x 50 | yes | 3 | 0 | 8-32 | 0 | 4.5 | 7.8 |
| SH-L | Shoulder shell | body | 84 | 164 x 148 x 111 | yes | 0 | 4 | 5-5 | 0 | 3.1 | 6.2 |
| SH-R | Shoulder shell | body | 84 | 164 x 148 x 111 | yes | 0 | 4 | 5-5 | 0 | 3.0 | 6.0 |
| SR-L | Calf shell | dark | 82 | 247 x 126 x 97 | yes | 0 | 4 | 5-5 | 0 | 5.2 | 4.7 |
| SR-R | Calf shell | dark | 82 | 247 x 126 x 97 | yes | 0 | 4 | 5-5 | 0 | 5.2 | 3.8 |
| TF-L | Thigh shell, front and outboard | body | 152 | 245 x 170 x 127 | yes | 4 | 0 | 16-27 | 194 | 4.2 | 5.8 |
| TF-R | Thigh shell, front and outboard | body | 152 | 245 x 170 x 127 | yes | 4 | 0 | 16-27 | 194 | 3.5 | 5.7 |
| TR-L | Thigh shell, rear | dark | 72 | 187 x 137 x 71 | yes | 2 | 2 | 5-17 | 0 | 3.1 | 6.5 |
| TR-R | Thigh shell, rear | dark | 72 | 187 x 137 x 71 | yes | 2 | 2 | 5-17 | 0 | 3.0 | 6.9 |
| UA-L | Upper-arm shell | body | 72 | 197 x 120 x 86 | yes | 0 | 4 | 5-5 | 0 | 2.6 | 6.5 |
| UA-R | Upper-arm shell | body | 72 | 197 x 120 x 86 | yes | 0 | 4 | 5-5 | 0 | 2.6 | 5.0 |
| UI-L | Upper-arm shell, inboard | dark | 42 | 197 x 99 x 32 | yes | 0 | 3 | 5-5 | 0 | 2.6 | 5.1 |
| UI-R | Upper-arm shell, inboard | dark | 42 | 197 x 99 x 32 | yes | 0 | 3 | 5-5 | 0 | 2.6 | 4.6 |
