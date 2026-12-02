# Third-Party Notices & Attributions

Gainmotion dirancang agar bersih secara lisensi dan siap dibuka sebagai proyek open-source. Berikut daftar komponen, konsep, dan lisensi pihak ketiga yang dirujuk atau digunakan selama pengembangan skill di repositori ini:

## 1. Library Runtime (Installed via Package Manager, Tidak Dibundel)
- **NumPy** — BSD-3-Clause License
- **OpenCV (`opencv-python`)** — Apache-2.0 License
- **Pillow (PIL Fork)** — MIT-CMU License
- **FFmpeg / FFprobe** — LGPL v2.1+ / GPL (digunakan sebagai executable CLI eksternal)
- **faster-whisper** *(opsional, untuk ekstraksi word-level timestamp)* — MIT License

## 2. Skill Referensi & Metodologi yang Digunakan Saat R&D
- **`kinetic-mograph-master`** *(dibundel di `shared/reference-skills/kinetic-mograph-master/`)* — Playbook internal dan skrip metrik gerak (`qa_and_audio_tools.py`, `mograph_kit.tsx`), menerapkan konsep *Additive Keyframe Overlapping* yang dianalisis dari struktur kurva *cubic-bezier* Alight Motion.
- **`rea-video`** *(dirujuk saja, tidak dibundel binary/venv)* — Apache-2.0 License. Digunakan dalam mode lokal offline (`--no-vlm --no-stems --no-asr --no-speakers --no-ocr`) untuk klasifikasi shot dan pemetaan ritme video referensi.
- **`reverse-any-video` (HyperFrames Skill)** *(dirujuk saja)* — Apache-2.0 License. Digunakan sebagai acuan metodologi inspeksi frame-by-frame dan verifikasi visual.

## 3. Catatan Penting Hak Cipta Audio Showcase (Sebelum Rilis Publik)
- Berkas showcase `skills/01-motion-teks/showcase/about_you_sample.mp4` di repositori **privat** ini memakai potongan audio lagu komersial (*The 1975 — About You*, 29 detik segmen *Most Replayed*) khusus untuk demonstrasi riset internal & perbandingan kualitas gerak.
- **Sebelum repositori ini diubah dari `private` menjadi `public` (open-source):** ganti audio pada showcase publik dengan trek **bebas royalti / CC0 / komposisi orisinal** atau render ulang sample menggunakan `songs/template_song.json` + audio berlisensi bebas agar bebas klaim hak cipta musik.
