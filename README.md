<!-- [Diubah oleh Gemini - 2026-12-02] Katalog Utama Bernomor Repo Gainmotion + Panduan Pembacaan Skill -->
# Gainmotion

**Koleksi Open-Source-Ready AI Agent Skills, Motion Engines, & Showcase Hasil Nyata untuk Produksi Motion Graphics Terprogram.**

Gainmotion mengumpulkan setiap skill motion design yang dibangun bersama AI Agent — lengkap dengan **engine generik siap pakai**, **daftar skill & platform editor yang digunakan**, **bedah referensi frame-by-frame**, **panduan referensi pembacaan skill**, serta **video hasil render + bukti QA terukur**. Setiap skill diberi **nomor urut (`01`, `02`, ...)** agar mudah ditelusuri, dipelajari, dan dipasang ke agen AI mana pun (Claude Code, Codex, Antigravity/Gemini, OpenCode).

---

## Katalog Skill Bernomor

| No | Skill | Isi Skill | Hasil Utama | Tujuan | Platform / Engine |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **01** | [**01-motion-teks**](skills/01-motion-teks/README.md) | Engine & playbook pembuatan video lirik/teks bergaya koding VSCode 3D: pengetikan karakter sinkron vokal, kursor blok merah + motion trail, kamera 3D *spring + additive overlapping*, optical bloom/halation, per-line DOF, serta 6 efek reaktif lirik (IntelliSense autocomplete, mirror reflection, 3D echo tunnel, RMS bokeh orb, dramatic snap, grand pull-back). | Video vertikal **`1080×1920 @ 60 fps`** (`about_you_sample.mp4`, 29 dtk) dengan **`CENTER near_static 0,00%`**, `30fps mean_jerk 0,704` (lebih halus dari referensi `0,753`), + engine Python generik data-driven (`songs/*.json`). | Memproduksi video *code-lyric* / kinetic coding typography sinematik yang konsisten 60 fps untuk lagu atau naskah apa pun hanya dengan mengganti file JSON + audio, tanpa keyframing manual di After Effects/Alight Motion. | **Python 3D Pinhole + OpenCV + NumPy Float32 + Pillow/FreeType + FFmpeg BT.709** *(dibangun oleh Gemini 4 Neon XHigh)* |
| *02* | *(Segera menyusul)* | Slot skill motion berikutnya — ikuti standar di [`CONTRIBUTING_SKILLS.md`](CONTRIBUTING_SKILLS.md). | — | — | — |

---

## Showcase Skill #01 — Motion Teks (`01-motion-teks`)

![Preview Hero Skill 01 Motion Teks](skills/01-motion-teks/showcase/preview_hero.jpg)

- **Video Hasil Lengkap (`1080×1920`, `60 fps`, `29,00 dtk`)**: [`skills/01-motion-teks/showcase/about_you_sample.mp4`](skills/01-motion-teks/showcase/about_you_sample.mp4)
- **Contact Sheet 2 fps & Micro-Strip 10 fps**: [`qa_sheet_2fps.jpg`](skills/01-motion-teks/showcase/qa_sheet_2fps.jpg) · [`qa_strip_10fps_intro.jpg`](skills/01-motion-teks/showcase/qa_strip_10fps_intro.jpg) · [`qa_strip_10fps_transition.jpg`](skills/01-motion-teks/showcase/qa_strip_10fps_transition.jpg) · [`qa_strip_10fps_climax.jpg`](skills/01-motion-teks/showcase/qa_strip_10fps_climax.jpg)
- **Laporan QA Terukur**: [`skills/01-motion-teks/showcase/QA_REPORT.md`](skills/01-motion-teks/showcase/QA_REPORT.md)

---

## Referensi Pembacaan Skill (*How to Read These Skills*)

Agar kamu (sebagai kreator/developer) maupun AI Agent memahami **mengapa hasil visualnya bisa sehalus ini** dan tidak sekadar menyalin kode secara mentah, baca repositori ini mengikuti urutan berikut (panduan mendalam ada di [**`HOW_TO_READ_SKILLS.md`**](HOW_TO_READ_SKILLS.md)):

