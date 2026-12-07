# Example Motion Workflows

Runnable end-to-end pipelines and agent prompt recipes for `motion-graphics-skills`.

## 1. Full Launch Reel Compiler (Python)

Generates an RK4 spring easing spec, Bodymovin `v5.9.0` Lottie JSON, 60fps Kinetic Typography SVG, WebGL2 GLSL shader backdrop, BPM-snapped storyboard, and FFmpeg broadcast render command:

```bash
python examples/build_launch_reel.py --out-dir out/launch_reel
```

Or inspect JSON summary without writing files:

```bash
python examples/build_launch_reel.py --summary-only
```

## 2. MCP Stdio Handshake & 7-Tool Smoke Test

```bash
python examples/mcp_stdio_smoke.py
```

## 3. Agent Prompt Recipes (Claude Code / Cursor / Gemini CLI / Antigravity)

- **Product Launch Reel (`9:16`):**
  > "Build a 128 BPM 9:16 launch storyboard for 'AI Motion Engine', generate a cyber-dark slam-reveal kinetic SVG title, and solve an energetic spring curve with ~12% overshoot."
- **Lottie UI Micro-Interaction:**
  > "Compile a 60fps `loading-orbit` Lottie JSON in `#6366f1` and `#22d3ee` and give me the FFmpeg command to convert rendered frames into an HD GitHub README GIF."
- **WebGL2 Backdrop:**
  > "Create an `aurora-mesh` GLSL ES 3.00 fragment shader + standalone HTML preview with `prefers-reduced-motion` support."
