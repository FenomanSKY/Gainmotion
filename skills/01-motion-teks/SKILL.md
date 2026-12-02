---
name: motion-teks
description: Membuat video motion teks / lirik bergaya koding VSCode dalam ruang kamera 3D (1080x1920, 60 fps, H.264 BT.709) dengan pengetikan sinkron vokal, kursor blok merah + motion trail, fisika kamera Additive Keyframe Overlapping, optical bloom/halation, per-line DOF, dan 6 efek reaktif lirik (IntelliSense autocomplete, mirror reflection, 3D echo tunnel, RMS bokeh orb, dramatic snap, grand pull-back). Gunakan saat user meminta membuat video lirik koding, kinetic coding typography, motion teks bergaya VSCode, atau memodifikasi engine Gainmotion Skill #01.
---
<!-- [Diubah oleh Gemini - 2026-12-02] Skill #01 Motion Teks (Gainmotion) berbasis Engine Code-Lyric 3D hasil Gemini 4 Neon -->

# Skill #01 — Motion Teks (`motion-teks`)

Skill ini memandu AI Agent dan editor untuk memproduksi video **Code-Style 3D Kinetic Lyric / Motion Teks** berkualitas sinematik (`1080×1920`, `60.00 fps`, BT.709) secara terprogram menggunakan engine Python 3D data-driven (`engine/`), tanpa GUI video editor berbayar.

---

## 0. Referensi Pembacaan Wajib (*Reading Order*)

Sebelum menulis manifest atau mengubah kode engine, baca berkas-berkas referensi berikut sesuai kebutuhan agar hasil visual tetap konsisten dan bebas dari jebakan klasik:

| Urutan | Berkas Referensi | Kapan & Mengapa Dibaca? |
| :-: | :--- | :--- |
| **1** | `DEPENDENCIES_AND_STACK.md` *(di folder skill ini)* | Memahami stack yang dipakai (Python 3D Pinhole + OpenCV + NumPy Float32 + Pillow/FreeType + FFmpeg) dan daftar skill pendukungnya. |
| **2** | `ANALISIS_FRAME_BY_FRAME.md` *(di folder skill ini)* | Patokan estetika exact: kode warna HEX (`#010101`, `#FF2420`, `#EEBA6B`, `#8BB2D7`, `#CED1D7`), rasio kursor (`0.52×`), skala macro (`3.18×`) vs overview (`1.0×`), serta 10 aturan gerak berkode. |
| **3** | `shared/reference-skills/kinetic-mograph-master/SKILL.md` & `references/keyframe-overlapping-physics.md` | **Wajib dibaca bila memodifikasi kamera/easing**: aturan *Additive Keyframe Overlapping* (mulai gerak berikut di 65–84% ekor gerak sebelumnya agar membentuk *inertia arc* tanpa berhenti `V = 0`). |
| **4** | `engine/songs/template_song.json` & `engine/songs/about_you.json` | Contoh struktur manifest JSON lengkap (line segments, token role override, camera mood, dan 6 tipe `effects`). |
| **5** | `showcase/QA_REPORT.md` *(bagian Perbaikan Iteratif)* | **Wajib dibaca sebelum render final**: memuat daftar jebakan nyata yang sudah dipecahkan (threshold motion blur `920 px/s`, `gap_ratio: 2.08` refleksi agar tidak menyentuh huruf `y/g/p`, skala font popup `0.43×`, dan kontrol halo bokeh). |

*(Jika skill ini dipasang secara terpisah di folder skill AI Agent seperti `~/.agents/skills/motion-teks/`, arahkan ke direktori `skills/01-motion-teks/engine/` pada klon lokal repositori **Gainmotion**.)*

---

## 1. Alur Produksi End-to-End (5 Fase Wajib)

### Fase 1 — Siapkan Audio, Potongan Momen, & Fitur Waktu
1. Pilih segmen audio yang paling kuat secara emosional (untuk YouTube, cek *Most Replayed heatmap* lewat `yt-dlp --dump-json`; durasi ideal Reels/Shorts **20–35 detik** dengan fade-in `0.12s` dan fade-out `1.2s`).
2. Jalankan `shared/tools/extract_audio_features.py` untuk mendapatkan:
   - **Envelope RMS 60 fps** (`*_rms_60fps.json`) agar bokeh orb & glow berdenyut sinkron musik.
   - **Word-level timestamps** (`*_words.json`, via `faster-whisper` dengan `initial_prompt` lirik resmi).
3. Verifikasi lirik & timestamp (perbaiki salah dengar Whisper bila ada, terutama pada vokal penuh reverb atau harmoni).

### Fase 2 — Ubah Lirik Menjadi Puisi Koding (*Code-Poetry Grammar*)
Terjemahkan lirik menjadi pseudocode JavaScript/TypeScript yang **valid secara visual & puitis**:
- **Struktur**: Gunakan blok kendali nyata (`if (...) { ... }`, `while (...)`, `const`, `return`, `// comment`, `object.method(arg)`), indentasi `4 spasi`, dan baris kosong (`"blank": true`) sebagai jeda emosional antar bait.
- **Panjang Baris**: **22–42 karakter** per baris — cukup panjang untuk tracking kamera horizontal yang indah, namun tetap rapi saat *Grand Pull-Back* akhir di layar vertikal `9:16`.
- **Alokasi Peran Warna (`token_roles`)**:
  - `keyword` / `danger` (**Merah `#FF2420`**): struktur & tegangan emosional (`if`, `return`, `===`, `break`, `cantRemember`, `surrender`).
  - `string` / `function` / `warm` (**Amber `#EEBA6B`**): frasa puitis & aksi utama (`"on a train"`, `"about you"`, `miss`, `think`, `about`).
  - `property` / `comment` (**Biru Es `#8BB2D7`**): memori, batin, objek reflektif, & bisikan (`heart`, `something`, `// ...`).
  - `identifier` / `punctuation` (**Putih Perak `#CED1D7`**): persona & sintaks (`I`, `you`, `my`, `()`, `{}`, `;`).
