<!-- [Modified by Gemini - 2026-12-08] Structural & Telemetry Breakdown for Gainmotion Skill #12 (scrapbook-voyage-edit) -->
# Frame-by-Frame & World Architecture Analysis — Skill #12 (`scrapbook-voyage-edit`)

This document captures the exact spatial layout, color zones, 16-beat camera choreography, 7-layer draw stack, and verified motion telemetry behind **Scrapbook Voyage Edit**.

---

## 1. Persistent 5-Zone Collage World Map (`68 × 44` World Units)

All 16 beats inhabit **one unified 3D persistent world** (`Z = -2.55` backdrop wall to `Z = +16.45` finale crane distance) connected clockwise by a living twisted crimson-gold memory yarn (`u_reveal_x` animated live along 15 world nodes) — **zero hard cuts** and **zero exposed dark voids**:

| Zone | World Region `(X, Y)` | Backdrop Surface & Base RGB | Mood Flare Tint | Beats |
| :--- | :--- | :--- | :--- | :---: |
| **1 · Warm Craft Desk** | `(-14..0, +3..+7)` | Cork / cutting-mat craft paper `(152, 110, 74)` | Warm Amber `(1.00, 0.80, 0.48)` | B01–B03 |
| **2 · Cobalt Blueprint Sky** | `(+2..+18, +1..+8)` | Vintage aviation denim-cobalt blueprint `(56, 108, 158)` | Sky Cyan `(0.56, 0.84, 1.00)` | B04–B06 |
| **3 · Deep Indigo Ocean** | `(+3..+18, -7..0)` | Nautical sea chart `(34, 74, 102)` | Sea Cyan `(0.56, 0.84, 1.00)` | B07–B09 |
| **4 · Terracotta Sunset City** | `(-13..+1, -7..+1)` | Terracotta coral-gold sunset board `(156, 78, 62)` | Coral Gold `(1.00, 0.52, 0.36)` | B10–B12 |
| **5 · Golden Velvet Stage** | `(-1..+10, -2..+2)` | Warm golden spotlight corkboard + crimson velvet curtains + checkered floor `(138, 96, 56)` | Stage Gold `(1.00, 0.82, 0.44)` | B13–B16 |

---

## 2. 16-Beat Fast-Tempo Choreography (`44.50 s`, Avg `2.78 s/beat`)

| Beat | Time `(s)` | Camera Target `(X, Y)` | Roll / FOV | Photo? | Primary Motion & Lyric Anchors |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **B01** | `0.00–2.78` | `(-12.0, +5.2)` | `-2.2° → +1.2°` / `46°` | No | Live-ink love letter (`u_reveal_x`) + fountain pen tracking (`I USED TO / RUN / AROUND`) |
| **B02** | `2.78–5.75` | `(-5.6, +5.2)` | `+2.0° → -1.8°` / `47°` | No | Fast whip right (`DIDN'T WANNA / SETTLE / DOWN / NO!`) + origami plane launches at `4.45 s` |
| **B03** | `5.75–8.25` | `(-0.6, +5.2)` | `-2.8° → +1.4°` / `50.5°→45.8°` | `#1` | Torn-paper portal splits open (`5.65–6.15 s`) revealing Polaroid `desk_smile` (`BUT NOW / I WAKE / EACH DAY`) |
| **B04** | `8.25–11.20` | `(+5.4, +5.4)` | `+6.5° → -1.0°` / `48°→46.5°` | `#2` | Blazing whip up-right into Cobalt Sky; airplane glides through face-safe upper lane over `sky_heart` (`SEE YOUR FACE`) |
| **B05** | `11.20–13.95` | `(+11.4, +5.4)` | `-2.2° → +2.5°` / `47°` | `#3` | Giant extruded gold `PHOTOGRAPH` + `sky_glam` magazine-torn card |
| **B06** | `13.95–16.85` | `(+16.2, +2.4)` | **`-10.5°`** / `48.5°` | No | Pure origami airplane cloud dive (`BUT BABY, / I NEED / MORE / THAN THAT!`) |
| **B07** | `16.85–19.35` | `(+15.6, -2.8)` | `+2.0° → -2.4°` / `47.5°` | No | Vertical ocean plunge into layered paper waves + heart-sail boat (`I NEED TO / KNOW / YOUR LIPS`) |
| **B08** | `19.35–21.85` | `(+10.2, -5.2)` | `-2.2° → +2.4°` / `47.2°` | No | Striped collage lighthouse + rotating golden beam cone (`NOTHING EVER MATTERED / MORE / THAN THAT!`) |
| **B09** | `21.85–24.85` | `(+4.2, -5.2)` | **`-11.2°`** / `48.5°` | `#4` | Dutch-roll gravity drop (`LOOK AT ME NOW, / I'M / FALLING!`) + `ocean_wink` card |
| **B10** | `24.85–27.80` | `(-2.0, -5.2)` | `+2.2° → -2.2°` / `47.5°` | No | 2-tier pop-up zine city skyline + festival bulbs + balloon (`CAN'T EVEN TALK, / STILL / STUTTERING!`) |
| **B11** | `27.80–31.10` | `(-8.4, -5.0)` | `-2.5° → +3.5°` / `47.2°` | `#5` | Sunset ridge + rising patchwork balloon + `city_marquee` (`THIS GROUND OF MINE / KEEPS / SHAKING!`) |
| **B12** | `31.10–33.05` | `(-11.8, -0.2)` | `-4.2° → +3.0°` / `48°→51.5°` | No | Ultra-fast `1.95 s` staccato explosion (`OH! / OH! / OH! / NOW!`) → whip plunge into center stage |
| **B13** | `33.05–36.85` | `(+0.8, +0.0)` | `-1.8° → +2.0°` / `47.5°` | Cutout | Golden velvet curtains + chandelier + 3D vinyl cutout (`Z=+0.70`) layered in front of giant gold `WANNA BE` (`Z=+0.18`) |
| **B14** | `36.85–38.80` | `(+7.8, +0.0)` | `-2.0° → +2.0°` / `47.5°` | `#6` | Hinged Air-Mail envelope opens `0°→176°` (Z-hinge recedes `ez+0.18 → ez+0.02` so flap never clips forehead) + `DELIVERED` stamp (`IS / SOMEBODY / TO YOU!`) |
| **B15** | `38.80–41.35` | 5-World Whip | `-4.5° → +3.8°` / `51°` | No | **`7×` shutter hyper-whip recap** (`bg_dim → 0.58`) + **Layer 7 camera-locked foreground lyrics**: Burst A (`ALL I / WANNA BE,`, `38.82–40.32 s`) → Burst B (`YEAH ALL I / EVER WANNA BE!`, `40.22–42.06 s`) |
| **B16** | `41.35–44.50` | `(+1.6, 0.0, Z→16.45)` | `0.0°` / `51.8°` | Hero | Rock-steady Grand Crane Pull-Out (`bg_dim → 0.48`) revealing all 5 worlds behind Envelope + 3D Cutout, framed by **Layer 7 camera-locked `IS SOMEBODY`** (top band) and **`TO YOU!` banner** (bottom band) |

