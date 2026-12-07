# [Modified by Gemini - 2026-12-08] Portable Automated QA & Visual Proof Sheet Generator for Gainmotion Skill #12 (scrapbook-voyage-edit)
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

ENGINE_DIR = pathlib.Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from fonts import get_font


def _find_shared_video_qa() -> pathlib.Path | None:
    cand = ENGINE_DIR.parents[2] / "shared" / "tools" / "video_qa.py"
    return cand if cand.is_file() else None


def probe_video(mp4_path: pathlib.Path) -> dict:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(mp4_path),
    ], text=True)
    info = json.loads(out)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    vdur = float(v.get("duration", info["format"]["duration"]))
    adur = float(a.get("duration", info["format"]["duration"]))
    abit = float(a.get("bit_rate", 0)) / 1000.0 if a.get("bit_rate") else 0.0
    return {
        "width": int(v["width"]),
        "height": int(v["height"]),
        "r_frame_rate": v["r_frame_rate"],
        "avg_frame_rate": v["avg_frame_rate"],
        "nb_frames": int(v.get("nb_frames", 0)),
        "pix_fmt": v["pix_fmt"],
        "color_space": v.get("color_space", ""),
        "color_primaries": v.get("color_primaries", ""),
        "color_transfer": v.get("color_transfer", ""),
        "v_duration_s": round(vdur, 4),
        "a_duration_s": round(adur, 4),
        "av_drift_ms": round(abs(vdur - adur) * 1000.0, 2),
        "audio_codec": a.get("codec_name", ""),
        "audio_sr": int(a.get("sample_rate", 0)),
        "audio_channels": int(a.get("channels", 0)),
        "audio_kbps": round(abit, 1),
        "size_mb": round(mp4_path.stat().st_size / (1024 * 1024), 2),
    }


def run_video_qa(mp4_path: pathlib.Path) -> dict:
    vqa = _find_shared_video_qa()
    if vqa is None:
        return {"skipped": True, "reason": "shared/tools/video_qa.py not found in standalone install", "failed": []}
    proc = subprocess.run([sys.executable, str(vqa), str(mp4_path)], capture_output=True, text=True)
    txt = proc.stdout.strip()
    try:
        return json.loads(txt)
    except Exception:
        return {"raw": txt, "stderr": proc.stderr.strip(), "rc": proc.returncode, "failed": ["parse_error"]}