- **3 Tema Bawaan (`theme`)**: `obsidian_crimson` *(default 1:1 referensi)*, `tokyo_midnight`, `monokai_ember` (atau custom dict override).

### Fase 3 — Koreografi 6 Efek Spesial Data-Driven (`effects[]`)
Pasang efek berdasarkan **makna lirik**, bukan acak:
1. **`autocomplete`**: Pasang saat kata kunci keraguan/pencarian sedang diketik (`items`: 2–3 kandidat puitis, mis. `["cantRemember", "cantLetGo"]`).
2. **`reflection`**: Pasang pada frasa nostalgia/kerinduan/cermin (`gap_ratio: 2.08` agar garis kaca tidak menyentuh ekor `y/g/p`).
3. **`echo_tunnel`**: Pasang pada baris klimaks berulang/gema (`layers: 22..26`, `step_z: 42`, `step_y: 34`, `pitch: 26°`).
4. **`bokeh_orb`**: Padukan dengan `echo_tunnel` pada puncak RMS musik (`cx: 0.50`, `cy: 0.38`, `radius: 64`, `intensity: 1.0`).
5. **`dramatic_snap`**: Transisi gelap singkat (`0.30–0.40 dtk`) setelah klimaks sebelum baris penutup sunyi untuk kontras maksimal.
6. **`overview_outro`**: Wajib di akhir video — *Grand Pull-Back* dari macro (`3.18×`) ke keseluruhan kode (`overview_zoom: 0.96..1.15`, kurva `amTail`), membuka seluruh DOF lalu *fade-to-black* bersih.

### Fase 4 — Precheck Still Cepat → Render 60 fps Full
1. **WAJIB Precheck 5 Still Kunci Dulu** (hanya ~3 detik — hemat waktu daripada langsung render 1.740 frame!):
   ```bash
   python render.py --song songs/<lagu>.json --preview-dir ./previews --preview-times <t_intro>,<t_popup>,<t_reflect>,<t_climax>,<t_overview>
   ```
   Periksa visual kelima PNG: pastikan popup tidak terpotong tepi kanan, garis refleksi bebas tabrakan descender, halo bokeh tidak meluap ke sudut, dan overview terbaca jelas.
2. **Render Master `1080×1920 @ 60 fps` BT.709**:
   ```bash
   python render.py --song songs/<lagu>.json --out <output.mp4> --workers 6 --audio-gain-db -2.0
   ```

### Fase 5 — Gerbang QA Wajib (Anti-Curang, Tidak Boleh Dilewati!)
1. Buat bukti visual:
   ```bash
   python qa_tools.py <output.mp4> --out-dir <qa_dir>
   ```
2. Ukur metrik gerak jujur di **10 fps DAN 30 fps** pada **area tengah (`--center 0.5`)**:
   ```bash
   python shared/reference-skills/kinetic-mograph-master/scripts/qa_and_audio_tools.py metrics <output.mp4> --fps 10 --center 0.5
   python shared/reference-skills/kinetic-mograph-master/scripts/qa_and_audio_tools.py metrics <output.mp4> --fps 30 --center 0.5
   ```
   - Target wajib: **`10fps CENTER near_static <= 1.0%`** (ideal `0.00%`), **`30fps CENTER mean_jerk <= 1.0`**.
3. Jalankan `shared/tools/video_qa.py <output.mp4>`:
   - Target wajib: `gambar_diam_terpanjang_s == 0.0`, `sunyi_terpanjang_s <= 1.0`, `puncak_dB <= -0.5 dB` (bebas clipping).
   - *(Catatan: gaya one-take 3D camera secara artistik wajar memiliki `shot_terpanjang_s > 12s` seperti referensi `17.3s`.)*
4. Verifikasi `ffprobe`: `1080x1920`, `60/1 fps`, `yuv420p`, `bt709` pada `color_space`, `color_transfer`, dan `color_primaries`, durasi video == audio.
5. **Inspeksi visual langsung** seluruh `qa_sheet_2fps.jpg` & 3 `qa_strip_10fps_*.jpg` sebelum menyatakan selesai!

---

## 2. Batas Keras & Guardrails
- **Jangan** ubah engine channel lain di luar skill ini.
- **Jangan** jalankan upload/publish publik tanpa persetujuan eksplisit pengguna.
- **Jangan** gunakan audio komersial pada repositori publik/open-source tanpa izin (ganti dengan trek bebas royalti/CC0 sebelum merilis publik).
- **Audio tidak bisa didengar otomatis oleh skrip** — selalu evaluasi level audio dari metrik numerik (`puncak_dB`, `rata2_dB`, `sunyi_terpanjang_s`) dan sampaikan ke pengguna untuk uji dengar akhir.
