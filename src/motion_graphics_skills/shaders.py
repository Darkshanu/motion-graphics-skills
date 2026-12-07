"""Procedural GLSL fragment shader & standalone WebGL2 HTML backdrop compiler."""

import html
from typing import Any, Dict, Tuple

from .lottie_gen import hex_to_lottie_rgba

SHADER_PRESETS = ("aurora-mesh", "cyber-grid", "liquid-chrome", "noir-grain")

VERTEX_SHADER_300 = """#version 300 es
in vec2 a_pos;
out vec2 v_uv;
void main() {
  v_uv = a_pos * 0.5 + 0.5;
  gl_Position = vec4(a_pos, 0.0, 1.0);
}"""


def _rgb_vec3(hex_color: str) -> Tuple[float, float, float]:
    rgba = hex_to_lottie_rgba(hex_color)
    return rgba[0], rgba[1], rgba[2]


def compile_shader_backdrop(
    preset: str = "aurora-mesh",
    primary_hex: str = "#6366f1",
    secondary_hex: str = "#ec4899",
    bg_hex: str = "#050816",
    speed: float = 1.0,
    include_html: bool = True,
) -> Dict[str, Any]:
    """Generate a GLSL ES 3.00 fragment shader and optional WebGL2 preview HTML."""
    if preset not in SHADER_PRESETS:
        raise ValueError(f"Unsupported shader preset '{preset}'. Supported: {', '.join(SHADER_PRESETS)}")
    if speed < 0:
        raise ValueError("speed must be >= 0.")

    p = _rgb_vec3(primary_hex)
    s = _rgb_vec3(secondary_hex)
    b = _rgb_vec3(bg_hex)

    header = f"""#version 300 es
precision highp float;
in vec2 v_uv;
out vec4 fragColor;
uniform float u_time;
uniform vec2 u_resolution;
const vec3 C_PRIMARY = vec3({p[0]}, {p[1]}, {p[2]});
const vec3 C_SECONDARY = vec3({s[0]}, {s[1]}, {s[2]});
const vec3 C_BG = vec3({b[0]}, {b[1]}, {b[2]});
const float SPEED = {round(float(speed), 4):.4f};
"""

    bodies = {
        "aurora-mesh": """float wave(vec2 uv, float freq, float phase) {
  return sin(uv.x * freq + u_time * SPEED + phase) * 0.5 + 0.5;
}
void main() {
  vec2 uv = v_uv;
  float a = wave(uv + vec2(0.0, uv.y * 1.4), 4.2, 0.0);
  float b = wave(uv.yx + vec2(uv.x * 1.1, 0.0), 5.5, 2.1);
  float ribbon = smoothstep(0.15, 0.92, a * b);
  vec3 col = mix(C_BG, mix(C_PRIMARY, C_SECONDARY, uv.x), ribbon * 0.85);
  fragColor = vec4(col, 1.0);
}""",
        "cyber-grid": """void main() {
  vec2 uv = (v_uv - 0.5) * 2.0;
  uv.x *= u_resolution.x / max(1.0, u_resolution.y);
  float horizon = abs(uv.y) + 0.12;
  vec2 p = vec2(uv.x / horizon, 1.0 / horizon + u_time * SPEED * 1.6);
  vec2 grid = abs(fract(p - 0.5) - 0.5) / fwidth(p);
  float line = 1.0 - min(min(grid.x, grid.y), 1.0);
  float glow = smoothstep(0.0, 0.8, 0.22 / horizon);
  vec3 col = C_BG + C_PRIMARY * line * glow + C_SECONDARY * glow * 0.25;
  fragColor = vec4(col, 1.0);
}""",
        "liquid-chrome": """void main() {
  vec2 uv = v_uv * 2.0 - 1.0;
  float t = u_time * SPEED * 0.8;
  for (int i = 1; i < 4; i++) {
    float fi = float(i);
    uv.x += 0.35 / fi * sin(fi * 2.5 * uv.y + t);
    uv.y += 0.35 / fi * cos(fi * 2.2 * uv.x - t);
  }
  float sheen = 0.5 + 0.5 * sin(uv.x + uv.y);
  vec3 col = mix(C_BG, mix(C_PRIMARY, C_SECONDARY, sheen), 0.78);
  fragColor = vec4(col, 1.0);
}""",
        "noir-grain": """float hash(vec2 p) {
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}
void main() {
  vec2 uv = v_uv;
  float dist = length(uv - vec2(0.5));
  float spot = smoothstep(0.75, 0.05, dist);
  float grain = (hash(uv * u_resolution + fract(u_time * SPEED) * 100.0) - 0.5) * 0.06;
  vec3 col = mix(C_BG, C_PRIMARY * 0.6 + C_SECONDARY * 0.2, spot * 0.55) + grain;
  fragColor = vec4(max(col, 0.0), 1.0);
}""",
    }

    fragment_shader = header + bodies[preset]
    result: Dict[str, Any] = {
        "preset": preset,
        "speed": speed,
        "uniforms": ["u_time", "u_resolution"],
        "vertex_shader": VERTEX_SHADER_300,
        "fragment_shader": fragment_shader,
    }

    if include_html:
        safe_title = html.escape(f"motion-graphics-skills · {preset}")
        result["html_preview"] = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>{safe_title}</title>
  <style>html,body,canvas{{margin:0;width:100%;height:100%;display:block;background:{html.escape(bg_hex, quote=True)};}}</style>
</head>
<body>
  <canvas id="gl"></canvas>
  <script>
    const canvas = document.getElementById("gl");
    const gl = canvas.getContext("webgl2");
    const vsSrc = {VERTEX_SHADER_300!r};
    const fsSrc = {fragment_shader!r};
    const compile = (type, src) => {{
      const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s;
    }};
    const prog = gl.createProgram();
    gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
    gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
    gl.linkProgram(prog); gl.useProgram(prog);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,1,-1,-1,1,1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(prog, "a_pos");
    gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const render = (ms) => {{
      canvas.width = innerWidth; canvas.height = innerHeight;
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform1f(gl.getUniformLocation(prog, "u_time"), reduced ? 0.0 : ms * 0.001);
      gl.uniform2f(gl.getUniformLocation(prog, "u_resolution"), canvas.width, canvas.height);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      if (!reduced) requestAnimationFrame(render);
    }};
    requestAnimationFrame(render);
  </script>
</body>
</html>"""

    return result
