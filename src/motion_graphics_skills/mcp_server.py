"""Zero-dependency Model Context Protocol (MCP) stdio server for Motion Graphics workflows."""

import json
import sys
from typing import Any, Dict, Optional

from . import __version__
from .lottie_gen import SUPPORTED_LOTTIE_PRESETS, compile_lottie_json
from .physics import compile_cubic_bezier_frames, solve_spring_physics
from .shaders import SHADER_PRESETS, compile_shader_backdrop
from .storyboard import (
    ASPECT_DIMENSIONS,
    FFMPEG_PRESETS,
    build_motion_storyboard,
    generate_ffmpeg_render_plan,
)
from .svg_kinetic import STYLES, THEMES, generate_kinetic_typography_svg


TOOLS_SCHEMA = [
    {
        "name": "solve_spring_physics",
        "description": "Solve exact RK4 damped spring physics and export CSS linear(), Framer Motion, Remotion, and GSAP configs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "stiffness": {"type": "number", "default": 180.0},
                "damping": {"type": "number", "default": 18.0},
                "mass": {"type": "number", "default": 1.0},
                "initial_velocity": {"type": "number", "default": 0.0},
                "fps": {"type": "integer", "default": 60},
                "max_seconds": {"type": "number", "default": 5.0},
            },
        },
    },
    {
        "name": "compile_cubic_bezier_frames",
        "description": "Evaluate a CSS cubic-bezier(x1, y1, x2, y2) curve into normalized frame values and ASCII sparkline.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "x1": {"type": "number", "default": 0.22},
                "y1": {"type": "number", "default": 1.0},
                "x2": {"type": "number", "default": 0.36},
                "y2": {"type": "number", "default": 1.0},
                "frames": {"type": "integer", "default": 30},
            },
        },
    },
    {
        "name": "generate_kinetic_typography_svg",
        "description": f"Compile a self-contained 60fps CSS-animated Kinetic Typography SVG with beat-synced staggers and prefers-reduced-motion. Themes: {', '.join(THEMES)}. Styles: {', '.join(STYLES)}.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "lines": {"type": "array", "items": {"type": "string"}},
                "width": {"type": "integer", "default": 1080},
                "height": {"type": "integer", "default": 1920},
                "theme": {"type": "string", "default": "cyber-dark"},
                "bpm": {"type": "integer", "default": 120},
                "style": {"type": "string", "default": "slam-reveal"},
            },
            "required": ["lines"],
        },
    },
    {
        "name": "compile_lottie_json",
        "description": f"Compile valid Bodymovin v5.9.0 Lottie JSON. Presets: {', '.join(SUPPORTED_LOTTIE_PRESETS)}.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "preset": {"type": "string", "default": "scale-pop"},
                "width": {"type": "integer", "default": 512},
                "height": {"type": "integer", "default": 512},
                "fps": {"type": "integer", "default": 60},
                "duration_s": {"type": "number", "default": 1.5},
                "primary_hex": {"type": "string", "default": "#6366f1"},
                "accent_hex": {"type": "string", "default": "#22d3ee"},
            },
        },
    },
    {
        "name": "compile_shader_backdrop",
        "description": f"Generate a GLSL ES 3.00 fragment shader and standalone WebGL2 HTML preview. Presets: {', '.join(SHADER_PRESETS)}.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "preset": {"type": "string", "default": "aurora-mesh"},
                "primary_hex": {"type": "string", "default": "#6366f1"},
                "secondary_hex": {"type": "string", "default": "#ec4899"},
                "bg_hex": {"type": "string", "default": "#050816"},
                "speed": {"type": "number", "default": 1.0},
                "include_html": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "build_motion_storyboard",
        "description": f"Build a BPM-snapped multi-scene storyboard timeline with frame numbers and camera moves. Aspect ratios: {', '.join(ASPECT_DIMENSIONS)}.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "scenes": {"type": "array", "items": {"type": "string"}},
                "bpm": {"type": "integer", "default": 128},
                "aspect_ratio": {"type": "string", "default": "9:16"},
                "fps": {"type": "integer", "default": 60},
                "beats_per_scene": {"type": "integer", "default": 4},
            },
            "required": ["title", "scenes"],
        },
    },
    {
        "name": "generate_ffmpeg_render_plan",
        "description": f"Generate broadcast-grade FFmpeg render commands. Presets: {', '.join(FFMPEG_PRESETS)}.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "input_pattern": {"type": "string", "default": "frames/%04d.png"},
                "output_name": {"type": "string", "default": "render"},
                "fps": {"type": "integer", "default": 60},
                "preset": {"type": "string", "default": "mp4-hq"},
                "width": {"type": "integer", "default": 1080},
                "height": {"type": "integer", "default": 1920},
            },
        },
    },
]


