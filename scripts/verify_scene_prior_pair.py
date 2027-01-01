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
COOPERATIVE_REFERENCE_SHA256 = "90aa7de6d0777c76977172e9a24d3add653bf2380108fd197591143a74d8e87b"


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


def verify_cooperative_pair(control_dir, withdrawal_dir):
    from src.exploration.evaluation import cooperative_scene_prior as cooperative
    from src.exploration.evaluation.scene_prior import COOPERATIVE_REVOKED

    control_bytes = (control_dir / "diagnosis.json").read_bytes()
    if hashlib.sha256(control_bytes).hexdigest() != COOPERATIVE_REFERENCE_SHA256:
        raise ValueError("Archived cooperative control identity differs from the frozen attempt")
    reference = json.loads(control_bytes)["episode"]
    observed = json.loads((withdrawal_dir / "diagnosis.json").read_text(encoding="utf-8"))["episode"]
    a, b = reference["result"]["provenance"], observed["result"]["provenance"]
    if b["scene_prior_case"] != "cooperative-withdrawal":
        raise ValueError("Expected the cooperative withdrawal attempt")
    dt = reference["result"]["frame_dt"]
    fault, end = round(cooperative.WITHDRAWAL_TIME_S / dt), round(cooperative.WITHDRAWAL_HORIZON_S / dt)
    robots = tuple(cooperative.GOALS)
    grids_match = True
    for rid in robots:
        name = f"scene-prior-grid-{rid}.npz"
        with np.load(control_dir / name) as prior, np.load(withdrawal_dir / name) as fresh:
            grids_match &= all(np.array_equal(prior[key], fresh[key]) for key in ("grid", "origin", "resolution"))
    inputs = ("sample", "goals", "configuration_sha256", "navigation_pose", "method",
              "robot_reservations", "robot_collision_radii_m", "reservation_geometry_sha256")

    def trajectory(history):
        return np.asarray([[row["positions"][rid] for rid in robots] for row in history["trajectory"]])

    def commands(history):
        return [[row["commands"][rid] for rid in robots] for row in history["commands"][:fault]]

    original, received = trajectory(reference), trajectory(observed)
    checks = dict(
        same_inputs=grids_match and all(a[key] == b[key] for key in inputs),
        matching_prefix=commands(reference) == commands(observed)
        and np.array_equal(original[:fault+1], received[:fault+1])
        and all([row[key] for row in reference[field][:fault+1]] ==
                [row[key] for row in observed[field][:fault+1]]
                for field, key in (("trajectory", "elapsed_s"), ("steps", "coverage"))),
        reference_both_moving_at_fault=all(np.linalg.norm(
            reference["commands"][fault]["commands"][rid]["linear"]) > .01 for rid in robots),
        observed_at_common_end=len(received) > end
        and observed["trajectory"][end]["elapsed_s"] == cooperative.WITHDRAWAL_HORIZON_S,
        both_bindings_revoked_on_schedule=len(observed["commands"]) > fault
        and observed["commands"][fault]["elapsed_s"] == cooperative.WITHDRAWAL_TIME_S
        and all(observed["commands"][fault]["motion_clearance"][rid]["reason"] == COOPERATIVE_REVOKED
                and observed["commands"][fault]["navigation"][rid][VERSION]["prior_bound"] is False for rid in robots),
    )
    result = dict(reference_diagnosis_sha256=COOPERATIVE_REFERENCE_SHA256, checks=checks,
                  max_prefix_body_delta_m=max_gap(received[:fault+1], original[:fault+1]), robots={})
    if checks["observed_at_common_end"]:
        for index, rid in enumerate(robots):
            advanced = float(np.linalg.norm(original[end, index, :2] - original[fault, index, :2]))
            gap = float(np.linalg.norm(original[end, index, :2] - received[end, index, :2]))
            checks.update({f"{rid}_reference_advanced": advanced >= .30, f"{rid}_endpoints_separated": gap >= .25})
            result["robots"][rid] = dict(reference_fault_to_end_m=advanced, endpoint_difference_m=gap)
        result.update(reference_end_coverage=reference["steps"][end]["coverage"],
                      withdrawal_end_coverage=observed["steps"][end]["coverage"])
    result["passed"] = all(checks.values())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", type=Path, required=True)
    parser.add_argument("--withdrawal", type=Path, required=True)
    parser.add_argument("--cooperative", action="store_true", help="Use the paired two-robot withdrawal control")
    args = parser.parse_args()
    result = (verify_cooperative_pair(args.control, args.withdrawal) if args.cooperative
              else verify_pair(args.control, args.withdrawal))
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    with (args.withdrawal / "paired-verification.json").open("x", encoding="utf-8") as out:
        out.write(payload)
    print(payload, end="")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
