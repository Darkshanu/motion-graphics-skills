"""Command-line interface for Motion Graphics Agent Skills and MCP server."""

import argparse
import json
import sys
from typing import List, Optional

from .lottie_gen import compile_lottie_json
from .mcp_server import serve_stdio
from .physics import compile_cubic_bezier_frames, solve_spring_physics
from .shaders import compile_shader_backdrop
from .storyboard import build_motion_storyboard, generate_ffmpeg_render_plan
from .svg_kinetic import generate_kinetic_typography_svg


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="motion-graphics-skills",
        description="Motion Graphics Agent Skills CLI & MCP JSON-RPC 2.0 compiler.",
    )
    parser.add_argument(
        "--mcp",
        action="store_true",
        help="Run as an MCP stdio server for Claude Code, Cursor, Gemini CLI, and Antigravity.",
    )
    sub = parser.add_subparsers(dest="command")

    sp = sub.add_parser("spring", help="Solve damped spring physics and export framework configs")
    sp.add_argument("--stiffness", type=float, default=180.0)
    sp.add_argument("--damping", type=float, default=18.0)
    sp.add_argument("--mass", type=float, default=1.0)
    sp.add_argument("--velocity", type=float, default=0.0)
    sp.add_argument("--fps", type=int, default=60)

    bz = sub.add_parser("bezier", help="Sample a cubic-bezier(x1,y1,x2,y2) easing curve")
    bz.add_argument("coords", nargs=4, type=float, metavar=("X1", "Y1", "X2", "Y2"))
    bz.add_argument("--frames", type=int, default=30)

    svg_p = sub.add_parser("kinetic-svg", help="Generate a 60fps CSS-animated kinetic typography SVG")
    svg_p.add_argument("lines", nargs="+", help="Text lines to animate")
    svg_p.add_argument("--theme", default="cyber-dark")
    svg_p.add_argument("--style", default="slam-reveal")
    svg_p.add_argument("--bpm", type=int, default=120)
    svg_p.add_argument("--width", type=int, default=1080)
    svg_p.add_argument("--height", type=int, default=1920)
    svg_p.add_argument("--out", default=None, help="Optional output .svg file path")

    lot_p = sub.add_parser("lottie", help="Compile Bodymovin v5.9.0 Lottie JSON")
    lot_p.add_argument("--preset", default="scale-pop")
    lot_p.add_argument("--primary", default="#6366f1")
    lot_p.add_argument("--accent", default="#22d3ee")
    lot_p.add_argument("--fps", type=int, default=60)
    lot_p.add_argument("--duration", type=float, default=1.5)
    lot_p.add_argument("--out", default=None, help="Optional output .json file path")

    sh_p = sub.add_parser("shader", help="Generate GLSL ES 3.00 fragment shader & WebGL2 preview")
    sh_p.add_argument("--preset", default="aurora-mesh")
    sh_p.add_argument("--primary", default="#6366f1")
    sh_p.add_argument("--secondary", default="#ec4899")
    sh_p.add_argument("--speed", type=float, default=1.0)
    sh_p.add_argument("--html-out", default=None, help="Optional output .html preview path")

    sb_p = sub.add_parser("storyboard", help="Build BPM-snapped multi-scene storyboard")
    sb_p.add_argument("title", help="Project or reel title")
    sb_p.add_argument("scenes", nargs="+", help="Ordered scene descriptions")
    sb_p.add_argument("--bpm", type=int, default=128)
    sb_p.add_argument("--aspect", default="9:16")
    sb_p.add_argument("--fps", type=int, default=60)

    ff_p = sub.add_parser("ffmpeg-plan", help="Generate FFmpeg render command")
    ff_p.add_argument("--preset", default="mp4-hq")
    ff_p.add_argument("--input", default="frames/%04d.png")
    ff_p.add_argument("--output", default="render")
    ff_p.add_argument("--fps", type=int, default=60)
    ff_p.add_argument("--width", type=int, default=1080)
    ff_p.add_argument("--height", type=int, default=1920)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.mcp:
        serve_stdio()
        return 0
    if not args.command:
        parser.print_help()
        return 0

    try:
        if args.command == "spring":
            res = solve_spring_physics(args.stiffness, args.damping, args.mass, args.velocity, args.fps)
        elif args.command == "bezier":
            x1, y1, x2, y2 = args.coords
            res = compile_cubic_bezier_frames(x1, y1, x2, y2, frames=args.frames)
        elif args.command == "kinetic-svg":
            res = generate_kinetic_typography_svg(
                args.lines, width=args.width, height=args.height, theme=args.theme, bpm=args.bpm, style=args.style
            )
            if args.out:
                with open(args.out, "w", encoding="utf-8") as f:
                    f.write(res["svg"])
        elif args.command == "lottie":
            res = compile_lottie_json(
                preset=args.preset, fps=args.fps, duration_s=args.duration, primary_hex=args.primary, accent_hex=args.accent
            )
            if args.out:
                with open(args.out, "w", encoding="utf-8") as f:
                    json.dump(res, f, indent=2)
        elif args.command == "shader":
            res = compile_shader_backdrop(
                preset=args.preset, primary_hex=args.primary, secondary_hex=args.secondary, speed=args.speed
            )
            if args.html_out and "html_preview" in res:
                with open(args.html_out, "w", encoding="utf-8") as f:
                    f.write(res["html_preview"])
        elif args.command == "storyboard":
            res = build_motion_storyboard(args.title, args.scenes, bpm=args.bpm, aspect_ratio=args.aspect, fps=args.fps)
        elif args.command == "ffmpeg-plan":
            res = generate_ffmpeg_render_plan(
                input_pattern=args.input, output_name=args.output, fps=args.fps, preset=args.preset, width=args.width, height=args.height
            )
        else:
            parser.print_help()
            return 1
        print(json.dumps(res, indent=2))
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
