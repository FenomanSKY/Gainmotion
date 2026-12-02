<!-- [Diubah oleh Gemini - 2026-12-02] Inventaris Lengkap Platform Editor, Engine, Library, dan Skill yang Digunakan Gemini 4 Neon -->
# Platform Editor, Stack Teknis, & Daftar Skill yang Digunakan (`01-motion-teks`)

Dokumen ini mencatat secara transparan **seluruh bahan, platform, library, dan skill** yang digunakan oleh **Gemini 4 Neon XHigh** saat membedah referensi, membangun engine, dan merender video hasil [`showcase/about_you_sample.mp4`](showcase/about_you_sample.mp4).

---

## 1. Platform Editor / Rendering Engine yang Dipakai

**Penting:** Video ini **TIDAK dibuat dengan GUI editor konvensional** (seperti Adobe After Effects, Premiere Pro, CapCut, atau Alight Motion). Seluruh frame dirender 100% secara **terprogram (*Code-Driven 3D Compositor*)** agar bisa dipakai ulang untuk lagu apa pun hanya dengan mengubah file JSON:

| Lapisan | Teknologi / Platform yang Dipakai | Peran Spesifik dalam Hasil Akhir |
| :--- | :--- | :--- |
| **Rendering Core & 3D Camera** | **Python 3.10+ · OpenCV (`cv2.warpPerspective`) · NumPy `float32`** | Kamera 3D pinhole sejati (`fov=42°`, `rx/ry/rz` perspektif, homografi bidang teks & 26 lapis 3D echo tunnel), komposisi linear float32 anti-clipping, *velocity-driven directional motion blur*, *dual-stage optical bloom/halation*, vignette, dan film grain anti-banding. |
| **Tipografi & UI Vector** | **Pillow (`PIL`) + FreeType (`3.5×` Supersampling + Dual Mipmap)** | Merender font monospace (`CascadiaMono.ttf` / fallback cross-platform) pada skala `3.5×` agar saat kamera zoom macro `3.18×` huruf tetap setajam vektor (0 piksel pecah), + mipmap `1.5×` khusus overview anti-shimmer, serta menggambar kartu UI VSCode IntelliSense & refleksi kaca. |
| **Video Encoder & Audio Muxer** | **FFmpeg & FFprobe (`libx264` + `aac`)** | Menerima stream raw `rgb24` 60 fps dari 6 worker Python multiprocessing, meng-encode H.264 High Profile `CRF 16`, `yuv420p`, VUI penuh **`bt709`**, `+faststart`, lalu mux audio asli `AAC 192 kbps 44.1 kHz` dengan gain headroom `-2.0 dB` (`puncak -1.1 dB`, bebas clipping). |
| **Sinkronisasi Vokal & Musik** | **FFmpeg PCM + `faster-whisper` (`small`, int8 CPU)** | Mengekstrak **RMS amplitude envelope 60 fps** (membuat bokeh orb & glow berdenyut mengikuti musik) serta **word-level timestamps** (48 kata) untuk mengunci waktu ketikan tiap karakter ke nyanyian. |
| **Pengambilan Data Referensi & Lagu** | **`yt-dlp` (Metadata + YouTube Most Replayed Heatmap)** | Menemukan detik yang paling sering di-replay penonton YouTube (`heatmap value = 1.0000` di `183.12s–186.39s` untuk *The 1975 — About You*). |
| **Lingkungan Agen Pengembang** | **Orca IDE + Antigravity CLI (`gemini-4-neon-xhigh`)** | Menjalankan alur riset frame-by-frame, penulisan kode modular, render paralel, inspeksi visual iteratif v1 → v3 → final, dan verifikasi QA otomatis. |

---

## 2. Daftar Skill yang Digunakan Gemini 4 Neon

Selama proses pembuatan Skill #01 ini, Gemini 4 Neon memadukan **4 skill/tool kunci** berikut:

| # | Nama Skill / Tool | Lokasi di Repo Gainmotion | Bagaimana Gemini Memakainya? |
| :-: | :--- | :--- | :--- |
| **1** | **`kinetic-mograph-master`** | [`shared/reference-skills/kinetic-mograph-master/`](../../shared/reference-skills/kinetic-mograph-master/SKILL.md) | Sumber **fisika gerak utama**: porting 6 kurva *cubic-bezier* Alight Motion (`amTail`, `amMid`, `amSym`, `amSmooth`, `amOut`, `whip`) dan sistem **Additive Keyframe Overlapping** ke `engine/easing.py` & `engine/camera.py`, serta pengukuran kejujuran gerak `CENTER 50%×50%` lewat `scripts/qa_and_audio_tools.py`. |
| **2** | **`rea-video`** *(Apache-2.0, CLI lokal offline)* | Dirujuk di [`shared/reference-skills/READING_GUIDE.md`](../../shared/reference-skills/READING_GUIDE.md) | Dipakai pada Tahap 1 dalam mode offline (`--no-vlm --no-stems --no-asr --no-speakers --no-ocr`) untuk mengonfirmasi video referensi adalah `100% code_render` dengan 2 shot besar dipisahkan oleh *dramatic snap blackout*. |
| **3** | **`reverse-any-video`** *(HyperFrames, Apache-2.0)* | Dirujuk di [`shared/reference-skills/READING_GUIDE.md`](../../shared/reference-skills/READING_GUIDE.md) | Dipakai sebagai disiplin bedah frame-by-frame: mengunci resolusi/fps eksak dari `ffprobe`, mengekstrak strip rapat `12 fps` pada setiap transisi/efek 1–3 frame (*cursor trail*, *autocomplete popup*, *mirror reflection*, *echo tunnel*), dan mengukur HEX warna dari piksel asli. |
| **4** | **`video-qa` (`video_qa.py`)** | [`shared/tools/video_qa.py`](../../shared/tools/video_qa.py) | Dipakai pada Tahap 4 QA untuk memastikan 0 detik gambar diam, 0 detik sunyi, puncak audio aman (`-1.1 dB`), dan tidak ada glitch/clipping sebelum rilis. |

---

## 3. Inspirasi Estetika & Kurva Gerak

- **VSCode Dark Syntax Highlighting**: Struktur warna sintaks (`keyword`, `operator`, `string`, `function`, `property`, `comment`, `identifier`, `gutter`), indentasi 4 spasi, dan UI popup IntelliSense.
- **Alight Motion Keyframe Overlapping**: Filosofi bahwa kecepatan kamera tidak boleh jatuh ke `V = 0` antar perpindahan — digabung dengan *spring tracking* + *continuous living drift* sehingga `10fps CENTER near_static = 0,00%`.
- **Anamorphic Cinema Optics**: *Phosphor halation* 2 lapis, *per-line Depth of Field* (3 level pre-cached), *anamorphic horizontal flare* pada bokeh orb, dan *native 1:1 film grain* anti-banding.
