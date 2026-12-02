<!-- [Diubah oleh Gemini - 2026-12-02] Laporan Reverse Engineering Frame-by-Frame Video Referensi Code-Lyric -->
# Analisis Frame-by-Frame (Motion Editor Breakdown): Video Referensi Code-Lyric

- **File Referensi**: `<reference_video.mp4> (TikTok Code-Lyric 60fps Reference)`
- **Spesifikasi Teknis (`ffprobe`)**: `1080×1920` (9:16 vertikal), `60.00 fps` (`1.684` frame), durasi `28,07 dtk`, H.265/HEVC `yuv420p` BT.709, audio AAC LC `44.1 kHz` stereo (`128 kbps`).
- **Klasifikasi `rea-video` offline**: `100% code / template render`, `2` shot besar (`0.000s–17.633s` dan `17.633s–28.067s` dipisahkan oleh *snap blackout* tepat setelah klimaks 3D echo tunnel).
- **Bukti Inspeksi Visual**:
  - Contact sheet 2 fps penuh: `analysis/ref_sheet_2fps.jpg`
  - Micro-strip 12 fps (5 segmen kunci): `analysis/strip_01_intro_12fps.jpg`, `strip_02_swoop_autocomplete_12fps.jpg`, `strip_03_mirror_12fps.jpg`, `strip_04_tunnel_bokeh_12fps.jpg`, `strip_05_outro_12fps.jpg`
  - Frame full-res 1080×1920 terukur: `analysis/frame_*.png`

---

## 1. Metrik Kuantitatif Referensi (Tolok Ukur Wajib)

Hasil pengukuran langsung menggunakan `qa_and_audio_tools.py metrics`:

| Sampling FPS | Area Ukur | `mean_diff` | `near_static (%)` | `mean_jerk` | Makna Motion Editor |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **10 fps** (`281` frame) | Full Frame | `2.804` | `1.43%` | `0.555` | Gerak visual padat & terkendali |
| **10 fps** (`281` frame) | **Center 50%×50%** | **`4.935`** | **`0.00%`** | **`1.279`** | **Subjek utama tidak pernah diam mati sepanjang 28 dtk!** |
| **30 fps** (`842` frame) | Full Frame | `1.924` | `3.33%` | `0.257` | Halus di 30/60 fps tanpa getar kasar |
| **30 fps** (`842` frame) | **Center 50%×50%** | `3.273` | `1.43%` | `0.753` | Kontinuitas kamera terjaga hingga sub-detik |

*(Catatan `video_qa.py` pada referensi: `gambar_diam_terpanjang_s = 0.17s` — jauh di bawah batas 2.0s; `puncak_dB = -3.2 dB`; `shot_terpanjang_s = 17.3s` karena gaya one-take camera rig tanpa hard cut sebelum drop 17.63s.)*

---

## 2. Estetika Gelap Sinematik, Optical Bloom/Halation, DOF & Skema Warna Syntax (HEX Terukur)

Referensi bukan screen-recording VSCode mentah, melainkan **simulasi IDE sinematik dalam ruang kamera 3D** dengan filosofi *dark void + phosphor halation* (nyaris seluruh layar adalah ruang hampa hitam agar cahaya teks & kursor merah terasa seperti proyektor/layar CRT modern dalam gelap):

### 2.1 Palet Warna Syntax (Diukur Langsung dari Piksel Full-Res 1080×1920)

