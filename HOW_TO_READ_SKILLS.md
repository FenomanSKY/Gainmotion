<!-- [Diubah oleh Gemini - 2026-12-02] Panduan Referensi Pembacaan Skill untuk Manusia & AI Agent di Gainmotion -->
# Panduan Referensi Pembacaan Skill (`HOW_TO_READ_SKILLS.md`)

Repositori **Gainmotion** dirancang agar setiap skill **tidak hanya berisi kode mentah**, tetapi juga menyimpan **cara berpikir editor motion, referensi fisika gerak, inventaris platform/tools, dan bukti hasil visualnya**. Panduan ini menjelaskan cara membaca skill di sini — baik untuk **manusia** yang ingin belajar/memodifikasi, maupun untuk **AI Agent** (Claude Code, Codex, Antigravity/Gemini, OpenCode) yang diminta mengeksekusi skill secara otomatis.

---

## 1. Anatomi Standar Setiap Skill (`skills/NN-<nama-skill>/`)

Setiap skill bernomor selalu mengikuti 6 komponen baku berikut:

| File / Folder | Untuk Siapa? | Apa yang Kamu Dapat Jika Membacanya? |
| :--- | :--- | :--- |
| **`README.md`** | Manusia & Pengunjung GitHub | Gambaran cepat: **nomor skill, isi, hasil nyata, tujuan**, preview gambar/video, dan perintah cepat 3 langkah untuk langsung mencoba. |
| **`SKILL.md`** | **AI Agent** *(dan pengguna)* | **Otak & SOP eksekusi.** Memiliki YAML frontmatter (`name`, `description`) agar otomatis terdeteksi AI Agent, dilengkapi **urutan bacaan wajib**, alur produksi langkah demi langkah, aturan keras anti-gagal, dan checklist gerbang QA. |
| **`DEPENDENCIES_AND_STACK.md`** | Manusia & DevOps/Agent | Daftar transparan **platform editor/render apa yang dipakai**, kenapa stack tersebut dipilih, library/CLI apa yang wajib terpasang, font apa yang digunakan, serta **skill-skill lain yang ikut dipakai** saat membangun skill ini. |
| **`ANALISIS_FRAME_BY_FRAME.md`** | Motion Editor & AI Agent | Bukti riset visual: bagaimana video referensi dibedah pada 2 fps & 10–12 fps, kode warna HEX piksel nyata, fisika kamera, timing kursor/teks, dan efek spesial yang kemudian diterjemahkan ke parameter kode. |
| **`engine/`** | Engineer & AI Agent | Kode sumber **generik & data-driven** (bukan hardcode 1 proyek) + `songs/template_song.json` + `test_engine.py` untuk verifikasi otomatis. |
| **`showcase/`** | Reviewer & QA | Bukti visual nyata hasil eksekusi skill: video MP4 final, `preview_hero.jpg`, contact sheet 2 fps, micro-strip 10 fps, dan `QA_REPORT.md` berisi angka metrik terukur + daftar perbaikan iteratif v1 → final. |

---

## 2. Urutan Pembacaan yang Disarankan (*Reading Order*)

### A. Jalur Pembacaan untuk **Manusia** (Ingin Paham & Replikasi Hasil)
1. **Lihat Hasilnya Dulu**: Buka `skills/NN-<nama>/showcase/preview_hero.jpg` dan putar `showcase/*.mp4` agar otak punya patokan visual konkret.
2. **Pahami Apa & Mengapa**: Baca `skills/NN-<nama>/README.md` (Isi, Hasil, Tujuan) dan `DEPENDENCIES_AND_STACK.md` (tahu bahwa ini dibangun dengan Python + OpenCV + NumPy + Pillow + FFmpeg, tanpa After Effects).
3. **Pelajari Rahasia Geraknya**: Baca `skills/NN-<nama>/ANALISIS_FRAME_BY_FRAME.md` + [`shared/reference-skills/kinetic-mograph-master/references/keyframe-overlapping-physics.md`](shared/reference-skills/kinetic-mograph-master/references/keyframe-overlapping-physics.md).
   - *Mengapa bagian ini krusial?* Karena 80% perbedaan antara "animasi kode kaku mirip PowerPoint" dan "motion sinematik 60 fps" berasal dari **Additive Keyframe Overlapping** (kecepatan kamera tidak pernah jatuh ke nol di sambungan gerak) dan **per-line optical hierarchy** (bloom + halation + DOF).
