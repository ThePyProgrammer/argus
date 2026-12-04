"""Verify the matched prefix and post-withdrawal outcome against the archived pilot."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from src.exploration.evaluation.scene_prior import (
    REVOKED, VERSION, WITHDRAWAL_HORIZON_S, WITHDRAWAL_TIME_S,
)


REFERENCE_SHA256 = "bc010cd2c09c6fc99fdb2f44cdbacb9378be84b6cba0dc9eb446d706e509a577"


def max_gap(samples, reference):
    if samples.shape != reference.shape or samples.size == 0:
        return None
    return float(np.abs(samples - reference).max())


def verify_pair(control_dir, withdrawal_dir):
    control_bytes = (control_dir / "diagnosis.json").read_bytes()
    if hashlib.sha256(control_bytes).hexdigest() != REFERENCE_SHA256:
        raise ValueError("Archived control identity differs from the frozen pilot")
    control = json.loads(control_bytes)["episode"]
    received = json.loads((withdrawal_dir / "diagnosis.json").read_text(encoding="utf-8"))["episode"]
    if received["result"]["provenance"]["scene_prior_case"] != "withdrawal":
        raise ValueError("Expected the scene-prior withdrawal attempt")
    dt = control["result"]["frame_dt"]
    fault_index, final_index = round(WITHDRAWAL_TIME_S / dt), round(WITHDRAWAL_HORIZON_S / dt)
    robots = ("robot_a", "robot_b")

    def body(history):
        return np.array([[row["positions"][rid] for rid in robots] for row in history["trajectory"]])

    def motion(history):
        return np.array([[*row["commands"][rid]["linear"], row["commands"][rid]["yaw_rate"]]
                         for row in history["commands"][:fault_index] for rid in robots])

    def modes(history):
        return [[(row["commands"][rid]["mode"], row["commands"][rid]["waypoint"]) for rid in robots]
                for row in history["commands"][:fault_index]]

    reference, observed = body(control), body(received)
    posture_gap = max_gap(observed[:fault_index + 1], reference[:fault_index + 1])
    command_gap = max_gap(motion(received), motion(control))
    with np.load(control_dir / "scene-prior-grid.npz") as old, np.load(withdrawal_dir / "scene-prior-grid.npz") as new:
        same_grid = all(np.array_equal(old[key], new[key]) for key in ("grid", "origin", "resolution"))
    initial_keys = ("sample", "goal", "configuration_sha256", "navigation_pose", "method")
    a, b = control["result"]["provenance"], received["result"]["provenance"]
    prefix_steps = slice(0, fault_index + 1)
    same_timing = [row["elapsed_s"] for row in control["trajectory"][prefix_steps]] == [
        row["elapsed_s"] for row in received["trajectory"][prefix_steps]]
    same_coverage = [row["coverage"] for row in control["steps"][prefix_steps]] == [
        row["coverage"] for row in received["steps"][prefix_steps]]
    checks = dict(
        same_inputs=same_grid and all(a[k] == b[k] for k in initial_keys),
        matching_prefix=same_timing and same_coverage and modes(received) == modes(control) and posture_gap is not None
        and posture_gap <= 1e-7 and command_gap is not None and command_gap <= 1e-7,
        reference_translated_at_fault=bool(np.linalg.norm(
            control["commands"][fault_index]["commands"]["robot_a"]["linear"]) > .01),
        observed_at_common_end=len(observed) > final_index
        and received["trajectory"][final_index]["elapsed_s"] == WITHDRAWAL_HORIZON_S,
    )
    result = dict(reference_diagnosis_sha256=REFERENCE_SHA256, checks=checks, max_prefix_body_delta_m=posture_gap,
                  max_prefix_command_delta=command_gap, fault_s=WITHDRAWAL_TIME_S, comparison_end_s=WITHDRAWAL_HORIZON_S)
    if len(received["commands"]) > fault_index:
        record = received["commands"][fault_index]
        checks["binding_revoked_on_schedule"] = (
            record["elapsed_s"] == WITHDRAWAL_TIME_S
            and record["motion_clearance"]["robot_a"]["reason"] == REVOKED
            and record["navigation"]["robot_a"][VERSION]["prior_bound"] is False
        )
    else:
        checks["binding_revoked_on_schedule"] = False
    if checks["observed_at_common_end"]:
        origin = reference[fault_index, 0, :2]
        advancement = float(np.linalg.norm(reference[final_index, 0, :2] - origin))
        difference = float(np.linalg.norm(reference[final_index, 0, :2] - observed[final_index, 0, :2]))
        checks.update(reference_advanced=advancement >= .30, endpoints_separated=difference >= .25)
        result.update(reference_fault_to_end_m=advancement, endpoint_difference_m=difference,
                      reference_end_coverage=control["steps"][final_index]["coverage"],
                      withdrawal_end_coverage=received["steps"][final_index]["coverage"])
    result["passed"] = all(checks.values())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", type=Path, required=True)
    parser.add_argument("--withdrawal", type=Path, required=True)
    args = parser.parse_args()
    result = verify_pair(args.control, args.withdrawal)
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    with (args.withdrawal / "paired-verification.json").open("x", encoding="utf-8") as out:
        out.write(payload)
    print(payload, end="")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
