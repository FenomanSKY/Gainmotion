# [Modified by Gemini - 2026-12-05] Gainmotion Skill #09 (editorial-loop-lyric) — Portable QA Telemetry, Contact Sheets, Hero Grid & 6-Worlds Proof Builder
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_ROOT = str(Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from auto_theme import CONCEPT_WORLDS
from gl_core import GLRenderer
from scenes import EditorialSceneEngine


def _find_video_qa_script() -> Optional[Path]:
    """Locate Gainmotion's shared/tools/video_qa.py relative to this module."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "shared" / "tools" / "video_qa.py"
        if cand.exists():
            return cand
    return None


def _label_font(size: int = 16) -> ImageFont.FreeTypeFont:
    candidates = [
        # Windows
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        # macOS
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                continue
    return ImageFont.load_default()


def probe_video(video_path: Path) -> Dict[str, Any]:
    cmd = ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video_path)]
    out = subprocess.check_output(cmd, text=True, encoding="utf-8")
    data = json.loads(out)
    vstream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    astream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    v_dur = float(vstream.get("duration") or data.get("format", {}).get("duration") or 0.0)
    a_dur = float(astream.get("duration") or v_dur)
    drift_ms = round(abs(v_dur - a_dur) * 1000.0, 2)
    return {
        "width": int(vstream.get("width", 0)),
        "height": int(vstream.get("height", 0)),
        "r_frame_rate": vstream.get("r_frame_rate", ""),
        "avg_frame_rate": vstream.get("avg_frame_rate", ""),
        "pix_fmt": vstream.get("pix_fmt", ""),
        "color_space": vstream.get("color_space", ""),
        "color_primaries": vstream.get("color_primaries", ""),
        "color_transfer": vstream.get("color_transfer", ""),
        "video_codec": vstream.get("codec_name", ""),
        "video_duration_s": round(v_dur, 4),
        "audio_codec": astream.get("codec_name", ""),
        "audio_sample_rate": int(astream.get("sample_rate", 0) or 0),
        "audio_channels": int(astream.get("channels", 0) or 0),
        "audio_bit_rate": int(astream.get("bit_rate", 0) or 0),
        "audio_duration_s": round(a_dur, 4),
        "av_drift_ms": drift_ms,
        "file_size_mb": round(video_path.stat().st_size / (1024 * 1024), 2),
    }


def run_video_qa(video_path: Path) -> Dict[str, Any]:
    script = _find_video_qa_script()
    if script is None:
        return {"error": "shared/tools/video_qa.py not found", "failed": ["missing_video_qa"]}
    out = subprocess.check_output(
        [sys.executable, "-I", "-B", "-X", "utf8", str(script), str(video_path)],
        text=True,
        encoding="utf-8",
    )
    return json.loads(out)


def compute_30fps_telemetry(video_path: Path) -> Dict[str, Any]:
    w, h = 320, 240
    cx0, cx1 = w // 4, 3 * w // 4
    cy0, cy1 = h // 4, 3 * h // 4

    cmd = [
        "ffmpeg", "-v", "error",
        "-i", str(video_path),
        "-vf", f"fps=30,scale={w}:{h}:flags=area",
        "-f", "rawvideo", "-pix_fmt", "gray", "-",
    ]
    raw = subprocess.check_output(cmd)
    n_frames = len(raw) // (w * h)
    frames = np.frombuffer(raw[: n_frames * w * h], dtype=np.uint8).reshape(n_frames, h, w)

    lumas: List[float] = []
    dark_lt10 = 0
    white_gt242 = 0
    flow_p90_list: List[float] = []
    diff_full_list: List[float] = []
    diff_ctr_list: List[float] = []
    diff10_full: List[float] = []
    diff10_ctr: List[float] = []

    prev_u8 = None
    prev_f = None
    prev_ctr = None
    prev10_f = None
    prev10_ctr = None

    for fi in range(n_frames):
        u8 = frames[fi]
        gf = u8.astype(np.float32)
        ctr = gf[cy0:cy1, cx0:cx1]
        ml = float(gf.mean())
        lumas.append(ml)
        if ml < 10.0:
            dark_lt10 += 1
        if ml > 242.0:
            white_gt242 += 1

        if prev_f is not None:
            diff_full_list.append(float(np.abs(gf - prev_f).mean()))
            diff_ctr_list.append(float(np.abs(ctr - prev_ctr).mean()))
            flow = cv2.calcOpticalFlowFarneback(prev_u8, u8, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            mag = np.sqrt(flow[:, :, 0] ** 2 + flow[:, :, 1] ** 2)
            flow_p90_list.append(float(np.percentile(mag, 90)))

        if fi % 3 == 0:
            if prev10_f is not None:
                diff10_full.append(float(np.abs(gf - prev10_f).mean()))
                diff10_ctr.append(float(np.abs(ctr - prev10_ctr).mean()))
            prev10_f = gf
            prev10_ctr = ctr

        prev_u8 = u8
        prev_f = gf
        prev_ctr = ctr

    af = np.asarray(flow_p90_list, dtype=np.float64)
    df = np.asarray(diff_full_list, dtype=np.float64)
    dc = np.asarray(diff_ctr_list, dtype=np.float64)
    lu = np.asarray(lumas, dtype=np.float64)
    d10f = np.asarray(diff10_full, dtype=np.float64)
    d10c = np.asarray(diff10_ctr, dtype=np.float64)

    per_sec = []
    n_sec = math.ceil(n_frames / 30)
    for sec in range(n_sec):
        i0, i1 = sec * 30, min(n_frames, (sec + 1) * 30)
        sl_lu = lumas[i0:i1]
        sl_fl = flow_p90_list[max(0, i0 - 1):max(0, i1 - 1)]
        sl_df = diff_full_list[max(0, i0 - 1):max(0, i1 - 1)]
        if not sl_lu:
            continue
        per_sec.append({
            "sec": sec,
            "t_range": f"{sec:02d}-{sec+1:02d}s",
            "mean_luma": round(float(np.mean(sl_lu)), 1),
            "max_luma": round(float(np.max(sl_lu)), 1),
            "flow_p50": round(float(np.median(sl_fl)), 2) if sl_fl else 0.0,
            "pct_slow_flow": round(float(np.mean(np.array(sl_fl) < 1.5) * 100.0), 1) if sl_fl else 0.0,
            "diff_max": round(float(np.max(sl_df)), 2) if sl_df else 0.0,
        })

    return {
        "frames_30fps": n_frames,
        "mean_luma": round(float(lu.mean()), 2) if len(lu) else 0.0,
        "min_luma": round(float(lu.min()), 2) if len(lu) else 0.0,
        "max_luma": round(float(lu.max()), 2) if len(lu) else 0.0,
        "dark_lt10": dark_lt10,
        "white_gt242": white_gt242,
        "pct_slow_flow_lt_1_5": round(float((af < 1.5).mean() * 100.0), 2) if len(af) else 0.0,
        "pct_slow_diff_lt_3_0": round(float((df < 3.0).mean() * 100.0), 2) if len(df) else 0.0,
        "flow_p10": round(float(np.percentile(af, 10)), 3) if len(af) else 0.0,
        "flow_p25": round(float(np.percentile(af, 25)), 3) if len(af) else 0.0,
        "flow_p50": round(float(np.percentile(af, 50)), 3) if len(af) else 0.0,
        "flow_p90": round(float(np.percentile(af, 90)), 3) if len(af) else 0.0,
        "diff_mean": round(float(df.mean()), 3) if len(df) else 0.0,
        "diff_cv": round(float(df.std() / max(df.mean(), 1e-6)), 3) if len(df) else 0.0,
        "mean_jerk30_full": round(float(np.abs(np.diff(df)).mean()), 3) if len(df) > 1 else 0.0,
        "mean_jerk30_ctr": round(float(np.abs(np.diff(dc)).mean()), 3) if len(dc) > 1 else 0.0,
        "pct_10fps_near_static_full_lt_0_15": round(float((d10f < 0.15).mean() * 100.0), 2) if len(d10f) else 0.0,
        "pct_10fps_near_static_ctr_lt_0_15": round(float((d10c < 0.15).mean() * 100.0), 2) if len(d10c) else 0.0,
        "per_second": per_sec,
    }


def _extract_video_frames_at_times(video_path: Path, times: List[float], tw: int, th: int) -> List[Image.Image]:
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    imgs: List[Image.Image] = []
    for ts in times:
        idx = min(max(0, total - 1), max(0, int(round(ts * fps))))
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, bgr = cap.read()
        if not ok or bgr is None:
            imgs.append(Image.new("RGB", (tw, th), (20, 0, 20)))
        else:
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            imgs.append(Image.fromarray(rgb).resize((tw, th), Image.Resampling.LANCZOS))
    cap.release()
    return imgs


def build_2fps_contact_sheet(
    video_path: Path,
    out_jpg: Path,
    title: str = "Gainmotion Skill #09 - 2 fps QA Contact Sheet",
) -> Path:
    info = probe_video(video_path)
    dur = float(info["video_duration_s"])
    times = [round(i * 0.5, 2) for i in range(int(dur * 2) + 1) if i * 0.5 <= dur - 0.02]
    tw, th = 280, 210
    imgs = _extract_video_frames_at_times(video_path, times, tw, th)
    cols = 6
    rows = math.ceil(len(imgs) / cols)
    font = _label_font(15)
    canvas = Image.new("RGB", (cols * tw + 12, 38 + rows * (th + 22) + 12), (12, 12, 16))
    dr = ImageDraw.Draw(canvas)
    dr.text((12, 10), f"{title} ({len(imgs)} frames, dur={dur:.2f}s)", fill=(255, 235, 140), font=font)
    for k, (ts, im) in enumerate(zip(times, imgs)):
        r, c = divmod(k, cols)
        x = 6 + c * tw
        y = 38 + r * (th + 22)
        canvas.paste(im, (x, y + 20))
        dr.rectangle([x, y, x + tw - 2, y + 19], fill=(26, 26, 34))
        dr.text((x + 6, y + 2), f"t={ts:05.2f}s", fill=(235, 245, 255), font=font)
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=88)
    return out_jpg


def build_10fps_micro_strip(
    video_path: Path,
    out_jpg: Path,
    t_start: float,
    t_end: float,
    title: str,
) -> Path:
    """Build a 10 fps transition inspection contact strip (pure ASCII labels)."""
    times = [round(t_start + i * 0.10, 2) for i in range(int(round((t_end - t_start) * 10)) + 1)]
    tw, th = 240, 180
    imgs = _extract_video_frames_at_times(video_path, times, tw, th)
    cols = 7
    rows = math.ceil(len(imgs) / cols)
    font = _label_font(14)
    canvas = Image.new("RGB", (cols * tw + 12, 38 + rows * (th + 22) + 12), (12, 12, 16))
    dr = ImageDraw.Draw(canvas)
    dr.text(
        (12, 10),
        f"{title} | 10 fps strip ({t_start:05.2f}s - {t_end:05.2f}s, {len(imgs)} frames)",
        fill=(255, 232, 140),
        font=font,
    )
    for k, (ts, im) in enumerate(zip(times, imgs)):
        r, c = divmod(k, cols)
        x = 6 + c * tw
        y = 38 + r * (th + 22)
        canvas.paste(im, (x, y + 20))
        dr.rectangle([x, y, x + tw - 2, y + 19], fill=(26, 26, 34))
        dr.text((x + 6, y + 2), f"t={ts:05.2f}s", fill=(235, 245, 255), font=font)
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=90)
    return out_jpg


def build_preview_hero_grid(
    video_path: Path,
    out_jpg: Path,
    shots: List[Tuple[float, str]],
    title: str = "Gainmotion Skill #09 - editorial-loop-lyric (Auto-Theme 7-Act Showcase)",
) -> Path:
    """Build an 8-panel (4x2) README preview hero grid with pure ASCII labels."""
    tw, th = 420, 315
    times = [t for t, _ in shots]
    imgs = _extract_video_frames_at_times(video_path, times, tw, th)
    cols = 4
    rows = math.ceil(len(imgs) / cols)
    font_h = _label_font(19)
    font_s = _label_font(14)
    pad = 10
    canvas = Image.new("RGB", (cols * (tw + pad) + pad, 52 + rows * (th + 26 + pad) + pad), (10, 10, 14))
    dr = ImageDraw.Draw(canvas)
    dr.text((14, 14), title, fill=(255, 234, 150), font=font_h)
    for k, ((ts, lbl), im) in enumerate(zip(shots, imgs)):
        r, c = divmod(k, cols)
        x = pad + c * (tw + pad)
        y = 52 + r * (th + 26 + pad)
        dr.rectangle([x, y, x + tw, y + 24], fill=(24, 24, 34))
        dr.text((x + 8, y + 4), f"{lbl}  (t={ts:05.2f}s)", fill=(235, 245, 255), font=font_s)
        canvas.paste(im, (x, y + 25))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=92)
    return out_jpg


def build_6_concept_worlds_showcase(out_jpg: Path) -> Path:
    """
    Render a visual proof sheet of ALL 6 auto-theme code-only concept worlds:
    Row = Concept World (1..6) | Col 1 = Act 3A Corridor | Col 2 = Act 3B Portal & Emblem | Col 3 = Act 6 3D Vortex Props.
    """
    sample_lyrics = {
        "golden_romance_youth": ("18", "the", "Playground", "loved you since", "Eighteen", "1 8"),
        "haunted_noir_winter": ("Christmas", "the", "Halls", "of your", "Haunted", "Home"),
        "celestial_midnight_dream": ("Starlight", "through", "Midnight", "across the", "Galaxy", "Sky"),
        "nostalgic_analog_memory": ("Cassette", "on", "Rewind", "our golden", "Memory", "Tape"),
        "heartbreak_crimson_rain": ("Goodbye", "in the", "Rain", "falling", "Broken", "Apart"),
        "neon_cyber_pulse": ("Electric", "the", "Highway", "chasing", "Neon", "Pulse"),
    }
    tw, th = 360, 270
    font_h = _label_font(15)
    font_s = _label_font(12)

    worlds = list(CONCEPT_WORLDS.keys())
    canvas = Image.new("RGB", (tw * 3 + 32, 50 + len(worlds) * (th + 34) + 16), (10, 10, 14))
    dr = ImageDraw.Draw(canvas)
    dr.text(
        (16, 14),
        "Skill #09 - 6 Auto-Theme Code-Only Concept Worlds (Zero AI Images) | Col 1: Corridor | Col 2: Portal | Col 3: 3D Props",
        fill=(255, 232, 130),
        font=font_h,
    )

    renderer = GLRenderer(width=720, height=540)
    try:
        for row_i, wid in enumerate(worlds):
            title, cs, cser, ps, ptop, pbot = sample_lyrics[wid]
            spec = CONCEPT_WORLDS[wid]
            kw_hint = " ".join(spec["keywords"][:4])
            manifest = {
                "title": title,
                "mood_hint": kw_hint,
                "theme_mode": "auto",
                "width": 720,
                "height": 540,
                "fps": 60,
                "duration_s": 6.0,
                "acts": [
                    {"id": "a1", "type": "orbital_opener", "start": 0.0, "end": 0.5, "headline": title.upper(), "subline": kw_hint},
                    {"id": "a2", "type": "serif_card_flip", "start": 0.5, "end": 1.0, "script_lead": "my", "serif_main": title, "serif_accent": "now", "card_flip_word": "go", "bars_word": "into"},
                    {
                        "id": "a3",
                        "type": "corridor_portal",
                        "start": 1.0,
                        "end": 3.5,
                        "corridor_start": 1.0,
                        "corridor_end": 2.2,
                        "corridor_script": cs,
                        "corridor_serif": cser,
                        "portal_start": 2.2,
                        "portal_end": 3.3,
                        "portal_script": ps,
                        "portal_serif_top": ptop,
                        "portal_serif_bottom": pbot,
                        "shutter_start": 3.3,
                        "shutter_close": 3.45,
                        "breath_end": 3.5,
                    },
                    {"id": "a4", "type": "stacked_monument", "start": 3.5, "end": 4.0, "lines": [{"text": title.upper(), "start": 3.5, "end": 3.9}], "reveal_word": "now"},
                    {"id": "a5", "type": "ribbon_calligraphy", "start": 4.0, "end": 4.5, "upper_script": kw_hint, "lower_script": title, "hero_script": title},
                    {"id": "a6", "type": "vortex_3d_props", "start": 4.5, "end": 5.8, "prop_count": 32, "zoom_pulses": [5.0], "subtitles": [{"text": spec["label"].lower(), "start": 4.5, "end": 5.7}]},
                    {"id": "a7", "type": "loop_outro", "start": 5.8, "end": 6.0},
                ],
            }
            eng = EditorialSceneEngine(renderer, manifest)
            y0 = 50 + row_i * (th + 34)
            rep = eng.theme_report
            hdr_txt = (
                f"[{row_i+1}] {spec['label']} | world={rep['detected_concept_world']} | "
                f"corridor={rep['selected_corridor_style']} | emblem={rep['selected_portal_emblem']} | "
                f"prop={rep['selected_vortex_prop_style']}"
            )
            dr.rectangle([12, y0, tw * 3 + 20, y0 + 24], fill=(24, 24, 34))
            dr.text((18, y0 + 4), hdr_txt, fill=(225, 242, 255), font=font_s)

            for col_i, ts in enumerate([1.65, 2.75, 5.15]):
                pp = eng.get_post_params(ts)
                renderer.begin_accum()
                renderer.begin_subsample(pp.bg_rgb)
                eng.render_subsample(ts)
                renderer.end_subsample_into_accum(1.0)
                rgb = renderer.finish_post_and_read_rgb(
                    t=ts,
                    bg_void=eng.c_bg_void,
                    bloom_strength=pp.bloom_strength,
                    bloom_thresh=pp.bloom_thresh,
                    atmo_strength=pp.atmo_strength,
                    atmo_color=pp.atmo_color,
                    atmo_vel=pp.atmo_vel,
                    shutter_open=pp.shutter_open,
                    shutter_angle_deg=pp.shutter_angle_deg,
                    burn_amt=pp.burn_amt,
                    burn_peak_white=pp.burn_peak_white,
                    burn_mid=eng.c_burn_mid,
                    burn_hot=eng.c_burn_hot,
                    vig_strength=pp.vig_strength,
                    vig_edge_dark=pp.vig_edge_dark,
                    grain_amt=0.005,
                )
                im = Image.frombytes("RGB", (720, 540), rgb).resize((tw, th), Image.Resampling.LANCZOS)
                canvas.paste(im, (12 + col_i * (tw + 4), y0 + 28))
    finally:
        renderer.release()

    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=90)
    return out_jpg


def audit_video_full(video_path: Path) -> Dict[str, Any]:
    ffp = probe_video(video_path)
    vqa = run_video_qa(video_path)
    tel = compute_30fps_telemetry(video_path)
    vqa_failed = vqa.get("failed", ["err"])
    gates = {
        "resolution_1440x1080": (ffp["width"] == 1440 and ffp["height"] == 1080),
        "fps_60_1": (ffp["r_frame_rate"] == "60/1"),
        "pix_fmt_yuv420p": (ffp["pix_fmt"] == "yuv420p"),
        "bt709_full": (
            ffp["color_space"] == "bt709"
            and ffp["color_primaries"] == "bt709"
            and ffp["color_transfer"] == "bt709"
        ),
        "aac_44100_stereo": (
            ffp["audio_codec"] == "aac"
            and ffp["audio_sample_rate"] == 44100
            and ffp["audio_channels"] == 2
        ),
        "av_drift_le_15ms": (ffp["av_drift_ms"] <= 15.0),
        "video_qa_clean": (len(vqa_failed) == 0),
        "jerk30_le_2_2": (tel["mean_jerk30_full"] <= 2.2),
        "near_static10_le_6pct": (tel["pct_10fps_near_static_full_lt_0_15"] <= 6.0),
        "slow_flow_le_38pct": (tel["pct_slow_flow_lt_1_5"] <= 38.0),
    }
    return {
        "video_file": video_path.name,
        "ffprobe": ffp,
        "video_qa": vqa,
        "telemetry_30fps": tel,
        "gates": gates,
        "all_gates_pass": all(gates.values()),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Gainmotion Skill #09 (editorial-loop-lyric) QA Tools")
    ap.add_argument("--video", type=Path, default=None, help="Rendered MP4 to audit")
    ap.add_argument("--out-json", type=Path, default=None, help="Output path for QA JSON metrics")
    ap.add_argument("--sheet-2fps", type=Path, default=None, help="Output path for 2 fps contact sheet JPG")
    ap.add_argument("--strips-dir", type=Path, default=None, help="Directory for 10 fps transition micro-strips")
    ap.add_argument("--hero-out", type=Path, default=None, help="Output path for 8-panel preview_hero.jpg")
    ap.add_argument("--showcase-6worlds", type=Path, default=None, help="Output path for 6-Concept Worlds proof JPG")
    args = ap.parse_args()

    if args.showcase_6worlds is not None:
        out_p = build_6_concept_worlds_showcase(args.showcase_6worlds)
        print(json.dumps({"showcase_6worlds": str(out_p)}, indent=2))
        if args.video is None:
            return

    if args.video is None:
        ap.error("--video or --showcase-6worlds is required")

    res = audit_video_full(args.video)
    dur = float(res["ffprobe"]["video_duration_s"])

    if args.sheet_2fps is not None:
        sh = build_2fps_contact_sheet(args.video, args.sheet_2fps)
        res["sheet_2fps"] = sh.name

    if args.strips_dir is not None:
        args.strips_dir.mkdir(parents=True, exist_ok=True)
        # Transition strips scale automatically for 45s or 30s edits
        if dur >= 40.0:
            strip_specs = [
                ("qa_strip_10fps_cardflip.jpg", 7.60, 10.30, "Act 2 Card Flip -> Flying Bars"),
                ("qa_strip_10fps_corridor_portal.jpg", 12.60, 15.30, "Act 3 Corridor -> Sunburst Pavilion"),
                ("qa_strip_10fps_ribbons_vortex.jpg", 33.70, 36.40, "Act 5 Snap Zoom-Out -> Act 6 3D Vortex"),
            ]
        else:
            strip_specs = [
                ("qa_strip_10fps_cardflip.jpg", 4.10, 5.50, "Act 2 Card Flip -> Flying Bars"),
                ("qa_strip_10fps_corridor_portal.jpg", 5.80, 7.60, "Act 3 Corridor -> Portal"),
                ("qa_strip_10fps_ribbons_vortex.jpg", 19.00, 21.70, "Act 5 Snap Zoom-Out -> Act 6 3D Vortex"),
            ]
        strips_made: List[str] = []
        for fname, t0, t1, lbl in strip_specs:
            p = build_10fps_micro_strip(
                args.video,
                args.strips_dir / fname,
                max(0.0, min(dur - 0.5, t0)),
                max(0.2, min(dur - 0.05, t1)),
                lbl,
            )
            strips_made.append(p.name)
        res["strips_10fps"] = strips_made

    if args.hero_out is not None:
        if dur >= 40.0:
            hero_shots = [
                (4.00, "Act 1 - Orbital Opener"),
                (7.60, "Act 2A - Editorial Serif"),
                (9.00, "Act 2C - Light Card Flip"),
                (12.20, "Act 3A - Playground Arches"),
                (16.00, "Act 3B - Sunburst Pavilion"),
                (25.00, "Act 4 - Stacked Monument"),
                (33.30, "Act 5 - 3D Woven Ribbons"),
                (36.80, "Act 6 - 3D Love Letter Vortex"),
            ]
        else:
            hero_shots = [
                (2.00, "Act 1 - Orbital Opener"),
                (4.10, "Act 2A - Editorial Serif"),
                (4.75, "Act 2C - Light Card Flip"),
                (5.80, "Act 3A - Architectural Corridor"),
                (7.30, "Act 3B - Portal & Emblem"),
                (10.90, "Act 4 - Stacked Monument"),
                (18.50, "Act 5 - 3D Woven Ribbons"),
                (25.20, "Act 6 - 3D Procedural Vortex"),
            ]
        hero_p = build_preview_hero_grid(args.video, args.hero_out, hero_shots)
        res["preview_hero"] = hero_p.name

    if args.out_json is not None:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(res, indent=2), encoding="utf-8")

    summary = {
        "ffprobe": res["ffprobe"],
        "video_qa_failed": res["video_qa"].get("failed"),
        "video_qa_still_s": res["video_qa"].get("longest_still_s"),
        "video_qa_shot_s": res["video_qa"].get("longest_shot_s"),
        "telemetry": {k: v for k, v in res["telemetry_30fps"].items() if k != "per_second"},
        "gates": res["gates"],
        "all_gates_pass": res["all_gates_pass"],
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
