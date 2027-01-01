"""Reproduce the #22 host contact-field discrepancy on the frozen single world."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from time import perf_counter
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mujoco
import mujoco_warp as mjw
import numpy as np
import warp as wp

from scripts.benchmark_mujoco_warp import STATE, contact_pairs
from scripts.benchmark_slam_gpu import sha256, timestamp, write_json, revision


def canonical(pairs):
    return sorted({tuple(sorted(map(int, pair))) for pair in pairs})


def legacy(data):
    # Intentionally reproduce the deprecated pre-#27 diagnostic.
    return sorted({tuple(sorted((int(c.geom1),int(c.geom2)))) for c in data.contact[:data.ncon]})


def audit(source, previous, report):
    manifest = dict(line.split("  ",1)[::-1] for line in (source/"input-sha256.txt").read_text().splitlines())
    for name in ("scene.mjb","replay.npz","input.json"):
        if sha256(source/name)!=manifest[name]:
            raise ValueError(f"Frozen input digest failed: {name}")
    report["source_sha256"] = {name:manifest[name] for name in ("scene.mjb","replay.npz","input.json")}
    model = mujoco.MjModel.from_binary_path(str(source/"scene.mjb"))
    config = json.loads((source/"input.json").read_text())
    starts = tuple(config["qpos_starts"].values())
    with np.load(source/"replay.npz") as saved:
        state, controls = saved["states"][0],saved["controls"]
    original = json.loads(previous.read_text())
    old_rows = [canonical(row["contact_pairs"]) for step in original["trajectory"] for row in step["substeps"]]
    if len(old_rows)!=len(controls) or len(controls)!=600:
        raise ValueError("The frozen 600-step continuity replay is required")
    report["previous_report_sha256"] = sha256(previous)
    def initial():
        data = mujoco.MjData(model)
        mujoco.mj_setState(model,data,state,STATE)
        mujoco.mj_forward(model,data)
        return data
    with wp.ScopedDevice("cuda:0"):
        host,cpu = initial(),initial()
        wm,wd = mjw.put_model(model),mjw.put_data(model,host,nworld=1)
        control_buffer = wp.empty(wd.ctrl.shape,dtype=wp.float32,device="cpu")
        report["capacity"] = dict(contacts=wd.naconmax,constraints=wd.njmax)
        for i,control in enumerate(controls):
            cpu.ctrl[:] = control
            mujoco.mj_step(model,cpu)
            control_buffer.numpy()[:] = control
            wp.copy(wd.ctrl,control_buffer)
            mjw.step(wm,wd)
            wp.synchronize_device()
            count = int(wd.nacon.numpy()[0])
            if count>wd.naconmax or int(wd.ncollision.numpy()[0])>wd.naconmax or int(wd.nefc.numpy()[0])>wd.njmax:
                raise RuntimeError("Overflow would invalidate contact-field comparison")
            native = canonical(wd.contact.geom.numpy()[:count][wd.contact.worldid.numpy()[:count]==0])
            mjw.get_data_into(host,model,wd)
            report["rows"].append(dict(step=i+1,classic=contact_pairs(cpu),classic_legacy=legacy(cpu),
                device=native,readback=contact_pairs(host),legacy=legacy(host),archived_legacy=old_rows[i],
                root_difference_m=float(max(np.linalg.norm(cpu.qpos[s:s+3]-host.qpos[s:s+3]) for s in starts))))
    comparisons = (("classic","device"),("device","readback"),("device","legacy"),
                   ("classic","classic_legacy"),("legacy","archived_legacy"),("classic","legacy"))
    report["differences"] = {f"{a}_vs_{b}":sum(row[a]!=row[b] for row in report["rows"]) for a,b in comparisons}
    report["max_root_difference_m"] = max(row["root_difference_m"] for row in report["rows"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--previous-report",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    start = perf_counter()
    report = dict(status="started",started_at=timestamp(),revision=revision(),rows=[])
    try:
        audit(args.input,args.previous_report,report)
        report["status"] = "completed"
    except BaseException:
        report.update(status="failed",error=traceback.format_exc())
        raise
    finally:
        report.update(ended_at=timestamp(),wall_s=perf_counter()-start)
        write_json(args.output/"report.json",report)


if __name__=="__main__":
    main()
