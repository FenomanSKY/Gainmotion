<!-- [Modified by Gemini - 2026-12-02] Global English Translation of Production Pitfalls & QA Standards -->
# Remotion Production Pipeline, Pitfalls & Honest QA Standards

Battle-tested engineering notes for rendering code-driven motion graphics cleanly and verifying motion without metric loopholes.

---

## 1. Critical Technical Pitfalls to Avoid

1. **Crossfade Midpoint Black Flash (`Trans` Opacity Bug):**
   - **Root cause:** Multiplying `opacity = inP * (1 - outP)` on both outgoing and incoming scenes leaves both at `0.5` alpha at midpoint, allowing the underlying root background (black/white) to bleed through as a flash.
   - **Mandatory fix:** Keep the outgoing scene **fully opaque** (`const opacity = inP;` — never `inP * (1 - outP)`). Blur and subtly scale the outgoing scene while the incoming scene fades in cleanly on top.
   - **Secondary cause:** Putting an opaque dark `backgroundColor` on the outer wrapper of a sliding incoming scene over a bright scene. Keep the outer wrapper transparent until the card itself fills the viewport.
2. **Headless `<Audio>` `ECONNREFUSED ::1:3000` in Containers/VMs:**
   - Localhost IPv6 media serving inside headless Chromium containers often fails intermittently.
   - **Reliable pattern:** Render silent H.264 first, then mux audio deterministically with FFmpeg:
     ```bash
     ffmpeg -y -i raw_video.mp4 -i audio.mp3 \
       -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest final_output.mp4
     ```
3. **Never Use `<AbsoluteFill style={{inset: -80}}>` for Camera Shake / Overscan:**
   - `<AbsoluteFill>` enforces `width: 100%; height: 100%`, so negative `inset` shifts content off-center to the top-left instead of expanding the canvas symmetrically.
   - **Fix:** Apply `transform: scale(1.06)` + `transformOrigin: '50% 50%'` on an inner wrapper and match the root `backgroundColor`.
4. **Match `--concurrency` to Available CPU Cores:**
   - Exceeding physical/allocated cores causes Remotion CLI to reject or thrash headless browser workers.
5. **Frame-Accurate Audio Waveforms Without `<Audio>`:**
   - Pre-extract a per-frame RMS JSON array via `scripts/qa_and_audio_tools.py audio` (or `shared/tools/extract_audio_features.py`) and import it directly into your renderer.
6. **Cropped Reference Assets & Ghost Text:**
   - Always inspect cropped visual assets at 1:1 scale so leftover caption pixels or edge UI borders never appear as ghost text.

---

## 2. Honest Anti-Cheat QA Standards

Run both visual and quantitative audits before declaring any render complete:

1. **2 fps Contact Sheet (`qa_and_audio_tools.py sheet`):**
   - Compare side-by-side against the reference video's 2 fps contact sheet.
   - Inspect for black frames, edge text clipping, overlapping headers, ghost text, and rhythmic pacing.
2. **Never Compare Mismatched Sampling FPS & Guard Against "Gradient Cheating":**
   - `near_static %` at **`10 fps`** and **`30 fps`** are **NOT comparable** (frame deltas at 10 fps span 3× more motion than at 30 fps). Always evaluate reference vs. rendered video at the **exact same sampling FPS** (`--fps 10` and `--fps 30`).
   - **Metric loophole:** A gently drifting background gradient or small bottom waveform can drive full-frame `near_static` to `0%` even while **the primary subject in the center of the frame sits completely frozen**.
   - **Mandatory safeguard in `qa_and_audio_tools.py metrics`:** Always inspect BOTH `FULL FRAME` AND **`CENTER (50%×50%)`** so stalled focal elements are caught immediately.
