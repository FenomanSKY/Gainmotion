# Pemeriksaan wajib sebelum video dikirim ke user, semua channel (lihat AGENTS.md root). Python biasa, butuh numpy + ffmpeg.
#   python video_qa.py <video.mp4> [--long]   (--long: pakai batas long walau klip < 70 s, mis. klip uji long)
# Angka ini membantu menilai sunyi, ribut, dan bagian yang diam; ia tidak menggantikan melihat gambarnya. Audio tidak bisa didengar agent, jadi katakan itu ke user.
import json, subprocess, sys
import numpy as np

V = sys.argv[1]
SR, FPS, GW, GH = 22050, 6, 160, 90

def run(args): return subprocess.run(args, capture_output=True).stdout
a = np.frombuffer(run(['ffmpeg', '-v', 'error', '-i', V, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-']), dtype=np.int16).astype(np.float64) / 32768
hop = SR // 20
rms = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
db = 20 * np.log10(np.maximum(rms, 1e-6))
def longest(mask, dt):
    best = cur = 0; at = 0
    for i, m in enumerate(mask):
        cur = cur + 1 if m else 0
        if cur > best: best, at = cur, i - cur + 1
    return round(best * dt, 2), round(at * dt, 2)
silence, silence_at = longest(db < -45, .05)
speech = db[db > np.percentile(db, 70)]

g = np.frombuffer(run(['ffmpeg', '-v', 'error', '-i', V, '-vf', f'fps={FPS},scale={GW}:{GH},format=gray', '-f', 'rawvideo', '-']), dtype=np.uint8)
g = g[:len(g) // (GW * GH) * GW * GH].reshape(-1, GH, GW).astype(np.float32)
d = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))
still, still_at = longest(d < .25, 1 / FPS)
cuts = np.where(d > 12)[0]
edges = np.concatenate(([0], cuts, [len(d)]))
shot = np.diff(edges) / FPS
i = int(np.argmax(shot))

short = g.shape[0] / FPS < 70 and '--long' not in sys.argv
R = {
 'durasi_s': round(len(a) / SR, 1),
 'puncak_dB': round(float(20 * np.log10(np.abs(a).max() or 1e-6)), 1),
 'rata2_dB': round(float(20 * np.log10(np.sqrt(np.mean(a ** 2)) or 1e-6)), 1),
 'bagian_keras_dB': round(float(np.mean(speech)), 1),
 'sunyi_terpanjang_s': silence, 'sunyi_mulai_s': silence_at,
 'porsi_sunyi_pct': round(float((db < -45).mean() * 100), 1),
 'gambar_diam_terpanjang_s': still, 'diam_mulai_s': still_at,
 'jumlah_potongan': int(len(cuts)), 'shot_terpanjang_s': round(float(shot[i]), 1), 'shot_mulai_s': round(float(edges[i] / FPS), 1),
}
L = {'sunyi_terpanjang_s': 1.0, 'gambar_diam_terpanjang_s': 2.0 if short else 3.0, 'shot_terpanjang_s': 12 if short else 25}
fails = [k for k, v in L.items() if R[k] > v]
if R['puncak_dB'] > -.5: fails.append('puncak_dB')
if R['porsi_sunyi_pct'] > 3: fails.append('porsi_sunyi_pct')
R['batas'] = L; R['gagal'] = fails
print(json.dumps(R, ensure_ascii=False, indent=1))