| Peran Token / Elemen | Contoh di Referensi | HEX Inti (Aktif) | HEX Puncak (p95) | HEX Redup (Baris Tidak Aktif) |
| :--- | :--- | :---: | :---: | :---: |
| **Latar Void Utama** | Sudut frame | `#010101` | `#020202` | — |
| **Ambient Warm Vignette** | Belakang blok kode (outro/klimaks) | `#28130F` | `#5C2412` | `#010101` di tepi |
| **Kursor Blok Merah** | Kursor aktif | `#FF2420` | `#FF2724` | Glow luar `rgba(255,36,32,0.75)` |
| **Keyword / Operator / Aksi Kritis** | `if`, `===`, `break` | `#FF2420` | `#FF2624` | `#9C1B16` |
| **String / Function Call / Kata Hangat** | `"I love you"`, `promise`, `tell`, `youKnow`, `dontWannaBe`, `"anymore"` | `#EEBA6B` | `#F2C58B` | `#9E6734` – `#A56B32` |
| **Properti / Objek Reflektif / Komentar** | `areHonest`, `mirror`, `// she's heard before` | `#8BB2D7` – `#90B1D1` | `#A1C0DF` | `#7192B4` – `#749CC3` |
| **Identifier Dasar & Tanda Baca** | `wouldYou`, `you`, `it`, `what`, `I`, `()`, `{}`, `;`, `.` | `#CED1D7` | `#D1D3D9` | `#7A7D85` – `#818188` |
| **Nomor Baris (Gutter)** | `01`, `02`, `03`, `05`, `06`, `07`, `09`, `11` | `#555862` | `#6C6E74` | Hanya tampil di baris berisi kode |
| **Popup Autocomplete (Baris Aktif)** | `areHonest` | `#171C27` (bg) | `#90B1D1` (teks) | — |
| **Popup Autocomplete (Baris Nonaktif)** | `areReady` | `#080910` (bg) | `#5A6070` (teks) | — |
| **Bokeh Orb Klimaks** | Pusat piringan cahaya (`15.50s`) | `#FFCA65` (core) | `#FFC86C` | Halo `#8E3314` → `#5C2412` |

### 2.2 Proporsi Tipografi, Gutter & Skala Kamera
- **Jenis Huruf**: Monospace geometris modern berujung melengkung halus (`l`, `t`, `r`, `y` melengkung rapi — sangat cocok dengan `CascadiaMono.ttf` lokal).
- **Ukuran Dasar (Overview `scale = 1.0`, diukur dari `frame_27.20s.png`)**:
  - Blok kode total `773 × 760 px` di dalam kanvas `1080 × 1920 px` (`margin kiri ~102 px`, `y = 551..1311`).
  - Tinggi kursor overview `16 × 34 px` (rasio `W:H = 1 : 2.125`), setara `fontSize ≈ 31–32 px`, `lineHeight ≈ 68–72 px` (`~2.2× fontSize`), indentasi blok `4 spasi` (`~76 px`), ukuran angka gutter `~38%` dari `fontSize` (`~12–13 px`) dengan jarak gutter ~`32 px` di kiri kolom kode.
- **Skala Macro Typing (`frame_01.50s`–`21.00s`)**:
  - Kursor terukur `45..54 × 99..112 px` → faktor pembesaran kamera **`3.1× – 3.3×`** terhadap overview!
  - Posisi vertikal baris aktif dipertahankan di sekitar pusat optik layar (`y ≈ 860–960 px`).
- **Optical Bloom / Halation & Depth-of-Field (DOF)**:
  - Setiap token yang menyala memiliki **2 lapis glow**: *tight core bloom* (radius ~8–12 px dalam warna tokennya sendiri) + *wide warm phosphor halation* (radius ~35–70 px, rona oranye/merah hangat tipis di ruang gelap).
  - **DOF Fokus Baris**: Baris yang sedang diketik (`distance = 0`) 100% tajam dan terang. Baris 1 tingkat di atasnya (`distance = 1`) meredup ke `opacity ~0.58` + `blur ~1.2–1.8 px`; baris 2+ tingkat di atasnya meredup ke `opacity ~0.28–0.38` + `blur ~2.8–4.0 px`. Saat *Grand Pull-Back* akhir, DOF dibuka penuh (`blur → 0`, `opacity → 1.0`) sehingga seluruh puisi kode menyala utuh.

---

## 3. Mekanisme Pengetikan Teks, Kursor Blok Merah & Motion Trail

Dari pengamatan micro-strip 12 fps (`strip_01` s/d `strip_03`):
1. **Revealing Karakter-demi-Karakter Sinkron Vokal**:
   - Karakter tidak diketik pada kecepatan metronom konstan! Kecepatan pengetikan dikunci ketat ke **timestamp mulai–selesai setiap kata vokal** (`word.start → word.end`).
   - Kata pendek/cepat muncul dalam 3–6 frame per karakter (~30–50 ms/char); kata panjang/melodis seperti `"I love you"` atau `dontWannaBe` melebar mengikuti durasi nyanyian, dan simbol sintaks (`(`, `)`, `===`, `{`, `}`, `;`, `.`, `//`) diketik cepat tepat pada jeda napas/transisi antar kata.
   - Setiap karakter yang baru muncul memiliki micro-pop halus (`opacity 0→1` dalam 2–3 frame, sedikit flare kecerahan sesaat lalu stabil).
