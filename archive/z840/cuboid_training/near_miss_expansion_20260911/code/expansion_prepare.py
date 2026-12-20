#!/usr/bin/env python3
"""Freeze a new matched experiment, without selecting inputs by their scores."""
import argparse
from pathlib import Path
import time
from expansion_runner import atomic, digest, read

BASE=Path(__file__).resolve().parents[1]
OLD=BASE.parent/"near_miss_extreme_20260911"


def prepare(base,baseline,heights,count,max_components,prime_bound,job_seconds,case_seconds):
    if (base/"release.json").exists():raise ValueError("Refusing to overwrite a frozen release")
    if not 1<=count<=1000 or any(h not in (40,1000,10000,100000,1000000) for h in heights):raise ValueError("Invalid prior-input census")
    expected="3097fd7a205e5bd31f6762feea87ec38442739166cb1264c31e1c2cbe98ea06a"
    if digest(baseline/"release.json")!=expected:raise ValueError("Prior experiment release mismatch")
    plan=dict(schema_version=1,title="More partners, same inputs",created_at=time.time(),seed="extreme-blocks-20260911-v1",
        sampling_rule="First frozen indices in each declared height; no redrawing, score selection, or replacement",
        levels=[dict(height=h,target_inputs=count) for h in heights],max_components=max_components,prime_bound=prime_bound,
        job_wall_seconds=job_seconds,case_wall_seconds=case_seconds,max_case_work_bytes=512<<20,
        original_release_sha256=expected,primary_outcome="Exact global relative minimum versus the same earlier input",
        secondary_outcomes=["absolute minimum","aligned-prefix fraction minimum","CPU cost by component stage"],
        full_partner_set=False,interval_coverage=False,primitive_only_minimum=False,pair_tail_frequency=False,
        component_policy="Entire isolated prime power remains an exponent-one coprime component")
    atomic(base/"plan.json",plan);plan_sha=digest(base/"plan.json");cases={}
    for index in range(count):
        for hi,height in enumerate(heights):
            ident=f"h{height}_{index:04d}";path=baseline/"work/summaries"/(ident+".json");old=read(path)
            if old["case_id"]!=ident or old["result"]["status"]!="COMPLETE" or old["result"]["partners"]!=40:
                raise ValueError("Earlier result is missing/incomplete")
            task=dict(id=ident,height=height,index=index,priority=index*len(heights)+hi,plan_sha256=plan_sha,
                baseline_input_digest=old["construction"]["digest"],baseline_recipe=old["construction"]["recipe"],
                baseline_summary_sha256=digest(path),baseline_archive_sha256=old["archive_sha256"],
                baseline_relative=old["result"]["best_by_metric"]["relative_fracT"])
            dest=base/"work/cases"/(ident+".json");atomic(dest,task);cases[ident]=digest(dest)
    atomic(base/"work/admission.json",dict(plan_sha256=plan_sha,case_sha256=cases))
    runtime=("expansion_runner.py","expansion_math.py","refine_components.py","extreme_verify_alert.py")
    sources={"code/"+name:digest(base/"code"/name) for name in runtime}
    sources["../near_miss_extreme_20260911/code/extreme_blocks.py"]=digest(baseline/"code/extreme_blocks.py")
    support={"code/"+name:digest(base/"code"/name) for name in ("expansion_prepare.py","expansion_mirror.py","expansion_dashboard.py")}
    atomic(base/"release.json",dict(schema_version=1,plan_sha256=plan_sha,admission_sha256=digest(base/"work/admission.json"),
        source_sha256=sources,support_source_sha256=support))
    return dict(inputs=len(cases),release_sha256=digest(base/"release.json"),plan_sha256=plan_sha)


if __name__=="__main__":
    import json
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--base",type=Path,default=BASE);p.add_argument("--baseline",type=Path,default=OLD)
    p.add_argument("--heights",default="40,1000,10000");p.add_argument("--count",type=int,default=256)
    p.add_argument("--max-components",type=int,default=8);p.add_argument("--prime-bound",type=int,default=100000)
    p.add_argument("--job-seconds",type=int,default=7200);p.add_argument("--case-seconds",type=int,default=900)
    a=p.parse_args();print(json.dumps(prepare(a.base,a.baseline,[int(v) for v in a.heights.split(',')],a.count,a.max_components,a.prime_bound,a.job_seconds,a.case_seconds)))
