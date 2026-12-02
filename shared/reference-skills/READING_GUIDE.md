<!-- [Diubah oleh Gemini - 2026-12-02] Peta Referensi Pembacaan Skill Pendukung di shared/reference-skills/ -->
# Panduan Bacaan Skill Pendukung (`shared/reference-skills/`)

Folder ini mengumpulkan seluruh **skill referensi, playbook motion, dan metodologi reverse-engineering** yang dipakai oleh AI Agent (Gemini 4 Neon) saat membedah video referensi dan membangun engine di Gainmotion.

---

## 1. `kinetic-mograph-master/` *(Dibundel Penuh — Fondasi Fisika Gerak)*

Skill ini adalah fondasi matematis dan estetika yang membuat motion graphics terprogram **tidak kaku seperti slide PowerPoint**.

### Urutan Membaca:
1. **[`kinetic-mograph-master/SKILL.md`](kinetic-mograph-master/SKILL.md)** *(Baca Wajib Pertama)*
   - Ringkasan 4 fase produksi: Bedah 2 fps & 6–12 fps → Desain Kamera Estafet (*Continuous Keyframe Overlapping*) → Arsitektur Anti-PowerPoint → QA Anti-Curang (`CENTER 50%×50%`).
   - Daftar 6 kurva *cubic-bezier* standar (`amTail`, `amMid`, `amSym`, `amSmooth`, `amOut`, `whip`) yang diimplementasikan langsung di `skills/01-motion-teks/engine/engine/easing.py`.
2. **[`kinetic-mograph-master/references/keyframe-overlapping-physics.md`](kinetic-mograph-master/references/keyframe-overlapping-physics.md)** *(Baca Wajib untuk Pahami Kamera)*
   - Menjelaskan secara fisika mengapa keyframe kamera sekuensial yang berhenti ke `V = 0` terasa robotik, sedangkan **Additive Keyframe Overlapping** (mulai gerak berikutnya di 65%–84% ekor gerak sebelumnya) otomatis menciptakan **belokan melengkung organik (*inertia arc*)** dan momentum kontinu.
3. **[`kinetic-mograph-master/references/claude-thought-playbook.md`](kinetic-mograph-master/references/claude-thought-playbook.md)** *(Untuk Riset & Standar Kualitas)*
   - Playbook menerjemahkan video referensi menjadi 8–12 aturan gerak berkode konkret dan daftar kesalahan klasik motion AI.
4. **[`kinetic-mograph-master/references/remotion-pitfalls-and-pipeline.md`](kinetic-mograph-master/references/remotion-pitfalls-and-pipeline.md)** *(Opsional — Jika Membangun Engine Berbasis Remotion/React)*
   - Tips menghindari *black flash*, *audio muxing* via FFmpeg, dan standar pengukuran metrik pada FPS yang setara.
5. **[`kinetic-mograph-master/scripts/qa_and_audio_tools.py`](kinetic-mograph-master/scripts/qa_and_audio_tools.py)** *(Tool Eksekusi QA)*
   - Jalankan untuk mengukur `mean_diff`, `near_static %`, dan `mean_jerk` pada Full Frame & Center Crop 50%×50%:
     ```bash
     python shared/reference-skills/kinetic-mograph-master/scripts/qa_and_audio_tools.py metrics <video.mp4> --fps 10 --center 0.5
     python shared/reference-skills/kinetic-mograph-master/scripts/qa_and_audio_tools.py metrics <video.mp4> --fps 30 --center 0.5
     ```

---

## 2. Metodologi Reverse-Engineering Video *(Rujukan Eksternal Apache-2.0)*

Saat membedah video referensi `01-motion-teks` dari nol, Gemini 4 Neon juga memadukan 2 metodologi reverse-engineering berikut (dirujuk secara konseptual & CLI eksternal tanpa membundel binary/venv):

### A. `rea-video` *(Apache-2.0)*
- **Fungsi**: Klasifikasi otomatis apakah setiap shot berasal dari `code_render`, rekaman kamera, 3D, atau AI, sekaligus mendeteksi titik potong (*shot boundaries*), tempo BPM, dan peta ritme (`video/rhythm.md`, `video/sound.md`).
- **Cara pakai lokal offline** *(tanpa mengirim video ke API luar)*:
  ```bash
  rea-video decompose <referensi.mp4> -o out/ref --no-vlm --no-stems --no-asr --no-speakers --no-ocr --lang en
  ```
- **Perannya di Skill #01**: Mengonfirmasi video referensi adalah `100% code_render` yang terdiri dari `2` shot besar dipisahkan oleh *dramatic snap blackout* tepat setelah klimaks *3D echo tunnel*.

### B. `reverse-any-video` *(HyperFrames Skill — Apache-2.0)*
- **Fungsi**: Disiplin reverse-engineering presisi:
  1. Selalu kunci ukuran kanvas, FPS, dan durasi persis dari video asli (`ffprobe`).
  2. Jangan hanya mengandalkan contact sheet 1–2 fps — **wajib ekstrak frame berurutan 10–15 fps** pada setiap transisi, kemunculan teks, blur, dan efek khusus untuk menangkap gerak 1–3 frame (seperti *cursor motion trail* dan *popup timing*).
  3. Ukur ukuran teks, rasio kursor, dan palet warna langsung dari piksel frame full-resolution, lalu verifikasi hasil render ulang terhadap referensi secara visual.

---

## 3. Tool Pendukung Bersama (`shared/tools/`)

- **[`shared/tools/video_qa.py`](../tools/video_qa.py)**: Pemeriksaan otomatis durasi, puncak audio (`puncak_dB <= -0,5 dB`), jeda sunyi terpanjang, gambar diam terpanjang, dan jumlah potongan shot.
- **[`shared/tools/extract_audio_features.py`](../tools/extract_audio_features.py)**: Ekstraktor **RMS 60 fps JSON** (untuk animasi reaktif musik) dan **word-level timestamps** (opsional via `faster-whisper`) dari file audio `.wav`/`.mp3`/`.mp4` apa pun.