def analyze_motion_and_luma(mp4_path: pathlib.Path) -> dict:
    cap = cv2.VideoCapture(str(mp4_path))
    lumas = []
    dark_lt10 = 0
    white_gt242 = 0
    flows30 = []
    prev30 = None
    prev10_center = None
    ns10_cnt = 0
    ns10_tot = 0

    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % 2 == 0:
            small = cv2.resize(frame, (320, 180), interpolation=cv2.INTER_AREA)
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            m = float(gray.mean())
            lumas.append(m)
            if m < 10.0:
                dark_lt10 += 1
            if m > 242.0:
                white_gt242 += 1
            if prev30 is not None:
                fl = cv2.calcOpticalFlowFarneback(prev30, gray, None, 0.5, 3, 13, 3, 5, 1.2, 0)
                mag = np.hypot(fl[..., 0], fl[..., 1])
                flows30.append(float(np.percentile(mag, 90)))
            prev30 = gray

        if idx % 6 == 0:
            h, w = frame.shape[:2]
            crop = frame[h // 4 : (3 * h) // 4, w // 4 : (3 * w) // 4]
            c_small = cv2.resize(crop, (160, 90), interpolation=cv2.INTER_AREA)
            c_gray = cv2.cvtColor(c_small, cv2.COLOR_BGR2GRAY).astype(np.float32)
            if prev10_center is not None:
                mad = float(np.mean(np.abs(c_gray - prev10_center)))
                ns10_tot += 1
                if mad < 1.0:
                    ns10_cnt += 1
            prev10_center = c_gray
        idx += 1
    cap.release()

    fa = np.asarray(flows30, dtype=np.float32)
    jerk = float(np.mean(np.abs(np.diff(fa)))) if len(fa) > 2 else 0.0
    return {
        "frames_read": idx,
        "mean_luma": round(float(np.mean(lumas)), 2),
        "min_luma": round(float(np.min(lumas)), 2),
        "max_luma": round(float(np.max(lumas)), 2),
        "dark_lt10": int(dark_lt10),
        "white_gt242": int(white_gt242),
        "flow30_p50": round(float(np.percentile(fa, 50)), 3),
        "flow30_p90": round(float(np.percentile(fa, 90)), 3),
        "pct_active_gt0_5": round(float(np.mean(fa > 0.5) * 100.0), 2),
        "mean_jerk_30fps": round(jerk, 3),
        "center_near_static_10fps_pct": round(100.0 * ns10_cnt / max(1, ns10_tot), 2),
    }


def make_proof_sheets(mp4_path: pathlib.Path, out_dir: pathlib.Path, title: str, config_path: pathlib.Path) -> dict:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    stations = cfg.get("stations", [])
    cap = cv2.VideoCapture(str(mp4_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    dur_s = total / max(1.0, fps)

    def grab_at(sec: float) -> Image.Image:
        fi = max(0, min(total - 1, int(round(sec * fps))))
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, bgr = cap.read()
        if not ok:
            return Image.new("RGB", (640, 360), (20, 20, 20))
        return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))

    f_hdr = get_font("sans_bold", 24)
    f_lbl = get_font("mono_bold", 14)

    # 1) 2 fps Contact Sheet (every 0.50 s across the video)
    times_2fps = [round(i * 0.5, 2) for i in range(int(dur_s * 2.0) + 1) if i * 0.5 <= dur_s - 0.02]
    cols2, tw2, th2, pad2, hdr2 = 10, 240, 135, 6, 48
    rows2 = (len(times_2fps) + cols2 - 1) // cols2
    sheet2 = Image.new("RGB", (cols2 * tw2 + (cols2 + 1) * pad2, hdr2 + rows2 * (th2 + pad2) + pad2), (14, 15, 20))
    d2 = ImageDraw.Draw(sheet2)
    d2.text((12, 11), f"{title} — Full 2 FPS Contact Sheet ({dur_s:.2f}s @ {fps:.0f}fps)", font=f_hdr, fill=(246, 246, 250))
    for i, ts in enumerate(times_2fps):
        r, c = divmod(i, cols2)
        x = pad2 + c * (tw2 + pad2)
        y = hdr2 + r * (th2 + pad2)
        sheet2.paste(grab_at(ts).resize((tw2, th2), Image.Resampling.LANCZOS), (x, y))
        d2.rectangle((x, y, x + 64, y + 18), fill=(0, 0, 0))
        d2.text((x + 4, y + 2), f"{ts:05.2f}s", font=get_font("mono_bold", 12), fill=(255, 224, 110))
    p_2fps = out_dir / "qa_sheet_2fps.jpg"
    sheet2.save(p_2fps, quality=88)

    # 2) 10 fps Transition Micro-Strips (3 rows x 10 frames)
    windows = [
        ("Desk -> Cobalt Sky Whip (10.60s - 11.50s)", 10.60),
        ("Sky -> Ocean Sail Dive (16.60s - 17.50s)", 16.60),
        ("Hyper-Whip -> Grand Pull-Out (41.20s - 42.10s)", 41.20),
    ]
    tw, th = 224, 126
    strip = Image.new("RGB", (10 * tw + 11 * 6, 52 + 3 * (th + 30) + 10), (14, 15, 20))
    ds = ImageDraw.Draw(strip)
    ds.text((10, 12), f"{title} — 10 FPS One-Take Transition Strips (Zero-Cut Verification)", font=f_hdr, fill=(245, 245, 250))
    for r, (label, t0) in enumerate(windows):
        y = 52 + r * (th + 30)
        ds.text((10, y + 4), label, font=f_lbl, fill=(110, 225, 255))
        for c in range(10):
            ts = min(dur_s - 0.02, t0 + c * 0.10)
            x = 6 + c * (tw + 6)
            strip.paste(grab_at(ts).resize((tw, th), Image.Resampling.LANCZOS), (x, y + 24))
            ds.rectangle((x, y + 24, x + 64, y + 42), fill=(0, 0, 0))
            ds.text((x + 4, y + 26), f"{ts:05.2f}s", font=get_font("mono_bold", 12), fill=(255, 255, 255))
    p_strip = out_dir / "qa_strip_10fps_transitions.jpg"
    strip.save(p_strip, quality=90)

    # 3) 16-Frame Ending Lyric Legibility Sheet (37.00s -> 44.35s)
    end_times = [
        37.20, 38.00, 38.60, 39.00,
        39.40, 39.90, 40.35, 40.95,
        41.40, 41.80, 42.15, 42.55,
        43.00, 43.45, 43.95, 44.35,
    ]
    ew, eh, epad = 480, 270, 8
    esheet = Image.new("RGB", (4 * ew + 5 * epad, 52 + 4 * (eh + 24) + epad), (14, 15, 20))
    de = ImageDraw.Draw(esheet)
    de.text((12, 12), f"{title} — Camera-Locked Ending Lyrics Proof (37.20s - 44.35s)", font=f_hdr, fill=(246, 246, 250))
    for i, ts in enumerate(end_times):
        r, c = divmod(i, 4)
        x = epad + c * (ew + epad)
        y = 52 + r * (eh + 24)
        esheet.paste(grab_at(min(dur_s - 0.02, ts)).resize((ew, eh), Image.Resampling.LANCZOS), (x, y + 20))
        de.text((x + 4, y + 2), f"t = {ts:05.2f}s", font=f_lbl, fill=(255, 214, 108))
    p_end = out_dir / "qa_ending_37s_to_44p5s.jpg"
    esheet.save(p_end, quality=90)

    cap.release()
    return {
        "sheet_2fps": str(p_2fps),
        "strip_10fps": str(p_strip),
        "ending_proof": str(p_end),
    }


def main():
    ap = argparse.ArgumentParser(description="Gainmotion Skill #12 QA & Proof Sheet Generator")
    ap.add_argument("--video", type=pathlib.Path, required=True)
    ap.add_argument("--out-dir", type=pathlib.Path, required=True)
    ap.add_argument("--title", default="Skill #12 Scrapbook Voyage Edit")
    ap.add_argument("--config", type=pathlib.Path, default=ENGINE_DIR / "songs" / "default_voyage.json")
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    probe = probe_video(args.video)
    vqa = run_video_qa(args.video)
    motion = analyze_motion_and_luma(args.video)
    sheets = make_proof_sheets(args.video, args.out_dir, args.title, args.config)

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    expected_frames = int(cfg.get("project", {}).get("num_frames", 2670))
    vqa_failed = vqa.get("failed", vqa.get("gagal", ["err"])) if isinstance(vqa, dict) else ["err"]

    gates = {
        "even_resolution": probe["width"] > 0 and probe["width"] % 2 == 0 and probe["height"] > 0 and probe["height"] % 2 == 0,
        "fps_60_cfr": probe["r_frame_rate"] == "60/1" and probe["avg_frame_rate"] == "60/1",
        "exact_expected_frames": probe["nb_frames"] == expected_frames,
        "bt709_all3": (
            probe["color_space"] == "bt709"
            and probe["color_primaries"] == "bt709"
            and probe["color_transfer"] == "bt709"
        ),
        "av_drift_lt_20ms": probe["av_drift_ms"] <= 20.0,
        "video_qa_pass": len(vqa_failed) == 0,
        "no_black_frames": motion["dark_lt10"] == 0,
        "no_white_blowout": motion["white_gt242"] == 0,
        "low_near_static": motion["center_near_static_10fps_pct"] <= 5.0,
        "alive_motion": motion["pct_active_gt0_5"] >= 55.0,
    }
    report = {
        "title": args.title,
        "video": args.video.name,
        "all_gates_pass": all(gates.values()),
        "gates": gates,
        "probe": probe,
        "video_qa": vqa,
        "motion": motion,
        "sheets": {k: pathlib.Path(v).name for k, v in sheets.items()},
    }
    out_json = args.out_dir / "qa_metrics.json"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if not report["all_gates_pass"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
