#!/usr/bin/env python3
"""Frozen, restartable matched-input expansion experiment; no interval credit."""
import argparse
import fcntl
import functools
import gzip
import hashlib
import json
import os
from pathlib import Path
import signal
import statistics
import subprocess
import sys
import tempfile
import time

import psutil
import expansion_math as mathcore
import refine_components

BASE = Path(__file__).resolve().parents[1]
THRESHOLDS = tuple(range(10, 101, 10))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic(path, value, compressed=False):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()
    if compressed: raw = gzip.compress(raw, mtime=0)
    fd, name = tempfile.mkstemp(prefix="."+path.name, dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(raw); out.flush(); os.fsync(out.fileno())
        os.replace(name, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try: os.fsync(directory)
        finally: os.close(directory)
    finally:
        if os.path.exists(name): os.unlink(name)


def read(path, default=None):
    path = Path(path)
    try: raw = path.read_bytes()
    except FileNotFoundError: return default
    return json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw)


def frozen(base):
    release = read(base/"release.json")
    if not release or digest(base/"plan.json")!=release["plan_sha256"]:
        raise ValueError("Frozen plan mismatch")
    for relative, expected in release["source_sha256"].items():
        if digest(base/relative)!=expected: raise ValueError("Frozen source mismatch: "+relative)
    if digest(base/"work/admission.json")!=release["admission_sha256"]:
        raise ValueError("Frozen admission mismatch")
    admission=read(base/"work/admission.json")
    if admission["plan_sha256"]!=release["plan_sha256"]: raise ValueError("Admission plan mismatch")
    return read(base/"plan.json"), release, admission


def ratio(record):
    return tuple(mathcore.integer(record[k]) for k in ("relative_numerator_hex", "relative_denominator_hex"))


def compare_records(a, b):
    return mathcore._fraction_cmp(ratio(a), ratio(b))


def persist_candidate(base, ident, coordinates):
    """Write raw coordinates before stopping; independent collector verifies."""
    if coordinates.get("phase")!="EXACT_ZERO_PENDING": return
    value=dict(case_id=ident, status="PENDING_INDEPENDENT_VERIFICATION", found_epoch=time.time(),
        coordinates_hex={k:mathcore.encode(coordinates[k]) for k in ("x","y","z","target")},
        indices=list(coordinates["indices"]), coverage_credit=False)
    errors=[]
    for path in (base/"alerts"/(ident+"_pending.json"),base/"CANDIDATE_HALT.json"):
        try:atomic(path,value)
        except Exception as exc:errors.append(type(exc).__name__+": "+str(exc))
    if errors:
        print("URGENT_EXACT_CANDIDATE_STORAGE_FAILURE "+json.dumps(value),file=sys.stderr,flush=True)
        raise OSError("Candidate storage needs attention: "+"; ".join(errors))


def validate_stage(row, stage, task_sha, release_sha):
    if row["task_sha256"]!=task_sha or row["release_sha256"]!=release_sha or row["component_digest"]!=stage["component_digest"]:
        raise ValueError("Stage provenance mismatch")
    result=row["result"]
    components=sorted(stage["components"])
    expected_hex=[[mathcore.encode(v),e] for v,e in components]
    x=mathcore.integer(1)
    for value,exponent in components:x*=value**exponent
    recipe=result["recipe"]
    if recipe.get("version")!=mathcore.VERSION or recipe.get("components_hex")!=expected_hex or recipe.get("x_hex_sha256")!=hashlib.sha256(mathcore.encode(x).encode()).hexdigest():
        raise ValueError("Stage recipe differs from the admitted components")
    if result["full_partner_set"] is not False: raise ValueError("False full-partner coverage")
    if result["status"]=="COMPLETE":
        if not result["complete"] or result["targets_processed"]!=stage["partners"] or result["selected_partners"]!=stage["partners"] or result["selected_pairs_total"]!=stage["pairs"]:
            raise ValueError("Stage completeness mismatch")


def run_case(base, ident, cpu):
    os.sched_setaffinity(0, {cpu})
    lock_path=base/"work/locks"/(ident+".lock"); lock_path.parent.mkdir(parents=True,exist_ok=True)
    lock=open(lock_path,"a"); fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    plan,release,admission=frozen(base)
    task_path=base/"work/cases"/(ident+".json"); task=read(task_path); task_sha=digest(task_path)
    release_sha=digest(base/"release.json")
    if admission["case_sha256"].get(ident)!=task_sha or task["id"]!=ident or task["plan_sha256"]!=release["plan_sha256"]:
        raise ValueError("Unadmitted case")
    started=time.monotonic(); cpu0=time.process_time()
    deadline=started+plan["case_wall_seconds"]
    generated=refine_components.generate_refined(task["height"],task["index"],plan["seed"],
        max_components=plan["max_components"],prime_bound=plan["prime_bound"],deadline_monotonic=deadline)
    if generated["baseline"]["input_digest"]!=task["baseline_input_digest"]:
        raise ValueError("Input differs from its earlier matched baseline")
    refined=refine_components.serializable(generated)
    results=[]; previous=None; progress_path=base/"work/progress"/(ident+".json")
    for stage in generated["stages"]:
        r=stage["component_count"]
        stage_path=base/"work/stages"/(ident+"_r"+str(r)+".json.gz")
        saved=read(stage_path)
        if saved:
            validate_stage(saved,stage,task_sha,release_sha)
            if saved["result"]["status"]!="COMPLETE": raise ValueError("Committed stage is incomplete")
            result=saved["result"]
        else:
            cp_path=base/"work/checkpoints"/(ident+"_r"+str(r)+".json")
            cp=read(cp_path)
            if cp and (cp["release_sha256"]!=release_sha or cp["task_sha256"]!=task_sha or cp["component_digest"]!=stage["component_digest"]):
                raise ValueError("Checkpoint source/input mismatch")
            old_cpu=cp.get("cpu_seconds",0) if cp else 0
            old_wall=cp.get("wall_seconds",0) if cp else 0
            score_cpu=time.process_time(); score_wall=time.monotonic()
            def progress(event):
                atomic(cp_path,dict(release_sha256=release_sha,task_sha256=task_sha,component_digest=stage["component_digest"],
                    checkpoint=event["checkpoint"],cpu_seconds=old_cpu+time.process_time()-score_cpu,
                    wall_seconds=old_wall+time.monotonic()-score_wall))
                atomic(progress_path,dict(case_id=ident,height=task["height"],cpu=cpu,component_count=r,
                    achieved_components=generated["achieved_components"],selected_partners=stage["partners"],
                    targets_processed=event["targets_processed"],targets_total=event["targets_total"],
                    target_walk_steps=event["target_walk_steps"],updated_at=time.time(),phase=event["phase"]))
                return not (base/"STOP").exists() and not (base/"CANDIDATE_HALT.json").exists() and time.monotonic()<deadline
            result=mathcore.score_components(generated["x"],stage["components"],thresholds=THRESHOLDS,
                progress=progress,checkpoint=cp["checkpoint"] if cp else None,checkpoint_targets=64,
                candidate_callback=lambda value:persist_candidate(base,ident,value),
                max_seconds=max(.01,deadline-time.monotonic()),max_work_bytes=plan["max_case_work_bytes"])
            if "timing" in result:
                result["timing"]["total_cpu_seconds"]+=old_cpu
                result["timing"]["total_wall_seconds"]+=old_wall
            row=dict(task_sha256=task_sha,release_sha256=release_sha,component_digest=stage["component_digest"],result=result)
            validate_stage(row,stage,task_sha,release_sha)
            if result["status"]=="COMPLETE": atomic(stage_path,row,compressed=True)
        if result["status"]!="COMPLETE":
            atomic(base/"work/held"/(ident+".json"),dict(case_id=ident,stage=r,status=result["status"],at=time.time(),
                reason="Stopped, capacity limited, or case time budget reached; incomplete work receives no completion credit"))
            return
        record=result["best_by_metric"]["relative_fracT"]
        if r==4 and compare_records(record,task["baseline_relative"])!=0:
            raise ArithmeticError("Recomputed baseline differs from frozen earlier exact result")
        if previous is not None and compare_records(record,previous)>0:
            raise ArithmeticError("Nested partner expansion worsened the exact global relative minimum")
        previous=record; results.append(result)
    receipt=dict(schema_version=1,case_id=ident,height=task["height"],index=task["index"],status="COMPLETE",
        task_sha256=task_sha,release_sha256=release_sha,completed_at=time.time(),refinement=refined,
        baseline_source_summary_sha256=task["baseline_summary_sha256"],stages=results,
        max_requested_components=plan["max_components"],achieved_components=generated["achieved_components"],
        full_partner_set=False,coverage_credit=False,wall_seconds=time.monotonic()-started,
        cpu_seconds=sum(s["timing"]["total_cpu_seconds"] for s in results)+generated["statistics"]["cpu_seconds"])
    atomic(base/"work/results"/(ident+".json.gz"),receipt,compressed=True)


def compact(receipt, archive_sha):
    stages=[]
    for result in receipt["stages"]:
        record=result["best_by_metric"]["relative_fracT"]
        stages.append(dict(component_count=result["component_count"],selected_partners=result["selected_partners"],
            logical_pair_opportunities=result["selected_pairs_total"],target_walk_steps=result["target_walk_steps"],
            targets_processed=result["targets_processed"],input_tail_flags=result["input_tail_flags"],
            closeness_bits=record["approximate_closeness_bits"],primitive_physical=record["primitive_physical"],
            geometry_fingerprint=record["geometry_fingerprint"],cpu_seconds=result["timing"]["total_cpu_seconds"],
            relative_numerator_hex=record["relative_numerator_hex"],relative_denominator_hex=record["relative_denominator_hex"],
            wall_seconds=result["timing"]["total_wall_seconds"]))
    return {k:receipt[k] for k in ("case_id","height","index","status","task_sha256","release_sha256","completed_at",
        "achieved_components","max_requested_components","full_partner_set","coverage_credit","wall_seconds","cpu_seconds")} | dict(
        stages=stages,archive_sha256=archive_sha,refinement_status=receipt["refinement"]["status"])


def validate_receipt(receipt, task, task_sha, release_sha):
    if receipt["case_id"]!=task["id"] or receipt["height"]!=task["height"] or receipt["task_sha256"]!=task_sha or receipt["release_sha256"]!=release_sha:
        raise ValueError("Receipt identity mismatch")
    if receipt["status"]!="COMPLETE" or receipt["full_partner_set"] is not False or receipt["coverage_credit"] is not False:
        raise ValueError("Receipt completeness/scope mismatch")
    if [s["component_count"] for s in receipt["stages"]]!=list(range(4,receipt["achieved_components"]+1)):
        raise ValueError("Missing expansion stage")
    meta=receipt["refinement"]
    original=refine_components.pinned_generator().generate_blocks(task["height"],task["index"],task["baseline_recipe"]["seed"])
    if original["digest"]!=task["baseline_input_digest"] or meta["baseline"]["input_digest"]!=original["digest"]:
        raise ValueError("Receipt odd edge differs from the frozen baseline")
    expected=refine_components.refine(original["blocks"],max_components=receipt["max_requested_components"],prime_bound=meta["proof_metadata"]["prime_bound"])
    if expected["achieved_components"]!=receipt["achieved_components"] or expected["split_certificates"]!=meta["split_certificates"]:
        raise ValueError("Receipt does not reproduce the deterministic refinement")
    previous=None
    for result,stage in zip(receipt["stages"],expected["stages"]):
        validate_stage(dict(task_sha256=task_sha,release_sha256=release_sha,component_digest=stage["component_digest"],result=result),stage,task_sha,release_sha)
        n=(3**result["component_count"]-1)//2
        if result["status"]!="COMPLETE" or not result["complete"] or result["targets_processed"]!=n or result["selected_partners"]!=n or result["selected_pairs_total"]!=n*(n-1)//2:
            raise ValueError("Incomplete stage cannot receive completion credit")
        record=result["best_by_metric"]["relative_fracT"]
        if previous is None and compare_records(record,task["baseline_relative"])!=0: raise ValueError("Baseline mismatch")
        if previous is not None and compare_records(record,previous)>0: raise ValueError("Nested score regression")
        previous=record


def best_case(summary):
    first,last=summary["stages"][0],summary["stages"][-1]
    return dict(case_id=summary["case_id"],height=summary["height"],baseline_bits=first["closeness_bits"],
        refined_bits=last["closeness_bits"],baseline_partners=first["selected_partners"],refined_partners=last["selected_partners"],
        baseline_cpu_seconds=first["cpu_seconds"],refined_cpu_seconds=last["cpu_seconds"],
        primitive_physical=last["primitive_physical"],winner_primitive=last["primitive_physical"],record_path="work/results/"+summary["case_id"]+".json.gz")


def winner_of(summaries):
    return min(summaries,key=functools.cmp_to_key(lambda a,b:compare_records(a["stages"][-1],b["stages"][-1])),default=None)


def aggregate(plan,tasks,summaries,active,failures,held):
    levels=[]
    for spec in plan["levels"]:
        height=spec["height"]; ids=[i for i,t in tasks.items() if t["height"]==height]
        done=[summaries[i] for i in ids if i in summaries]
        gains=[s["stages"][-1]["closeness_bits"]-s["stages"][0]["closeness_bits"] for s in done]
        partners=[s["stages"][-1]["selected_partners"] for s in done]
        counts=lambda stage:{str(b):sum(bool(s["stages"][stage]["input_tail_flags"][str(b)]) for s in done) for b in THRESHOLDS}
        winner=winner_of(done)
        running=sum(i in active and i not in summaries for i in ids)
        errors=sum(i in failures and i not in summaries and i not in active for i in ids)
        held_count=sum(i in held and i not in summaries and i not in active and i not in failures for i in ids)
        levels.append(dict(height=height,height_exponent=height,target_inputs=len(ids),completed=len(done),running=running,
            status="COMPLETE" if len(done)==len(ids) else "RUNNING" if running else "PENDING",
            baseline_partners=40,full_partner_set=False,selection_scope="Exact global minima in selected component divisors",
            pending=len(ids)-len(done)-running-errors-held_count,errors=errors,held=held_count,
            selected_partners_mean=statistics.mean(partners) if partners else None,selected_partners_min=min(partners,default=None),
            selected_partners_max=max(partners,default=None),baseline_threshold_input_counts=counts(0),refined_threshold_input_counts=counts(-1),
            logical_pair_opportunities=sum(s["stages"][-1]["logical_pair_opportunities"] for s in done),
            targets_processed=sum(t["targets_processed"] for s in done for t in s["stages"]),
            targets_total=sum(t["selected_partners"] for s in done for t in s["stages"]),
            target_walk_steps=sum(t["target_walk_steps"] for s in done for t in s["stages"]),
            mean_bit_gain=statistics.mean(gains) if gains else None,median_bit_gain=statistics.median(gains) if gains else None,
            improved_inputs=sum(compare_records(s["stages"][-1],s["stages"][0])<0 for s in done),
            unchanged_inputs=sum(compare_records(s["stages"][-1],s["stages"][0])==0 for s in done),best_case=best_case(winner) if winner else None,
            cpu_seconds=sum(s["cpu_seconds"] for s in done),mean_cpu_seconds=statistics.mean(s["cpu_seconds"] for s in done) if done else None,
            wall_seconds=sum(s["wall_seconds"] for s in done),estimated_seconds_remaining=None,
            eta_assumption="Waiting for enough completed work at this digit count",
            component_counts={str(r):sum(s["achieved_components"]==r for s in done) for r in range(4,9)}))
    return levels


def main_loop(base,cpus):
    work=base/"work";work.mkdir(parents=True,exist_ok=True)
    lock=open(work/"coordinator.lock","a");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    plan,release,admission=frozen(base);release_sha=digest(base/"release.json")
    # Only reclaim worker processes belonging to this exact runner and base.
    for p in psutil.process_iter(["pid","cmdline","uids"]):
        cmd=p.info.get("cmdline") or []
        if p.pid==os.getpid() or not p.info.get("uids") or p.info["uids"].real!=os.getuid():continue
        if str(Path(__file__).resolve()) in cmd and "--case" in cmd and "--base" in cmd and cmd[cmd.index("--base")+1]==str(base):
            try:p.terminate();p.wait(3)
            except psutil.TimeoutExpired:p.kill();p.wait(3)
            except psutil.NoSuchProcess:pass
    tasks={}
    for ident,sha in admission["case_sha256"].items():
        path=work/"cases"/(ident+".json")
        if digest(path)!=sha:raise ValueError("Admitted task changed")
        tasks[ident]=read(path)
    if len(tasks)!=sum(s["target_inputs"] for s in plan["levels"]):raise ValueError("Admitted task census mismatch")
    started_record=read(work/"started.json")
    if not started_record:
        started_record=dict(started_at=time.time(),release_sha256=release_sha);atomic(work/"started.json",started_record)
    if started_record["release_sha256"]!=release_sha:raise ValueError("Restart release mismatch")
    started=started_record["started_at"]
    summaries={};active={};failures={};held={};stop=[False]
    for sig in (signal.SIGINT,signal.SIGTERM):signal.signal(sig,lambda *_:stop.__setitem__(0,True))
    psutil.cpu_percent(None);last_status=0;status=None
    try:
        while True:
            for ident in tasks:
                if ident in summaries:continue
                archive=work/"results"/(ident+".json.gz")
                if archive.exists():
                    receipt=read(archive)
                    validate_receipt(receipt,tasks[ident],admission["case_sha256"][ident],release_sha)
                    summaries[ident]=compact(receipt,digest(archive));atomic(work/"summaries"/(ident+".json"),summaries[ident])
                    failures.pop(ident,None);held.pop(ident,None)
            for ident,job in list(active.items()):
                code=job["process"].poll()
                if code is None:continue
                job["log"].close();del active[ident]
                if ident in summaries or (work/"results"/(ident+".json.gz")).exists():continue
                holding=read(work/"held"/(ident+".json"))
                if holding:held[ident]=holding
                else:
                    failure=dict(case_id=ident,exit_code=code,at=time.time(),log="work/logs/"+ident+".log")
                    failures[ident]=failure;atomic(work/"failures"/(ident+".json"),failure)
            halt=read(base/"CANDIDATE_HALT.json",{})
            if not halt:
                pending_alert=next((base/"alerts").glob("*_pending.json"),None)
                if pending_alert:halt=read(pending_alert,{})
            reason="CANDIDATE_HALT" if halt else "STOPPED" if stop[0] or (base/"STOP").exists() else "BUDGET_REACHED" if time.time()-started>=plan["job_wall_seconds"] else None
            if not reason:
                occupied={v["cpu"] for v in active.values()}
                for cpu in cpus:
                    if cpu in occupied:continue
                    available=[i for i in tasks if i not in summaries and i not in active and i not in failures and i not in held and not (work/"results"/(i+".json.gz")).exists()]
                    if not available:break
                    ident=min(available,key=lambda i:(tasks[i]["priority"],i))
                    path=work/"logs"/(ident+".log");path.parent.mkdir(parents=True,exist_ok=True);log=open(path,"ab",buffering=0)
                    process=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),"--base",str(base),"--case",ident,"--cpu",str(cpu)],stdout=log,stderr=log)
                    active[ident]=dict(process=process,log=log,cpu=cpu,started_at=time.time())
            levels=aggregate(plan,tasks,summaries,active,failures,held)
            complete=len(summaries)==len(tasks)
            terminal=reason or ("COMPLETE" if complete else "INCOMPLETE" if not active and not any(l["pending"] for l in levels) else None)
            if time.time()-last_status>=2 or terminal:
                workers=[]
                for ident,job in active.items():
                    progress=read(work/"progress"/(ident+".json"),{})
                    workers.append(dict(case_id=ident,height=tasks[ident]["height"],cpu=job["cpu"],pid=job["process"].pid,
                        elapsed_seconds=time.time()-job["started_at"],**{k:v for k,v in progress.items() if k not in ("case_id","height","cpu")}))
                done=list(summaries.values());winner=winner_of(done)
                status=dict(schema_version=1,status=terminal or "RUNNING",job_status=terminal or "RUNNING",title=plan["title"],
                    started_at=started,updated_at=time.time(),elapsed_seconds=time.time()-started,job_wall_seconds=plan["job_wall_seconds"],
                    total_inputs=len(tasks),completed=len(summaries),running=sum(l["running"] for l in levels),pending=sum(l["pending"] for l in levels),
                    errors=len(failures),held=len(held),levels=levels,workers=workers,best_case=best_case(winner) if winner else None,
                    host="z840 Broadwell",host_logical_cpus=os.cpu_count(),host_cpu_percent=psutil.cpu_percent(None),
                    assigned_physical_cores=len(cpus),allocated_physical_cores=len(cpus),assigned_cpus=cpus,thresholds=list(THRESHOLDS),
                    prime_bound=plan["prime_bound"],max_components=plan["max_components"],
                    alerts=dict(candidate_count=int(bool(halt)),verified_count=0),release_sha256=release_sha,
                    full_partner_set=False,interval_coverage=False,primitive_only_minima=False,pair_tail_counts=False,
                    scope="Exact global minima in nested selected partner pools of the SAME earlier inputs. No interval coverage.")
                atomic(work/"status.json",status);last_status=time.time()
            if terminal:break
            time.sleep(.5)
    finally:
        for job in active.values():
            if job["process"].poll() is None:job["process"].terminate()
        for job in active.values():
            try:job["process"].wait(timeout=8)
            except subprocess.TimeoutExpired:job["process"].kill();job["process"].wait()
            job["log"].close()
        if status:
            for level in status["levels"]:
                level["pending"]+=level["running"];level["running"]=0
            status["workers"]=[];status["pending"]+=status["running"];status["running"]=0;status["updated_at"]=time.time()
            atomic(work/"status.json",status)
    print(json.dumps({k:status[k] for k in ("status","completed","total_inputs","errors","held")}),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base",type=Path,default=BASE);parser.add_argument("--case");parser.add_argument("--cpu",type=int,default=0)
    parser.add_argument("--cpus",default="14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43")
    args=parser.parse_args();base=args.base.resolve()
    if args.case:run_case(base,args.case,args.cpu)
    else:main_loop(base,[int(v) for v in args.cpus.split(",")])


if __name__=="__main__":main()
