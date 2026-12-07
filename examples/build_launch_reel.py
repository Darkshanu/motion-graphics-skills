"""End-to-end example: compile a complete motion graphics launch kit with zero dependencies."""

import argparse
import json
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from motion_graphics_skills.lottie_gen import compile_lottie_json  # noqa: E402
from motion_graphics_skills.physics import solve_spring_physics  # noqa: E402
from motion_graphics_skills.shaders import compile_shader_backdrop  # noqa: E402
from motion_graphics_skills.storyboard import (  # noqa: E402
    build_motion_storyboard,
    generate_ffmpeg_render_plan,
)
from motion_graphics_skills.svg_kinetic import generate_kinetic_typography_svg  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile a complete motion graphics launch kit.")
    parser.add_argument("--out-dir", default="out", help="Directory to write compiled assets")
    parser.add_argument("--summary-only", action="store_true", help="Print JSON summary without writing files")
    args = parser.parse_args()

    spring = solve_spring_physics(stiffness=220.0, damping=16.0, mass=1.0, fps=60)
    lottie = compile_lottie_json(preset="loading-orbit", fps=60, duration_s=1.5)
    kinetic_svg = generate_kinetic_typography_svg(
        ["ZERO CONFIG.", "RK4 PHYSICS.", "SHIP MOTION."],
        theme="cyber-dark",
        style="slam-reveal",
        bpm=128,
    )
    shader = compile_shader_backdrop(preset="aurora-mesh", include_html=True)
    storyboard = build_motion_storyboard(
        title="Motion Graphics Skills Launch",
        scenes=[
            "Hook: Stop Guessing Keyframes",
            "Physics: Real RK4 Springs & Beziers",
            "Assets: Valid Lottie + GLSL Shaders + Kinetic SVG",
            "CTA: Star Darkshanu/motion-graphics-skills",
        ],
        bpm=128,
        aspect_ratio="9:16",
        fps=60,
    )
    ffmpeg_plan = generate_ffmpeg_render_plan(preset="mp4-hq", fps=60, width=1080, height=1920)

    if not args.summary_only:
        os.makedirs(args.out_dir, exist_ok=True)
        with open(os.path.join(args.out_dir, "kinetic_title.svg"), "w", encoding="utf-8") as f:
            f.write(kinetic_svg["svg"])
        with open(os.path.join(args.out_dir, "loading_orbit.lottie.json"), "w", encoding="utf-8") as f:
            json.dump(lottie, f, indent=2)
        with open(os.path.join(args.out_dir, "aurora_backdrop.html"), "w", encoding="utf-8") as f:
            f.write(shader["html_preview"])
        with open(os.path.join(args.out_dir, "storyboard.json"), "w", encoding="utf-8") as f:
            json.dump(storyboard, f, indent=2)

    summary = {
        "spring_regime": spring["regime"],
        "spring_overshoot_percent": spring["overshoot_percent"],
        "spring_duration_ms": spring["duration_ms"],
        "lottie_version": lottie["v"],
        "lottie_layers": len(lottie["layers"]),
        "kinetic_svg_bytes": len(kinetic_svg["svg"]),
        "shader_preset": shader["preset"],
        "storyboard_total_frames": storyboard["total_frames"],
        "ffmpeg_output": ffmpeg_plan["output_file"],
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
