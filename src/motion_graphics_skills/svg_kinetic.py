"""Self-contained 60fps CSS-animated Kinetic Typography SVG generator."""

import html
from typing import Any, Dict, List

THEMES: Dict[str, Dict[str, str]] = {
    "cyber-dark": {"bg": "#060814", "glow": "#6366f1", "fg": "#f8fafc", "accent": "#22d3ee"},
    "editorial-light": {"bg": "#f8fafc", "glow": "#e2e8f0", "fg": "#0f172a", "accent": "#2563eb"},
    "neon-acid": {"bg": "#050505", "glow": "#22c55e", "fg": "#fafafa", "accent": "#a3e635"},
    "luxury-gold": {"bg": "#0b0907", "glow": "#b45309", "fg": "#fef3c7", "accent": "#f59e0b"},
}

STYLES = ("slam-reveal", "wave-stagger", "blur-focus", "type-wipe")


def generate_kinetic_typography_svg(
    lines: List[str],
    width: int = 1080,
    height: int = 1920,
    theme: str = "cyber-dark",
    bpm: int = 120,
    style: str = "slam-reveal",
    font_family: str = "Inter, system-ui, -apple-system, sans-serif",
) -> Dict[str, Any]:
    """Compile a self-contained animated SVG with beat-synced line staggers and reduced-motion support."""
    cleaned_lines = [line.strip() for line in lines if line and line.strip()]
    if not cleaned_lines:
        raise ValueError("At least one non-empty text line is required.")
    if theme not in THEMES:
        raise ValueError(f"Unsupported theme '{theme}'. Supported: {', '.join(THEMES.keys())}")
    if style not in STYLES:
        raise ValueError(f"Unsupported style '{style}'. Supported: {', '.join(STYLES)}")
    if bpm <= 0 or width <= 0 or height <= 0:
        raise ValueError("bpm, width, and height must be > 0.")

    palette = THEMES[theme]
    beat_s = 60.0 / bpm
    stagger_s = round(beat_s / 2.0, 3)
    font_size = max(32, min(int(width * 0.085), int(height / (len(cleaned_lines) * 2.2))))
    line_height = font_size * 1.28
    block_height = line_height * len(cleaned_lines)
    start_y = (height - block_height) / 2.0 + font_size * 0.82

    anim_map = {
        "slam-reveal": """@keyframes mgKinetic {
  0% { opacity: 0; transform: translateY(48px) scale(1.18); }
  70% { opacity: 1; transform: translateY(-6px) scale(0.98); }
  100% { opacity: 1; transform: translateY(0) scale(1); }
}""",
        "wave-stagger": """@keyframes mgKinetic {
  0% { opacity: 0; transform: translateY(36px) skewY(4deg); }
  65% { opacity: 1; transform: translateY(-4px) skewY(-1deg); }
  100% { opacity: 1; transform: translateY(0) skewY(0deg); }
}""",
        "blur-focus": """@keyframes mgKinetic {
  0% { opacity: 0; filter: blur(14px); transform: scale(0.94); }
  100% { opacity: 1; filter: blur(0px); transform: scale(1); }
}""",
        "type-wipe": """@keyframes mgKinetic {
  0% { opacity: 0; letter-spacing: 0.28em; transform: translateX(-28px); }
  100% { opacity: 1; letter-spacing: -0.02em; transform: translateX(0); }
}""",
    }

    text_elements: List[str] = []
    delay_rules: List[str] = []
    for idx, line in enumerate(cleaned_lines):
        y_pos = round(start_y + idx * line_height, 1)
        delay_s = round(idx * stagger_s, 3)
        fill = palette["accent"] if idx == len(cleaned_lines) - 1 else palette["fg"]
        escaped = html.escape(line, quote=True)
        text_elements.append(
            f'  <text class="mg-line mg-l{idx}" x="50%" y="{y_pos}" text-anchor="middle" fill="{fill}">{escaped}</text>'
        )
        delay_rules.append(f".mg-l{idx} {{ animation-delay: {delay_s}s; }}")

    total_duration_s = round(len(cleaned_lines) * stagger_s + beat_s, 3)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{html.escape(' '.join(cleaned_lines), quote=True)}">
  <defs>
    <radialGradient id="mgGlow" cx="50%" cy="45%" r="55%">
      <stop offset="0%" stop-color="{palette['glow']}" stop-opacity="0.38" />
      <stop offset="100%" stop-color="{palette['bg']}" stop-opacity="0" />
    </radialGradient>
    <style>
      .mg-line {{
        font-family: {html.escape(font_family, quote=True)};
        font-size: {font_size}px;
        font-weight: 800;
        letter-spacing: -0.02em;
        opacity: 0;
        transform-box: fill-box;
        transform-origin: center;
        animation: mgKinetic {round(beat_s * 0.9, 3)}s cubic-bezier(0.16, 1, 0.3, 1) forwards;
      }}
      {' '.join(delay_rules)}
      {anim_map[style]}
      @media (prefers-reduced-motion: reduce) {{
        .mg-line {{ animation: none !important; opacity: 1 !important; transform: none !important; filter: none !important; }}
      }}
    </style>
  </defs>
  <rect width="{width}" height="{height}" fill="{palette['bg']}" />
  <rect width="{width}" height="{height}" fill="url(#mgGlow)" />
{chr(10).join(text_elements)}
</svg>"""

    return {
        "width": width,
        "height": height,
        "theme": theme,
        "style": style,
        "bpm": bpm,
        "stagger_s": stagger_s,
        "total_duration_s": total_duration_s,
        "lines_count": len(cleaned_lines),
        "svg": svg,
    }
