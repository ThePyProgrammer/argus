"""Offline resident-control MuJoCo Warp graph rollout experiment (#27)."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import fields, is_dataclass
from hashlib import sha256 as array_sha256
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter
import traceback

START = perf_counter()
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mujoco
import numpy as np
import warp as wp
import mujoco_warp as mjw

from scripts.benchmark_mujoco_warp import STATE, record_vram
from scripts.benchmark_slam_gpu import sha256, timestamp, write_json, revision

STEPS, CADENCE, WORKERS = 600, 5, 8
CONTACTS_PER_WORLD, CONSTRAINTS_PER_WORLD = 96, 192
FALL_HEIGHT_M, HEADROOM_MIB = .16, 1024
HAZARD_BITS = (1 << 8) | (1 << 9) | (1 << 10) | (1 << 12)
FEET = ("FL", "FR", "RL", "RR")
ROBOTS = ("robot_a", "robot_b")


def control_sweep(recorded, worlds):
    """Unique scales around the first applied control, with world zero exact."""
    scales = np.array([1.0] + [1.0 + ((i+1)//2)*.0015*(-1 if i%2 else 1)
                               for i in range(1, worlds)], dtype=np.float64)
    controls = recorded[0][None, None, :] + scales[None, :, None] * (recorded[:, None, :] - recorded[0])
    controls[:, 0] = recorded
    return controls, scales


def contact_table(model):
    owners = []
    leg_ids = []
    floor = model.geom("floor").id
    for gid in range(model.ngeom):
        body_name = model.body(model.geom_bodyid[gid]).name
        owner = next((i for i, robot in enumerate(ROBOTS) if body_name.startswith(robot + "_")), -1)
        name = model.geom(gid).name
        leg = next((i*4+j for i, robot in enumerate(ROBOTS) for j, foot in enumerate(FEET)
                    if name == robot + "_" + foot), -1)
        owners.append(owner)
        leg_ids.append(leg)
    if sorted(leg for leg in leg_ids if leg >= 0) != list(range(8)):
        raise ValueError("Exactly eight named Go2 feet are required")
    table = np.empty((model.ngeom, model.ngeom), np.int32)
    for a in range(model.ngeom):
        for b in range(model.ngeom):
            if a == floor or b == floor:
                other = b if a == floor else a
                foot, owner = leg_ids[other], owners[other]
                bit = foot if foot >= 0 else 8+owner if owner >= 0 else 12
            elif owners[a] >= 0 and owners[b] >= 0:
                bit = 11 if owners[a] == owners[b] else 10
            else:
                bit = 12
            table[a, b] = 1 << bit
    return table


@wp.kernel
def apply_control(controls: wp.array3d(dtype=float), step: wp.array(dtype=int), ctrl: wp.array2d(dtype=float),
                  echo: wp.array3d(dtype=float)):
    world, actuator = wp.tid()
    i = step[0]
    if i < controls.shape[0]:
        value = controls[i, world, actuator]
        ctrl[world, actuator] = value
        if actuator == 0:
            echo[i, world, 0] = value
        if actuator == controls.shape[2] - 1:
            echo[i, world, 1] = value


@wp.kernel
def sample_world(step: wp.array(dtype=int), qpos: wp.array2d(dtype=float), qvel: wp.array2d(dtype=float),
                 clocks: wp.array(dtype=float), constraints: wp.array(dtype=int), start_a: int, start_b: int,
                 time_out: wp.array2d(dtype=float), fall_out: wp.array2d(dtype=int),
                 qpos_out: wp.array3d(dtype=float), qvel_out: wp.array3d(dtype=float),
                 counts: wp.array2d(dtype=int)):
    world = wp.tid()
    i = step[0]
    if i < time_out.shape[0]:
        time_out[i, world] = clocks[world]
        flags = int(0)
        if qpos[world, start_a+2] < 0.16:
            flags = flags | 1
        if qpos[world, start_b+2] < 0.16:
            flags = flags | 2
        fall_out[i, world] = flags
        wp.atomic_max(counts, i, 2, constraints[world])
        if i % 5 == 4:
            slot = i // 5
            for j in range(qpos.shape[1]):
                qpos_out[slot, world, j] = qpos[world, j]
            for j in range(qvel.shape[1]):
                qvel_out[slot, world, j] = qvel[world, j]


@wp.kernel
def sample_contacts(step: wp.array(dtype=int), nacon: wp.array(dtype=int), geom: wp.array(dtype=wp.vec2i),
                    worldids: wp.array(dtype=int), table: wp.array2d(dtype=int),
                    masks: wp.array2d(dtype=int), exact_pairs: wp.array2d(dtype=wp.uint32),
                    counts: wp.array2d(dtype=int)):
    j = wp.tid()
    i = step[0]
    if i < masks.shape[0] and j < nacon[0]:
        pair = geom[j]
        world = worldids[j]
        if pair[0] < 0 or pair[1] < 0 or pair[0] >= table.shape[0] or pair[1] >= table.shape[0] or world < 0 or world >= masks.shape[1]:
            wp.atomic_add(counts, i, 3, 1)
        else:
            wp.atomic_or(masks, i, world, table[pair[0], pair[1]])
            if world == 0:
                key = wp.min(pair[0], pair[1]) * table.shape[0] + wp.max(pair[0], pair[1])
                wp.atomic_or(exact_pairs, i, key//32, wp.uint32(1) << wp.uint32(key%32))


@wp.kernel
def finish_step(step: wp.array(dtype=int), nacon: wp.array(dtype=int), ncollision: wp.array(dtype=int),
                counts: wp.array2d(dtype=int)):
    i = step[0]
    if i < counts.shape[0]:
        counts[i, 0] = nacon[0]
        counts[i, 1] = ncollision[0]
    step[0] = i+1


def data_arrays(value):
    """Enumerate the pinned Data and nested array storage for pointer-stable reset."""
    if isinstance(value, wp.array):
        if value.size:
            yield value
    elif is_dataclass(value):
        for field in fields(value):
            yield from data_arrays(getattr(value, field.name))


def load_fixture(path, worlds, steps, report):
    manifest = dict(line.split("  ", 1)[::-1] for line in (path / "input-sha256.txt").read_text().splitlines())
    for name in ("scene.mjb", "replay.npz", "input.json"):
        if sha256(path/name) != manifest[name]:
            raise ValueError(f"Frozen fixture digest failure: {name}")
    report["input_sha256"] = {name: manifest[name] for name in ("scene.mjb", "replay.npz", "input.json")}
    config = json.loads((path / "input.json").read_text())
    model = mujoco.MjModel.from_binary_path(str(path / "scene.mjb"))
    if model.nflex or model.nplugin or model.nu != 24 or config["config"]["sim_steps_per_frame"] != CADENCE:
        raise ValueError("Unsupported non-frozen rigid two-Go2 fixture")
    with np.load(path/"replay.npz") as saved:
        initial, recorded, expected_times = saved["states"][0], saved["controls"][:steps], saved["physics_times"][:steps]
    if len(recorded) != steps or not np.allclose(expected_times, config["boot_elapsed_s"]+model.opt.timestep*np.arange(1, steps+1), atol=1e-10, rtol=0):
        raise ValueError("Frozen control and physics clock sequences differ")
    controls, scales = control_sweep(recorded, worlds)
    if not np.isfinite(controls).all() or np.any(controls < model.actuator_ctrlrange[:, 0]) or np.any(controls > model.actuator_ctrlrange[:, 1]):
        raise ValueError("Control sweep exceeds the authored actuator range")
    report["control_sha256_float64"] = array_sha256(controls.tobytes()).hexdigest()
    report["control_sha256_float32"] = array_sha256(controls.astype(np.float32).tobytes()).hexdigest()
    report["scales"] = scales.tolist()
    starts = tuple(config["qpos_starts"][robot] for robot in ROBOTS)
    report["root_starts"] = list(starts)
    return model, initial, controls, expected_times, starts, contact_table(model)


def initialize(model, data, state):
    mujoco.mj_resetData(model, data)
    mujoco.mj_setState(model, data, state, STATE)
    mujoco.mj_forward(model, data)


def pair_bits(pairs, ngeom):
    out = np.zeros((ngeom*ngeom+31)//32, dtype=np.uint32)
    if pairs.size:
        keys = np.minimum(pairs[:, 0], pairs[:, 1])*ngeom + np.maximum(pairs[:, 0], pairs[:, 1])
        np.bitwise_or.at(out, keys//32, np.uint32(1) << (keys%32).astype(np.uint32))
    return out


def classic_world(model, data, controls, starts, table, exact):
    steps, nq, nv = len(controls), model.nq, model.nv
    result = dict(qpos=np.empty((steps//CADENCE, nq)), qvel=np.empty((steps//CADENCE, nv)),
                  time=np.empty(steps), falls=np.empty(steps, np.int32), masks=np.empty(steps, np.int32),
                  counts=np.zeros((steps, 4), np.int32), echo=np.empty((steps, 2)))
    if exact:
        result["pairs"] = np.empty((steps, (model.ngeom*model.ngeom+31)//32), np.uint32)
    for i, control in enumerate(controls):
        data.ctrl[:] = control
        result["echo"][i] = data.ctrl[[0, -1]]
        mujoco.mj_step(model, data)
        result["time"][i] = data.time
        result["falls"][i] = int(data.qpos[starts[0]+2]<FALL_HEIGHT_M) | (2*int(data.qpos[starts[1]+2]<FALL_HEIGHT_M))
        pairs = np.asarray(data.contact.geom)
        if len(pairs) != data.ncon or (pairs < 0).any() or (pairs >= model.ngeom).any():
            raise ValueError("Unexpected CPU contact geometry layout")
        result["masks"][i] = np.bitwise_or.reduce(table[pairs[:,0], pairs[:,1]], initial=0)
        result["counts"][i, (0, 2)] = data.ncon, data.nefc
        if exact:
            result["pairs"][i] = pair_bits(pairs, model.ngeom)
        if i%CADENCE == CADENCE-1:
            result["qpos"][i//CADENCE] = data.qpos
            result["qvel"][i//CADENCE] = data.qvel
    result["warnings"] = np.asarray(data.warning.number).copy()
    return result


class ClassicRollout:
    def __init__(self, model, initial, controls, starts, table, workers, report):
        self.model, self.initial, self.controls, self.starts, self.table = model, initial, controls, starts, table
        self.worlds = controls.shape[1]
        self.data = [mujoco.MjData(model) for _ in range(self.worlds)]
        self.workers = min(workers, self.worlds)
        self.pool = ThreadPoolExecutor(max_workers=self.workers) if self.workers > 1 else None
        report["classic_workers"] = self.workers
        before = perf_counter()
        self.reset()
        for d in self.data:
            mujoco.mj_step(model,d)
        report["jit_or_warm_step_ms"] = (perf_counter()-before)*1000

    def reset(self):
        for data in self.data:
            initialize(self.model, data, self.initial)

    def one(self, world):
        return classic_world(self.model, self.data[world], self.controls[:,world], self.starts, self.table, world==0)

    def run(self):
        rows = list(self.pool.map(self.one, range(self.worlds))) if self.pool else [self.one(i) for i in range(self.worlds)]
        result = {key: np.stack([row[key] for row in rows],axis=1) for key in ("qpos","qvel","time","falls","masks","echo")}
        counts = np.stack([row["counts"] for row in rows],axis=1)
        result["counts"] = np.stack([counts[:,:,0].sum(axis=1), counts[:,:,1].sum(axis=1), counts[:,:,2].max(axis=1), counts[:,:,3].sum(axis=1)],axis=1)
        result["pairs"] = rows[0]["pairs"]
        result["warnings"] = np.stack([row["warnings"] for row in rows])
        return result

    def close(self):
        if self.pool:
            self.pool.shutdown()


class GpuRollout:
    def __init__(self, model, initial, controls, starts, table, graph, report):
        self.device = wp.get_device("cuda:0")
        self.steps, self.worlds, self.nu = controls.shape
        self.starts = starts
        data = mujoco.MjData(model)
        initialize(model, data, initial)
        self.model = mjw.put_model(model)
        self.data = mjw.put_data(model,data,nworld=self.worlds,nconmax=CONTACTS_PER_WORLD,
                                 nccdmax=CONTACTS_PER_WORLD,njmax=CONSTRAINTS_PER_WORLD)
        d = self.data
        report["capacity"] = dict(contacts=d.naconmax, ccd_contacts=d.naccdmax, constraints=d.njmax)
        report["graph_conditional"] = self.model.opt.graph_conditional
        self.snapshot = [(array,wp.clone(array)) for array in data_arrays(d)]
        before = perf_counter()
        self.controls = wp.array(controls.astype(np.float32),dtype=wp.float32,device=self.device)
        self.table = wp.array(table,dtype=wp.int32,device=self.device)
        wp.synchronize_device(self.device)
        report["control_upload_ms"] = (perf_counter()-before)*1000
        report["control_upload_bytes"] = controls.size*4
        self.step = wp.zeros(1,dtype=wp.int32,device=self.device)
        dims = (self.steps,self.worlds)
        self.outputs = dict(qpos=wp.zeros((self.steps//CADENCE,self.worlds,model.nq),dtype=wp.float32),
                            qvel=wp.zeros((self.steps//CADENCE,self.worlds,model.nv),dtype=wp.float32),
                            time=wp.zeros(dims,dtype=wp.float32), falls=wp.zeros(dims,dtype=wp.int32),
                            masks=wp.zeros(dims,dtype=wp.int32), echo=wp.zeros((*dims,2),dtype=wp.float32),
                            pairs=wp.zeros((self.steps,(model.ngeom*model.ngeom+31)//32),dtype=wp.uint32),
                            counts=wp.zeros((self.steps,4),dtype=wp.int32))
        before = perf_counter()
        self.substep()
        wp.synchronize_device(self.device)
        report["jit_or_warm_step_ms"] = (perf_counter()-before)*1000
        self.reset()
        self.graph = None
        report["graph_capture_ms"] = 0.0
        if graph:
            before = perf_counter()
            with wp.ScopedCapture(device=self.device) as capture:
                self.substep()
            wp.synchronize_device(self.device)
            self.graph = capture.graph
            report["graph_capture_ms"] = (perf_counter()-before)*1000
        self.reset()
        report["reset_snapshot_bytes"] = sum(array.size*wp.types.type_size_in_bytes(array.dtype) for array,_ in self.snapshot)

    def reset(self):
        for target, snapshot in self.snapshot:
            wp.copy(target,snapshot)
        self.step.zero_()
        for array in self.outputs.values():
            array.zero_()
        wp.synchronize_device(self.device)

    def substep(self):
        d, out = self.data, self.outputs
        wp.launch(apply_control,dim=(self.worlds,self.nu),inputs=[self.controls,self.step,d.ctrl,out["echo"]],device=self.device)
        mjw.step(self.model,d)
        wp.launch(sample_world,dim=self.worlds,inputs=[self.step,d.qpos,d.qvel,d.time,d.nefc,*self.starts,
                  out["time"],out["falls"],out["qpos"],out["qvel"],out["counts"]],device=self.device)
        wp.launch(sample_contacts,dim=d.naconmax,inputs=[self.step,d.nacon,d.contact.geom,d.contact.worldid,self.table,
                  out["masks"],out["pairs"],out["counts"]],device=self.device)
        wp.launch(finish_step,dim=1,inputs=[self.step,d.nacon,d.ncollision,out["counts"]],device=self.device)

    def run(self):
        for _ in range(self.steps):
            if self.graph is None:
                self.substep()
            else:
                wp.capture_launch(self.graph)
        wp.synchronize_device(self.device)

    def transfer(self):
        result = {name:value.numpy() for name,value in self.outputs.items()}
        result["step_index"] = self.step.numpy()
        result["final_ctrl"] = self.data.ctrl.numpy()
        wp.synchronize_device(self.device)
        return result

    def close(self):
        wp.synchronize_device(self.device)


def capacity_exceedances(counts, capacity):
    return int(np.count_nonzero((counts[:,0]>=capacity["contacts"]) |
                               (counts[:,1]>=min(capacity["contacts"],capacity["ccd_contacts"])) |
                               (counts[:,2]>=capacity["constraints"]) | (counts[:,3]!=0)))


def score(result, controls, times, initial_qpos, starts, capacity=None):
    expected_echo = controls[:,:,[0,-1]].astype(result["echo"].dtype)
    if not np.array_equal(result["echo"],expected_echo):
        raise ValueError("Applied-control index/world echo mismatch")
    if capacity is not None:
        if result["step_index"].tolist() != [len(controls)] or not np.array_equal(result["final_ctrl"],controls[-1].astype(np.float32)):
            raise ValueError("Final GPU control or step index mismatch")
    if not all(np.isfinite(result[k]).all() for k in ("qpos","qvel","time")):
        raise ValueError("Nonfinite rollout state")
    time_error = float(np.max(np.abs(result["time"]-times[:,None])))
    if time_error > (5e-5 if capacity else 1e-10):
        raise ValueError("Rollout clock did not reach the expected horizon")
    feet = (result["masks"][:,:,None] & (1<<np.arange(8)))!=0
    roots = np.stack([result["qpos"][:,:,start:start+3] for start in starts],axis=2)
    initial_roots = np.asarray([initial_qpos[start:start+3] for start in starts])
    hazards = (result["masks"] & HAZARD_BITS)!=0
    capacity_errors = capacity_exceedances(result["counts"],capacity) if capacity else 0
    warnings = int(np.sum(result.get("warnings",0)))
    return dict(max_clock_error_s=time_error, end_displacement_m=np.linalg.norm(roots[-1]-initial_roots,axis=-1).tolist(),
                foot_duty=feet.mean(axis=0).tolist(), foot_transitions=np.count_nonzero(feet[1:]!=feet[:-1],axis=0).tolist(),
                hazard_any=hazards.any(axis=0).tolist(), hazard_steps=hazards.sum(axis=0).tolist(),
                hazard_categories=[np.any((result["masks"] & (1<<bit))!=0,axis=0).tolist() for bit in (8,9,10,12)],
                fall_any=(result["falls"]!=0).any(axis=0).tolist(), max_counts=result["counts"].max(axis=0).tolist(),
                capacity_exceedances=capacity_errors, cpu_warning_count=warnings)


def compare(a,b,starts):
    roots = [np.stack([r["qpos"][:,:,s:s+7] for s in starts],axis=2).astype(np.float64) for r in (a,b)]
    diff = np.linalg.norm(roots[0][...,:3]-roots[1][...,:3],axis=-1)
    qa,qb = roots[0][...,3:],roots[1][...,3:]
    dot = np.sum(qa*qb,axis=-1)/(np.linalg.norm(qa,axis=-1)*np.linalg.norm(qb,axis=-1))
    angles = np.rad2deg(2*np.arccos(np.clip(np.abs(dot),0,1)))
    feet = [(r["masks"][:,:,None]&(1<<np.arange(8)))!=0 for r in (a,b)]
    transitions = [np.count_nonzero(f[1:]!=f[:-1],axis=0) for f in feet]
    hazard_equal = all(np.array_equal(np.any((a["masks"]&(1<<bit))!=0,axis=0),
                                      np.any((b["masks"]&(1<<bit))!=0,axis=0)) for bit in (8,9,10,12))
    return dict(max_root_m=float(diff.max()), max_root_deg=float(angles.max()),
                max_final_root_m=float(diff[-1].max()), max_qpos_abs=float(np.max(np.abs(a["qpos"]-b["qpos"]))),
                max_qvel_abs=float(np.max(np.abs(a["qvel"]-b["qvel"]))),
                foot_duty_max_abs=float(np.max(np.abs(feet[0].mean(axis=0)-feet[1].mean(axis=0)))),
                foot_transition_max_abs=int(np.max(np.abs(transitions[0]-transitions[1]))),
                hazard_any_equal=hazard_equal, fall_any_equal=all(np.array_equal(np.any((a["falls"]&(1<<bit))!=0,axis=0),
                                                                                np.any((b["falls"]&(1<<bit))!=0,axis=0)) for bit in (0,1)),
                exact_pair_step_mismatches_world0=int(np.count_nonzero(np.any(a["pairs"]!=b["pairs"],axis=1))),
                contact_mask_step_world_mismatches=int(np.count_nonzero(a["masks"]!=b["masks"])))


def repeat_gate(comparison):
    return (comparison["max_root_m"]<=.001 and comparison["max_root_deg"]<=.1 and comparison["max_qpos_abs"]<=.005
            and comparison["max_qvel_abs"]<=.05 and comparison["foot_duty_max_abs"]<=.02
            and comparison["foot_transition_max_abs"]<=2 and comparison["hazard_any_equal"] and comparison["fall_any_equal"])


def motion_gate(comparison):
    return (comparison["max_root_m"]<=.01 and comparison["max_root_deg"]<=1.0 and comparison["max_final_root_m"]<=.01
            and comparison["hazard_any_equal"] and comparison["fall_any_equal"])


def contact_gate(comparison):
    return motion_gate(comparison) and comparison["foot_duty_max_abs"]<=.05 and comparison["foot_transition_max_abs"]<=4


def free_mib():
    return int(subprocess.check_output(["nvidia-smi","--id=0","--query-gpu=memory.free","--format=csv,noheader,nounits"],text=True).strip())


def run(args, output, report):
    before = perf_counter()
    model, initial, controls, times, starts, table = load_fixture(args.input,args.worlds,args.steps,report)
    initial_data = mujoco.MjData(model)
    initialize(model,initial_data,initial)
    report["input_setup_ms"] = (perf_counter()-before)*1000
    gpu = args.mode in ("eager","graph")
    report["headroom_before_mib"] = free_mib() if gpu else None
    if gpu and report["headroom_before_mib"]<HEADROOM_MIB:
        raise RuntimeError("Insufficient sampled memory before allocation")
    before = perf_counter()
    runner = (GpuRollout(model,initial,controls,starts,table,args.mode=="graph",report) if gpu else
              ClassicRollout(model,initial,controls,starts,table,1 if args.mode=="classic-serial" else WORKERS,report))
    report["startup_ms"] = (perf_counter()-START)*1000
    report["runner_setup_ms"] = (perf_counter()-before)*1000
    report["headroom_after_allocation_mib"] = free_mib() if gpu else None
    report["runs"] = []
    results = []
    try:
        if gpu and report["headroom_after_allocation_mib"]<HEADROOM_MIB:
            raise RuntimeError("Insufficient sampled memory after allocation")
        for i in range(args.repeats):
            start = perf_counter()
            runner.reset()
            reset_end = perf_counter()
            result = runner.run()
            run_end = perf_counter()
            if gpu:
                result = runner.transfer()
            transfer_end = perf_counter()
            scores = score(result,controls,times,initial_data.qpos,starts,report.get("capacity"))
            finish = perf_counter()
            row = dict(repeat=i+1,reset_ms=(reset_end-start)*1000,physics_and_collection_ms=(run_end-reset_end)*1000,
                       transfer_ms=(transfer_end-run_end)*1000,score_ms=(finish-transfer_end)*1000,
                       wall_ms=(finish-start)*1000,world_steps_per_s=args.worlds*args.steps/(finish-start),
                       rollouts_per_s=args.worlds/(finish-start),transfer_bytes=sum(v.nbytes for v in result.values()) if gpu else 0,
                       score=scores)
            report["runs"].append(row)
            results.append(result)
            np.savez_compressed(output/f"rollout-{i+1}.npz",**result)
            write_json(output/"partial.json",report)
        if len(results)>1:
            report["reset_comparisons"] = [compare(results[0],r,starts) for r in results[1:]]
            report["reset_gate"] = all(repeat_gate(r) for r in report["reset_comparisons"])
        for row in report["runs"]:
            if row["score"]["capacity_exceedances"] or row["score"]["cpu_warning_count"]:
                report["capacity_gate"] = False
                break
        else:
            report["capacity_gate"] = True
    finally:
        runner.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--mode",choices=("classic-serial","classic-parallel","eager","graph"),required=True)
    parser.add_argument("--worlds",type=int,choices=(1,8,32,64),required=True)
    parser.add_argument("--steps",type=int,choices=(10,STEPS),default=STEPS)
    parser.add_argument("--repeats",type=int,choices=(1,2),default=2)
    parser.add_argument("--pair",type=int,default=1)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    report = dict(status="started",started_at=timestamp(),revision=revision(),mode=args.mode,worlds=args.worlds,
                  steps=args.steps,repeats=args.repeats,pair=args.pair,versions=dict(mujoco=mujoco.__version__,
                  mujoco_warp=version("mujoco-warp"),warp=wp.__version__,numpy=np.__version__))
    try:
        if tuple(report["versions"].values()) != ("3.6.0","3.6.0","1.12.0","2.4.3"):
            raise RuntimeError("Pinned optional runtime versions required")
        if args.mode in ("eager","graph"):
            with record_vram(args.output,report),wp.ScopedDevice("cuda:0"):
                run(args,args.output,report)
            devices = report["vram"].get("devices",{})
            report["headroom_gate"] = bool(devices) and min(d["min_free_mib"] for d in devices.values())>=HEADROOM_MIB
        else:
            run(args,args.output,report)
        report["status"] = "completed"
    except BaseException:
        report.update(status="failed",error=traceback.format_exc())
        raise
    finally:
        report["ended_at"] = timestamp()
        write_json(args.output/"report.json",report)


if __name__ == "__main__":
    main()