1. **Mulai dari Katalog & Gambaran Besar** → `README.md` ini lalu `skills/<NN-nama>/README.md` *(pahami isi, tujuan, hasil visual, dan platform editor/engine yang dipakai).*
2. **Baca Kontrak Eksekusi Agen** → `skills/<NN-nama>/SKILL.md` *(aturan main, alur 5 fase end-to-end, tata bahasa lirik→kode, dan gerbang QA wajib).*
3. **Pelajari Referensi Skill Pendukung (Fondasi Fisika Gerak)** → [`shared/reference-skills/READING_GUIDE.md`](shared/reference-skills/READING_GUIDE.md) lalu [`shared/reference-skills/kinetic-mograph-master/SKILL.md`](shared/reference-skills/kinetic-mograph-master/SKILL.md) & [`references/keyframe-overlapping-physics.md`](shared/reference-skills/kinetic-mograph-master/references/keyframe-overlapping-physics.md) *(memahami konsep Additive Keyframe Overlapping & anti-diam-mati yang membedakan motion pro dari slide PowerPoint).*
4. **Cek Inventaris Platform & Stack** → `skills/<NN-nama>/DEPENDENCIES_AND_STACK.md` *(tahu persis tidak butuh After Effects/Premiere — cukup Python + OpenCV + NumPy + Pillow + FFmpeg).*
5. **Bedah Referensi & Bukti QA** → `skills/<NN-nama>/ANALISIS_FRAME_BY_FRAME.md` + `skills/<NN-nama>/showcase/QA_REPORT.md` *(lihat bagaimana observasi piksel/frame diterjemahkan menjadi parameter kode & perbaikan iteratif v1 → v3 → final).*
6. **Jalankan & Modifikasi Engine** → `skills/<NN-nama>/engine/` *(uji `python test_engine.py`, salin `songs/template_song.json`, lalu render lagu baru).*

---

## Struktur Repositori

```text
Gainmotion/
├── README.md                              # Katalog utama bernomor & panduan cepat
├── HOW_TO_READ_SKILLS.md                  # Panduan referensi pembacaan skill (Manusia & AI Agent)
├── CONTRIBUTING_SKILLS.md                 # SOP standar menambah skill baru bernomor (02, 03, ...)
├── LICENSE                                # MIT License
├── THIRD_PARTY_NOTICES.md                 # Atribusi lisensi & catatan hak cipta audio showcase
├── shared/                                # Bahan, skill referensi, & tool QA lintas skill
│   ├── reference-skills/
│   │   ├── READING_GUIDE.md               # Peta bacaan skill pendukung (kinetic-mograph, rea-video, reverse-any-video)
│   │   └── kinetic-mograph-master/        # Playbook motion, fisika overlapping Alight Motion, & qa_and_audio_tools.py
│   └── tools/
│       ├── video_qa.py                    # Pemeriksaan otomatis sunyi, diam, puncak audio, & potongan
│       └── extract_audio_features.py      # Ekstraktor RMS 60fps & Whisper word-timestamps untuk lagu baru
└── skills/
    └── 01-motion-teks/                    # Skill #01 — Motion Teks (Code-Style Kinetic Lyric Video)
        ├── README.md                      # Ringkasan Skill #01 (Isi, Hasil, Tujuan, Stack, Quick Start)
        ├── SKILL.md                       # Instruksi standar AI Agent (Claude/Codex/Gemini/OpenCode)
        ├── DEPENDENCIES_AND_STACK.md      # Inventaris lengkap platform, library, font, & skill yang dipakai Gemini
        ├── ANALISIS_FRAME_BY_FRAME.md     # Bedah motion-editor video referensi
        ├── engine/                        # Engine Python 3D generik portable + template lagu + unit test
        └── showcase/                      # Video hasil 60fps, preview hero, contact sheets, & QA report
```

---

## Lisensi & Catatan Open-Source

Seluruh kode engine & dokumentasi asli di repositori ini berlisensi **MIT** ([`LICENSE`](LICENSE)). Atribusi pihak ketiga dan catatan penting sebelum membuka repositori dari `private` menjadi `public` (termasuk penggantian audio musik komersial pada showcase riset) tercantum lengkap di [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
