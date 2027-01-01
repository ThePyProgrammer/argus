"""Paired dashboard accelerator and independent GPU companion workload (#35)."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256 as hash_bytes
from importlib.metadata import version
import json
from pathlib import Path
import sys
from time import perf_counter, time_ns, sleep
import traceback

START = perf_counter()
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mujoco
import numpy as np

from scripts.benchmark_mujoco_warp import ClassicCamera, WarpCamera, STATE, camera_settings, record_vram
from scripts.benchmark_slam_gpu import (correspondences, pipeline, registration_row, rejection_cases,
                                        read_replay, sha256, timestamp, revision, write_json)
from src.bridge.sensor_types import SensorFrame

WORLDS = 32
RENDER_INDICES = (0, 40, 80)
CPU_REFERENCE_SHA = "014c27a9fe2a15c1fa0a572a7dbaa567976538c7f0a11f4b6b03b58b4146f150"
GRAPH_REFERENCE_SHA = "386c1d39e92fbe5de33ad272d627e4bdcc68b7973e2848fa5218744cc05c0ed2"
RENDER_REFERENCE_SHA = "ec77183a827d85f31f979755fa1491265c4bc5fb5bb5de2dbecb3305f57ff9a7"


def frozen_model(path):
    manifest = dict(line.split("  ", 1)[::-1] for line in (path/"input-sha256.txt").read_text().splitlines())
    for name in ("scene.mjb", "replay.npz", "input.json"):
        if sha256(path/name) != manifest[name]:
            raise ValueError(f"Frozen fixture digest mismatch: {name}")
    model = mujoco.MjModel.from_binary_path(str(path/"scene.mjb"))
    with np.load(path/"replay.npz") as saved:
        states = saved["states"]
    return model, mujoco.MjData(model), states


def wait_marker(path, timeout=180):
    end = perf_counter()+timeout
    while not path.exists():
        if perf_counter()>end:
            raise TimeoutError(f"Missing coordination marker {path}")
        sleep(.05)


def summarize(rows, timing_fields):
    return {key:dict(median=float(np.median(values)),p95=float(np.percentile(values,95)))
            for key in timing_fields for values in [[r[key] for r in rows]]}


def dashboard(args, report, output):
    import torch
    from scripts.benchmark_yolo_gpu import (ARCHIVE_SHA, WEIGHT_SHA, YOLOv11Backend, detect, diagnostics,
                                           diagnostic_images, render_one, verify_backend)

    frames,width,height=read_replay(args.archive,report)
    if report["archive_sha256"]!=ARCHIVE_SHA or sha256(args.weights)!=WEIGHT_SHA:
        raise ValueError("Frozen RGB-D archive or checkpoint changed")
    report["weight_sha256"]=WEIGHT_SHA
    torch.set_num_threads(4)
    if torch.get_num_interop_threads()!=1:
        torch.set_num_interop_threads(1)
    report["torch_threads"]=dict(intraop=torch.get_num_threads(),interop=torch.get_num_interop_threads())
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    if args.device=="cuda:0" and not torch.cuda.is_available():
        raise RuntimeError("Explicit CUDA detector unavailable")
    before=perf_counter()
    backend=YOLOv11Backend(str(args.weights),device=args.device)
    backend._yolo.overrides.update(imgsz=640,iou=.7,rect=True,half=False,max_det=300)
    if args.device=="cuda:0":
        torch.cuda.synchronize()
    report["model_init_ms"]=(perf_counter()-before)*1000
    report["parameter_device"]=str(next(backend.model.parameters()).device)
    if report["parameter_device"]!=args.device:
        raise ValueError("YOLO parameters on unintended device")
    mixed=list(diagnostic_images(args))
    report["mixed_input_manifest"]=[dict(id=identity,sha256=hash_bytes(img.tobytes()).hexdigest()) for identity,img,_ in mixed]
    model,data,states=frozen_model(args.replay)
    camera=ClassicCamera(model,[0,1],width,height,args.expected_gl,report)
    report["rows"]=[]
    try:
        consumers=[pipeline(width,height,float(fovy)) for fovy in frames["fovy"]]
        with correspondences(args.slam,report),ThreadPoolExecutor(max_workers=1) as executor:
            if args.companion:
                wait_marker(args.companion/"ready")
                (args.companion/"start").write_text("start\n")
            for index in range(120):
                now=float(frames["time_s"][index])
                inputs=[SensorFrame(frames["rgb"][index,slot],frames["depth"][index,slot],None,now,
                                    body_from_camera=frames["mounts"][slot]) for slot in range(2)]
                sample=index%len(mixed)
                detector_inputs=[inputs[0],SensorFrame(mixed[sample][1],None,None,now)]
                mujoco.mj_setState(model,data,states[index+1],STATE)
                mujoco.mj_forward(model,data)
                epoch=time_ns(); start=perf_counter(); jobs=[]; rendered=[]
                for slot,frame in enumerate(detector_inputs):
                    rendered.append(render_one(camera,data,slot))
                    ready=perf_counter()
                    jobs.append(executor.submit(detect,backend,frame,ready,args.device,f"{index}:{slot}"))
                capture_end=perf_counter()
                poses=[consumer.process_frame(frame) for consumer,frame in zip(consumers,inputs)]
                slam_end=perf_counter()
                detections=[job.result() for job in jobs]
                end=perf_counter(); end_epoch=time_ns()
                row=dict(index=index,sim_time_s=now,warmup=index<20,start_ns=epoch,end_ns=end_epoch,
                         detections=detections,camera_1_detector_substitution=report["mixed_input_manifest"][sample],
                         pose=np.asarray(poses).tolist(),reference=frames["reference"][index].tolist(),
                         decisions=[registration_row(consumer) for consumer in consumers],
                         step_ms=(end-start)*1000,capture_ms=(capture_end-start)*1000,
                         slam_ms=(slam_end-capture_end)*1000,capture_to_pose_ms=(slam_end-start)*1000,
                         rgb_exact=[bool(np.array_equal(color,frame.rgb)) for (color,_),frame in zip(rendered,inputs)],
                         depth_exact=[bool(np.array_equal(depth,frame.depth)) for (_,depth),frame in zip(rendered,inputs)])
                report["rows"].append(row)
                if index==0:
                    report["predictor"]=verify_backend(backend,args.device)
                    report["startup_to_first_pair_ms"]=(end-START)*1000
                if index%20==19:
                    write_json(output/"partial.json",report)
            report["timed_start_ns"]=report["rows"][20]["start_ns"]
            report["timed_end_ns"]=report["rows"][-1]["end_ns"]
            if args.companion:
                (args.companion/"stop").write_text("stop\n")
            report["rejections"]=rejection_cases()
        report["diagnostics"]=diagnostics(args,backend)
    finally:
        if args.companion:
            (args.companion/"stop").write_text("stop\n")
        camera.close()
    identities=[item["id"] for row in report["rows"] for item in row["detections"]]
    if identities!=[f"{i}:{slot}" for i in range(120) for slot in (0,1)]:
        raise ValueError("Detector frame identity mismatch")
    if any(row["accepted"] for row in report["rejections"].values()):
        raise ValueError("Unsupported SLAM fixture accepted")
    timed=report["rows"][20:]
    report["stages"]=summarize(timed,("step_ms","capture_ms","slam_ms","capture_to_pose_ms"))
    report["stages"].update(summarize([d for row in timed for d in row["detections"]],
                                      ("queue_ms","inference_ms","frame_to_detection_ms")))
    report["pairs_per_s"]=100000/sum(r["step_ms"] for r in timed)
    report["missing_or_duplicate"]=0;report["pending_at_next_step"]=0
    if args.device=="cuda:0":
        report["allocator"]=dict(peak_allocated_bytes=torch.cuda.max_memory_allocated(),peak_reserved_bytes=torch.cuda.max_memory_reserved())


def companion(args, report, output):
    import warp as wp
    from scripts.benchmark_warp_graph_rollout import (GpuRollout,load_fixture,initialize,score,compare,
                                                     motion_gate,contact_gate,repeat_gate,free_mib)
    from scripts.benchmark_warp_readback import DevicePrepare,collect_host,collect_device,verify_arrays

    if (sha256(args.cpu_reference)!=CPU_REFERENCE_SHA or sha256(args.graph_reference)!=GRAPH_REFERENCE_SHA
            or sha256(args.render_reference)!=RENDER_REFERENCE_SHA):
        raise ValueError("Companion reference hash differs")
    with np.load(args.cpu_reference) as saved:
        cpu_ref={k:saved[k] for k in saved.files}
    with np.load(args.graph_reference) as saved:
        graph_ref={k:saved[k] for k in saved.files}
    previous=json.loads(args.render_reference.read_text())
    expected_hashes={i:previous["rows"][i]["outputs"]["full"]["sha256"] for i in RENDER_INDICES}
    report["expected_render_hashes"]=expected_hashes
    report["headroom_before_mib"]=free_mib()
    if report["headroom_before_mib"]<1024:
        raise RuntimeError("Insufficient headroom for companion")
    model,initial,controls,times,starts,table=load_fixture(args.replay,WORLDS,600,report)
    init=mujoco.MjData(model); initialize(model,init,initial)
    rollout=GpuRollout(model,initial,controls,starts,table,True,report)
    render_model,data,states=frozen_model(args.replay)
    ids=[0,1];width,height=320,240;crop=(0,0,width,height)
    mujoco.mj_setState(render_model,data,states[1],STATE);mujoco.mj_forward(render_model,data)
    camera=WarpCamera(render_model,data,ids,width,height,WORLDS,report)
    far=camera_settings(render_model,ids,width,height)["far_m"]
    preparer=DevicePrepare(camera.rc.rgb_data,camera.rc.depth_data,camera.offsets,WORLDS,width,height,crop,far,camera.device)
    report["headroom_after_mib"]=free_mib()
    if report["headroom_after_mib"]<1024:
        raise RuntimeError("Insufficient companion headroom after allocation")
    def render_state(index):
        mujoco.mj_setState(render_model,data,states[index+1],STATE);mujoco.mj_forward(render_model,data)
        return camera.render_only(data,WORLDS)
    try:
        report["preflight"]=[]
        for index in RENDER_INDICES:
            render_state(index)
            # Use the exact timestamp from the prior frozen artifact schema.
            sim=previous["rows"][index]["sim_time_s"]
            a,blob_a,_=collect_host(camera,crop,far,ids,sim)
            b,blob_b,_=collect_device(preparer,crop,ids,sim)
            verify_arrays(a,b)
            digest=hash_bytes(blob_b).hexdigest()
            if blob_a!=blob_b or digest!=expected_hashes[index]:
                raise ValueError(f"Companion RGB-D preflight differs at index {index}")
            report["preflight"].append(dict(index=index,sha256=digest))
            del a,b,blob_a,blob_b
        def cycle(index):
            epoch=time_ns();before=perf_counter()
            rollout.reset();reset_end=perf_counter();rollout.run();run_end=perf_counter()
            data_out=rollout.transfer();transfer_end=perf_counter()
            scored=score(data_out,controls,times,init.qpos,starts,report["capacity"])
            classic_cmp=compare(cpu_ref,data_out,starts);graph_cmp=compare(graph_ref,data_out,starts)
            if not (motion_gate(classic_cmp) and contact_gate(classic_cmp) and repeat_gate(graph_cmp)) or scored["capacity_exceedances"]:
                raise ValueError("Companion graph scorer gate failed")
            score_end=perf_counter()
            state_index=RENDER_INDICES[index%len(RENDER_INDICES)]
            render=render_state(state_index)
            arrays,blob,stages=collect_device(preparer,crop,ids,previous["rows"][state_index]["sim_time_s"])
            digest=hash_bytes(blob).hexdigest()
            if digest!=expected_hashes[state_index]:
                raise ValueError("Companion RGB-D artifact digest changed")
            end=perf_counter()
            return dict(index=index,start_ns=epoch,end_ns=time_ns(),reset_ms=(reset_end-before)*1000,
                        graph_ms=(run_end-reset_end)*1000,transfer_ms=(transfer_end-run_end)*1000,
                        score_ms=(score_end-transfer_end)*1000,render=render,prepare=stages,
                        wall_ms=(end-before)*1000,render_index=state_index,render_sha256=digest,
                        classic_compare=classic_cmp,graph_compare=graph_cmp,capacity=scored["max_counts"],valid=True)
        report["warmup_cycle"]=cycle(0)
        report["startup_ms"]=(perf_counter()-START)*1000
        report["cycles"]=[]
        if args.companion:
            (output/"ready").write_text("ready\n")
            wait_marker(output/"start")
        index=0
        while (not (output/"stop").exists()) if args.companion else index<args.cycles:
            report["cycles"].append(cycle(index));index+=1
            write_json(output/"partial.json",report)
        if not report["cycles"]:
            raise ValueError("Companion did not finish a cycle")
        report["stages"]=summarize(report["cycles"],("reset_ms","graph_ms","transfer_ms","score_ms","wall_ms"))
        report["cycles_per_s"]=1000*len(report["cycles"])/sum(row["wall_ms"] for row in report["cycles"])
    finally:
        rollout.close();camera.close()


def overlap(rows,start,end):
    """Companion cycles are serial; return intersected duration and complete cycles."""
    if end<=start:
        raise ValueError("Invalid dashboard timing window")
    if any(a["end_ns"]>b["start_ns"] for a,b in zip(rows,rows[1:])):
        raise ValueError("Companion intervals overlap")
    covered=sum(max(0,min(end,row["end_ns"])-max(start,row["start_ns"])) for row in rows)
    complete=sum(start<=row["start_ns"] and row["end_ns"]<=end for row in rows)
    return dict(fraction=covered/(end-start),complete_cycles=complete,pass_gate=covered/(end-start)>=.80 and complete>=1)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=("dashboard","companion"),required=True)
    parser.add_argument("--output",type=Path,required=True)
    for name in ("replay","archive","weights","coco","bus","cpu-reference","graph-reference","render-reference"):
        parser.add_argument(f"--{name}",type=Path)
    parser.add_argument("--slam",choices=("cpu","cuda"),default="cpu")
    parser.add_argument("--device",choices=("cpu","cuda:0"),default="cpu")
    parser.add_argument("--expected-gl",default="NVIDIA")
    parser.add_argument("--companion",type=Path,help="Loaded mode coordination directory")
    parser.add_argument("--cycles",type=int,default=6)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    report=dict(status="started",started_at=timestamp(),revision=revision(),mode=args.mode,
                slam=args.slam,device=args.device,loaded=bool(args.companion))
    try:
        if args.mode=="dashboard":
            report["versions"]={name:version(name) for name in ("torch","torchvision","ultralytics","warp-lang","mujoco","numpy","open3d")}
            with record_vram(args.output,report):
                dashboard(args,report,args.output)
        else:
            import warp as wp
            if args.companion:
                with wp.ScopedDevice("cuda:0"):
                    companion(args,report,args.output)
            else:
                with record_vram(args.output,report),wp.ScopedDevice("cuda:0"):
                    companion(args,report,args.output)
        if "vram" in report:
            devices=report["vram"].get("devices",{})
            report["headroom_gate"]=bool(devices) and min(d["min_free_mib"] for d in devices.values())>=1024
        report["status"]="completed"
    except BaseException:
        report.update(status="failed",error=traceback.format_exc())
        raise
    finally:
        report["ended_at"]=timestamp();write_json(args.output/"report.json",report)


if __name__=="__main__":
    main()
