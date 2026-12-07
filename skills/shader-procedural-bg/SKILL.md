---
name: shader-procedural-bg
description: Generate GLSL ES 3.00 fragment shaders and zero-dependency WebGL2 HTML5 backdrop previews (aurora-mesh, cyber-grid, liquid-chrome, noir-grain). Use for luxury animated backgrounds and generative visuals.
---

# Procedural Shader Backdrop Skill

Use this skill when creating GPU-accelerated motion backdrops for hero sections, product demos, or video compositing.

## Workflow
1. **Select a shader preset:**
   - `aurora-mesh` — Domain-warped organic aurora ribbons
   - `cyber-grid` — Perspective synthwave horizon grid with bloom
   - `liquid-chrome` — Iridescent specular fluid waves
   - `noir-grain` — Studio radial spotlight with animated film grain
2. **Compile GLSL ES 3.00 + WebGL2 preview:**
   - Call `compile_shader_backdrop` via MCP, or run:
     ```bash
     python cli.py shader --preset aurora-mesh --primary "#6366f1" --secondary "#ec4899" --html-out backdrop.html
     ```
3. **Respect motion safety:** Always preserve the built-in `prefers-reduced-motion: reduce` freeze on frame `0` when embedding in web apps.
