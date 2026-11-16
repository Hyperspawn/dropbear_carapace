# CARAPACE Mk.6 parts list

- Coverage: **56 %** of the visible body with head and servo forearms left out (the figure comparable with Mk.4's 57 %, Mk.3's 66 %, Mk.2's 78 % and Mk.1's 37 %); **58 %** with the servo forearms counted, which this set now covers. Ray casting from 36 outside viewpoints (`tools/coverage.py`). Per zone: torso 52 %, pelvis 0 %, arm 83 %, hand 89 %, hip 26 %, thigh 65 %, shin 58 %, foot 39 %.
- Shells: **38**, total **2254 g** in PLA-CF at 1.0 mm skin (about 1240 g in a foaming LW-PLA at roughly 55 % density)
- Mounts: **133** in all. **43** sit on the frame's T-slots (nothing printed: a magnet on a T-nut). **90** sit on printed saddles where there is no extrusion under the shell (286 g of saddles printed solid).
- Hardware: 133 countersunk ring magnets 12 x 3 mm (M3), 133 steel discs 12 x 1 mm, 43 M3 T-nuts for 2020 extrusion with M3 x 6 countersunk screws, 90 M3 x 8 thread-forming screws: about 553 g
- Whole kit on the robot: about **3.09 kg**
- Harness raceway moulded into the shells: **0.69 m**, 14 cable-tie stations

Clearances are the smallest sampled distance (mm) to the robot's hardware or to a shell on another body: *rest* = standing pose, *moving* = worst case over the single-limb joint sweeps in `tools/check.py`. Sampling accuracy is about 1 mm. The mount bosses are left out of the rest figure against the body they sit on (they reach down to the frame by design). Size is the shell's bounding box in its print frame. Standoff is the distance from the frame face (or saddle top) to the shell's outer surface.

