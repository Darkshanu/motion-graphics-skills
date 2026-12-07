---
name: broadcast-export-qa
description: Generate deterministic FFmpeg render commands for 60fps H.264 MP4, transparent WebM VP9 alpha, ProRes 4444 alpha, and palettegen HD GIFs, alongside WCAG motion-safety QA. Use when exporting or optimizing rendered motion assets.
---

# Broadcast Export & Motion QA Skill

Use this skill when converting rendered image sequences or animations into social, web, or broadcast-ready deliverables.

## Workflow
1. **Generate the exact FFmpeg pipeline:**
   - Call `generate_ffmpeg_render_plan` via MCP, or run:
     ```bash
     python cli.py ffmpeg-plan --preset mp4-hq --fps 60 --width 1080 --height 1920
     python cli.py ffmpeg-plan --preset gif-hd --fps 30 --width 800 --height 450
     ```
2. **Choose the right delivery codec:**
   - `mp4-hq`: H.264 `yuv420p` + `+faststart` for X, YouTube Shorts, Instagram Reels, and browsers.
   - `webm-alpha`: Transparent VP9 (`yuva420p`) for web overlays.
   - `prores-alpha`: ProRes 4444 (`yuva444p10le`) for NLE compositing (Premiere/Resolve/Final Cut).
   - `gif-hd`: 2-pass `palettegen` + `paletteuse` with Sierra dithering for crisp GitHub README demos.
3. **Run Motion QA:** Verify `60fps` pacing, no clipped text outside safe margins, and `prefers-reduced-motion` fallbacks on all web exports.
