# CARAPACE Mk.3 parts list

- Coverage: **66 %** of the visible body with head and servo forearms left out (the figure comparable with Mk.2's 78 % and Mk.1's 37 %); **67 %** with the servo forearms counted, which this set now covers. Ray casting from 36 outside viewpoints (`tools/coverage.py`). Per zone: torso 84 %, pelvis 0 %, arm 76 %, hand 88 %, hip 24 %, thigh 65 %, shin 55 %, foot 39 %.
- Shells: **34**, total **2659 g** in PLA-CF at 1.0 mm skin (about 1462 g in a foaming LW-PLA at roughly 55 % density)
- Mounts: **127** in all. **48** sit on the frame's T-slots (nothing printed: a magnet on a T-nut). **79** sit on printed saddles where there is no extrusion under the shell (288 g of saddles printed solid).
- Hardware: 127 countersunk ring magnets 12 x 3 mm (M3), 127 steel discs 12 x 1 mm, 48 M3 T-nuts for 2020 extrusion with M3 x 6 countersunk screws, 79 M3 x 8 thread-forming screws: about 535 g
- Whole kit on the robot: about **3.48 kg**
- Harness raceway moulded into the shells: **0.80 m**, 16 cable-tie stations

Clearances are the smallest sampled distance (mm) to the robot's hardware or to a shell on another body: *rest* = standing pose, *moving* = worst case over the single-limb joint sweeps in `tools/check.py`. Sampling accuracy is about 1 mm. The mount bosses are left out of the rest figure against the body they sit on (they reach down to the frame by design). Size is the shell's bounding box in its print frame. Standoff is the distance from the frame face (or saddle top) to the shell's outer surface.

| ID | Part | Tone | Mass g | Size mm | Fits 256 bed | T-slot mounts | Saddle mounts | Standoff mm | Raceway mm | Clearance rest | Clearance moving |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BKL-L | Back shell, lower | body | 63 | 224 x 168 x 28 | yes | 1 | 3 | 5-27 | 110 | 4.2 | 18.9 |
| BKL-R | Back shell, lower | body | 63 | 224 x 168 x 28 | yes | 1 | 3 | 5-27 | 110 | 4.2 | 18.9 |
| BKU-L | Back shell, upper (wraps over the shoulder line to the collar) | body | 149 | 247 x 196 x 193 | yes | 3 | 1 | 5-45 | 95 | 4.2 | 8.0 |
| BKU-R | Back shell, upper (wraps over the shoulder line to the collar) | body | 149 | 247 x 196 x 193 | yes | 3 | 1 | 5-45 | 95 | 3.9 | 7.8 |
| CHL-L | Abdomen shell | body | 91 | 220 x 174 x 27 | yes | 4 | 0 | 23-27 | 0 | 6.0 | 10.8 |
| CHL-R | Abdomen shell | body | 91 | 220 x 174 x 27 | yes | 4 | 0 | 23-27 | 0 | 5.6 | 10.9 |
| CHU-L | Chest shell (wraps over the shoulder line to the collar) | body | 153 | 224 x 220 x 194 | yes | 4 | 0 | 22-45 | 0 | 5.5 | 4.7 |
| CHU-R | Chest shell (wraps over the shoulder line to the collar) | body | 153 | 224 x 220 x 194 | yes | 4 | 0 | 22-45 | 0 | 5.1 | 4.6 |
| FA-L | Forearm cuff | body | 35 | 105 x 95 x 79 | yes | 0 | 3 | 5-5 | 0 | 2.0 | 7.3 |
| FA-R | Forearm cuff | body | 35 | 105 x 95 x 79 | yes | 0 | 3 | 5-5 | 0 | 2.1 | 7.1 |
| FL-L | Flank shell | dark | 106 | 224 x 221 x 14 | yes | 0 | 4 | 5-5 | 0 | 8.7 | 7.1 |
| FL-R | Flank shell | dark | 106 | 224 x 221 x 14 | yes | 0 | 4 | 5-5 | 0 | 14.5 | 7.6 |
| FT-L | Toe shell | body | 37 | 178 x 114 x 49 | yes | 0 | 3 | 5-5 | 0 | 2.7 | 22.1 |
| FT-R | Toe shell | body | 37 | 178 x 114 x 49 | yes | 0 | 3 | 5-5 | 0 | 2.0 | 16.2 |
| GA-L | Gauntlet | dark | 58 | 152 x 86 x 70 | yes | 0 | 4 | 5-5 | 0 | 2.6 | 7.7 |
| GA-R | Gauntlet | dark | 58 | 152 x 86 x 70 | yes | 0 | 4 | 5-5 | 0 | 2.5 | 7.6 |
| HP-L | Hip cap | body | 32 | 128 x 115 x 83 | yes | 0 | 4 | 5-5 | 0 | 3.9 | 4.7 |
| HP-R | Hip cap | body | 32 | 128 x 115 x 83 | yes | 0 | 4 | 5-5 | 0 | 4.0 | 4.7 |
| PB | Belt, rear plate (over the two rear hip motors) | dark | 82 | 183 x 183 x 158 | yes | 0 | 3 | 5-5 | 0 | 1.9 | 6.1 |
| PF | Belt, front plate | dark | 73 | 241 x 134 x 55 | yes | 2 | 2 | 5-16 | 0 | 2.1 | 4.7 |
| SFL-L | Greave, lower | body | 29 | 159 x 98 x 48 | yes | 2 | 1 | 5-9 | 0 | 5.2 | 6.2 |
| SFL-R | Greave, lower | body | 29 | 159 x 98 x 48 | yes | 2 | 1 | 5-9 | 0 | 5.2 | 4.4 |
| SFU-L | Greave, upper | body | 46 | 172 x 96 x 50 | yes | 3 | 0 | 8-32 | 0 | 4.5 | 7.5 |
| SFU-R | Greave, upper | body | 46 | 172 x 96 x 50 | yes | 3 | 0 | 8-32 | 0 | 4.7 | 7.7 |
| SH-L | Shoulder shell | body | 83 | 154 x 144 x 105 | yes | 0 | 4 | 5-5 | 0 | 3.2 | 6.8 |
| SH-R | Shoulder shell | body | 83 | 154 x 144 x 105 | yes | 0 | 4 | 5-5 | 0 | 3.0 | 6.5 |
| SR-L | Calf shell | dark | 82 | 247 x 126 x 97 | yes | 0 | 4 | 5-5 | 0 | 5.2 | 4.6 |
| SR-R | Calf shell | dark | 82 | 247 x 126 x 97 | yes | 0 | 4 | 5-5 | 0 | 5.3 | 3.7 |
| TF-L | Thigh shell, front and outboard | body | 152 | 245 x 170 x 127 | yes | 4 | 0 | 16-27 | 194 | 3.7 | 5.8 |
| TF-R | Thigh shell, front and outboard | body | 152 | 245 x 170 x 127 | yes | 4 | 0 | 16-27 | 194 | 2.0 | 5.8 |
| TR-L | Thigh shell, rear | dark | 72 | 187 x 137 x 71 | yes | 2 | 2 | 5-17 | 0 | 3.2 | 6.5 |
| TR-R | Thigh shell, rear | dark | 72 | 187 x 137 x 71 | yes | 2 | 2 | 5-17 | 0 | 3.6 | 6.2 |
| UA-L | Upper-arm shell | body | 63 | 197 x 118 x 84 | yes | 0 | 4 | 5-5 | 0 | 2.8 | 4.7 |
| UA-R | Upper-arm shell | body | 63 | 197 x 118 x 84 | yes | 0 | 4 | 5-5 | 0 | 2.7 | 4.6 |
