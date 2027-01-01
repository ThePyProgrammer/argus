"""Evaluate the frozen #35 experiment, retaining per-run equivalence and timing results."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.benchmark_combined_gpu import overlap
from scripts.benchmark_slam_gpu import compare as compare_slam
from scripts.run_combined_gpu_campaign import COMBINATIONS

TIMINGS = ("step_ms", "capture_to_pose_ms", "frame_to_detection_ms")


def load_report(path):
    report = json.loads((path / "report.json").read_text())
    if report["status"] != "completed":
        raise ValueError(f"Incomplete attempt: {path}")
    return report


def timed_detections(report):
    return [detection for row in report["rows"] if not row["warmup"] for detection in row["detections"]]


def near_threshold(report):
    return [{"id": row["id"], "boxes": row["near_threshold"]} for row in report["diagnostics"]]


def equivalence(reference, candidate):
    from scripts.benchmark_yolo_gpu import compare_rows, label_score

    if reference["mixed_input_manifest"] != candidate["mixed_input_manifest"]:
        raise ValueError("Different detector input manifests")
    if [row["camera_1_detector_substitution"] for row in reference["rows"]] != [
        row["camera_1_detector_substitution"] for row in candidate["rows"]
    ]:
        raise ValueError("Different detector input schedule")
    if reference["weight_sha256"] != candidate["weight_sha256"]:
        raise ValueError("Different detector weights")
    if reference["versions"] != candidate["versions"]:
        raise ValueError("Different dashboard environments")
    if reference["opengl_identity"] != candidate["opengl_identity"]:
        raise ValueError("Different classic OpenGL renderer")
    if set(reference["rejections"]) != set(candidate["rejections"]):
        raise ValueError("Different refusal fixtures")
    slam = compare_slam(reference, candidate)
    timed = compare_rows(timed_detections(reference), timed_detections(candidate))
    diagnostic = compare_rows(reference["diagnostics"], candidate["diagnostics"])
    near = compare_rows(near_threshold(reference), near_threshold(candidate))
    return dict(
        slam=slam, timed_boxes=timed, diagnostic_boxes=diagnostic,
        near_threshold=near, label_score=label_score(candidate["diagnostics"]),
        passed=slam["readiness_pass"] and all(
            result["denominator"] > 0 and result["agreement"] >= 0.99
            for result in (timed, diagnostic)
        ),
    )


def memory(report):
    devices = report["vram"]["devices"].values()
    return dict(peak_used_mib=max(d["peak_used_mib"] for d in devices),
                min_free_mib=min(d["min_free_mib"] for d in devices))


def companion_summary(report, dashboard=None):
    rows = report["cycles"]
    expected = report["expected_render_hashes"]
    valid = bool(rows) and all(row["valid"] and row["render_sha256"] == expected[str(row["render_index"])]
                               for row in rows)
    elapsed = (rows[-1]["end_ns"] - rows[0]["start_ns"]) / 1e9
    result = dict(cycles=len(rows), cycles_per_s=report["cycles_per_s"],
                  elapsed_cycles_per_s=len(rows)/elapsed,
                  stage_timings=report["stages"], all_cycles_valid=valid,
                  allocation_headroom_mib=report["headroom_after_mib"])
    if dashboard is None:
        result.update(memory=memory(report), passed=valid and report["headroom_gate"] and len(rows)==6)
    else:
        result["overlap"] = overlap(rows, dashboard["timed_start_ns"], dashboard["timed_end_ns"])
        window_s = (dashboard["timed_end_ns"] - dashboard["timed_start_ns"]) / 1e9
        result["complete_cycles_per_timed_s"] = result["overlap"]["complete_cycles"] / window_s
        result["passed"] = valid and result["overlap"]["pass_gate"] and dashboard["headroom_gate"]
    return result


def percent_change(candidate, baseline):
    return 100 * (candidate / baseline - 1)


def admissible_dashboard(change, baseline_passed, candidate_passed):
    return (baseline_passed and candidate_passed and change["step_ms"] <= -10
            and change["capture_to_pose_ms"] <= 5 and change["frame_to_detection_ms"] <= 5)


def aggregate(root):
    isolated = [companion_summary(load_report(root / f"isolated-companion-{i}")) for i in (1, 2, 3)]
    output = dict(isolated_companion=isolated, dashboard={}, selections={})
    anchor = load_report(root / "idle-cpu-cpu-1")
    for load in ("idle", "loaded"):
        references = {i: load_report(root / f"{load}-cpu-cpu-{i}") for i in (1, 2, 3)}
        reference_check = {i: equivalence(anchor, report) for i, report in references.items()}
        configurations = {}
        for slam, detector in COMBINATIONS:
            cases = []
            for i in (1, 2, 3):
                name = f"{load}-{slam}-{detector}-{i}"
                report = load_report(root / name)
                comparison = equivalence(references[i], report)
                companion = (companion_summary(load_report(root / f"companion-{name}"), report)
                             if load == "loaded" else None)
                expected_device = "cuda:0" if detector == "cuda" else "cpu"
                device_gate = (report["parameter_device"] == expected_device
                               and report["predictor"]["device"] == expected_device
                               and report["missing_or_duplicate"] == 0
                               and report["pending_at_next_step"] == 0
                               and (slam == "cpu" or report["cuda"]["device"] == "cuda:0"))
                cases.append(dict(
                    name=name, comparison=comparison, reference_check=reference_check[i],
                    stages=report["stages"], pairs_per_s=report["pairs_per_s"],
                    memory=memory(report), companion=companion,
                    actual_duration_s=(report["timed_end_ns"]-report["timed_start_ns"])/1e9,
                    startup_ms=report["startup_to_first_pair_ms"], device_gate=device_gate,
                    rgb_exact=sum(sum(row["rgb_exact"]) for row in report["rows"]),
                    depth_exact=sum(sum(row["depth_exact"]) for row in report["rows"]),
                    accepted=sum(item["accepted"] for row in report["rows"] for item in row["decisions"]),
                    passed=comparison["passed"] and reference_check[i]["passed"] and device_gate
                           and report["headroom_gate"] and (companion is None or companion["passed"]),
                ))
            statistics = {key: {stat: median([case["stages"][key][stat] for case in cases])
                                for stat in ("median", "p95")} for key in cases[0]["stages"]}
            configurations[f"{slam}-{detector}"] = dict(
                cases=cases, stages=statistics, passed=all(case["passed"] for case in cases),
                pairs_per_s=median([case["pairs_per_s"] for case in cases]),
            )
        baseline = configurations["cpu-cpu"]
        for key, config in configurations.items():
            change = {name: percent_change(config["stages"][name]["p95"], baseline["stages"][name]["p95"])
                      for name in TIMINGS}
            config["change_p95_pct"] = change
            config["admissible"] = admissible_dashboard(change, baseline["passed"], config["passed"])
        eligible = [key for key, config in configurations.items() if config["admissible"]]
        selection = min(eligible, key=lambda key: configurations[key]["stages"]["step_ms"]["p95"]) if eligible else (
            "cpu-cpu" if baseline["passed"] else None)
        output["dashboard"][load] = configurations
        output["selections"][load] = selection
    preferred = output["selections"]["loaded"]
    loaded = output["dashboard"]["loaded"]
    idle = output["dashboard"]["idle"]
    output["loaded_vs_idle"] = {
        key: {name: percent_change(loaded[key]["stages"][name]["p95"], idle[key]["stages"][name]["p95"])
              for name in TIMINGS} for key in loaded
    }
    output["companion_concurrency_supported"] = bool(
        preferred and idle[preferred]["passed"] and loaded[preferred]["passed"]
        and all(case["passed"] for case in isolated)
        and output["loaded_vs_idle"][preferred]["step_ms"] <= 5
    )
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    result = aggregate(args.root)
    with (args.root / "comparison.json").open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()




