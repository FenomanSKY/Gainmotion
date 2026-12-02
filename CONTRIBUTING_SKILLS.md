<!-- [Diubah oleh Gemini - 2026-12-02] Panduan Standar Penambahan Skill Bernomor Baru ke Repo Gainmotion -->
# Panduan Menambahkan Skill Baru ke Gainmotion (`CONTRIBUTING_SKILLS.md`)

Agar repositori **Gainmotion** tetap rapi, konsisten, dan siap menjadi repositori open-source berkualitas tinggi seiring bertambahnya koleksi skill (`01`, `02`, `03`, ...), setiap skill baru wajib mengikuti standar pengemasan berikut.

---

## 1. Konvensi Penomoran & Nama Folder

Gunakan format dua digit bernomor urut + slug huruf kecil dipisah tanda hubung:

```text
skills/
├── 01-motion-teks/
├── 02-<nama-skill-berikutnya>/
└── 03-<nama-skill-lainnya>/
```

---

## 2. Daftar Berkas Wajib dalam Setiap Folder Skill

Setiap folder `skills/NN-<slug>/` **wajib** memuat:

1. **`README.md`** — Ringkasan manusia yang jelas berisi:
   - Nomor & nama skill
   - **Isi Skill** (apa teknik & komponennya)
   - **Hasil** (format video/output + metrik utama + preview visual)
   - **Tujuan** (masalah kreatif/produksi apa yang diselesaikan)
   - **Referensi Pembacaan Skill** (*Reading Order*)
   - **Quick Start** (cara menjalankan di mesin baru)
2. **`SKILL.md`** — Kontrak standar AI Agent dengan YAML frontmatter (`name`, `description`), **urutan bacaan wajib**, alur kerja langkah demi langkah, aturan keras visual/audio, dan checklist gerbang QA.
3. **`DEPENDENCIES_AND_STACK.md`** — Catatan transparan tentang:
   - **Platform editor / rendering engine** yang dipakai (mis. Python + OpenCV + FFmpeg, Remotion + WebGL2, Three.js, HyperFrames/GSAP, dll)
   - **Daftar skill pendukung** dari `shared/reference-skills/` atau skill eksternal yang digunakan saat pembuatan
   - **Library, runtime, dan font** yang diperlukan
4. **`ANALISIS_FRAME_BY_FRAME.md`** *(bila berasal dari bedah referensi)* — Catatan observasi motion-editor (warna HEX, fisika kamera, timing, dan efek spesial).
5. **`engine/`** — Engine generik data-driven + template manifest + `requirements.txt` / `package.json` + minimal 1 skrip tes mandiri (`test_engine.py` / `npm test`).
   - **Wajib portable**: 0 path absolut pribadi (`C:\Users\<user>\...`, `<drive>:\Workspace\...`) dan 0 credential/API key!
6. **`showcase/`** — Bukti hasil nyata dari skill tersebut:
   - Video hasil render (`.mp4`, ukuran ideal `< 30 MB` agar ringan di Git)
   - `preview_hero.jpg` (strip 4–6 frame kunci agar langsung tampil di GitHub)
   - Contact sheet & micro-strip QA (`qa_sheet_2fps.jpg`, `qa_strip_10fps_*.jpg`)
   - `QA_REPORT.md` berisi hasil `ffprobe`, metrik gerak, `video_qa.py`, dan catatan perbaikan iteratif.

---

## 3. Checklist Wajib Sebelum Commit & Push Skill Baru

- [ ] Tambahkan 1 baris baru di tabel **Katalog Skill Bernomor** pada [`README.md`](README.md) root (Nomor, Nama, Isi, Hasil, Tujuan, Platform).
- [ ] Jika skill baru memakai tool/playbook lintas-skill baru, taruh di `shared/` dan catat di `shared/reference-skills/READING_GUIDE.md` serta `THIRD_PARTY_NOTICES.md`.
- [ ] Pastikan tidak ada lisensi terlarang (jangan menyalin kode sumber GPL/AGPL ke repo MIT; cukup rujuk sebagai CLI/eksternal bila perlu).
- [ ] Jalankan scan kebersihan: **0 secrets, 0 token, 0 path pribadi, 0 file sementara (`__pycache__`, `tmp/`, `.venv/`)**.
- [ ] Jalankan unit test engine (`test_engine.py` / setara) dan pastikan lulus 100% dari folder repo sendiri.
- [ ] Catat hak cipta audio/aset pada showcase di `THIRD_PARTY_NOTICES.md` sebelum repo dibuka ke publik.
