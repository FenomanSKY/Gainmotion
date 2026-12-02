<!-- [Diubah oleh Gemini - 2026-12-02] README Skill #01 Motion Teks untuk Repo Gainmotion -->
# Skill #01 — Motion Teks (`01-motion-teks`)

![Preview Hero 01 Motion Teks](showcase/preview_hero.jpg)

---

## Ringkasan Singkat

- **Nomor Skill**: `01`
- **Nama**: `motion-teks` *(Code-Style 3D Kinetic Lyric & Typography Engine)*
- **Isi Skill**: Playbook AI Agent (`SKILL.md`), bedah motion-editor frame-by-frame (`ANALISIS_FRAME_BY_FRAME.md`), inventaris stack (`DEPENDENCIES_AND_STACK.md`), serta engine Python 3D generik data-driven (`engine/`) yang menghasilkan animasi pengetikan kode bergaya VSCode Dark dalam ruang kamera 3D dengan *Additive Keyframe Overlapping*, *optical bloom/halation*, *per-line DOF*, *cursor motion trail*, dan 6 efek spesial reaktif lirik (`autocomplete`, `reflection`, `echo_tunnel`, `bokeh_orb`, `dramatic_snap`, `overview_outro`).
- **Hasil**: Video vertikal **`1080×1920 @ 60.00 fps`**, H.264 `yuv420p` BT.709, audio AAC `192 kbps 44.1 kHz` sinkron vokal ([`showcase/about_you_sample.mp4`](showcase/about_you_sample.mp4)) — terukur **`CENTER near_static = 0,00%`** (10 fps), **`FULL mean_diff = 2,796`** (±0,3% dari referensi `2,804`), dan **`30fps CENTER mean_jerk = 0,704`** (lebih halus daripada referensi `0,753`).
- **Tujuan**: Menghasilkan video lirik lagu atau tipografi koding sinematik 60 fps secara otomatis, cepat direplikasi, dan konsisten kualitasnya hanya dengan mengganti file manifest JSON + audio, tanpa perlu keyframing manual di After Effects atau Alight Motion.

---

## Referensi Pembacaan Skill (*Reading Order*)

Baca berurutan agar paham total bagaimana hasil visualnya dicapai:

1. **[`SKILL.md`](SKILL.md)** — SOP & aturan eksekusi end-to-end untuk AI Agent maupun kreator (5 fase produksi + tata bahasa lirik→kode + gerbang QA).
2. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — Daftar lengkap **platform editor/render, library, font, model AI, dan skill-skill lain** yang digunakan Gemini 4 Neon saat membangun engine & sample ini.
3. **[`ANALISIS_FRAME_BY_FRAME.md`](ANALISIS_FRAME_BY_FRAME.md)** — Hasil reverse-engineering video referensi (kode warna HEX piksel nyata, skala macro vs overview, fisika *carriage-return swoop*, dan 4 efek signature).
4. **[`../../shared/reference-skills/READING_GUIDE.md`](../../shared/reference-skills/READING_GUIDE.md)** & **[`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`](../../shared/reference-skills/kinetic-mograph-master/SKILL.md)** — Dasar fisika *Additive Keyframe Overlapping* (Alight Motion curves) & metrik QA anti-curang.
5. **[`showcase/QA_REPORT.md`](showcase/QA_REPORT.md)** — Metrik verifikasi + 6 temuan visual yang diperbaiki selama iterasi v1 → v3 → final.

---

## Showcase & Bukti Hasil

| Aset | Keterangan | Tautan |
| :--- | :--- | :--- |
| **Video Sample Final** | `1080×1920`, `60 fps`, `29,00 dtk`, BT.709, `16,17 MB` | [`showcase/about_you_sample.mp4`](showcase/about_you_sample.mp4) |
| **Hero Strip (6 Momen)** | Intro 3D tilt, IntelliSense popup, glass reflection, 3D echo + bokeh orb, snap blackout, grand pull-back | [`showcase/preview_hero.jpg`](showcase/preview_hero.jpg) |
| **Contact Sheet 2 fps** | 58 frame penuh (`0,00s – 29,00s`) | [`showcase/qa_sheet_2fps.jpg`](showcase/qa_sheet_2fps.jpg) |
| **Micro-Strip 10 fps** | Detail per 0,1 detik pada intro, transisi/popup/refleksi, dan klimaks/outro | [`intro`](showcase/qa_strip_10fps_intro.jpg) · [`transition`](showcase/qa_strip_10fps_transition.jpg) · [`climax`](showcase/qa_strip_10fps_climax.jpg) |
| **Laporan QA Lengkap** | `ffprobe`, metrik 10fps & 30fps, `video_qa.py`, dan log perbaikan iteratif | [`showcase/QA_REPORT.md`](showcase/QA_REPORT.md) |

---

## Quick Start (Menjalankan Engine untuk Lagu Baru)

### 1. Instalasi Dependensi
Pastikan **Python 3.10+** dan **FFmpeg / FFprobe** tersedia di `PATH`, lalu pasang library Python:
```bash
cd skills/01-motion-teks/engine
pip install -r requirements.txt
```

### 2. Verifikasi Engine (Unit Test Mandiri)
```bash
python test_engine.py
# Output: ALL ENGINE GENERICITY TESTS PASSED!
```

### 3. Ekstrak RMS 60 fps & Word Timestamps dari Lagumu
```bash
python ../../../shared/tools/extract_audio_features.py path/to/your_song.wav --out-dir ./songs --fps 60 --whisper small --lang en
```

### 4. Buat Manifest JSON & Render Preview Still Dulu (2–3 Detik)
Salin `songs/template_song.json` menjadi `songs/lagu_kamu.json`, isi lirik koding + timing + efek, lalu cek still kunci sebelum render penuh:
```bash
python render.py --song songs/lagu_kamu.json --preview-dir ./previews --preview-times 1.8,4.9,12.6,22.8,28.2
```

### 5. Render Full 1080×1920 @ 60 fps + QA
```bash
python render.py --song songs/lagu_kamu.json --out ./output_60fps.mp4 --workers 6
python qa_tools.py ./output_60fps.mp4 --out-dir ./qa_out
python ../../../shared/reference-skills/kinetic-mograph-master/scripts/qa_and_audio_tools.py metrics ./output_60fps.mp4 --fps 10 --center 0.5
python ../../../shared/tools/video_qa.py ./output_60fps.mp4
```
