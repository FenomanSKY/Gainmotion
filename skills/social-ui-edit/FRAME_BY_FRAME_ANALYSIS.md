<!-- [Modified by Gemini - 2026-12-04] Forensic 907-Frame 30 fps Analysis & 38 Transition Curves for Gainmotion Skill #05 (social-ui-edit) -->
# Frame-by-Frame Reference Analysis — Skill #05 (`social-ui-edit`)

This document distills the complete **907-frame forensic audit at 30 fps** (`f0–f906`, corresponding to even frames `0–1812` at 60 fps, duration `30.200 s`) that powers Skill `#05`'s `design: "ref4-film"` preset choreography.

---

## 1. Measurement Methodology

- **Sampling:** All 907 frames (`720×540` diagnostic scale, `1440×1080` native master) were inspected visually across 11 contact sheets and analyzed numerically with SIFT feature matching + RANSAC affine tracking.
- **Coordinate convention:** `+X` right, `+Y` down, positive rotation clockwise. Camera pan to the right shifts tracked scene features to the left.
- **Boundary precision:** `1` sample at `30 fps` (`33.333 ms`), linearly interpolated to `60 fps` during GPU rendering (`ReferenceScene.curve_at`).
- **Dual-metric transitions:** Geometric moves (`desk-pan`, `iris-spin`, `story-swipe`, `status-track`) are parameterized by tracked pixel displacement or degrees; non-geometric optical transitions (`page-peel`, `invert/flash`, `bloom`, `credit-wipe`) are parameterized by normalized ROI absolute intensity progress per frame.

---

## 2. Scene Map (`S01–S18` Across Two Cycles + Climax)