2. **Kursor Blok Merah (`#FF2420`) + Motion Trail / Ghosting**:
   - Kursor berupa balok vertikal solid tepat di sebelah kanan karakter terakhir (`width ≈ 0.56 × charWidth`, `height ≈ 1.12 × fontSize`, sudut radius `~2 px`), memancarkan halo merah-oranye intens.
   - **Motion Trail / Afterimage Smear**: Saat kursor melompat dari kolom `x_{t-1}` ke `x_t` (terlihat jelas di `00.25s`, `00.83s`, `03.17s`, `04.52s`, `09.62s`), tertinggal **jejak hantu merah horizontal** sepanjang lintasan perpindahan (3–5 salinan memudar di belakang kursor dengan decay eksponensial dalam 4–6 frame, plus sedikit *stretch* horizontal saat melesat cepat).
   - Saat berhenti sebentar di jeda vokal (`17.70s–18.80s` atau `23.50s–25.00s`), kursor **tidak pernah hilang total secara kaku**, melainkan **berdenyut lembut (soft pulse opacity 0.72 ↔ 1.0 + halo breathing)** agar ritme visual tetap hidup.

---

## 4. Fisika Kamera 3D: Tracking Kata-ke-Kata & Carriage-Return Swoop Antar Baris

### 4.1 Tracking Kata-ke-Kata (Continuous Overlapping Momentum)
- Posisi kamera tidak dikunci kaku (`camX = cursorX`). Sebaliknya, kamera memakai **critical-damped spring / additive overlapping chain** (`evalCamChain` + spring tracking) yang **terus meluncur halus** mengikuti ujung ketikan dengan sedikit *lead/lag* organik (kursor bergerak di rentang horizontal `48%–78%` lebar frame).
- **Rotasi 3D Perspektif Hidup**: Bidang editor berada dalam ruang 3D (`perspective ~1100 px`). Selama pengetikan, sudut `rotateX` (`+2°..+7°`), `rotateY` (`-8°..+8°` condong berlawanan arah pan sehingga terasa seperti kamera mengintip secara sinematik dari samping!), dan `rotateZ` (`-4.5°..+4.5°` roll perlahan yang berubah polaritas antar baris) bergerak kontinu memakai gelombang halus + additive impulse.
- **Anti-Diam-Mati (Zero Static Frame)**: Bahkan ketika vokal menahan suku kata atau jeda 1–1,5 detik (`01.67s–02.25s`, `17.70s–18.80s`, `23.50s–25.00s`), kamera selalu memiliki **micro-drift zoom-in lambat + floating sway** sehingga `CENTER near_static = 0.00%`!

### 4.2 Fisika Perpindahan Baris (Carriage-Return Diagonal Swoop Arc)
Diamati detail di `strip_02` (`03.68s–04.35s`, `05.93s–06.60s`) dan `strip_03` (`08.20s–08.70s`):
1. **Fase 1 — Zoom-Out Nafas (`~0.25–0.35 dtk` di akhir baris)**: Begitu karakter terakhir baris (`{`, `;`, `)`) selesai, kamera menarik mundur sedikit (`zoom 3.2× → 2.45×`) selama ~15–20 frame agar penonton sempat menyerap utuh frasa baris tersebut.
2. **Fase 2 — Carriage-Return Diagonal Swoop Arc (`~0.35–0.50 dtk`, overlapping 65–80% dengan akhir fase 1)**:
   - Kamera menukik diagonal ke **kiri-bawah** menuju awal baris berikutnya dengan lintasan **melengkung (inertia arc)** — sumbu X dan Y memiliki fase easing sedikit bergeser (`amMid` / `amTail`) sehingga membentuk busur, bukan garis patah L!
   - Disertai **velocity-driven directional motion blur** (blur sebanding dengan `|v_cam|`) dan pergeseran polaritas sudut `rotateY` / `rotateZ` (mis. dari roll `+3.8°` meluncur ke `-4.2°`).
3. **Fase 3 — Penutupan Blok (`}` Mini-Overview Breath)**: Saat menutup blok `if (...) { ... }` (`06.02s–06.43s`), kamera menarik mundur ke `~1.85×` sesaat sehingga seluruh 3 baris blok terbaca serempak sebelum menukik tajam ke blok baru (`line 05`).

