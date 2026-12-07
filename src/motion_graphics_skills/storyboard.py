"""BPM-snapped multi-scene storyboard director & FFmpeg broadcast export planner."""

import shutil
from typing import Any, Dict, List

ASPECT_DIMENSIONS: Dict[str, tuple] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}

CAMERA_MOVES = ("push-in", "whip-pan", "orbital-tilt", "macro-lock")
TRANSITIONS = ("morph-cut", "luma-wipe", "zoom-snap", "cross-dissolve")
FFMPEG_PRESETS = ("mp4-hq", "webm-alpha", "prores-alpha", "gif-hd")


def build_motion_storyboard(
    title: str,
    scenes: List[str],
    bpm: int = 128,
    aspect_ratio: str = "9:16",
    fps: int = 60,
    beats_per_scene: int = 4,
) -> Dict[str, Any]:
    """Generate a beat-synced, frame-accurate storyboard timeline from scene prompts."""
    cleaned = [s.strip() for s in scenes if s and s.strip()]
    if not cleaned:
        raise ValueError("At least one scene description is required.")
    if aspect_ratio not in ASPECT_DIMENSIONS:
        raise ValueError(f"Unsupported aspect_ratio '{aspect_ratio}'. Supported: {', '.join(ASPECT_DIMENSIONS.keys())}")
    if bpm <= 0 or fps <= 0 or beats_per_scene <= 0:
        raise ValueError("bpm, fps, and beats_per_scene must be > 0.")

    width, height = ASPECT_DIMENSIONS[aspect_ratio]
    beat_s = 60.0 / bpm
    scene_dur_s = beat_s * beats_per_scene
    timeline: List[Dict[str, Any]] = []

    cursor_s = 0.0
    for idx, text in enumerate(cleaned):
        start_s = round(cursor_s, 3)
        end_s = round(cursor_s + scene_dur_s, 3)
        timeline.append(
            {
                "scene_index": idx + 1,
                "label": text,
                "start_s": start_s,
                "end_s": end_s,
                "start_frame": int(round(start_s * fps)),
                "end_frame": int(round(end_s * fps)),
                "beats": beats_per_scene,
                "camera_move": CAMERA_MOVES[idx % len(CAMERA_MOVES)],
                "transition_in": "fade-in" if idx == 0 else TRANSITIONS[idx % len(TRANSITIONS)],
                "stagger_step_ms": int(round((beat_s / 4.0) * 1000)),
            }
        )
        cursor_s += scene_dur_s

    total_s = round(cursor_s, 3)
    return {
        "title": (title or "Untitled Motion Sequence").strip(),
        "aspect_ratio": aspect_ratio,
        "resolution": {"width": width, "height": height},
        "fps": fps,
        "bpm": bpm,
        "beat_duration_s": round(beat_s, 4),
        "total_duration_s": total_s,
        "total_frames": int(round(total_s * fps)),
        "scenes": timeline,
    }


def generate_ffmpeg_render_plan(
    input_pattern: str = "frames/%04d.png",
    output_name: str = "render",
    fps: int = 60,
    preset: str = "mp4-hq",
    width: int = 1080,
    height: int = 1920,
) -> Dict[str, Any]:
    """Build deterministic FFmpeg commands for broadcast MP4, alpha WebM/ProRes, and GIFs."""
    if preset not in FFMPEG_PRESETS:
        raise ValueError(f"Unsupported preset '{preset}'. Supported: {', '.join(FFMPEG_PRESETS)}")
    if fps <= 0 or width <= 0 or height <= 0:
        raise ValueError("fps, width, and height must be > 0.")

    scale_filter = f"scale={width}:{height}:flags=lanczos"
    if preset == "mp4-hq":
        cmd = (
            f'ffmpeg -y -framerate {fps} -i "{input_pattern}" '
            f'-vf "{scale_filter},format=yuv420p" -c:v libx264 -profile:v high -crf 16 '
            f'-movflags +faststart "{output_name}.mp4"'
        )
        output_file = f"{output_name}.mp4"
    elif preset == "webm-alpha":
        cmd = (
            f'ffmpeg -y -framerate {fps} -i "{input_pattern}" '
            f'-vf "{scale_filter},format=yuva420p" -c:v libvpx-vp9 -b:v 0 -crf 22 '
            f'-auto-alt-ref 0 "{output_name}.webm"'
        )
        output_file = f"{output_name}.webm"
    elif preset == "prores-alpha":
        cmd = (
            f'ffmpeg -y -framerate {fps} -i "{input_pattern}" '
            f'-vf "{scale_filter},format=yuva444p10le" -c:v prores_ks -profile:v 4444 '
            f'"{output_name}.mov"'
        )
        output_file = f"{output_name}.mov"
    else:  # gif-hd
        cmd = (
            f'ffmpeg -y -framerate {fps} -i "{input_pattern}" '
            f'-vf "fps={min(fps, 30)},{scale_filter},split[s0][s1];'
            f'[s0]palettegen=max_colors=256:stats_mode=diff[p];'
            f'[s1][p]paletteuse=dither=sierra2_4a" "{output_name}.gif"'
        )
        output_file = f"{output_name}.gif"

    return {
        "preset": preset,
        "fps": fps,
        "resolution": f"{width}x{height}",
        "output_file": output_file,
        "ffmpeg_installed": shutil.which("ffmpeg") is not None,
        "command": cmd,
    }
