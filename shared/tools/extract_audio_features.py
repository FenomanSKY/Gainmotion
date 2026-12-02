# [Diubah oleh Gemini - 2026-12-02] Helper generik ekstraksi envelope RMS 60fps & (opsional) word-level timestamps Whisper dari audio lagu apa pun
"""Extract 60fps RMS amplitude envelope and optional faster-whisper word timestamps for any song clip.

Usage:
  python extract_audio_features.py input.wav --out-dir ./song_data --fps 60
  python extract_audio_features.py input.wav --out-dir ./song_data --fps 60 --whisper small --lang en
"""
import argparse
import json
import os
import subprocess
import numpy as np


def extract_rms(audio_path: str, fps: int = 60):
    pcm = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", audio_path,
        "-f", "s16le", "-acodec", "pcm_s16le", "-ac", "1", "-ar", "44100", "-"
    ])
    samples = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    duration = len(samples) / 44100.0
    n_frames = int(round(duration * fps))
    hop = 44100.0 / fps
    rms_vals = []
    for i in range(n_frames):
        a = int(i * hop)
        b = min(len(samples), int((i + 1) * hop))
        seg = samples[a:b]
        rms = float(np.sqrt(np.mean(seg * seg))) if len(seg) > 0 else 0.0
        rms_vals.append(rms)
    mx = max(rms_vals) or 1.0
    rms_norm = [round(v / mx, 4) for v in rms_vals]
    return {"fps": fps, "duration": round(duration, 4), "frames": n_frames, "rms_norm": rms_norm}


def extract_words(audio_path: str, model_size: str = "small", lang: str = "en", prompt: str = ""):
    from faster_whisper import WhisperModel

    pcm = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", audio_path,
        "-f", "s16le", "-acodec", "pcm_s16le", "-ac", "1", "-ar", "16000", "-"
    ])
    audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        audio,
        language=lang,
        word_timestamps=True,
        initial_prompt=prompt or None,
        vad_filter=False,
    )
    words = []
    for seg in segments:
        for w in seg.words or []:
            words.append({
                "word": w.word.strip(),
                "start": round(float(w.start), 3),
                "end": round(float(w.end), 3),
                "prob": round(float(w.probability), 3),
            })
    return words


def main():
    parser = argparse.ArgumentParser(description="Extract RMS envelope and optional word timestamps")
    parser.add_argument("audio", help="Input audio/video file (wav, mp3, m4a, mp4)")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--fps", type=int, default=60, help="Target video FPS (default: 60)")
    parser.add_argument("--whisper", default=None, help="Optional faster-whisper model size (tiny/base/small/medium)")
    parser.add_argument("--lang", default="en", help="Language code for Whisper (default: en)")
    parser.add_argument("--prompt", default="", help="Optional lyrics hint for Whisper alignment")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.audio))[0]

    rms_data = extract_rms(args.audio, fps=args.fps)
    rms_out = os.path.join(args.out_dir, f"{stem}_rms_{args.fps}fps.json")
    with open(rms_out, "w", encoding="utf-8") as f:
        json.dump(rms_data, f)
    print(f"Saved RMS envelope: {rms_out} ({rms_data['frames']} frames, {rms_data['duration']}s)")

    if args.whisper:
        words = extract_words(args.audio, model_size=args.whisper, lang=args.lang, prompt=args.prompt)
        w_out = os.path.join(args.out_dir, f"{stem}_words.json")
        with open(w_out, "w", encoding="utf-8") as f:
            json.dump({"words": words}, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(words)} words: {w_out}")


if __name__ == "__main__":
    main()