---

## 5. Katalog Lengkap 4 Efek Visual Spesial Reaktif Lirik di Referensi

| # | Nama Efek | Waktu di Referensi | Pemicu Lirik/Kode | Mekanisme Visual Detail |
| :-: | :--- | :---: | :--- | :--- |
| **1** | **VSCode IntelliSense Autocomplete Popup** | `06.93s–07.27s` (`frame_07.10s.png`) | `if (you.areH...` → `areHonest` | Kartu UI IDE gelap (`#080910`, border tipis `#1E2433`) menempel di **bidang 3D yang sama** tepat di bawah properti yang sedang diketik (`500×257 px` pada skala macro). Baris 1 tersorot `#171C27` + teks `#90B1D1` (`areHonest`), baris 2 alternatif puitis redup `#5A6070` (`areReady`). Muncul smooth ease-out, lalu menghilang begitu kata terselesaikan. |
| **2** | **Mirror / Glass Reflection** | `09.37s–10.87s` (`frame_09.80s.png`) | `tell(mirror, ...)` | Tepat di bawah garis dasar baris aktif muncul **garis permukaan kaca tipis horizontal** (`rgba(140,175,220,0.28)`, `~1.5px`, memudar di ujung kiri/kanan), diikuti **bayangan teks terbalik vertikal (`scaleY(-1)`)** yang ikut terketik *real-time* dalam warna biru-abu pudar (`opacity ~0.30 → 0.0` gradien vertikal + `blur ~1.5px`). Memudar halus setelah kata `mirror` berlalu. |
| **3** | **3D Infinite Echo Stack / Tunnel + Pulsing Golden Bokeh Orb** | `13.53s–17.62s` (`frame_15.50s.png`, `strip_04`) | `// she's heard before` (klimaks gema) | Baris kunci direplikasi berulang (`12–24` lapis) mundur & naik ke kedalaman Z 3D (*receding perspective tunnel*, miring kuat pada `rotateX` ~`28°–38°` & `rotateZ` ~`-6°..+5°`) dengan *progressive DOF blur* dan *depth fade*. Di tengah mekar **Bokeh Orb kuning-emas** (`core #FFCA65`, diameter `~129 px`) berdenyut mengikuti RMS musik dengan **volumetric orange-red glow** (`#8E3314` → `#5C2412`) + *anamorphic horizontal light streak* yang menyinari teks gema di sekelilingnya (`screen/lighter` blend). Diakhiri **snap collapse ke gelap** (`17.53s–17.65s`) untuk kontras sunyi dramatis. |
| **4** | **Grand Pull-Back Overview + Warm Crimson Wash + Fade Out** | `26.47s–28.05s` (`frame_27.20s.png`, `strip_05`) | Akhir baris terakhir (`"anymore");`) | Kamera menarik mundur megah (`scale 3.2× → 1.0×` dalam `~0.75 dtk`, kurva `amTail`), sudut 3D merata mendekati `0°` (menyisakan sedikit *floating tilt* ~`1°` agar tetap hidup), seluruh baris redup kembali menyala penuh, latar belakang menampilkan cahaya radial hangat `#28130F`, ditahan ~`0.6–0.9 dtk` dengan *slow drift* lalu *fade to black* halus di akhir klip. |

---

## 6. Formula Mengubah Lirik Lagu Menjadi Kode Puitis (Code-Poetry Grammar)

