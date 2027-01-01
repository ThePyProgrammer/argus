"""Run independent #35 dashboard and companion processes in fresh directories."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter,sleep

SCRIPT=Path(__file__).with_name("benchmark_combined_gpu.py")
COMBINATIONS=(("cpu","cpu"),("cuda","cpu"),("cpu","cuda"),("cuda","cuda"))


def launch(command,env,log):
    stream=log.open("xb")
    try:
        process=subprocess.Popen(command,env=env,stdout=stream,stderr=subprocess.STDOUT)
    finally:
        stream.close()
    return process


def check_ready(process,path):
    end=perf_counter()+240
    while not (path/"ready").exists():
        if process.poll() is not None:
            raise RuntimeError(f"Companion exited before ready: {path}")
        if perf_counter()>end:
            raise TimeoutError(f"Companion startup timed out: {path}")
        sleep(.1)


def require_success(process,name):
    if process.wait()!=0:
        raise RuntimeError(f"Process failed: {name}")


def campaign(args):
    out=args.output;out.mkdir(parents=True,exist_ok=True)
    settings=out/"setup"/"ultralytics";settings.mkdir(parents=True,exist_ok=True)
    base=os.environ.copy()
    dash_env=dict(base,PYTHONPATH=os.pathsep.join(map(str,(args.warp_extra,args.dashboard_site))),
                  PYTHONNOUSERSITE="1",OMP_NUM_THREADS="4",MKL_NUM_THREADS="4",OPENBLAS_NUM_THREADS="1",YOLO_CONFIG_DIR=str(settings))
    worker_env=dict(base,OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
    worker_env.pop("PYTHONPATH",None)
    dash_options=["--replay",str(args.replay),"--archive",str(args.archive),"--weights",str(args.weights),
                  "--bus",str(args.bus),"--coco",str(args.coco)]
    worker_options=["--replay",str(args.replay),"--cpu-reference",str(args.cpu_reference),
                    "--graph-reference",str(args.graph_reference),"--render-reference",str(args.render_reference)]
    for repeat in (1,2,3):
        name=f"isolated-companion-{repeat}";folder=out/name
        if not folder.exists():
            print(f"Starting {name}",flush=True)
            require_success(launch([str(args.companion_python),"-u",str(SCRIPT),"--mode","companion","--output",str(folder),*worker_options],worker_env,out/f"{name}.log"),name)
            print(f"Finished {name}",flush=True)
    for repeat in (1,2,3):
        combinations=COMBINATIONS if repeat%2 else tuple(reversed(COMBINATIONS))
        for loaded in ((False,True) if repeat%2 else (True,False)):
            for slam,detector in combinations:
                name=f"{'loaded' if loaded else 'idle'}-{slam}-{detector}-{repeat}";folder=out/name
                if folder.exists():
                    print(f"Existing attempt retained: {name}",flush=True)
                    continue
                worker=None; worker_folder=out/f"companion-{name}"
                print(f"Starting {name}",flush=True)
                try:
                    if loaded:
                        worker=launch([str(args.companion_python),"-u",str(SCRIPT),"--mode","companion","--output",str(worker_folder),
                                       "--companion",str(worker_folder),*worker_options],worker_env,out/f"companion-{name}.log")
                        check_ready(worker,worker_folder)
                    command=[str(args.dashboard_python),"-u",str(SCRIPT),"--mode","dashboard","--output",str(folder),
                             "--slam",slam,"--device","cuda:0" if detector=="cuda" else "cpu",*dash_options]
                    if loaded:
                        command+= ["--companion",str(worker_folder)]
                    require_success(launch(command,dash_env,out/f"{name}.log"),name)
                finally:
                    if worker is not None:
                        if worker_folder.exists():
                            (worker_folder/"stop").write_text("stop\n")
                            (worker_folder/"start").write_text("start\n")
                        try:
                            result=worker.wait(timeout=60)
                        except subprocess.TimeoutExpired:
                            worker.terminate();worker.wait();raise
                        if result!=0:
                            raise RuntimeError(f"Companion process failed: {worker_folder}")
                print(f"Finished {name}",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("output","dashboard-python","dashboard-site","warp-extra","companion-python","replay","archive",
                 "weights","coco","bus","cpu-reference","graph-reference","render-reference"):
        parser.add_argument(f"--{name}",type=Path,required=True)
    campaign(parser.parse_args())


if __name__=="__main__":
    main()
