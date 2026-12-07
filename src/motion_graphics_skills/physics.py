"""Exact RK4 damped spring physics and cubic-bezier curve compilers."""

import math
from typing import Any, Dict, List


def _spring_accel(pos: float, vel: float, stiffness: float, damping: float, mass: float) -> float:
    return (-stiffness * (pos - 1.0) - damping * vel) / mass


def solve_spring_physics(
    stiffness: float = 180.0,
    damping: float = 18.0,
    mass: float = 1.0,
    initial_velocity: float = 0.0,
    fps: int = 60,
    max_seconds: float = 5.0,
) -> Dict[str, Any]:
    """Solve a damped harmonic oscillator via 4th-order Runge-Kutta (RK4).

    Returns settling time, overshoot percentage, damping regime, sampled frames,
    and drop-in configs for CSS linear(), Framer Motion, Remotion, and GSAP.
    """
    if stiffness <= 0 or mass <= 0 or damping < 0 or fps <= 0 or max_seconds <= 0:
        raise ValueError("stiffness, mass, fps, max_seconds must be > 0 and damping >= 0.")

    substeps = 4
    dt = 1.0 / (fps * substeps)
    max_frames = int(fps * max_seconds)

    pos = 0.0
    vel = float(initial_velocity)
    frames: List[float] = [0.0]
    peak_vel = abs(vel)
    settled_streak = 0
    settling_frame = max_frames

    for frame_idx in range(1, max_frames + 1):
        for _ in range(substeps):
            k1_x = vel
            k1_v = _spring_accel(pos, vel, stiffness, damping, mass)

            x2 = pos + 0.5 * dt * k1_x
            v2 = vel + 0.5 * dt * k1_v
            k2_x = v2
            k2_v = _spring_accel(x2, v2, stiffness, damping, mass)

            x3 = pos + 0.5 * dt * k2_x
            v3 = vel + 0.5 * dt * k2_v
            k3_x = v3
            k3_v = _spring_accel(x3, v3, stiffness, damping, mass)

            x4 = pos + dt * k3_x
            v4 = vel + dt * k3_v
            k4_x = v4
            k4_v = _spring_accel(x4, v4, stiffness, damping, mass)

            pos += (dt / 6.0) * (k1_x + 2.0 * k2_x + 2.0 * k3_x + k4_x)
            vel += (dt / 6.0) * (k1_v + 2.0 * k2_v + 2.0 * k3_v + k4_v)
            peak_vel = max(peak_vel, abs(vel))

        frames.append(round(pos, 5))
        if abs(pos - 1.0) < 0.001 and abs(vel) < 0.005:
            settled_streak += 1
            if settled_streak >= 6:
                settling_frame = frame_idx
                break
        else:
            settled_streak = 0

    frames[-1] = 1.0 if abs(frames[-1] - 1.0) < 0.01 else frames[-1]
    duration_s = round(settling_frame / fps, 3)
    duration_ms = int(round(duration_s * 1000))
    overshoot_pct = round(max(0.0, (max(frames) - 1.0) * 100.0), 2)
    zeta = damping / (2.0 * math.sqrt(stiffness * mass))
    if zeta < 0.98:
        regime = "underdamped"
    elif zeta <= 1.02:
        regime = "critically-damped"
    else:
        regime = "overdamped"

    # Downsample to <= 25 stops for compact CSS linear(...)
    step = max(1, len(frames) // 24)
    sampled = [frames[i] for i in range(0, len(frames), step)]
    if sampled[-1] != frames[-1]:
        sampled.append(frames[-1])
    css_stops = ", ".join(f"{v:.4g}" for v in sampled)

    return {
        "params": {
            "stiffness": stiffness,
            "damping": damping,
            "mass": mass,
            "initial_velocity": initial_velocity,
            "fps": fps,
        },
        "damping_ratio": round(zeta, 4),
        "regime": regime,
        "settling_frames": settling_frame,
        "duration_s": duration_s,
        "duration_ms": duration_ms,
        "overshoot_percent": overshoot_pct,
        "peak_velocity": round(peak_vel, 3),
        "frames": frames,
        "exports": {
            "css_linear": f"linear({css_stops})",
            "css_transition": f"transform {duration_ms}ms linear({css_stops})",
            "framer_motion": {
                "type": "spring",
                "stiffness": stiffness,
                "damping": damping,
                "mass": mass,
                "velocity": initial_velocity,
            },
            "remotion": {
                "fps": fps,
                "config": {"stiffness": stiffness, "damping": damping, "mass": mass},
            },
            "gsap": {
                "duration": duration_s,
                "ease": "elastic.out(1, 0.4)" if overshoot_pct > 4 else "power3.out",
            },
        },
    }


def _sample_bezier(t: float, p1: float, p2: float) -> float:
    u = 1.0 - t
    return 3.0 * u * u * t * p1 + 3.0 * u * t * t * p2 + t * t * t


def _sample_bezier_deriv(t: float, p1: float, p2: float) -> float:
    u = 1.0 - t
    return 3.0 * u * u * p1 + 6.0 * u * t * (p2 - p1) + 3.0 * t * t * (1.0 - p2)


def _solve_bezier_x(x_target: float, x1: float, x2: float) -> float:
    t = x_target
    for _ in range(8):
        err = _sample_bezier(t, x1, x2) - x_target
        if abs(err) < 1e-6:
            return t
        deriv = _sample_bezier_deriv(t, x1, x2)
        if abs(deriv) < 1e-6:
            break
        t = max(0.0, min(1.0, t - err / deriv))

    lo, hi = 0.0, 1.0
    for _ in range(20):
        mid = 0.5 * (lo + hi)
        if _sample_bezier(mid, x1, x2) < x_target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def compile_cubic_bezier_frames(
    x1: float = 0.22,
    y1: float = 1.0,
    x2: float = 0.36,
    y2: float = 1.0,
    frames: int = 30,
) -> Dict[str, Any]:
    """Evaluate a CSS cubic-bezier(x1, y1, x2, y2) curve into normalized frames."""
    if not (0.0 <= x1 <= 1.0 and 0.0 <= x2 <= 1.0):
        raise ValueError("Cubic-bezier x1 and x2 must be within [0.0, 1.0].")
    if frames < 2:
        raise ValueError("frames must be >= 2.")

    values: List[float] = []
    for i in range(frames):
        x = i / (frames - 1)
        t = _solve_bezier_x(x, x1, x2)
        values.append(round(_sample_bezier(t, y1, y2), 5))

    bars = " .:-=+*#%@"
    spark = "".join(
        bars[max(0, min(len(bars) - 1, int(round(max(0.0, min(1.2, v)) / 1.2 * (len(bars) - 1)))))]
        for v in values
    )

    return {
        "cubic_bezier": f"cubic-bezier({x1}, {y1}, {x2}, {y2})",
        "frames_count": frames,
        "min_value": min(values),
        "max_value": max(values),
        "overshoot_percent": round(max(0.0, (max(values) - 1.0) * 100.0), 2),
        "values": values,
        "sparkline": spark,
    }