| Shot | 30 fps Range & Time | Mean Flow (`dx, dy` px/s @ 720p) | Media Type & Kinetic Behavior |
| :--- | :--- | :---: | :--- |
| **`S01` (`sms`)** | `f0–41` · `0.00–1.37 s` | `+171.0, -12.3` | Photo attachment slides in from left while camera pulls back from two green bubbles (`keeps`, `shaking`) with cool blue flare, then peels from bottom-right. |
| **`S02` (`clock`)** | `f42–119` · `1.40–3.97 s` | `0.0, -7.8` | Hero portrait + RGBA cutout foreground; 3D beveled glass numerals (`23 / 02→05`) behind matte; tilted PiP switches pose at `f57`, `f76`, `f99`. |
| **`S03a` (`disc`)** | `f120–183` · `4.00–6.10 s` | `+55.5, +0.6` | Clock irises into spinning metallic CD-R (`−118.97°/s` CCW) with Sharpie title & hub portrait; **2-stage cinema letterbox** (`50 px` → `116 px`); camera pans to `Lyrics` then `artist-` + `photo.jpg` (`23x23px`). |
| **`S03b` (`disc` live)** | `f184–205` · `6.13–6.83 s` | `-63.6, -29.1` | Circular **live video** reveals inside the CD-R (`S03b` clip slot) with reply bubble while cinema margins hold both side columns readable. |
| **`S04a` (`portrait`)** | `f206–224` · `6.87–7.47 s` | `+12.6, -27.3` | Full-bleed **live video** punch (`S04a` clip slot) as cinema bars open smoothly to `0 px`. |
| **`S04b` (`collage`)** | `f225–248` · `7.50–8.27 s` | `+14.1, +0.9` | Same **live video** shrinks into circular spotlight (`S04b` clip slot) while 4 vertical photo strips slide cleanly behind it + top lyric pill & 3 action buttons. |
| **`S05` (`feed`)** | `f249–290` · `8.30–9.67 s` | `-0.3, 0.0` | IG Feed card flips from `-68°` edge-on yaw (`T10`) to upright, script signature wipes in from left, carousel splits 1→2 (`T11`), brief flash/invert tail (`T12`). |
| **`S06` (`status`)** | `f291–332` · `9.70–11.07 s` | `-0.6, -27.0` | WhatsApp Dark (`#11191D`) `Updates` + `Status` rail gliding left (`T13`) across 6+ cards + `Channel` live lyric row + `Explore` + bottom nav. |
| **`S07` (`story`)** | `f333–369` · `11.10–12.30 s` | `-251.1, -6.9` | Final Status card zooms smoothly (`status_zoom`, `T14`) directly into full-screen IG Story #1, then swipes 1 screen width left (`T15`) to Story #2 with bottom lyric capsule. |
| **`S08` (`library`)** | `f370–437` · `12.33–14.57 s` | `+1.5, -2.4` | Backdrop blurs & darkens; frameless 3×3 iOS Photos `Library` scales from center (`T16`), followed by **2 isolated 1-tile column reels** (`f392` col 2 up, `f413` col 0 down) and progressive word-by-word description reveal; flash/invert exit (`T19`). |
| **`S09` (`editorial`)** | `f438–454` · `14.60–15.13 s` | `+0.3, +0.9` | 100% full-bleed warm-graded **live color video** (`S09` clip slot), drifting lens flare, publisher badge, artist + serif title. |
| **`S10` (`clock` #2)** | `f455–476` · `15.17–15.87 s` | `+49.5, -27.9` | Warm exposure bridge (`T20`) into compact Cycle 2 Glass Clock (`23 / 05`). |
| **`S11a–b` (`disc` #2)** | `f477–563` · `15.90–18.77 s` | `+61.8 → -91.2` | Cycle 2 iris-spin (`T21`) into CD-R (`−115.65°/s`), 2nd **2-stage cinema letterbox** (`50 px` → `116 px`), `Lyrics`/`artist-` desk pans (`T22–T23`), and circular **live video** (`S11b` clip slot). |
| **`S12a–b` (`portrait`+`collage`)** | `f564–605` · `18.80–20.17 s` | `+76.8 → +18.6` | Cycle 2 full-bleed **live video** (`S12a`) collapsing into circular spotlight over 4 new vertical photo strips (`S12b`) + pill `i just don't care`. |
| **`S13` (`feed` #2)** | `f606–647` · `20.20–21.57 s` | `-45.6, 0.0` | Cycle 2 edge-on 3D card landing (`T27`), 2-up carousel swipe (`T28`), and invert/flash tail (`T29`). |
| **`S14` (`status` #2)** | `f648–689` · `21.60–22.97 s` | `-1.2, -26.7` | Cycle 2 WhatsApp Dark rail (`T30`) with fresh portrait lineup and live Channel lyric. |
| **`S15` (`story` #2)** | `f690–726` · `23.00–24.20 s` | `-266.1, -19.2` | Cycle 2 `status_zoom` (`T31`) + Story horizontal swipe (`T32`). |
| **`S16` (`library` #2)** | `f727–790` · `24.23–26.33 s` | `+1.8, -2.4` | Cycle 2 frameless 3×3 Library (`T33`), **2 isolated 1-tile column reels** (`f749` col 2 up, `f770` col 0 down), word-by-word description, and flash/invert exit (`T36`). |
| **`S17+18` (`editorial` B&W)** | `f791–906` · `26.37–30.20 s` | `+0.3 → 0.0` | 100% full-bleed high-contrast **monochrome live video** (`S17+18` clip slot, continuously moving through final frame `1811` — zero dead black fadeout), closing flash (`T37`), and wiping credit (`T38`). |

---

## 3. All 38 Measured Transition Curves (`T01–T38`)

Every `start / peak / end` triple is recorded at `30 fps` (`f30`) and `60 fps` (`f60`). The engine stores the exact measured `curve30` arrays directly in `motion_events` so runtime interpolation reproduces the exact peak timing with zero Bézier approximation error.

| ID | Mechanism | `f30` (start/peak/end) | `f60` (start/peak/end) | Duration (ms) | Measured Peak Velocity | Accel:Decel Ratio | Equivalent Bézier |
| :--- | :--- | :---: | :---: | ---: | :--- | :---: | :--- |
| **`T01`** | `sms_pan` (desk-pan) | `14/16/25` | `28/32/50` | `366.7` | `4247.2 px/s` | `2:9` | `(0.376, 0.743, 0.400, 1.000)` |
| **`T02`** | `sms_reveal` (zoom-out) | `26/30/36` | `52/60/72` | `333.3` | `11.37 % scale/f` | `4:6` | `(0.264, 0.000, 0.288, 1.000)` |
| **`T03`** | `peel` (page-peel) | `38/42/46` | `76/84/92` | `266.7` | `28.98 % ROI/f` | `4:4` | `(0.320, 0.098, 0.344, 0.771)` |
| **`T04`** | `iris` (iris-spin) | `110/121/127` | `220/242/254` | `566.7` | `1439.3 deg/s` | `11:6` | `(0.712, 0.000, 0.736, 1.000)` |
| **`T05`** | `lyrics` (desk-pan) | `136/142/154` | `272/284/308` | `600.0` | `769.2 px/s` | `6:12` | `(0.320, 0.000, 0.344, 1.000)` |
| **`T06`** | `artist` (desk-pan) | `155/164/180` | `310/328/360` | `833.3` | `2282.0 px/s` | `9:16` | `(0.320, 0.000, 0.344, 1.000)` |
| **`T07`** | `circle` (desk-recenter) | `180/186/199` | `360/372/398` | `633.3` | `8.03 % scale/f` | `6:13` | `(0.264, 0.000, 0.288, 1.000)` |
| **`T08`** | `punch` (zoom-in/bloom) | `202/206/209` | `404/412/418` | `233.3` | `40.98 % ROI/f` | `4:3` | `(0.488, 0.000, 0.512, 0.857)` |
| **`T09`** | `strips` (circular mask) | `221/228/243` | `442/456/486` | `733.3` | `12.01 % scale/f` | `7:15` | `(0.264, 0.000, 0.288, 1.000)` |
| **`T10`** | `land` (3D flip/land) | `246/249/261` | `492/498/522` | `500.0` | `20.92 % ROI/f` | `3:12` | `(0.152, 0.031, 0.176, 0.783)` |
| **`T11`** | `carousel` (swipe-left) | `266/271/285` | `532/542/570` | `633.3` | `873.2 px/s` | `5:14` | `(0.152, 0.000, 0.176, 1.000)` |
| **`T12`** | `flash` (invert/flash) | `288/291/295` | `576/582/590` | `233.3` | `25.17 % ROI/f` | `3:4` | `(0.376, 0.312, 0.400, 0.834)` |
| **`T13`** | `track` (status-rail) | `306/311/329` | `612/622/658` | `766.7` | `1343.5 px/s` | `5:18` | `(0.152, 0.000, 0.176, 1.000)` |
| **`T14`** | `card` (status_zoom) | `329/332/343` | `658/664/686` | `466.7` | `16.99 % scale/f` | `3:11` | `(0.320, 0.667, 0.344, 1.000)` |
| **`T15`** | `swipe` (story-swipe) | `343/353/369` | `686/706/738` | `866.7` | `4483.3 px/s` | `10:16` | `(0.320, 0.000, 0.344, 1.000)` |
| **`T16`** | `grid` (library scale-up) | `369/375/387` | `738/750/774` | `600.0` | `2400.0 px/s` | `6:12` | `(0.320, 0.000, 0.344, 1.000)` |
| **`T17`** | `tile1` (reel beat #1) | `392/394/398` | `784/788/796` | `200.0` | `40.03 % ROI/f` | `2:4` | `(0.264, 0.048, 0.288, 0.712)` |
| **`T18`** | `tile2` (reel beat #2) | `413/415/419` | `826/830/838` | `200.0` | `36.77 % ROI/f` | `2:4` | `(0.208, 0.000, 0.232, 0.659)` |
| **`T19`** | `mirror` (invert/flash) | `434/437/438` | `868/874/876` | `133.3` | `43.03 % ROI/f` | `3:1` | `(0.096, 0.453, 0.120, 0.000)` |
| **`T20`** | `clock2` (warm bridge) | `454/457/461` | `908/914/922` | `233.3` | `41.09 % ROI/f` | `3:4` | `(0.544, 0.954, 0.568, 0.841)` |
| **`T21`** | `iris` (cycle 2 spin) | `468/479/484` | `936/958/968` | `533.3` | `1473.9 deg/s` | `11:5` | `(0.712, 0.000, 0.736, 1.000)` |
| **`T22`** | `lyrics` (cycle 2 pan) | `493/500/511` | `986/1000/1022` | `600.0` | `536.3 px/s` | `7:11` | `(0.376, 0.000, 0.400, 0.975)` |
| **`T23`** | `artist` (cycle 2 pan) | `512/522/537` | `1024/1044/1074` | `833.3` | `2448.4 px/s` | `10:15` | `(0.320, 0.000, 0.344, 1.000)` |
| **`T24`** | `circle` (cycle 2 recenter) | `537/543/556` | `1074/1086/1112` | `633.3` | `8.74 % scale/f` | `6:13` | `(0.264, 0.000, 0.288, 1.000)` |
| **`T25`** | `punch` (cycle 2 bloom) | `559/564/567` | `1118/1128/1134` | `266.7` | `41.46 % ROI/f` | `5:3` | `(0.544, 0.018, 0.568, 0.884)` |
| **`T26`** | `strips` (cycle 2 mask) | `578/585/600` | `1156/1170/1200` | `733.3` | `13.10 % scale/f` | `7:15` | `(0.320, 0.067, 0.344, 1.000)` |
| **`T27`** | `land` (cycle 2 flip) | `603/606/618` | `1206/1212/1236` | `500.0` | `16.28 % ROI/f` | `3:12` | `(0.208, 0.118, 0.232, 0.761)` |
| **`T28`** | `carousel` (cycle 2 swipe) | `623/628/642` | `1246/1256/1284` | `633.3` | `941.9 px/s` | `5:14` | `(0.152, 0.000, 0.232, 1.000)` |
| **`T29`** | `flash` (cycle 2 invert) | `645/648/652` | `1290/1296/1304` | `233.3` | `25.29 % ROI/f` | `3:4` | `(0.712, 0.978, 0.848, 0.709)` |
| **`T30`** | `track` (cycle 2 rail) | `664/669/686` | `1328/1338/1372` | `733.3` | `1530.1 px/s` | `5:17` | `(0.376, 0.779, 0.400, 1.000)` |
| **`T31`** | `card` (cycle 2 zoom) | `686/690/700` | `1372/1380/1400` | `466.7` | `19.37 % scale/f` | `4:10` | `(0.208, 0.000, 0.232, 1.000)` |
| **`T32`** | `swipe` (cycle 2 story) | `700/710/726` | `1400/1420/1452` | `866.7` | `4790.6 px/s` | `10:16` | `(0.320, 0.000, 0.344, 1.000)` |
| **`T33`** | `grid` (cycle 2 library) | `726/732/744` | `1452/1464/1488` | `600.0` | `2400.0 px/s` | `6:12` | `(0.320, 0.000, 0.344, 1.000)` |
| **`T34`** | `tile1` (cycle 2 reel #1) | `747/752/755` | `1494/1504/1510` | `266.7` | `35.97 % ROI/f` | `5:3` | `(0.544, 0.037, 0.568, 0.760)` |
| **`T35`** | `tile2` (cycle 2 reel #2) | `770/773/778` | `1540/1546/1556` | `266.7` | `31.17 % ROI/f` | `3:5` | `(0.320, 0.041, 0.344, 0.803)` |
| **`T36`** | `mirror` (cycle 2 invert) | `790/794/795` | `1580/1588/1590` | `166.7` | `42.53 % ROI/f` | `4:1` | `(0.712, 0.290, 0.736, 0.949)` |
| **`T37`** | `closing` (flash/credit) | `856/858/879` | `1712/1716/1758` | `766.7` | `61.67 % ROI/f` | `2:21` | `(0.040, 1.000, 0.120, 0.985)` |
| **`T38`** | `credit_exit` (wipe-out) | `896/901/906` | `1792/1802/1812` | `333.3` | `13.81 % ROI/f` | `5:5` | `(0.656, 0.639, 0.736, 0.981)` |

---

## 4. Micro-Detail Refinements Built into v4 (`ref4-film`)

1. **Two-Stage Cinema Letterbox Aperture (`cinema_bars`):**
   - Cycle 1: `f30 120→128` ramps `0→50 px`, holds `50 px` (`f30 128–140`), `f30 140→158` tightens to `116 px` (`848 px` active cinema window at `1080p`), holds `116 px` (`f30 158–201`), and `f30 201→206` opens cleanly back to `0 px`.
   - Cycle 2 mirrors the exact two plateaus (`f30 478→486→497→515→559→564`).
   - While cinema bars are active, the CD-R diameter scales cleanly (`524` design units) and both `Lyrics` and `artist-` side panels pin independently inside the aperture so zero text is ever clipped during the `disc_zoom` punch-out.
2. **Frameless 3×3 Library + Isolated 1-Tile Column Reels (`reel_starts30`):**
   - A single OpenGL screen-space scissor (`c.ctx.scissor`) bounds the 3×3 grid viewport (`y = 143..620` in design space).
   - Beat 1 scrolls **Column 2 (right)** up by exactly 1 tile pitch (`-160` design units / `231.47 px` native) via `ease_out_expo(p)` while Columns 0 & 1 stay `0.00 px` locked; Beat 2 scrolls **Column 0 (left)** down by `+160` design units while Columns 1 & 2 stay `0.00 px` locked.
   - Underneath the grid, the editorial description stays fixed in layout while each word fades cleanly in sequence across `17` distinct reveal beats.
3. **100% Full-Bleed Editorial & Zero Blank Frames:**
   - `S09` and `S17+18` render 100% edge-to-edge full-bleed live video (`clear_color_delta = 0`, zero PNG checkerboard side margins) and keep live video running continuously through frame `1811` (`last_luma = 132.23`).