| ID | Part | Tone | Mass g | Size mm | Fits 256 bed | T-slot mounts | Saddle mounts | Standoff mm | Raceway mm | Clearance rest | Clearance moving |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AB | Sternum blade | body | 76 | 249 x 192 x 27 | yes | 4 | 0 | 18-24 | 0 | 5.2 | - |
| BK-L | Back plate | body | 31 | 166 x 146 x 40 | yes | 0 | 3 | 5-5 | 0 | 3.5 | 25.4 |
| BK-R | Back plate | body | 31 | 166 x 146 x 40 | yes | 0 | 3 | 5-5 | 0 | 3.3 | 25.4 |
| CH-L | Chest plate | body | 82 | 225 x 173 x 42 | yes | 4 | 0 | 20-29 | 0 | 4.1 | 17.0 |
| CH-R | Chest plate | body | 82 | 225 x 173 x 42 | yes | 4 | 0 | 20-29 | 0 | 4.2 | 16.8 |
| FA-L | Forearm cuff | body | 35 | 105 x 95 x 78 | yes | 0 | 3 | 5-5 | 0 | 2.0 | 7.4 |
| FA-R | Forearm cuff | body | 35 | 105 x 95 x 78 | yes | 0 | 3 | 5-5 | 0 | 1.7 | 7.3 |
| FI-L | Forearm cuff, inboard | dark | 19 | 94 x 94 x 30 | yes | 0 | 3 | 5-5 | 0 | 1.8 | 5.8 |
| FI-R | Forearm cuff, inboard | dark | 19 | 94 x 94 x 30 | yes | 0 | 3 | 5-5 | 0 | 1.9 | 5.1 |
| FL-L | Flank, front (wraps the lower front corner of the core) | dark | 58 | 242 x 119 x 77 | yes | 1 | 2 | 5-30 | 0 | 5.1 | - |
| FL-R | Flank, front (wraps the lower front corner of the core) | dark | 58 | 242 x 119 x 77 | yes | 1 | 2 | 5-30 | 0 | 5.1 | - |
| FT-L | Toe shell | body | 37 | 178 x 114 x 49 | yes | 0 | 3 | 5-5 | 0 | 2.4 | 22.7 |
| FT-R | Toe shell | body | 37 | 178 x 114 x 49 | yes | 0 | 3 | 5-5 | 0 | 2.8 | 16.3 |
| GA-L | Gauntlet | dark | 58 | 152 x 86 x 70 | yes | 0 | 4 | 5-5 | 0 | 2.5 | 7.7 |
| GA-R | Gauntlet | dark | 58 | 152 x 86 x 70 | yes | 0 | 4 | 5-5 | 0 | 2.5 | 7.6 |
| HP-L | Hip cap | body | 35 | 128 x 119 x 83 | yes | 0 | 4 | 5-5 | 0 | 3.7 | 8.8 |
| HP-R | Hip cap | body | 35 | 128 x 119 x 83 | yes | 0 | 4 | 5-5 | 0 | 3.9 | 8.9 |
| LB | Lumbar blade | body | 55 | 186 x 128 x 29 | yes | 3 | 0 | 27-28 | 0 | 4.9 | - |
| PB | Belt, rear plate (over the two rear hip motors) | dark | 82 | 183 x 183 x 158 | yes | 0 | 3 | 5-5 | 0 | 1.9 | 6.1 |
| PF | Belt blade (carries the breastplate's V down the pelvis) | body | 33 | 130 x 115 x 23 | yes | 2 | 1 | 5-16 | 0 | 2.4 | 22.4 |
| RL-L | Flank, rear | dark | 58 | 250 x 113 x 56 | yes | 0 | 4 | 5-5 | 150 | 4.3 | 26.1 |
| RL-R | Flank, rear | dark | 58 | 250 x 113 x 56 | yes | 0 | 4 | 5-5 | 150 | 5.2 | 26.2 |
| SFL-L | Greave, lower | body | 38 | 206 x 96 x 71 | yes | 3 | 0 | 8-10 | 0 | 4.6 | 6.3 |
| SFL-R | Greave, lower | body | 38 | 206 x 96 x 71 | yes | 3 | 0 | 8-10 | 0 | 4.8 | 4.2 |
| SFU-L | Greave, upper | body | 47 | 173 x 96 x 50 | yes | 3 | 0 | 8-32 | 0 | 4.6 | 7.6 |
| SFU-R | Greave, upper | body | 47 | 173 x 96 x 50 | yes | 3 | 0 | 8-32 | 0 | 4.6 | 7.7 |
| SH-L | Shoulder shell | body | 83 | 154 x 144 x 105 | yes | 0 | 4 | 5-5 | 0 | 3.2 | 7.0 |
| SH-R | Shoulder shell | body | 83 | 154 x 144 x 105 | yes | 0 | 4 | 5-5 | 0 | 3.0 | 7.1 |
| SR-L | Calf shell | dark | 82 | 247 x 126 x 97 | yes | 0 | 4 | 5-5 | 0 | 5.2 | 4.7 |
| SR-R | Calf shell | dark | 82 | 247 x 126 x 97 | yes | 0 | 4 | 5-5 | 0 | 5.2 | 3.7 |
| TF-L | Thigh shell, front and outboard | body | 152 | 245 x 170 x 127 | yes | 4 | 0 | 16-27 | 194 | 3.3 | 5.8 |
| TF-R | Thigh shell, front and outboard | body | 152 | 245 x 170 x 127 | yes | 4 | 0 | 16-27 | 194 | 3.5 | 5.3 |
| TR-L | Thigh shell, rear | dark | 72 | 187 x 137 x 71 | yes | 2 | 2 | 5-17 | 0 | 3.9 | 6.2 |
| TR-R | Thigh shell, rear | dark | 72 | 187 x 137 x 71 | yes | 2 | 2 | 5-17 | 0 | 3.2 | 6.5 |
| UA-L | Upper-arm shell | body | 73 | 197 x 117 x 80 | yes | 0 | 4 | 5-5 | 0 | 2.8 | 7.4 |
| UA-R | Upper-arm shell | body | 73 | 197 x 117 x 80 | yes | 0 | 4 | 5-5 | 0 | 2.8 | 7.3 |
| UI-L | Upper-arm shell, inboard | dark | 44 | 197 x 100 x 30 | yes | 0 | 3 | 5-5 | 0 | 2.6 | 5.8 |
| UI-R | Upper-arm shell, inboard | dark | 44 | 197 x 100 x 30 | yes | 0 | 3 | 5-5 | 0 | 2.6 | 5.1 |
