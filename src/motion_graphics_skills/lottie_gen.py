"""Procedural Bodymovin v5.9.0 Lottie JSON compiler."""

import re
from typing import Any, Dict, List

HEX_RE = re.compile(r"^#?[0-9a-fA-F]{6}$")
SUPPORTED_LOTTIE_PRESETS = (
    "scale-pop",
    "slide-up-fade",
    "pulse-ring",
    "kinetic-badge",
    "loading-orbit",
)


def hex_to_lottie_rgba(hex_color: str) -> List[float]:
    """Convert #RRGGBB hex string into normalized [r, g, b, 1.0] Lottie color."""
    cleaned = (hex_color or "").strip()
    if not HEX_RE.match(cleaned):
        raise ValueError(f"Invalid hex color '{hex_color}' (expected #RRGGBB).")
    raw = cleaned[1:] if cleaned.startswith("#") else cleaned
    r = round(int(raw[0:2], 16) / 255.0, 4)
    g = round(int(raw[2:4], 16) / 255.0, 4)
    b = round(int(raw[4:6], 16) / 255.0, 4)
    return [r, g, b, 1.0]


def _kf(t: int, start_val: Any, end_val: Any = None, ease_out=(0.16, 1.0), ease_in=(0.84, 0.0)) -> Dict[str, Any]:
    if end_val is None:
        return {"t": t, "s": start_val}
    dims = len(start_val) if isinstance(start_val, list) else 1
    return {
        "t": t,
        "s": start_val,
        "o": {"x": [ease_out[0]] * dims, "y": [ease_out[1]] * dims},
        "i": {"x": [ease_in[0]] * dims, "y": [ease_in[1]] * dims},
    }


def _static(val: Any) -> Dict[str, Any]:
    return {"a": 0, "k": val}


