# CARAPACE Mk.2 parts list

- Coverage: **78 %** of the visible body (head and hands left out), measured by ray casting from 36 outside viewpoints (`tools/coverage.py`). Per zone: torso 83 %, arm 81 %, hip 54 %, thigh 73 %, shin 93 %, foot 65 %.
- Shells: **54**, total **3193 g** in PLA-CF at 1.0 mm skin (about 1756 g in a foaming LW-PLA at roughly 55 % density)
- MagSeats: **208**, 1540 g if printed solid; they are towers, so roughly 539 g with two walls and 15 % infill (not sliced yet)
- Magnets: **416 x D8x3** N52 discs, about 470 g
- Whole kit on the robot: about **4.2 kg** (shells + hollow seats + magnets)
- Harness raceway moulded into the shells: **2.25 m**, 46 cable-tie stations

Clearances are the smallest sampled distance (mm) to any other rigid body's hardware or any shell on another body: *rest* = standing pose, *moving* = worst case over the joint sweeps in `tools/check.py`. Sampling accuracy is about 1 mm. Size is the shell's bounding box in its print frame.

| ID | Part | Tone | Mass g | Size mm | Fits 256 bed | Magnet pairs | Seat height mm | Raceway mm | Clearance rest | Clearance moving |
|---|---|---|---|---|---|---|---|---|---|---|
| ABF-L | Waist shell, front | dark | 47 | 163 x 157 x 53 | yes | 4 | 9-12 | 0 | 4.9 | 19.3 |
| ABF-R | Waist shell, front | dark | 47 | 163 x 157 x 53 | yes | 4 | 9-12 | 0 | 4.8 | 19.3 |
| ABR-L | Waist shell, rear | dark | 53 | 164 x 162 x 43 | yes | 4 | 9-24 | 118 | 2.8 | 28.5 |
| ABR-R | Waist shell, rear | dark | 53 | 164 x 162 x 43 | yes | 4 | 9-24 | 118 | 2.5 | 28.7 |
| ABS-L | Waist and hip shell, side | dark | 79 | 232 x 188 x 61 | yes | 4 | 7-9 | 0 | 4.9 | 6.9 |
| ABS-R | Waist and hip shell, side | dark | 79 | 232 x 188 x 61 | yes | 4 | 7-9 | 0 | 8.3 | 6.8 |
| CHF-L | Chest shell, front | body | 89 | 253 x 205 x 61 | yes | 4 | 7-9 | 0 | 4.8 | 5.4 |
| CHF-R | Chest shell, front | body | 89 | 253 x 205 x 61 | yes | 4 | 7-9 | 0 | 4.2 | 5.2 |
| CHR-L | Chest shell, rear | body | 63 | 238 x 175 x 43 | yes | 4 | 8-23 | 195 | 4.5 | 9.2 |
| CHR-R | Chest shell, rear | body | 63 | 238 x 175 x 43 | yes | 4 | 8-23 | 195 | 4.4 | 9.5 |
| CHS-L | Chest shell, side | body | 56 | 217 x 204 x 49 | yes | 4 | 9-17 | 0 | 5.6 | 7.3 |
| CHS-R | Chest shell, side | body | 56 | 217 x 204 x 49 | yes | 4 | 9-17 | 0 | 8.6 | 7.4 |
| FAI-L | Forearm shell, inner | dark | 25 | 123 x 113 x 58 | yes | 3 | 7-8 | 0 | 3.1 | 6.3 |
| FAI-R | Forearm shell, inner | dark | 25 | 123 x 113 x 58 | yes | 3 | 7-8 | 0 | 3.1 | 6.5 |
| FAO-L | Forearm shell, outer | body | 31 | 116 x 113 x 65 | yes | 4 | 6-8 | 0 | 3.5 | 6.9 |
| FAO-R | Forearm shell, outer | body | 31 | 116 x 113 x 65 | yes | 4 | 6-8 | 0 | 3.4 | 7.0 |
| FT-L | Foot shell | body | 60 | 171 x 134 x 66 | yes | 4 | 7-8 | 0 | 4.1 | 9.1 |
| FT-R | Foot shell | body | 60 | 171 x 134 x 66 | yes | 4 | 7-8 | 0 | 4.0 | 6.0 |
| HL-L | Heel cup | dark | 22 | 130 x 89 x 69 | yes | 3 | 5-7 | 0 | 3.7 | 6.4 |
| HL-R | Heel cup | dark | 22 | 130 x 89 x 69 | yes | 3 | 5-7 | 0 | 3.7 | 8.9 |
| HPF-L | Hip pod, front | body | 58 | 231 x 160 x 99 | yes | 4 | 6-17 | 0 | 3.6 | 4.0 |
| HPF-R | Hip pod, front | body | 58 | 231 x 160 x 99 | yes | 4 | 6-17 | 0 | 3.0 | 3.9 |
| HPR-L | Hip pod, rear | body | 46 | 183 x 153 x 118 | yes | 4 | 8-10 | 0 | 3.2 | 3.3 |
| HPR-R | Hip pod, rear | body | 46 | 183 x 153 x 118 | yes | 4 | 8-10 | 0 | 2.7 | 3.2 |
| PVF-L | Pelvis shell, front | body | 30 | 156 x 133 x 34 | yes | 3 | 7-15 | 0 | 3.8 | 9.7 |
| PVF-R | Pelvis shell, front | body | 30 | 156 x 133 x 34 | yes | 3 | 7-15 | 0 | 3.7 | 9.7 |
| PVR-L | Pelvis shell, rear | body | 55 | 190 x 156 x 55 | yes | 4 | 18-30 | 104 | 6.4 | 6.2 |
| PVR-R | Pelvis shell, rear | body | 55 | 190 x 156 x 55 | yes | 4 | 18-30 | 104 | 6.6 | 6.2 |
| SH-L | Shoulder cap | body | 85 | 176 x 162 x 115 | yes | 4 | 7-8 | 0 | 3.5 | 8.1 |
| SH-R | Shoulder cap | body | 85 | 176 x 162 x 115 | yes | 4 | 7-8 | 0 | 3.5 | 7.8 |
| SHFL-L | Shin shell, front lower | body | 94 | 235 x 156 x 87 | yes | 4 | 7-14 | 0 | 4.2 | 5.9 |
| SHFL-R | Shin shell, front lower | body | 94 | 235 x 156 x 87 | yes | 4 | 7-14 | 0 | 3.8 | 6.0 |
| SHFU-L | Shin shell, front upper | body | 74 | 221 x 144 x 68 | yes | 4 | 7-16 | 0 | 5.0 | 4.7 |
| SHFU-R | Shin shell, front upper | body | 74 | 221 x 144 x 68 | yes | 4 | 7-16 | 0 | 5.1 | 5.1 |
| SHRL-L | Calf shell, lower | body | 88 | 228 x 155 x 82 | yes | 4 | 8-29 | 146 | 4.0 | 6.1 |
| SHRL-R | Calf shell, lower | body | 88 | 228 x 155 x 82 | yes | 4 | 8-29 | 146 | 3.7 | 5.4 |
| SHRU-L | Calf shell, upper | body | 81 | 216 x 144 x 84 | yes | 4 | 8-22 | 182 | 4.5 | 6.8 |
| SHRU-R | Calf shell, upper | body | 81 | 216 x 144 x 84 | yes | 4 | 8-22 | 182 | 4.4 | 5.3 |
| THFL-L | Thigh shell, front lower | body | 70 | 160 x 149 x 106 | yes | 4 | 8-23 | 116 | 4.0 | 7.9 |
| THFL-R | Thigh shell, front lower | body | 70 | 160 x 149 x 106 | yes | 4 | 8-23 | 116 | 4.2 | 7.9 |
| THFU-L | Thigh shell, front upper | body | 100 | 206 x 179 x 149 | yes | 4 | 9-10 | 126 | 4.3 | 7.0 |
| THFU-R | Thigh shell, front upper | body | 100 | 206 x 179 x 149 | yes | 4 | 9-10 | 126 | 4.2 | 7.3 |
| THRL-L | Thigh shell, rear | dark | 66 | 189 x 148 x 81 | yes | 4 | 8-8 | 0 | 4.7 | 6.6 |
| THRL-R | Thigh shell, rear | dark | 66 | 189 x 148 x 81 | yes | 4 | 8-8 | 0 | 4.7 | 6.4 |
| UAI-L | Upper-arm shell, inner | dark | 51 | 159 x 142 x 77 | yes | 4 | 7-28 | 0 | 4.5 | 5.4 |
| UAI-R | Upper-arm shell, inner | dark | 51 | 159 x 142 x 77 | yes | 4 | 7-28 | 0 | 3.1 | 5.2 |
| UAO-L | Upper-arm shell, outer | body | 65 | 198 x 143 x 79 | yes | 4 | 6-10 | 138 | 2.8 | 7.4 |
| UAO-R | Upper-arm shell, outer | body | 65 | 198 x 143 x 79 | yes | 4 | 6-10 | 138 | 2.4 | 7.0 |
| YKF-L | Shoulder yoke, front | body | 31 | 196 x 123 x 88 | yes | 3 | 8-10 | 0 | 3.8 | - |
| YKF-R | Shoulder yoke, front | body | 31 | 196 x 123 x 88 | yes | 3 | 8-10 | 0 | 3.5 | - |
| YKR-L | Shoulder yoke, rear | body | 47 | 205 x 141 x 58 | yes | 4 | 8-20 | 0 | 5.5 | 7.6 |
| YKR-R | Shoulder yoke, rear | body | 47 | 205 x 141 x 58 | yes | 4 | 8-20 | 0 | 5.5 | 7.8 |
| YKS-L | Shoulder yoke, side | body | 33 | 225 x 134 x 52 | yes | 4 | 8-10 | 0 | 5.5 | 11.4 |
| YKS-R | Shoulder yoke, side | body | 33 | 225 x 134 x 52 | yes | 4 | 8-10 | 0 | 5.5 | 11.3 |
