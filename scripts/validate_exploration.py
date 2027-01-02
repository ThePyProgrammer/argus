"""Run a fresh exploration validation and always export its recorded video."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.diagnose_exploration_floor import diagnose_floor
from scripts.render_exploration_video import render
from src.exploration.evaluation.scenarios import list_scenarios


def check_encoder():
    try:
        import imageio_ffmpeg
    except ImportError as exc:
        raise RuntimeError("Run with: uv run --with imageio-ffmpeg python scripts/validate_exploration.py ...") from exc
    imageio_ffmpeg.get_ffmpeg_exe()


def validate(scenario: str, seed: int, horizon: float, output: Path, *,
             record_scans=False, scene_prior=False, scene_prior_case="pilot",
             dashboard_device=None, dashboard_weights=None):
    """Keep failed algorithm outcomes and render them just like horizon completions."""
    if scene_prior_case != "pilot" and not scene_prior:
        raise ValueError("A scene-prior case requires --scene-prior")
    if dashboard_device is not None and (scene_prior or dashboard_weights is None):
        raise ValueError("Dashboard experiment requires explicit weights and the regular exploration policy")
    if dashboard_device is None and dashboard_weights is not None:
        raise ValueError("Dashboard weights require --dashboard-device")
    check_encoder()  # Fail before an expensive simulation if export is unavailable.
    output.mkdir(parents=True, exist_ok=False)
    status = {"scenario": scenario, "seed": seed, "horizon_s": horizon,
              "record_scans": record_scans, "phase": "simulation"}
    if scene_prior:
        status["navigation_method"] = "simulator_scene_prior_v1"
        status["scene_prior_case"] = scene_prior_case
    if dashboard_device is not None:
        status["dashboard_device"] = dashboard_device
    status_path = output / "validation.json"

    def save():
        status_path.write_text(json.dumps(status, indent=2) + "\n", encoding="utf-8")

    save()
    try:
        if scene_prior:
            if record_scans:
                raise ValueError("The scene-prior pilot does not insert camera scans")
            from src.exploration.evaluation.scene_prior import run_scene_prior
            report = run_scene_prior(scenario, seed, horizon, output, case=scene_prior_case)
        else:
            options = {"record_scans": True} if record_scans else {}
            if dashboard_device is None:
                report = diagnose_floor(scenario, seed, horizon, output, **options)
            else:
                from scripts.benchmark_mujoco_warp import record_vram

                memory = {}
                try:
                    with record_vram(output, memory):
                        report = diagnose_floor(scenario, seed, horizon, output, **options,
                                                dashboard_device=dashboard_device, dashboard_weights=dashboard_weights)
                finally:
                    (output / "dashboard-vram.json").write_text(json.dumps(memory, indent=2), encoding="utf-8")
        status.update(phase="video", termination_reason=report["episode"]["result"]["termination_reason"])
        save()
        # This also verifies the reconstructed body trace before encoding.
        render(output / "diagnosis.json", output / "top-view.mp4")
        status.update(phase="complete", video="top-view.mp4", preview="top-view.png",
                      video_verification="top-view.json")
        save()
        return report
    except BaseException as exc:
        status.update(failed_phase=status["phase"], phase="failed",
                      error=f"{type(exc).__name__}: {exc}")
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=list_scenarios(), default="cluttered_room")
    parser.add_argument("--seed", type=int, default=101)
    parser.add_argument("--horizon", type=float, default=10)
    parser.add_argument("--output", type=Path, required=True, help="New attempt directory")
    parser.add_argument("--record-scans", action="store_true", help="Archive accepted clouds for offline pose/map diagnosis")
    parser.add_argument("--scene-prior", action="store_true", help="Run the frozen simulator-only scene-prior pilot")
    parser.add_argument("--scene-prior-case", choices=("pilot", "withdrawal", "held-out", "cooperative",
                                                        "cooperative-withdrawal"), default="pilot",
                        help="Choose a frozen validation case for --scene-prior")
    parser.add_argument("--dashboard-device", choices=("cpu", "cuda:0"), help="Enable bounded dashboard inference validation")
    parser.add_argument("--dashboard-weights", type=Path, help="Frozen prior YOLO checkpoint")
    args = parser.parse_args()
    report = validate(args.scenario, args.seed, args.horizon, args.output,
                      record_scans=args.record_scans, scene_prior=args.scene_prior,
                      scene_prior_case=args.scene_prior_case, dashboard_device=args.dashboard_device,
                      dashboard_weights=args.dashboard_weights)
    print(json.dumps(report["episode"]["result"], indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