def _anim(keyframes: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {"a": 1, "k": keyframes}


def _rect_shape(size: List[float], radius: float, fill_rgba: List[float]) -> List[Dict[str, Any]]:
    return [
        {
            "ty": "gr",
            "nm": "RoundedCard",
            "it": [
                {"ty": "rc", "nm": "Rect", "p": _static([0, 0]), "s": _static(size), "r": _static(radius)},
                {"ty": "fl", "nm": "Fill", "c": _static(fill_rgba), "o": _static(100)},
                {"ty": "tr", "p": _static([0, 0]), "a": _static([0, 0]), "s": _static([100, 100]), "r": _static(0), "o": _static(100)},
            ],
        }
    ]


def _ring_shape(size: List[float], stroke_rgba: List[float], stroke_width: float) -> List[Dict[str, Any]]:
    return [
        {
            "ty": "gr",
            "nm": "Ring",
            "it": [
                {"ty": "el", "nm": "Ellipse", "p": _static([0, 0]), "s": _static(size)},
                {
                    "ty": "st",
                    "nm": "Stroke",
                    "c": _static(stroke_rgba),
                    "o": _static(100),
                    "w": _static(stroke_width),
                    "lc": 2,
                    "lj": 2,
                },
                {"ty": "tr", "p": _static([0, 0]), "a": _static([0, 0]), "s": _static([100, 100]), "r": _static(0), "o": _static(100)},
            ],
        }
    ]


def compile_lottie_json(
    preset: str = "scale-pop",
    width: int = 512,
    height: int = 512,
    fps: int = 60,
    duration_s: float = 1.5,
    primary_hex: str = "#6366f1",
    accent_hex: str = "#22d3ee",
) -> Dict[str, Any]:
    """Compile a valid Bodymovin v5.9.0 Lottie JSON object for motion UI primitives."""
    if preset not in SUPPORTED_LOTTIE_PRESETS:
        raise ValueError(f"Unsupported preset '{preset}'. Supported: {', '.join(SUPPORTED_LOTTIE_PRESETS)}")
    if width <= 0 or height <= 0 or fps <= 0 or duration_s <= 0:
        raise ValueError("width, height, fps, and duration_s must be > 0.")

    total_frames = max(12, int(round(fps * duration_s)))
    cx, cy = width / 2.0, height / 2.0
    primary = hex_to_lottie_rgba(primary_hex)
    accent = hex_to_lottie_rgba(accent_hex)
    mid = total_frames // 2
    end = total_frames

    layers: List[Dict[str, Any]] = []

    if preset == "scale-pop":
        layers.append(
            {
                "ddd": 0,
                "ind": 1,
                "ty": 4,
                "nm": "CoreBadge",
                "sr": 1,
                "ip": 0,
                "op": end,
                "st": 0,
                "ks": {
                    "o": _anim([_kf(0, [0], [100]), _kf(int(end * 0.25), [100])]),
                    "r": _static(0),
                    "p": _static([cx, cy, 0]),
                    "a": _static([0, 0, 0]),
                    "s": _anim([
                        _kf(0, [20, 20, 100], [112, 112, 100]),
                        _kf(int(end * 0.45), [112, 112, 100], [100, 100, 100]),
                        _kf(int(end * 0.75), [100, 100, 100]),
                    ]),
                },
                "shapes": _rect_shape([width * 0.48, height * 0.48], width * 0.12, primary),
            }
        )
        layers.append(
            {
                "ddd": 0,
                "ind": 2,
                "ty": 4,
                "nm": "AccentBurstRing",
                "sr": 1,
                "ip": 0,
                "op": end,
                "st": 0,
                "ks": {
                    "o": _anim([_kf(0, [0], [90]), _kf(int(end * 0.2), [90], [0]), _kf(int(end * 0.85), [0])]),
                    "r": _static(0),
                    "p": _static([cx, cy, 0]),
                    "a": _static([0, 0, 0]),
                    "s": _anim([_kf(0, [50, 50, 100], [140, 140, 100]), _kf(int(end * 0.85), [140, 140, 100])]),
                },
                "shapes": _ring_shape([width * 0.56, height * 0.56], accent, max(4.0, width * 0.02)),
            }
        )
    elif preset == "slide-up-fade":
        layers.append(
            {
                "ddd": 0,
                "ind": 1,
                "ty": 4,
                "nm": "SlideCard",
                "sr": 1,
                "ip": 0,
                "op": end,
                "st": 0,
                "ks": {
                    "o": _anim([_kf(0, [0], [100]), _kf(int(end * 0.45), [100])]),
                    "r": _static(0),
                    "p": _anim([_kf(0, [cx, cy + height * 0.22, 0], [cx, cy, 0]), _kf(int(end * 0.6), [cx, cy, 0])]),
                    "a": _static([0, 0, 0]),
                    "s": _static([100, 100, 100]),
                },
                "shapes": _rect_shape([width * 0.62, height * 0.34], width * 0.08, primary),
            }
        )
    elif preset == "pulse-ring":
        for idx, color in enumerate((primary, accent)):
            offset = idx * int(end * 0.25)
            layers.append(
                {
                    "ddd": 0,
                    "ind": idx + 1,
                    "ty": 4,
                    "nm": f"PulseRing{idx + 1}",
                    "sr": 1,
                    "ip": offset,
                    "op": end,
                    "st": offset,
                    "ks": {
                        "o": _anim([_kf(offset, [100], [0]), _kf(end, [0])]),
                        "r": _static(0),
                        "p": _static([cx, cy, 0]),
                        "a": _static([0, 0, 0]),
                        "s": _anim([_kf(offset, [45, 45, 100], [145, 145, 100]), _kf(end, [145, 145, 100])]),
                    },
                    "shapes": _ring_shape([width * 0.5, height * 0.5], color, max(4.0, width * 0.025)),
                }
            )
    elif preset == "kinetic-badge":
        layers.append(
            {
                "ddd": 0,
                "ind": 1,
                "ty": 4,
                "nm": "OrbitalFrame",
                "sr": 1,
                "ip": 0,
                "op": end,
                "st": 0,
                "ks": {
                    "o": _static(100),
                    "r": _anim([_kf(0, [0], [360]), _kf(end, [360])]),
                    "p": _static([cx, cy, 0]),
                    "a": _static([0, 0, 0]),
                    "s": _anim([_kf(0, [85, 85, 100], [105, 105, 100]), _kf(mid, [105, 105, 100], [85, 85, 100]), _kf(end, [85, 85, 100])]),
                },
                "shapes": _rect_shape([width * 0.45, height * 0.45], width * 0.1, primary),
            }
        )
    else:  # loading-orbit
        for idx, (color, scale_pct, rot_end) in enumerate(((primary, 100, 360), (accent, 72, -360))):
            ring = _ring_shape([width * 0.58, height * 0.58], color, max(5.0, width * 0.03))
            ring[0]["it"].insert(
                2,
                {
                    "ty": "tm",
                    "nm": "TrimPaths",
                    "s": _anim([_kf(0, [0], [35]), _kf(mid, [35], [75]), _kf(end, [75])]),
                    "e": _anim([_kf(0, [30], [90]), _kf(mid, [90], [100]), _kf(end, [100])]),
                    "o": _static(0),
                },
            )
            layers.append(
                {
                    "ddd": 0,
                    "ind": idx + 1,
                    "ty": 4,
                    "nm": f"OrbitArc{idx + 1}",
                    "sr": 1,
                    "ip": 0,
                    "op": end,
                    "st": 0,
                    "ks": {
                        "o": _static(100),
                        "r": _anim([_kf(0, [0], [rot_end]), _kf(end, [rot_end])]),
                        "p": _static([cx, cy, 0]),
                        "a": _static([0, 0, 0]),
                        "s": _static([scale_pct, scale_pct, 100]),
                    },
                    "shapes": ring,
                }
            )

    return {
        "v": "5.9.0",
        "fr": fps,
        "ip": 0,
        "op": total_frames,
        "w": width,
        "h": height,
        "nm": f"motion-graphics-skills-{preset}",
        "ddd": 0,
        "assets": [],
        "layers": layers,
    }
