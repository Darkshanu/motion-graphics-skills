import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from motion_graphics_skills.cli import main as cli_main  # noqa: E402
from motion_graphics_skills.lottie_gen import (  # noqa: E402
    SUPPORTED_LOTTIE_PRESETS,
    compile_lottie_json,
    hex_to_lottie_rgba,
)
from motion_graphics_skills.mcp_server import handle_mcp_request  # noqa: E402
from motion_graphics_skills.physics import (  # noqa: E402
    compile_cubic_bezier_frames,
    solve_spring_physics,
)
from motion_graphics_skills.shaders import SHADER_PRESETS, compile_shader_backdrop  # noqa: E402
from motion_graphics_skills.storyboard import (  # noqa: E402
    FFMPEG_PRESETS,
    build_motion_storyboard,
    generate_ffmpeg_render_plan,
)
from motion_graphics_skills.svg_kinetic import (  # noqa: E402
    STYLES,
    THEMES,
    generate_kinetic_typography_svg,
)


class PhysicsTests(unittest.TestCase):
    def test_underdamped_spring_overshoots_and_settles(self):
        res = solve_spring_physics(stiffness=240.0, damping=14.0, mass=1.0, fps=60)
        self.assertEqual(res["regime"], "underdamped")
        self.assertGreater(res["overshoot_percent"], 5.0)
        self.assertAlmostEqual(res["frames"][0], 0.0, places=4)
        self.assertAlmostEqual(res["frames"][-1], 1.0, places=2)
        self.assertTrue(res["exports"]["css_linear"].startswith("linear("))
        self.assertEqual(res["exports"]["framer_motion"]["type"], "spring")

    def test_overdamped_spring_has_zero_overshoot(self):
        res = solve_spring_physics(stiffness=100.0, damping=30.0, mass=1.0, fps=60)
        self.assertEqual(res["regime"], "overdamped")
        self.assertEqual(res["overshoot_percent"], 0.0)

    def test_cubic_bezier_endpoints_and_validation(self):
        res = compile_cubic_bezier_frames(0.16, 1.0, 0.3, 1.0, frames=25)
        self.assertEqual(res["frames_count"], 25)
        self.assertEqual(res["values"][0], 0.0)
        self.assertEqual(res["values"][-1], 1.0)
        self.assertEqual(len(res["sparkline"]), 25)
        with self.assertRaises(ValueError):
            compile_cubic_bezier_frames(1.5, 0.0, 0.5, 1.0)


class LottieAndSvgTests(unittest.TestCase):
    def test_hex_to_lottie_rgba(self):
        rgba = hex_to_lottie_rgba("#ff0080")
        self.assertEqual(rgba[0], 1.0)
        self.assertEqual(rgba[1], 0.0)
        self.assertAlmostEqual(rgba[2], 128 / 255.0, places=3)
        with self.assertRaises(ValueError):
            hex_to_lottie_rgba("not-a-hex")

    def test_all_lottie_presets_compile_valid_schema(self):
        for preset in SUPPORTED_LOTTIE_PRESETS:
            doc = compile_lottie_json(preset=preset, fps=60, duration_s=1.0)
            self.assertEqual(doc["v"], "5.9.0")
            self.assertEqual(doc["fr"], 60)
            self.assertEqual(doc["op"], 60)
            self.assertGreaterEqual(len(doc["layers"]), 1)

    def test_kinetic_svg_escapes_html_and_supports_reduced_motion(self):
        for theme in THEMES:
            for style in STYLES:
                res = generate_kinetic_typography_svg(
                    ["<Fast>", "Motion & Craft"], theme=theme, style=style, bpm=120
                )
                svg = res["svg"]
                self.assertIn("&lt;Fast&gt;", svg)
                self.assertIn("Motion &amp; Craft", svg)
                self.assertIn("prefers-reduced-motion: reduce", svg)


class ShaderAndStoryboardTests(unittest.TestCase):
    def test_all_shader_presets_emit_webgl2_glsl(self):
        for preset in SHADER_PRESETS:
            res = compile_shader_backdrop(preset=preset, include_html=True)
            self.assertIn("#version 300 es", res["fragment_shader"])
            self.assertIn("uniform float u_time;", res["fragment_shader"])
            self.assertIn("prefers-reduced-motion: reduce", res["html_preview"])

    def test_storyboard_bpm_math(self):
        sb = build_motion_storyboard(
            "Launch", ["Hook", "Demo", "CTA"], bpm=120, aspect_ratio="16:9", fps=60, beats_per_scene=4
        )
        self.assertEqual(sb["resolution"], {"width": 1920, "height": 1080})
        self.assertEqual(sb["beat_duration_s"], 0.5)
        self.assertEqual(sb["total_duration_s"], 6.0)
        self.assertEqual(sb["total_frames"], 360)
        self.assertEqual(sb["scenes"][1]["start_frame"], 120)

    def test_ffmpeg_render_presets(self):
        for preset in FFMPEG_PRESETS:
            plan = generate_ffmpeg_render_plan(preset=preset, fps=60)
            self.assertIn("ffmpeg -y", plan["command"])


class McpServerCliAndSkillsTests(unittest.TestCase):
    def test_mcp_protocol_and_all_7_tools(self):
        init_res = handle_mcp_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_res["result"]["serverInfo"]["name"], "motion-graphics-skills")

        tools_res = handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {t["name"] for t in tools_res["result"]["tools"]}
        self.assertEqual(
            names,
            {
                "solve_spring_physics",
                "compile_cubic_bezier_frames",
                "generate_kinetic_typography_svg",
                "compile_lottie_json",
                "compile_shader_backdrop",
                "build_motion_storyboard",
                "generate_ffmpeg_render_plan",
            },
        )

        call_res = handle_mcp_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "solve_spring_physics", "arguments": {"stiffness": 200, "damping": 20}},
            }
        )
        self.assertFalse(call_res["result"].get("isError", False))

    def test_cli_spring_and_lottie(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli_main(["spring", "--stiffness", "180", "--damping", "18"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["regime"], "underdamped")

    def test_all_6_skills_have_valid_frontmatter(self):
        skills_dir = os.path.join(ROOT_DIR, "skills")
        entries = sorted(os.listdir(skills_dir))
        self.assertEqual(len(entries), 6)
        for name in entries:
            skill_md = os.path.join(skills_dir, name, "SKILL.md")
            self.assertTrue(os.path.isfile(skill_md), f"Missing SKILL.md in {name}")
            with open(skill_md, "r", encoding="utf-8") as f:
                content = f.read()
            self.assertTrue(content.startswith("---\n"), f"{name} missing YAML frontmatter")
            self.assertIn(f"name: {name}", content)
            self.assertIn("description:", content)


if __name__ == "__main__":
    unittest.main()