def _tool_result(payload: Any, is_error: bool = False) -> Dict[str, Any]:
    text = payload if isinstance(payload, str) else json.dumps(payload, indent=2)
    result: Dict[str, Any] = {"content": [{"type": "text", "text": text}]}
    if is_error:
        result["isError"] = True
    return result


def handle_mcp_request(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Handle a single MCP JSON-RPC 2.0 request message."""
    req_id = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "motion-graphics-skills", "version": __version__},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SCHEMA}}

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "solve_spring_physics":
                out = solve_spring_physics(
                    stiffness=float(args.get("stiffness", 180.0)),
                    damping=float(args.get("damping", 18.0)),
                    mass=float(args.get("mass", 1.0)),
                    initial_velocity=float(args.get("initial_velocity", 0.0)),
                    fps=int(args.get("fps", 60)),
                    max_seconds=float(args.get("max_seconds", 5.0)),
                )
            elif name == "compile_cubic_bezier_frames":
                out = compile_cubic_bezier_frames(
                    x1=float(args.get("x1", 0.22)),
                    y1=float(args.get("y1", 1.0)),
                    x2=float(args.get("x2", 0.36)),
                    y2=float(args.get("y2", 1.0)),
                    frames=int(args.get("frames", 30)),
                )
            elif name == "generate_kinetic_typography_svg":
                out = generate_kinetic_typography_svg(
                    lines=list(args.get("lines") or []),
                    width=int(args.get("width", 1080)),
                    height=int(args.get("height", 1920)),
                    theme=str(args.get("theme", "cyber-dark")),
                    bpm=int(args.get("bpm", 120)),
                    style=str(args.get("style", "slam-reveal")),
                )
            elif name == "compile_lottie_json":
                out = compile_lottie_json(
                    preset=str(args.get("preset", "scale-pop")),
                    width=int(args.get("width", 512)),
                    height=int(args.get("height", 512)),
                    fps=int(args.get("fps", 60)),
                    duration_s=float(args.get("duration_s", 1.5)),
                    primary_hex=str(args.get("primary_hex", "#6366f1")),
                    accent_hex=str(args.get("accent_hex", "#22d3ee")),
                )
            elif name == "compile_shader_backdrop":
                out = compile_shader_backdrop(
                    preset=str(args.get("preset", "aurora-mesh")),
                    primary_hex=str(args.get("primary_hex", "#6366f1")),
                    secondary_hex=str(args.get("secondary_hex", "#ec4899")),
                    bg_hex=str(args.get("bg_hex", "#050816")),
                    speed=float(args.get("speed", 1.0)),
                    include_html=bool(args.get("include_html", True)),
                )
            elif name == "build_motion_storyboard":
                out = build_motion_storyboard(
                    title=str(args.get("title", "Untitled Sequence")),
                    scenes=list(args.get("scenes") or []),
                    bpm=int(args.get("bpm", 128)),
                    aspect_ratio=str(args.get("aspect_ratio", "9:16")),
                    fps=int(args.get("fps", 60)),
                    beats_per_scene=int(args.get("beats_per_scene", 4)),
                )
            elif name == "generate_ffmpeg_render_plan":
                out = generate_ffmpeg_render_plan(
                    input_pattern=str(args.get("input_pattern", "frames/%04d.png")),
                    output_name=str(args.get("output_name", "render")),
                    fps=int(args.get("fps", 60)),
                    preset=str(args.get("preset", "mp4-hq")),
                    width=int(args.get("width", 1080)),
                    height=int(args.get("height", 1920)),
                )
            else:
                raise ValueError(f"Unknown tool: {name}")
            return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(out)}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(f"Error: {exc}", is_error=True)}

    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def serve_stdio() -> None:
    """Run the newline-delimited JSON-RPC 2.0 MCP server over stdin/stdout."""
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle_mcp_request(msg)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
