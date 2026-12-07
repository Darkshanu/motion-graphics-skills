---
name: kinetic-typography
description: Design and compile beat-synced kinetic typography sequences, hook-first title reveals, and self-contained 60fps animated SVGs with accessibility fallbacks. Use when creating promo titles, Reels/Shorts captions, hero headlines, or animated SVG text.
---

# Kinetic Typography Skill

Use this skill whenever the user wants punchy, broadcast-grade kinetic text animations for product launches, Reels/Shorts (`9:16`), or hero sections (`16:9`).

## Workflow
1. **Determine rhythm & pacing:**
   - Extract 2–5 short, high-contrast lines (3–5 words max per line).
   - Pick a BPM (`110–140` for high-energy launches, `85–105` for editorial/luxury) and choose a style: `slam-reveal`, `wave-stagger`, `blur-focus`, or `type-wipe`.
2. **Compile deterministic 60fps animated SVG:**
   - Call the `generate_kinetic_typography_svg` MCP tool, or run:
     ```bash
     python cli.py kinetic-svg "ZERO CONFIG." "PURE PHYSICS." "SHIP FASTER." --theme cyber-dark --style slam-reveal --bpm 128 --out title.svg
     ```
3. **Verify motion craft & accessibility:**
   - Ensure the final punchline uses the high-contrast accent color.
   - Preserve `@media (prefers-reduced-motion: reduce)` so static readers still see crisp, readable typography.