Bedah struktur kode referensi:
```js
01  if ("I love you" === promise) {
02      wouldYou.break(it);
03  }
04
05  if (you.areHonest) {
06      tell(mirror, what.youKnow);
07  }
08  // she's heard before
09
10
11  I.dontWannaBe(you, "anymore");
```
**Aturan Emas Pemetaan Lirik → Kode Puitis**:
1. **Valid Secara Visual & Sintaks JS/TS**: Gunakan blok kendali nyata (`if (...) { ... }`, `while (...)`, `const`, `return`, `// comment`, method chaining `object.method(arg)`), indentasi 4 spasi konsisten, dan baris kosong sebagai jeda emosional antar bait.
2. **Satu Frasa Lirik = Satu Statement Ringkas (22–44 karakter)**: Cukup panjang agar kamera punya ruang tracking horizontal yang indah, namun cukup ringkas agar saat *Grand Pull-Back* akhir seluruh program muat rapi di bingkai vertikal `1080×1920` dengan margin kiri–kanan lega (`~10%`).
3. **Alokasi Warna Syntax untuk Emosi**:
   - **Merah (`#FF2420`)**: kata kunci struktural & kata penuh tegangan emosional (`if`, `while`, `return`, `===`, `break`, `cantRemember`, `surrender`).
   - **Emas/Oranye (`#EEBA6B`)**: frasa string puitis & panggilan fungsi aksi utama (`"about you"`, `"on a train"`, `"in the morning"`, `miss`, `think`).
   - **Biru Es (`#8BB2D7`)**: properti reflektif, objek batin, memori, & komentar lirih (`memory`, `heart`, `something`, `// ...`).
   - **Putih Perak (`#CED1D7`)**: subjek persona & tanda baca (`I`, `you`, `my`, `()`, `{}`, `.`, `;`).
4. **Pemetaan Efek Spesial ke Makna Lirik**:
   - **Autocomplete Popup**: pasang pada momen pencarian makna / keraguan / kata kunci properti yang ditebak sistem (mis. `memory.cantRemember` dengan kandidat `cantRemember` vs `stillHoldsYou`, atau `heart.surrender`!).
   - **Mirror / Glass Reflection**: pasang pada frasa nostalgia/kerinduan berulang (`miss(you, "on a train")` / `miss(you, "in the morning")`) sehingga kata yang merindukan itu memantul seperti jendela kereta pagi!
   - **3D Echo Tunnel + Pulsing Bokeh Orb**: pasang tepat pada klimaks gema vokal & puncak energi musik (di *About You*: transisi Carly Holt → klimaks Matty Healy *"I think about you"* + gema *"About you"*!).
   - **Grand Pull-Back Overview**: tepat setelah kata terakhir selesai dinyanyikan, memperlihatkan seluruh "program" utuh seperti puisi yang selesai dikompilasi.

---

## 7. Rangkuman 10 Aturan Gerak Berkode untuk Engine Reusable

1. **Resolution & Frame Rate**: `1080×1920`, `60.00 fps`, H.264 `yuv420p` BT.709.
2. **Continuous Camera Velocity**: Seluruh perpindahan kamera memakai **Additive Keyframe Overlapping + Spring Dampening** (`overlap 65–82%`, kurva `amTail`/`amMid`/`amSym`) + *continuous breathing drift* sehingga `CENTER near_static < 1%` (target `0.00%`).
3. **3D Perspective Plane**: Kamera 3D penuh (`perspective 1050–1200 px`, `x, y, z/scale, rotateX, rotateY, rotateZ`) dengan polaritas tilt dinamis mengikuti arah gerak kamera.
4. **Word-Synced Character Typing**: Setiap karakter dipetakan ke timestamp vokal aktual (`word.start → word.end`) dengan *glyph ignition pop* (2–3 frame).
5. **Crimson Block Cursor + Ghost Trail**: Kursor `#FF2420` dengan 4–6 lapis *horizontal trailing afterimage* + halo bloom merah + soft breathing pulse di jeda.
6. **Multi-Pass Optical Bloom & Halation**: Render glow berlapis (*tight token bloom* + *wide warm halation* + *ambient vignette*) agar terasa sinematik, bukan vektor datar.
7. **Depth-of-Field Line Dimming**: Baris non-aktif diredupkan dan di-blur proporsional terhadap jarak dari baris aktif, lalu pulih penuh saat *overview*.
8. **Velocity-Driven Directional Motion Blur**: Saat kamera melakukan *carriage-return swoop* cepat antar baris, aktifkan motion blur proporsional terhadap kecepatan kamera.
9. **Modular Lyric-Reactive Effects**: Engine mendukung pemicu efek data-driven dari manifest JSON: `autocomplete`, `reflection`, `echo_tunnel`, `bokeh_orb`, `overview_outro`, dan `dramatic_snap`.
10. **Strict Zero Black-Flash & Clean Audio Mastering**: Tidak ada flash kosong tak terencana; audio asli di-mux sinkron 1:1 pada 44.1 kHz AAC 192 kbps dengan headroom aman (`puncak_dB <= -0.8 dB`).

