#!/usr/bin/env python3
"""Durable, bounded CPU scheduling for explicitly admitted huge integer cases."""
from __future__ import annotations

import argparse
import fcntl
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

import psutil

BASE = Path(__file__).resolve().parents[1]
THRESHOLDS = tuple(range(30, 101, 10))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic(path, obj, compressed=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()
    if compressed:
        raw = gzip.compress(raw, mtime=0)
    fd, temporary = tempfile.mkstemp(prefix="."+path.name, dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(raw); out.flush(); os.fsync(out.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def read(path, default=None):
    path = Path(path)
    try:
        raw = path.read_bytes()
        if path.suffix == ".gz":
            raw = gzip.decompress(raw)
        return json.loads(raw)
    except FileNotFoundError:
        return default


def number(value):
    return int(value, 16) if isinstance(value, str) and value.startswith(("0x", "-0x")) else int(value)


def validate_task(task, plan, plan_hash):
    spec = next((s for s in plan["levels"] if s["height_exponent"]==task.get("height_exponent")),None)
    index = task.get("index")
    if spec is None or type(index) is not int or not 0<=index<spec["target_inputs"]:
        raise ValueError("Task outside frozen level/index census")
    if task.get("id") != f'h{spec["height_exponent"]}_{index:04d}':
        raise ValueError("Task identifier disagrees with its frozen slot")
    if task.get("plan_sha256") != plan_hash or task.get("sampling_arm") != spec["sampling_arm"]:
        raise ValueError("Task plan/arm provenance mismatch")
    if task.get("proof_status") not in ("VERIFIED","VERIFIED_CONSTRUCTION") or not task.get("validation_basis"):
        raise ValueError("Task lacks factor proof admission")
    if task.get("proof_status")=="VERIFIED_CONSTRUCTION":
        import extreme_blocks
        if task.get("block_recipe")!=extreme_blocks.recipe(task["height_exponent"],index,plan["seed"]):
            raise ValueError("Block construction recipe differs from frozen slot")
        if task.get("full_partner_set") is not False or task.get("scorer_source")!="extreme_block_math.py":
            raise ValueError("Block task must declare selected partner coverage")


def validate_receipt(receipt, task, task_sha, plan_hash, source_hash):
    for key in ("case_id","height_exponent","sampling_arm","proof_status"):
        wanted = task["id"] if key=="case_id" else task[key]
        if receipt.get(key)!=wanted:
            raise ValueError("Result/task mismatch: "+key)
    if receipt.get("task_sha256")!=task_sha or receipt.get("plan_sha256")!=plan_hash:
        raise ValueError("Result content provenance mismatch")
    if receipt.get("source_sha256")!=source_hash or receipt.get("prime_bank_sha256")!=task.get("prime_bank_sha256"):
        raise ValueError("Result scorer/bank provenance mismatch")
    if receipt.get("validation_basis")!=task.get("validation_basis"):
        raise ValueError("Result proof basis mismatch")
    for key in ("published_registry_sha256","published_source_sha256"):
        if receipt.get(key)!=task.get(key):
            raise ValueError("Result published proof provenance mismatch")
    result = receipt["result"]
    if result.get("full_partner_set",True)!=task.get("full_partner_set",True):
        raise ValueError("Result partner-set scope differs from admitted task")
    if result.get("status")=="COMPLETE":
        if not result.get("complete") or result.get("pairs_total")!=task["expected_pairs"] or result.get("pairs_processed")!=task["expected_pairs"] or result.get("partners")!=task["expected_partners"]:
            raise ValueError("Result completeness/census mismatch")


def is_complete_levels(levels):
    return bool(levels) and all(l["completed"]==l["target_inputs"] and not(l.get("errors",0) or l.get("timeouts",0)) for l in levels)


def compact_receipt(receipt, archive_sha):
    """Retain exact ranking evidence without loading giant witness duplicates."""
    source = receipt["result"]
    result = {k:source[k] for k in ("status","complete","partners","pairs_total","pairs_processed",
        "full_partner_set","complete_scope","complete_selected_pairs","selected_partners","selected_pairs_total","selection_scope",
        "target_comparisons","expected_target_comparisons","pair_tail_counts","comparison_tail_counts",
        "input_tail_flags","pair_tail_counts_primitive","comparison_tail_counts_primitive",
        "input_tail_flags_primitive","primitive_pairs_total","primitive_pairs_processed") if k in source}
    def record(value):
        if value is None:
            return None
        selected={k:value[k] for k in ("indices","relative_numerator_hex","relative_denominator_hex",
            "geometry_fingerprint","divisor_family_fingerprint","approximate_closeness_bits") if k in value}
        selected["absolute_residual_bits"]=value["absolute_residual_bits"] if "absolute_residual_bits" in value else number(value["absolute_residual_hex"]).bit_length()
        return selected
    result["best_by_metric"]={"relative_fracT":record(source.get("best_by_metric",{}).get("relative_fracT"))}
    result["best_relative_primitive"]=record(source.get("best_relative_primitive"))
    return {**{k:v for k,v in receipt.items() if k!="result"},"result":result,"archive_sha256":archive_sha}


def recover_orphans(base):
    """Called only after the exclusive coordinator lock is held."""
    recovered = []
    own_source = str(Path(__file__).resolve())
    for process in psutil.process_iter(["pid","cmdline","create_time","uids"]):
        info = process.info
        cmd = info.get("cmdline") or []
        if info["pid"]==os.getpid() or not info.get("uids") or info["uids"].real!=os.getuid():
            continue
        if own_source not in cmd or "--case" not in cmd or "--base" not in cmd:
            continue
        at = cmd.index("--base")
        if at+1>=len(cmd) or Path(cmd[at+1]).resolve()!=base:
            continue
        try:
            process.terminate()
            try:
                process.wait(timeout=3)
            except psutil.TimeoutExpired:
                process.kill(); process.wait(timeout=3)
            recovered.append(dict(pid=info["pid"],created_at=info["create_time"],case_id=cmd[cmd.index("--case")+1]))
        except psutil.NoSuchProcess:
            pass
    if recovered:
        atomic(base/"work"/("orphan_recovery_"+str(time.time_ns())+".json"),recovered)


def preserve_candidate(base, ident, coordinates):
    """Preserve coordinates before any independent verification can fail."""
    raw = {k:hex(number(v)) for k,v in coordinates.items() if k in ("x", "y", "z", "c", "target")}
    pending = dict(case_id=ident, status="PENDING_INDEPENDENT_VERIFICATION", coordinates_hex=raw,
                   found_epoch=time.time(), coverage_credit=False)
    atomic(base/"alerts"/(ident+"_pending.json"), pending)
    atomic(base/"CANDIDATE_HALT.json", pending)
    if not all(k in raw for k in ("x", "y", "z")):
        raise ValueError("Candidate retained but coordinate protocol is incomplete")
    x,y,z = (number(raw[k]) for k in ("x", "y", "z"))
    squares = (x*x+y*y, x*x+z*z, y*y+z*z, x*x+y*y+z*z)
    roots = [math.isqrt(v) for v in squares]
    verified = min(x,y,z)>0 and all(r*r==v for r,v in zip(roots,squares))
    result = dict(pending, status="VERIFIED_PERFECT_CUBOID" if verified else "VERIFICATION_FAILED",
                  independent_backend="Python int and math.isqrt", verified=verified,
                  diagonal_hex=list(map(hex, roots)), gcd_hex=hex(math.gcd(x,math.gcd(y,z))))
    atomic(base/"alerts"/(ident+"_verified.json"), result)
    atomic(base/"CANDIDATE_HALT.json", result)
    return result


def run_case(args):
    import extreme_math
    import gmpy2
    base = args.base.resolve()
    task_path = base/"work/cases"/(args.case+".json")
    task = read(task_path)
    if task is None or task["id"] != args.case or task.get("proof_status") not in ("VERIFIED","VERIFIED_CONSTRUCTION"):
        raise ValueError("Case is not admitted with a verified factorization")
    plan = read(base/"plan.json")
    validate_task(task,plan,digest(base/"plan.json"))
    release=read(base/"release.json")
    admission=read(base/"work/admission.json")
    if not release or not admission or digest(base/"work/admission.json")!=release["admission_sha256"] or admission["case_sha256"].get(args.case)!=digest(task_path):
        raise ValueError("Task is not in the frozen admission manifest")
    lease_path=base/"work/leases"/(args.case+".lock")
    lease_path.parent.mkdir(parents=True,exist_ok=True)
    lease=open(lease_path,"a")
    fcntl.flock(lease,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if args.cpu is not None:
        os.sched_setaffinity(0, {args.cpu})
    start = time.monotonic()
    cpu0 = time.process_time()
    ident = task["id"]
    progress_path = base/"work/progress"/(ident+".json")
    last = [0.0]
    def progress(value):
        now = time.monotonic()
        if now-last[0] >= 2:
            safe = {k:v for k,v in value.items() if isinstance(v,(str,int,float,bool,type(None))) and len(str(v))<300}
            atomic(progress_path, dict(safe, case_id=ident, updated_at=time.time(), elapsed_seconds=now-start))
            if value.get("checkpoint") is not None:
                atomic(base/"work/checkpoints"/(ident+".json.gz"),value["checkpoint"],compressed=True)
            last[0] = now
    def candidate(value):
        preserve_candidate(base, ident, value)
    checkpoint_path = base/"work/checkpoints"/(ident+".json.gz")
    saved = read(checkpoint_path)
    options=dict(thresholds=THRESHOLDS,progress=progress,checkpoint=saved,candidate_callback=candidate,
        checkpoint_pairs=64,pair_cap=plan["pair_cap"],partner_cap=plan["partner_cap"])
    construction=None
    scorer_source=Path(extreme_math.__file__)
    if task["proof_status"]=="VERIFIED_CONSTRUCTION":
        import extreme_blocks
        import extreme_block_math
        construction=extreme_blocks.generate_blocks(task["height_exponent"],task["index"],plan["seed"],
            deadline_monotonic=start+plan["per_input_seconds"])
        result=extreme_block_math.score_blocks(construction["x"],construction["blocks"],**options)
        scorer_source=Path(extreme_block_math.__file__)
    else:
        factors = []
        for value, exponent in task["factors"]:
            if isinstance(value,dict):
                power = value.get("mersenne_exponent")
                if type(power) is not int or power not in plan["published_mersenne_exponents"]:
                    raise ValueError("Unregistered symbolic prime")
                prime = (gmpy2.mpz(1)<<power)-1
            else:
                prime = gmpy2.mpz(value,16) if isinstance(value,str) and value.startswith("0x") else gmpy2.mpz(value)
            factors.append((prime,exponent))
        x = gmpy2.mpz(1)
        for prime, exponent in factors:
            x *= prime**exponent
        if "x_hex" in task and x != gmpy2.mpz(task["x_hex"],16):
            raise ValueError("Task factor product mismatch")
        result=extreme_math.score(x,factors,factors_proven=True,**options)
    receipt = dict(schema_version=1, case_id=ident, height_exponent=task["height_exponent"],
        sampling_arm=task["sampling_arm"], task_sha256=digest(task_path), plan_sha256=task["plan_sha256"],
        source_sha256=digest(scorer_source), proof_status=task["proof_status"],
        validation_basis=task["validation_basis"],published_registry_sha256=task.get("published_registry_sha256"),
        published_source_sha256=task.get("published_source_sha256"),
        prime_bank_sha256=task.get("prime_bank_sha256"), cpu_seconds=time.process_time()-cpu0,
        wall_seconds=time.monotonic()-start, completed_at=time.time(), result=result,
        construction=None if construction is None else dict(recipe=construction["recipe"],digest=construction["digest"],proof_metadata=construction["proof_metadata"]))
    archive_path=base/"work/results"/(ident+".json.gz")
    atomic(archive_path, receipt, compressed=True)
    atomic(base/"work/summaries"/(ident+".json"),compact_receipt(receipt,digest(archive_path)))


def record_ratio(rec):
    if not rec:
        return None
    # Explicitly accept the scorer's exact fields, never its rounded bit score.
    for a,b in (("relative_numerator_hex","relative_denominator_hex"),("absolute_residual_hex","target_square_hex")):
        if a in rec and b in rec:
            return number(rec[a]),number(rec[b])
    return None


def better(a,b):
    x,y = record_ratio(a),record_ratio(b)
    if x is None:
        return False
    if y is None:
        return True
    import extreme_math
    import gmpy2
    return extreme_math._fraction_cmp(tuple(map(gmpy2.mpz,x)),tuple(map(gmpy2.mpz,y)))<0


def small_record(record, ident, relative_path):
    if not record:
        return None
    ratio = record_ratio(record)
    bits = None
    if ratio and ratio[0]:
        bits = math.log2(ratio[1])-math.log2(ratio[0])
    return dict(case_id=ident, approximate_closeness_bits=bits, exact_zero=bool(ratio and not ratio[0]),
        record_path=relative_path, family_fingerprint=record.get("geometry_fingerprint"),
        exact_ratio_available_in_download=True,
        absolute_residual_bits=record.get("absolute_residual_bits",number(record.get("absolute_residual_hex","0x0")).bit_length()))


def empty_aggregate():
    return dict(pairs=0,input_counts={str(k):0 for k in THRESHOLDS},pair_counts={str(k):0 for k in THRESHOLDS},
        primitive_input_counts={str(k):0 for k in THRESHOLDS},primitive_pair_counts={str(k):0 for k in THRESHOLDS},
        primitive_pairs=0,best=None,best_small=None,best_primitive=None,best_primitive_small=None,families=set(),
        cpu_seconds=0.0,wall_seconds=0.0)


def ingest(aggregate, receipt):
    result = receipt["result"]
    if not result.get("complete") or result["pairs_processed"] != result["pairs_total"]:
        raise ValueError("Complete result lacks full pair census")
    aggregate["pairs"] += result["pairs_processed"]
    rec = result.get("best_by_metric",{}).get("relative_fracT")
    relative_path = "work/results/"+receipt["case_id"]+".json.gz"
    if rec and better(rec,aggregate["best"]):
        aggregate["best"] = rec
        aggregate["best_small"] = small_record(rec,receipt["case_id"],relative_path)
    ratio = record_ratio(rec)
    for k in THRESHOLDS:
        aggregate["input_counts"][str(k)] += int(bool(ratio and ratio[0]*(1<<k)<=ratio[1]))
        aggregate["pair_counts"][str(k)] += result["pair_tail_counts"][str(k)]
    if rec:
        aggregate["families"].add(rec["geometry_fingerprint"])
    primitive = result.get("best_relative_primitive")
    if primitive and better(primitive,aggregate["best_primitive"]):
        aggregate["best_primitive"] = primitive
        aggregate["best_primitive_small"] = small_record(primitive,receipt["case_id"],relative_path)
    ratio = record_ratio(primitive)
    for k in THRESHOLDS:
        aggregate["primitive_input_counts"][str(k)] += int(bool(ratio and ratio[0]*(1<<k)<=ratio[1]))
        aggregate["primitive_pair_counts"][str(k)] += result.get("pair_tail_counts_primitive",{}).get(str(k),0)
    aggregate["primitive_pairs"] += result.get("primitive_pairs_processed",0)
    aggregate["cpu_seconds"] += receipt["cpu_seconds"]
    aggregate["wall_seconds"] += receipt["wall_seconds"]


def main_loop(args):
    base = args.base.resolve()
    work = base/"work"
    work.mkdir(parents=True,exist_ok=True)
    lock = open(work/"runner.lock","w")
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    plan = read(base/"plan.json")
    plan_hash = digest(base/"plan.json")
    release = read(base/"release.json")
    if not release or release["plan_sha256"]!=plan_hash:
        raise ValueError("Frozen release receipt is required")
    for name, expected in release["source_sha256"].items():
        if digest(base/"code"/name)!=expected:
            raise ValueError("Frozen source changed: "+name)
    def source_hash(task):
        return release["source_sha256"][task.get("scorer_source","extreme_math.py")]
    admission = read(work/"admission.json")
    if not admission or digest(work/"admission.json")!=release["admission_sha256"] or admission["plan_sha256"]!=plan_hash:
        raise ValueError("Frozen admission manifest mismatch")
    recover_orphans(base)
    identity = read(work/"run_identity.json")
    if identity and identity["plan_sha256"] != plan_hash:
        raise ValueError("Frozen plan changed across restart")
    if not identity:
        identity = dict(plan_sha256=plan_hash,start_epoch=time.time(),host=os.uname().nodename)
        atomic(work/"run_identity.json",identity)
    cpus = [int(x) for x in args.cpus.split(',')]
    active = {}
    completed = {}
    aggregates = {spec["height_exponent"]:empty_aggregate() for spec in plan["levels"]}
    failures = read(work/"failures.json",{})
    tasks = {}
    stop = [False]
    def stopping(*_):
        stop[0] = True
    signal.signal(signal.SIGTERM,stopping)
    signal.signal(signal.SIGINT,stopping)
    psutil.cpu_percent(None)
    last_status = 0.0
    try:
        while True:
            now = time.time()
            for path in sorted((work/"cases").glob("*.json")):
                if path.stem not in tasks:
                    task = read(path)
                    if task["id"] != path.stem or task["plan_sha256"] != plan_hash:
                        raise ValueError("Admitted task identity mismatch")
                    validate_task(task,plan,plan_hash)
                    if admission["case_sha256"].get(path.stem)!=digest(path):
                        raise ValueError("Task content differs from its admission manifest")
                    tasks[path.stem] = task
            # A worker may finish the durable archive and stop before writing
            # its compact summary. Recover that transaction without rescoring.
            for path in sorted((work/"results").glob("*.json.gz")):
                ident=path.name[:-8]
                summary_path=work/"summaries"/(ident+".json")
                if ident in active or ident in completed or summary_path.exists():
                    continue
                if ident not in tasks:
                    raise ValueError("Unadmitted result archive")
                receipt=read(path)
                validate_receipt(receipt,tasks[ident],digest(work/"cases"/(ident+".json")),plan_hash,source_hash(tasks[ident]))
                atomic(summary_path,compact_receipt(receipt,digest(path)))
            for path in sorted((work/"summaries").glob("*.json")):
                ident = path.stem
                if ident not in completed:
                    receipt = read(path)
                    if ident not in tasks or receipt["task_sha256"] != digest(work/"cases"/(ident+".json")):
                        raise ValueError("Result task provenance mismatch")
                    validate_receipt(receipt,tasks[ident],digest(work/"cases"/(ident+".json")),plan_hash,source_hash(tasks[ident]))
                    if receipt.get("archive_sha256")!=digest(work/"results"/(ident+".json.gz")):
                        raise ValueError("Result archive differs from its compact receipt")
                    if receipt["result"]["status"] == "COMPLETE":
                        ingest(aggregates[receipt["height_exponent"]],receipt)
                        completed[ident] = dict(height_exponent=receipt["height_exponent"])
                        failures.pop(ident,None)
                    else:
                        failures[ident] = dict(status=receipt["result"]["status"],detail="Non-complete scorer result retained",at=now)
            for ident, job in list(active.items()):
                code = job["process"].poll()
                expired = now-job["started"] > plan["per_input_seconds"]
                if expired and code is None:
                    os.killpg(job["process"].pid,signal.SIGKILL)
                    job["process"].wait()
                    code = -signal.SIGKILL
                if code is not None:
                    if ident not in completed and not (work/"summaries"/(ident+".json")).exists() and not (work/"results"/(ident+".json.gz")).exists():
                        failures[ident] = dict(status="TIMEOUT" if expired else "ERROR",exit_code=code,at=now,
                            detail="No completed result; no coverage credit",log_path="work/logs/"+ident+".log")
                    job["log"].close()
                    del active[ident]
                    atomic(work/"failures.json",failures)
            halted = (base/"CANDIDATE_HALT.json").exists()
            budget_done = now-identity["start_epoch"] >= plan["overall_seconds"]
            preparation = read(work/"preparation.json",{})
            if not (stop[0] or halted or budget_done):
                occupied = {j["cpu"] for j in active.values()}
                for cpu in cpus:
                    if cpu in occupied:
                        continue
                    candidates = [ident for ident in tasks if ident not in completed and ident not in failures and ident not in active and not (work/"results"/(ident+".json.gz")).exists()]
                    if not candidates:
                        break
                    # Round-robin heights are encoded in admission_priority.
                    ident = min(candidates,key=lambda i:(tasks[i].get("admission_priority",0),i))
                    logpath = work/"logs"/(ident+".log")
                    logpath.parent.mkdir(parents=True,exist_ok=True)
                    log = open(logpath,"ab",buffering=0)
                    cmd = [sys.executable,str(Path(__file__).resolve()),"--base",str(base),"--case",ident,"--cpu",str(cpu)]
                    process = subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True)
                    active[ident] = dict(process=process,cpu=cpu,started=now,log=log)
            if now-last_status >= 2 or stop[0] or halted or budget_done:
                levels = []
                for spec in plan["levels"]:
                    height = spec["height_exponent"]
                    ids = {i for i,t in tasks.items() if t["height_exponent"]==height}
                    done = [r for i,r in completed.items() if i in ids]
                    bad = [r for i,r in failures.items() if i in ids]
                    aggregate = aggregates[height]
                    level_prep = preparation.get("levels",{}).get(str(height),{})
                    certificate = dict(level_prep.get("certificate",{}))
                    certificate["validation_basis"] = certificate.get("basis",certificate.get("validation_basis",""))
                    if spec.get("full_partner_set") is False:
                        certificate.update(verified=len(done),total=spec["target_inputs"],status="CONSTRUCTION_VERIFIED" if done else "CONSTRUCTION_RULE_VALIDATED")
                    levels.append(dict(spec,completed=len(done),running=len(ids & active.keys()),
                        pending=max(0,spec["target_inputs"]-len(done)-len(bad)-len(ids & active.keys())),
                        skipped=0,errors=sum(r["status"]!="TIMEOUT" for r in bad),timeouts=sum(r["status"]=="TIMEOUT" for r in bad),
                        admitted=len(ids),completed_pairs=aggregate["pairs"],threshold_input_counts=aggregate["input_counts"],threshold_pair_counts=aggregate["pair_counts"],
                        best_relative=aggregate["best_small"],unique_best_families=len(aggregate["families"]),certificate=certificate,
                        primitive_threshold_input_counts=aggregate["primitive_input_counts"],primitive_threshold_pair_counts=aggregate["primitive_pair_counts"],
                        best_primitive_relative=aggregate["best_primitive_small"],primitive_completed_pairs=aggregate["primitive_pairs"],
                        primitive_definition="gcd(x,y,z)==1; target-independent physical pair filter",
                        actual_digits_min=level_prep.get("actual_decimal_digits_min"),actual_digits_max=level_prep.get("actual_decimal_digits_max"),
                        factor_structure=spec.get("factor_structure","Four distinct primes, exponent one; 40 partners and 780 pairs per input"),
                        full_partner_set=spec.get("full_partner_set",True),selected_partner_count=40,
                        comparison_scope="All 780 pairs of the 40 selected partners" if spec.get("full_partner_set") is False else "All partners from the complete prime factorization",
                        status="COMPLETE" if len(done)==spec["target_inputs"] else "RUNNING" if ids & active.keys() else level_prep.get("status","PREPARING"),
                        preparation=level_prep,cpu_seconds=aggregate["cpu_seconds"],wall_seconds=aggregate["wall_seconds"]))
                all_done = is_complete_levels(levels)
                admitted_terminal = not active and all(i in completed or i in failures for i in tasks)
                preparation_finished = preparation.get("status") in ("COMPLETE","COMPLETE_WITH_DEFERRALS","HOLD")
                state = ("CANDIDATE_HALT" if halted else "STOPPED" if stop[0] else "BUDGET_REACHED" if budget_done else
                    "COMPLETE" if all_done else "INCOMPLETE" if preparation_finished and admitted_terminal else
                    "RUNNING" if active else "PREPARING")
                alert = read(base/"CANDIDATE_HALT.json",{})
                workers = [dict(id=f'cpu-{j["cpu"]}',cpu=j["cpu"],case_id=i,height_exponent=tasks[i]["height_exponent"],
                    status="SCORING",host=identity["host"],elapsed_seconds=now-j["started"],progress=read(work/"progress"/(i+".json"),{})) for i,j in active.items()]
                snapshot = dict(schema_version=1,experiment_id=plan["experiment_id"],status=state,updated_at=now,
                    start_epoch=identity["start_epoch"],levels=levels,workers=workers,host=identity["host"],
                    host_cpu_percent=psutil.cpu_percent(None),host_cpu_observed_at=now,
                    alerts=dict(candidate_count=int(bool(alert)),verified_count=int(bool(alert.get("verified")))),
                    sampling=plan.get("selection","Selected partner families; no uniform interval coverage"),
                    allocated_physical_cores=len(cpus),plan_sha256=plan_hash)
                atomic(work/"status.json",snapshot)
                last_status = now
                if state in ("COMPLETE","INCOMPLETE","CANDIDATE_HALT","STOPPED","BUDGET_REACHED"):
                    break
            time.sleep(.2)
    finally:
        for job in active.values():
            if job["process"].poll() is None:
                os.killpg(job["process"].pid,signal.SIGTERM)
        deadline = time.monotonic()+5
        for job in active.values():
            try:
                job["process"].wait(timeout=max(.1,deadline-time.monotonic()))
            except subprocess.TimeoutExpired:
                os.killpg(job["process"].pid,signal.SIGKILL)
                job["process"].wait()
            job["log"].close()
        final_status=read(work/"status.json")
        if final_status and final_status.get("status") in ("COMPLETE","INCOMPLETE","STOPPED","BUDGET_REACHED","CANDIDATE_HALT"):
            final_status["workers"]=[]
            for level in final_status["levels"]:
                level["pending"]+=level["running"]
                level["running"]=0
            final_status["updated_at"]=time.time()
            atomic(work/"status.json",final_status)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base",type=Path,default=BASE)
    parser.add_argument("--cpus",default="2,4,6,8,10,12")
    parser.add_argument("--case")
    parser.add_argument("--cpu",type=int)
    args = parser.parse_args()
    if args.case:
        run_case(args)
    else:
        main_loop(args)


if __name__ == "__main__":
    main()