4. **Cek Proses Perbaikan di `QA_REPORT.md`**: Bagian *"Perbaikan Iteratif"* menunjukkan bug nyata yang sempat muncul di render v1 (mis. blur teks, posisi popup, celah refleksi, halo bokeh meluap) dan parameter persis yang menyelesaikannya — ini menghemat berjam-jam trial-and-error ke depan.
5. **Praktekkan**: Jalankan `python test_engine.py`, salin `songs/template_song.json`, lalu render preview still 5 frame dulu (`--preview-dir`) sebelum render penuh 60 fps.

### B. Jalur Pembacaan untuk **AI Agent** (Saat Diminta Membuat Video Baru)
Ketika AI Agent mengaktifkan sebuah skill (misal `01-motion-teks`), agen wajib membaca secara berurutan:
1. `skills/NN-<nama>/SKILL.md` *(kontrak utama & gerbang QA).*
2. `shared/reference-skills/READING_GUIDE.md` → lalu baca file referensi spesifik yang ditunjuk (misal `kinetic-mograph-master/SKILL.md` untuk aturan metrik `CENTER near_static` dan `mean_jerk`).
3. `skills/NN-<nama>/engine/songs/template_song.json` & contoh manifest jadi (`about_you.json`) agar 100% patuh skema JSON.
4. `skills/NN-<nama>/showcase/QA_REPORT.md` bagian *Perbaikan Iteratif* agar **tidak mengulangi jebakan visual lama** (seperti `motion_blur` terlalu rendah atau `gap_ratio` refleksi menyentuh huruf `y/g/p`).

---

## 3. Peta Keterkaitan: Skill Pendukung → Dampak ke Hasil Akhir

| Bahan / Skill Pendukung di `shared/` | Di Mana Dibaca? | Dampak Langsung ke Hasil Visual |
| :--- | :--- | :--- |
| **Kinetic Mograph Master** *(Alight Motion Physics)* | `shared/reference-skills/kinetic-mograph-master/SKILL.md` & `references/keyframe-overlapping-physics.md` | Menghasilkan kamera 3D yang selalu mengalir melengkung (*inertia arc*) dengan **`CENTER near_static = 0,00%`** dan `30fps mean_jerk = 0,704` (tanpa berhenti patah per baris). |
| **Claude Thought Playbook** | `shared/reference-skills/kinetic-mograph-master/references/claude-thought-playbook.md` | Memaksa bedah referensi pada **2 fps (struktur)** + **10–12 fps (fisika transisi)** dan menerjemahkannya ke aturan berkode konkret sebelum menulis 1 baris kode. |
| **Motion Metrics QA (`qa_and_audio_tools.py`)** | `shared/reference-skills/kinetic-mograph-master/scripts/qa_and_audio_tools.py` | Mengukur kejujuran gerak pada area tengah **`CENTER 50%×50%`** pada FPS yang setara (10 fps & 30 fps) — mencegah ilusi "terlihat bergerak padahal subjek tengah diam". |
| **Video QA (`video_qa.py`)** | `shared/tools/video_qa.py` | Memverifikasi tidak ada *dead silence*, tidak ada frame beku, dan *audio peak* aman tanpa clipping (`<= -0,5 dB`). |
| **Audio Feature Extractor (`extract_audio_features.py`)** | `shared/tools/extract_audio_features.py` | Menghasilkan kurva RMS 60 fps (untuk membuat bokeh orb & glow berdenyut mengikuti bass/vokal) + word-level timestamps Whisper untuk sinkronisasi ketikan karakter. |
| **Reverse-Engineering Refs (`rea-video` & `reverse-any-video`)** | `shared/reference-skills/READING_GUIDE.md` | Memberi metodologi klasifikasi shot, ekstraksi ritme, dan verifikasi frame-by-frame bila nanti kamu ingin membuat skill **#02, #03, dst** dari video referensi baru. |

---

## 4. Cara Memasang Skill Gainmotion ke AI Agent-mu

- **Claude Code / Codex / OpenCode / Antigravity**:
  Salin (atau buat symlink/junction) folder `skills/01-motion-teks/` ke direktori skill agenmu (misalnya `~/.agents/skills/motion-teks/` atau `~/.claude/skills/motion-teks/`).
- **Contoh Prompt Siap Pakai ke AI Agent**:
  > *"Baca `skills/01-motion-teks/SKILL.md` beserta referensi bacaannya di `HOW_TO_READ_SKILLS.md`. Buatkan video motion teks 9:16 60 fps dari lagu `<file_audio.wav>` (detik `X–Y`), terjemahkan liriknya jadi pseudocode JS/TS puitis bertema `obsidian_crimson`, pasang efek autocomplete/reflection/echo_tunnel yang cocok dengan makna lirik, lalu render preview still dulu sebelum render final + QA."*