---

## 3. Seven-Layer Draw Stack & Typography Palette

- **Layer 0:** 5-Zone textured scrapbook wall (`bg_dim` dimmed cleanly during B15–B16).
- **Layer 1:** Frustum-culled 220 zine clippings + 4 animated 35mm Kodak filmstrips + 65 serrated washi tapes.
- **Layer 2:** Live-animated crimson-gold memory yarn (`u_reveal_x` along 15 clockwise nodes).
- **Layer 3:** All 5-world 3D props (letter, fountain pen, clouds, waves, sailboat, lighthouse + golden beam, 2-tier pop-up city, balloon, velvet stage, hinged Air-Mail envelope, and torn portal halves).
- **Layer 4:** 6 curated photo cards + optional 3D vinyl sticker cutout + 46 world-space 3D kinetic typography plaques (7 styles: `punk_yellow` `#FCD838`, `crimson_stamp` `#D01E30`, `gold_ballroom` `#FEDA60`, `ocean_navy` `#182E4C`, `dark_cutout` `#181416`, `script_ink` `#FAF4E6`, `ransom_dark` `#F8F0DE`).
- **Layer 5:** Frustum-culled 3D floating particles (38 paper gulls, 55 gold sparkles, 48 crimson hearts & confetti scraps).
- **Layer 6:** Grand Crane Pull-Out hero envelope + 3D cutout (`t >= 41.72 s`, rising only as B15 Burst B lift-fades out).
- **Layer 7:** **Camera-locked 3D foreground stage (`P @ M_cam`, `DEPTH_TEST` disabled)** rendering B15 Burst A, B15 Burst B, B16 `IS SOMEBODY`, and B16 `TO YOU!` banner razor-sharp with zero motion-blur smear during the `7×` hyper-whip recap.

---

## 4. Reference Benchmark Telemetry (Master v2)

- **Motion Dynamics (30 fps Farneback `320×180`):** `flow30_p50 = 1.045`, `flow30_p90 = 13.969` (`2.01×` faster than standard paper-craft pacing), `pct_active_gt0_5 = 82.38%`, `mean_jerk_30fps = 0.536`, `center_near_static_10fps_pct = 0.0%`.
- **Luminance & Color:** `mean_luma = 131.14 [56.84–176.19]`, `dark_lt10 = 0`, `white_gt242 = 0`, full `BT.709` (`color_space/primaries/transfer`).
- **Continuity (`video_qa.py`):** `failed: []`, `longest_still_s = 0.0 s`, `longest_shot_s = 1.5 s`, `peak_db = -2.4 dB`, `mean_db = -14.3 dB`, `longest_silence_s = 0.05 s (0.1%)` *(audio verified numerically)*.
