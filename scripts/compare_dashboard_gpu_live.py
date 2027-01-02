"""Evaluate the frozen #37 live dashboard campaign using common-time windows."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median

import numpy as np


def distribution(values):
    if not values:
        return None
    return dict(count=len(values), median=float(np.median(values)), p95=float(np.percentile(values, 95)))


def elapsed_ms(row, start, end):
    return (row[end] - row[start]) / 1e6


def load(path):
    status = json.loads((path / "validation.json").read_text())
    diagnosis_path = path / "diagnosis.json"
    diagnosis = json.loads(diagnosis_path.read_text()) if diagnosis_path.exists() else None
    memory_path = path / "dashboard-vram.json"
    memory = json.loads(memory_path.read_text()) if memory_path.exists() else {}
    return dict(name=path.name, validation=status, diagnosis=diagnosis, memory=memory,
                video_verified=status["phase"] == "complete" and all(
                    (path / name).is_file() for name in ("top-view.mp4", "top-view.json")))


def summarize(attempt, common_s):
    report = attempt["diagnosis"]
    if not report or not report.get("dashboard"):
        return dict(name=attempt["name"], valid=False, video=attempt["video_verified"],
                    validation=attempt["validation"])
    episode = report["episode"]
    result = episode["result"]
    dashboard = report["dashboard"]
    if not result or not result.get("valid"):
        return dict(name=attempt["name"], valid=False, video=attempt["video_verified"],
                    result=result, validation=attempt["validation"])
    origin = result["coverage"]["start_sim_time"]
    def in_window(row):
        return origin - 1e-9 <= row["sim_time"] <= origin + common_s + 1e-9
    ticks = [row for row in dashboard["ticks"] if in_window(row)]
    slams = [row for row in dashboard["slam"] if in_window(row) and row["status"] == "completed"]
    workers = {}
    complete = []
    for robot, worker in dashboard["workers"].items():
        rows = [row for row in worker["rows"] if in_window(row)]
        statuses = dict(Counter(row["status"] for row in rows))
        completed = [row for row in rows if row["status"] == "completed"]
        complete.extend(completed)
        workers[robot] = dict(submitted=len(rows), statuses=statuses,
                              full_run_statuses=dict(Counter(row["status"] for row in worker["rows"])),
                              drop_fraction=statuses.get("dropped", 0) / len(rows) if rows else None,
                              detection_ms=distribution([elapsed_ms(row, "submit_ns", "end_ns") for row in completed]),
                              thread_alive=worker["thread_alive"])
    steps = [step for step in episode["steps"] if step["elapsed_s"] <= common_s + 1e-9]
    devices = attempt["memory"].get("vram", {}).get("devices", {})
    contact = result["contact_measurements"]["episodes_by_kind"]
    failures = sum(count for worker in workers.values() for status, count in worker["full_run_statuses"].items()
                   if status.endswith("_error"))
    submitted = sum(worker["submitted"] for worker in workers.values())
    dropped = sum(worker["statuses"].get("dropped", 0) for worker in workers.values())
    counts = dict(Counter(row["tracking_status"] for row in slams))
    return dict(
        name=attempt["name"], valid=attempt["video_verified"], video=attempt["video_verified"],
        device=dashboard["device"], elapsed_s=result["elapsed_s"], termination=result["termination_reason"],
        coverage=steps[-1]["coverage"] if steps else None, final_coverage=result["coverage"]["coverage"],
        falls=sum(robot["falls"] for robot in result["reliability"]["per_robot"].values()),
        robot_obstacle_contacts=contact["robot_obstacle"], robot_robot_contacts=contact["robot_robot"],
        minimum_free_mib=min((d["min_free_mib"] for d in devices.values()), default=None),
        peak_used_mib=max((d["peak_used_mib"] for d in devices.values()), default=None),
        wall_seconds=result["wall_seconds"], measurement_wall_seconds=result["measurement_wall_seconds"],
        real_time_factor=result["real_time_factor"], setup_ms=elapsed_ms(dashboard, "setup_start_ns", "setup_end_ns"),
        tracking=counts, accepted=sum(row["accepted"] is True for row in slams),
        rejected=sum(row["accepted"] is False for row in slams), failures=failures,
        tick_ms=distribution([elapsed_ms(row, "start_ns", "end_ns") for row in ticks]),
        slam_ms=distribution([elapsed_ms(row, "start_ns", "end_ns") for row in slams]),
        capture_to_slam_ms=distribution([elapsed_ms(row, "capture_start_ns", "end_ns") for row in slams]),
        capture_end_to_slam_ms=distribution([elapsed_ms(row, "capture_end_ns", "end_ns") for row in slams]),
        detection_ms=distribution([elapsed_ms(row, "submit_ns", "end_ns") for row in complete]),
        queue_ms=distribution([elapsed_ms(row, "submit_ns", "start_ns") for row in complete]),
        dropped_fraction=dropped/submitted if submitted else None, workers=workers,
        ready=all(worker["statuses"].get("completed", 0) >= 5 for worker in workers.values())
              and len(workers) == 2 and not any(worker["thread_alive"] for worker in workers.values()),
    )


def analyze(root):
    pairs = [(load(root / f"live-cpu-{i:02d}"), load(root / f"live-cuda-{i:02d}")) for i in (1, 2, 3)]
    attempts = [attempt for pair in pairs for attempt in pair]
    completed = [attempt for attempt in attempts if attempt["diagnosis"] and
                 (attempt["diagnosis"]["episode"].get("result") or {}).get("valid")]
    common = min((attempt["diagnosis"]["episode"]["result"]["elapsed_s"] for attempt in completed), default=0.)
    summaries = [summarize(attempt, common) for attempt in attempts]
    result = dict(common_s=common, attempts=summaries, eligible=False, recommended=False)
    if len(completed) != 6 or not all(row["valid"] for row in summaries):
        result["reason"] = "Incomplete or invalid live attempts"
        return result
    minimum_counts = common >= 1.0 and all(row["ready"] for row in summaries)
    paired = []
    for cpu, cuda in zip(summaries[::2], summaries[1::2]):
        paired.append(dict(cpu=cpu["name"], cuda=cuda["name"],
                           coverage_change_pp=100*(cuda["coverage"]-cpu["coverage"]),
                           duration_delta_s=cuda["elapsed_s"]-cpu["elapsed_s"],
                           outcome_pass=(cuda["elapsed_s"] >= cpu["elapsed_s"]-1e-9 and
                                         not (cuda["termination"] == "algorithm_error" and cpu["termination"] != "algorithm_error") and
                                         cuda["falls"] <= cpu["falls"] and
                                         cuda["robot_obstacle_contacts"] <= cpu["robot_obstacle_contacts"] and
                                         cuda["robot_robot_contacts"] <= cpu["robot_robot_contacts"] and
                                         cuda["coverage"] >= cpu["coverage"]-.01-1e-12 and cuda["failures"] <= cpu["failures"])))
    result["pairs"] = paired
    memory_pass = all(row["minimum_free_mib"] is not None and row["minimum_free_mib"] >= 1024 for row in summaries)
    result.update(memory_pass=memory_pass, minimum_counts=minimum_counts)
    if not minimum_counts:
        result["reason"] = "Insufficient common live time or completed detector jobs"
        return result
    metrics = ("tick_ms", "capture_to_slam_ms", "detection_ms")
    groups = {"cpu": summaries[::2], "cuda": summaries[1::2]}
    latency = {mode: {key: {stat: median(row[key][stat] for row in rows)
                            for stat in ("median", "p95")} for key in metrics}
               for mode, rows in groups.items()}
    changes = {key: 100*(latency["cuda"][key]["p95"]/latency["cpu"][key]["p95"]-1) for key in metrics}
    drop_change = 100*(median(row["dropped_fraction"] for row in groups["cuda"]) -
                       median(row["dropped_fraction"] for row in groups["cpu"]))
    result.update(latency=latency, changes_p95_pct=changes, drop_change_pp=drop_change, eligible=True,
                  recommended=all(pair["outcome_pass"] for pair in paired) and memory_pass and
                  changes["tick_ms"] <= -10 and changes["capture_to_slam_ms"] <= 5 and
                  changes["detection_ms"] <= 5 and drop_change <= 5)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    result = analyze(args.root)
    with (args.root / "live-comparison.json").open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()

