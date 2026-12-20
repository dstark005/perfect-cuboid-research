#!/usr/bin/env python3
"""Read-only GPU/CPU-tail fleet dashboard. Never launches or controls work.

Cloned from structural_launch_20260913; only optional GPU worker telemetry,
separate prior-CPU coverage and published GPU-pilot presentation are added.
No historical comparison or runner status file is bundled with this clone.
"""
from __future__ import annotations

import argparse
import hashlib
from datetime import datetime, timezone
from fractions import Fraction
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import re
import time

BASE = Path(__file__).resolve().parent
MAX_SNAPSHOT_BYTES = 4 * 1024 * 1024
ACTIVE = {"RUNNING", "ACTIVE", "SEARCHING"}


def read_json(path):
    if path is None:
        return {}, None
    try:
        with Path(path).open("rb") as stream:
            raw = stream.read(MAX_SNAPSHOT_BYTES + 1)
        if len(raw) > MAX_SNAPSHOT_BYTES:
            raise ValueError("snapshot exceeds 4 MiB")
        value = json.loads(raw)
        if not isinstance(value, dict):
            raise ValueError("snapshot must be an object")
        return value, None
    except FileNotFoundError:
        return {}, "Waiting for " + str(path)
    except (OSError, ValueError, UnicodeError) as exc:
        return {}, "Snapshot unavailable: " + str(exc)


def integer(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value >= 0 else None
    if isinstance(value, str) and value.isascii() and value.isdecimal() and len(value) <= 1000:
        return int(value)
    return None


def finite(value):
    if isinstance(value, bool):
        return None
    try:
        value = float(value)
        return value if math.isfinite(value) and value >= 0 else None
    except (TypeError, ValueError, OverflowError):
        return None


def stamp(value):
    try:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            value = float(value)
        elif isinstance(value, str):
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                return None
            value = dt.timestamp()
        else:
            return None
        if not math.isfinite(value):
            return None
        datetime.fromtimestamp(value, timezone.utc)
        return value
    except (ValueError, OverflowError, OSError):
        return None


def utc(value):
    return datetime.fromtimestamp(value, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def duration(value):
    value = finite(value)
    if value is None:
        return "Unknown"
    seconds = int(value)
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)
    if days:
        return f"{days}d {hours:02d}h {minutes:02d}m"
    if hours:
        return f"{hours}h {minutes:02d}m"
    if minutes:
        return f"{minutes}m {seconds:02d}s"
    return f"{seconds}s"


def count(value):
    value = integer(value)
    return "Unknown" if value is None else f"{value:,}"


def decimal_fraction(value):
    if isinstance(value,int) and not isinstance(value,bool):
        return Fraction(value) if value>=0 else None
    if isinstance(value,str) and len(value)<=1000 and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?",value):
        return Fraction(value)
    return None


def floor_decimal(value,places=3):
    if value is None:return "Unknown"
    scale=10**places;scaled=value.numerator*scale//value.denominator
    return f"{scaled//scale:,}.{scaled%scale:0{places}d}"


def percentage(done, total):
    done, total = integer(done), integer(total)
    if done is None or total is None or total <= 0 or done > total:
        return None
    return float(Fraction(done * 100, total))


def object_or_empty(value):
    return value if isinstance(value, dict) else {}


def known_text(value,fallback="Unknown"):
    return fallback if value is None else str(value)


def message_list(value):
    if not value:
        return []
    if not isinstance(value, list):
        value = [value]
    return [str(row.get("message", row) if isinstance(row, dict) else row)[:4000] for row in value[:50]]


def describe_coverage(value):
    if not isinstance(value, dict):
        return str(value)
    parts=[]
    if value.get("cofactor_primes"):
        parts.append("Cofactor primes: " + ", ".join(map(str,value["cofactor_primes"])))
    if value.get("each_exponent_choices"):
        parts.append("exponents " + ", ".join(map(str,value["each_exponent_choices"])))
    if value.get("m_strictly_above") is not None:
        parts.append("m > " + count(value["m_strictly_above"]))
    if value.get("ratio"):
        parts.append("p ≥ ceil(m/"+str(value["ratio"])+")")
    if value.get("canonical_largest_exponent_one_prime"):
        parts.append("p is the largest exponent-one prime")
    if value.get("requires_at_least_one_cofactor_prime_in"):
        parts.append("contains at least one of " + ", ".join(map(str,value["requires_at_least_one_cofactor_prime_in"])))
    if value.get("tau_m_squared_at_most") is not None:
        parts.append("τ(m²) ≤ " + count(value["tau_m_squared_at_most"]))
    return "; ".join(parts)+"." if parts else json.dumps(value,sort_keys=True)


def window_view(value,now):
    value=object_or_empty(value)
    if not value:
        return dict(available=False,status="UNPUBLISHED",remaining="Unknown",remaining_seconds=None,
                    duration="Unknown",started_at="Unknown",deadline_at="Unknown",progress_percent=None,
                    deadline_reached=False)
    start=stamp(value.get("started_at"));deadline=stamp(value.get("deadline_at"))
    length=finite(value.get("duration_seconds"))
    if length is None and start is not None and deadline is not None and deadline>start:length=deadline-start
    remaining=max(0,deadline-now) if deadline is not None else finite(value.get("remaining_seconds"))
    state=str(value.get("status","UNKNOWN")).upper()
    expired=state=="DEADLINE_REACHED" or (deadline is not None and now>=deadline)
    if expired:remaining=0;state="DEADLINE_REACHED"
    progress=None
    if length and remaining is not None:progress=100*min(1,max(0,1-remaining/length))
    return dict(available=True,status=state,remaining=duration(remaining),remaining_seconds=remaining,
                duration=duration(length),started_at=utc(start) if start is not None else "Unknown",
                deadline_at=utc(deadline) if deadline is not None else "Unknown",
                progress_percent=progress,deadline_reached=expired)


def view(snapshot, comparison=None, now=None, stale_after=120, load_error=None,
         comparison_error=None, snapshot_path=None, manifest_available=False):
    now = time.time() if now is None else now
    errors = message_list(snapshot.get("errors"))
    warnings = []
    if load_error:
        warnings.append(load_error)
    if comparison_error:
        warnings.append("Historical comparison unavailable: " + comparison_error)
    schema = snapshot.get("schema_version", snapshot.get("schema", 1))
    if schema != 1:
        warnings.append("Unsupported snapshot schema; live counters are withheld.")
        snapshot = {}
    status = str(snapshot.get("status", "WAITING")).upper()
    updated = stamp(snapshot.get("updated_at"))
    heartbeat = stamp(snapshot.get("heartbeat_at", snapshot.get("updated_at")))
    future = any(v is not None and v > now + 60 for v in (updated, heartbeat))
    stale = not snapshot or updated is None or heartbeat is None or now-updated > stale_after or now-heartbeat > stale_after or future
    if snapshot and stale:
        warnings.append("Telemetry is stale or its timestamp is invalid. Worker activity and ETA are not presented as live.")
    if future:
        warnings.append("The collector clock is more than 60 seconds ahead.")
    families = object_or_empty(snapshot.get("families"))
    work = object_or_empty(snapshot.get("work"))
    coverage = object_or_empty(snapshot.get("coverage"))
    run_window=window_view(snapshot.get("run_window"),now)
    pause_reason=str(snapshot.get("pause_reason",snapshot.get("reason",snapshot.get("status_reason",""))))
    if run_window["available"]:
        length=finite(object_or_empty(snapshot.get("run_window")).get("duration_seconds"))
        if length is not None and length!=43200:
            warnings.append("Published run duration differs from the requested 12-hour window; review the deadline metadata.")
    if coverage.get("type", "structural_families") != "structural_families":
        warnings.append("Unexpected coverage type. This page never infers a contiguous frontier.")
    if coverage.get("contiguous_frontier") is not None:
        warnings.append("A structural snapshot supplied a contiguous frontier; it is intentionally not used.")
    family_percent = percentage(families.get("completed"), families.get("total"))
    work_percent = percentage(work.get("completed"), work.get("total_estimate"))
    for name, done, total in [("family", families.get("completed"), families.get("total")),
                              ("work", work.get("completed"), work.get("total_estimate"))]:
        d, t = integer(done), integer(total)
        if d is not None and t is not None and d > t:
            warnings.append(f"Reported completed {name} count exceeds its total; percentage withheld.")
    raw_workers = snapshot.get("workers", [])
    if not isinstance(raw_workers, list):
        raw_workers = []
        warnings.append("Invalid worker list.")
    workers = []
    for worker in raw_workers[:256]:
        if not isinstance(worker, dict):
            continue
        when = stamp(worker.get("heartbeat_at"))
        age = None if when is None else max(0, now-when)
        worker_stale = stale or when is None or now-when > stale_after or when > now+60
        worker_status = str(worker.get("status", "UNKNOWN")).upper()
        gpu=object_or_empty(worker.get("gpu"))
        gpu_when=stamp(worker.get("gpu_telemetry_at",worker.get("heartbeat_at")))
        gpu_stale=worker_stale or gpu_when is None or now-gpu_when>stale_after or gpu_when>now+60
        utilization=finite(worker.get("gpu_utilization_percent",gpu.get("utilization_percent")))
        if utilization is not None and utilization>100:utilization=None
        memory_used=integer(worker.get("gpu_memory_used_mib",gpu.get("memory_used_mib")))
        memory_total=integer(worker.get("gpu_memory_total_mib",gpu.get("memory_total_mib")))
        if memory_used is not None and memory_total is not None and memory_used>memory_total:
            warnings.append("Inconsistent GPU memory telemetry for "+str(worker.get("id","unknown worker"))+"; values withheld.")
            memory_used=memory_total=None
        if gpu_stale:utilization=memory_used=memory_total=None
        memory="Unknown" if memory_used is None and memory_total is None else count(memory_used)+" / "+count(memory_total)+" MiB"
        family = worker.get("current_family")
        if isinstance(family, (dict, list)):
            family = json.dumps(family, sort_keys=True)
        workers.append(dict(id=str(worker.get("id", "Unknown")), pid=str(worker.get("pid", "—")),
                            status=worker_status, stale=worker_stale,
                            fresh_active=not worker_stale and worker_status in ACTIVE,
                            current_family=str(family) if family is not None else "—",
                            heartbeat_age=duration(age), heartbeat_at=utc(when) if when is not None else "Unknown",
                            host=known_text(worker.get("host")),gpu_name=known_text(worker.get("gpu_name",gpu.get("name"))),
                            gpu_utilization="Unknown" if utilization is None else f"{utilization:g}%",
                            gpu_memory=memory,gpu_telemetry_stale=gpu_stale,
                            cpu_tail_threads=count(worker.get("cpu_tail_threads")),
                            batch_id=known_text(worker.get("batch_id"),"—")))
    active_workers = sum(w["fresh_active"] for w in workers)
    eta, eta_basis = None, "Waiting for enough measured work."
    supplied_eta = finite(snapshot.get("eta_seconds", snapshot.get("estimated_seconds_remaining")))
    if not stale and status == "RUNNING" and not run_window["deadline_reached"]:
        if supplied_eta is not None:
            eta = supplied_eta
            eta_basis = str(snapshot.get("eta_basis", "Runner-provided estimate; not a completion guarantee."))
        else:
            done, total = integer(work.get("completed")), integer(work.get("total_estimate"))
            started = stamp(snapshot.get("started_at"))
            elapsed = now-started if started is not None else None
            if done and total is not None and total >= done and elapsed is not None and elapsed > 0:
                try:
                    eta = float(Fraction(total-done, done)) * elapsed
                except OverflowError:
                    eta = None
                eta_basis = "Estimate from completed endpoint-pair slots / elapsed wall time. Family costs vary; in-flight estimates are excluded."
    elif run_window["deadline_reached"]:
        eta_basis="Authorized deadline reached; pending domains are not certified."
    elif status == "COMPLETED" and family_percent == 100:
        eta, eta_basis = 0, "All reported families are completed."
    elif status in {"PAUSED", "FAILED", "VALIDATING", "CANDIDATE", "STOPPING"}:
        eta_basis = "ETA withheld while " + status.lower() + "."
    elif stale:
        eta_basis = "ETA withheld until fresh telemetry arrives."
    if eta is not None and not math.isfinite(eta):
        eta = None
    merged_comparison = dict(object_or_empty(snapshot.get("comparison")))
    merged_comparison.update(object_or_empty(comparison))
    raw_prior=object_or_empty(snapshot.get("prior_cpu_coverage")) or object_or_empty(merged_comparison.get("prior_cpu_coverage"))
    prior_cpu=dict(available=bool(raw_prior),completed_families=count(raw_prior.get("completed_families")),
                   distinct_lower=count(raw_prior.get("distinct_odd_edges_lower_bound")),
                   updated_at=known_text(raw_prior.get("updated_at")),source=known_text(raw_prior.get("source")),
                   definition=known_text(raw_prior.get("definition"),"Earlier CPU certificates, shown separately. This dashboard never adds them to the GPU-phase headline counter."))
    raw_pilot=object_or_empty(snapshot.get("gpu_pilot")) or object_or_empty(merged_comparison.get("gpu_pilot"))
    gpu_pilot=dict(available=bool(raw_pilot),status=known_text(raw_pilot.get("status")),
                   workload=known_text(raw_pilot.get("workload")),speed_ratio=known_text(raw_pilot.get("speed_ratio")),
                   baseline_seconds=known_text(raw_pilot.get("baseline_seconds")),hybrid_seconds=known_text(raw_pilot.get("hybrid_seconds")),
                   source=known_text(raw_pilot.get("source")),
                   note=known_text(raw_pilot.get("note"),"Matched pilot measurements only. Not multiplied into the certified-number throughput ratio."))
    number_source=object_or_empty(snapshot.get("numbers"))
    if number_source and number_source.get("count_type") not in {"rigorous_prime_count_bounds","exact_prime_counts"}:
        warnings.append("Unknown number-count method; distinct-edge counters withheld.")
        number_source={}
    number_lower=integer(number_source.get("completed_lower_bound"))
    number_upper=integer(number_source.get("completed_upper_bound"))
    if number_lower is not None and number_upper is not None and number_lower>number_upper:
        warnings.append("Distinct-edge lower bound exceeds its upper bound; counters and rate withheld.")
        number_source={}
    number_exact=number_source.get("exact") is True
    number_rate=decimal_fraction(number_source.get("per_second_lower_bound"))
    if stale or status not in {"RUNNING","COMPLETED"} or run_window["deadline_reached"]:number_rate=None
    baseline=object_or_empty(merged_comparison.get("calendar_baseline"))
    baseline_n=decimal_fraction(baseline.get("odd_inputs"))
    baseline_elapsed=decimal_fraction(baseline.get("elapsed_seconds"))
    baseline_rate=baseline_n/baseline_elapsed if baseline_n and baseline_elapsed else None
    number_ratio=number_rate/baseline_rate if number_rate is not None and baseline_rate else None
    comparison_facts=[]
    for fact in merged_comparison.get("facts",[]) if isinstance(merged_comparison.get("facts",[]),list) else []:
        if isinstance(fact,dict):
            comparison_facts.append(dict(label=str(fact.get("label","Comparison")),value=str(fact.get("value","Unknown")),note=str(fact.get("note",""))))
        else:
            comparison_facts.append(dict(label="Context",value=str(fact),note=""))
    if baseline_rate is not None:
        comparison_facts.insert(1,dict(label="Old sweep calendar average",value=floor_decimal(baseline_rate)+" odd edges / second",note="20T odd inputs / 427,265.756s. Number throughput, not equal coverage geometry."))
    historical = object_or_empty(merged_comparison.get("historical_contiguous"))
    if not historical:
        historical = object_or_empty(merged_comparison.get("historical"))
    if not historical and "contiguous_odd_frontier" in merged_comparison:
        historical = merged_comparison
    history = dict(published=count(historical.get("published_odd_frontier")),
                   frontier=count(historical.get("contiguous_odd_frontier")),
                   status=str(historical.get("status", "Unknown")),
                   updated_at=str(historical.get("updated_at", "Unknown")),
                   source=str(historical.get("source", "Not supplied")))
    manifest = object_or_empty(snapshot.get("manifest"))
    raw_hits = snapshot.get("hits")
    hits = raw_hits if isinstance(raw_hits, list) else None
    omitted = coverage.get("omitted")
    if isinstance(omitted, list):
        omitted = "; ".join(map(str, omitted))
    queued_campaigns=[]
    for campaign in snapshot.get("queued_campaigns",[]) if isinstance(snapshot.get("queued_campaigns",[]),list) else []:
        if not isinstance(campaign,dict):continue
        queued_campaigns.append(dict(job_id=str(campaign.get("job_id","Unknown campaign")),
                                     status=str(campaign.get("status","QUEUED")),
                                     total=count(campaign.get("total_families",campaign.get("job_count",object_or_empty(campaign.get("families")).get("total")))),
                                     manifest=str(campaign.get("manifest_path",campaign.get("manifest","Not supplied")))))
    stages=[]
    raw_stages=snapshot.get("stages",[])
    for stage in raw_stages if isinstance(raw_stages,list) else []:
        if not isinstance(stage,dict):continue
        stages.append(dict(name=str(stage.get("name",stage.get("job_id","Unknown"))),
                           status=str(stage.get("status","UNKNOWN")).upper(),
                           completed=count(stage.get("completed")),total=count(stage.get("total")),
                           percent=percentage(stage.get("completed"),stage.get("total"))))
    valid_stage_rows=[s for s in raw_stages if isinstance(s,dict)] if isinstance(raw_stages,list) else []
    stage_counts_valid=bool(valid_stage_rows) and all(integer(s.get("completed")) is not None and integer(s.get("total")) is not None for s in valid_stage_rows)
    stages_combined=bool(stage_counts_valid and
        sum(integer(s["completed"]) for s in valid_stage_rows)==integer(families.get("completed")) and
        sum(integer(s["total"]) for s in valid_stage_rows)==integer(families.get("total")))
    active_stages=[s for s in stages if s["status"] in ACTIVE|{"VALIDATING"}]
    completed_stages=[s for s in stages if s["status"]=="COMPLETED"]
    if active_stages:
        stage_summary=" · ".join("Stage "+s["name"]+" "+s["status"].lower() for s in active_stages+completed_stages)
    elif stages and len(completed_stages)==len(stages):
        stage_summary="All "+str(len(stages))+" loaded stages completed"
    elif stages:
        stage_summary=" · ".join("Stage "+s["name"]+" "+s["status"].lower() for s in stages)
    else:stage_summary=""
    return dict(schema_version=1, job_id=str(snapshot.get("job_id", "Waiting for job")),
                status=status, stale=stale, snapshot_available=bool(snapshot),
                generated_at=utc(now), updated_at=utc(updated) if updated is not None else "Unknown",
                heartbeat_at=utc(heartbeat) if heartbeat is not None else "Unknown",
                heartbeat_age=duration(None if heartbeat is None else max(0, now-heartbeat)),
                host=str(snapshot.get("host", "Unknown")), synthetic=bool(snapshot.get("synthetic")),
                coverage_badge="STRUCTURAL FAMILIES · NOT CONTIGUOUS",
                families={k:count(families.get(k)) for k in ("total","completed","running","queued","failed","skipped_known","skipped_campaign_floor")},
                family_percent=family_percent,
                work=dict(completed=count(work.get("completed")),total=count(work.get("total_estimate")),
                          in_flight=count(work.get("in_flight_estimate")),
                          unit=str(work.get("unit", "endpoint_pair_slots")),percent=work_percent),
                eta=duration(eta),eta_basis=eta_basis,
                workers=workers,active_workers=active_workers,reported_workers=len(workers),
                worker_capacity=count(snapshot.get("worker_capacity",len(workers))),queued_campaigns=queued_campaigns,
                stages=stages,stage_summary=stage_summary,stages_combined=stages_combined,
                run_window=run_window,pause_reason=pause_reason,
                numbers=dict(completed_lower=count(number_source.get("completed_lower_bound")),
                             completed_upper=count(number_source.get("completed_upper_bound")),
                             total_lower=count(number_source.get("total_lower_bound")),
                             exact=number_exact,rate_lower=floor_decimal(number_rate),
                             calendar_ratio_lower=floor_decimal(number_ratio),
                             definition=str(number_source.get("definition","Only distinct odd edges in completed, disjoint family certificates are credited. Coordinate gaps are not counted.")),
                             count_type=str(number_source.get("count_type","Unavailable"))),
                hits_count="Unknown" if hits is None else str(len(hits)),hits=(hits or [])[:20],
                errors=errors,warnings=warnings,
                coverage=dict(description=describe_coverage(coverage.get("description", "Exact outside-prime families from the pinned manifest; not every intervening odd edge.")),
                              floor=count(coverage.get("odd_edge_floor")),
                              endpoint=count(coverage.get("largest_family_endpoint")),
                              omitted=str(omitted or "See the manifest for the exact omitted complement.")),
                manifest=dict(path=str(manifest.get("path", snapshot.get("manifest_path", "Not supplied"))),
                              sha256=str(manifest.get("sha256", snapshot.get("manifest_sha256", "Not supplied"))),
                              available=manifest_available),
                snapshot_path=str(snapshot_path or "Not supplied"),history=history,
                comparison=merged_comparison,comparison_facts=comparison_facts,
                prior_cpu_coverage=prior_cpu,gpu_pilot=gpu_pilot)


def make_handler(snapshot_path, comparison_path=None, manifest_path=None, stale_after=120):
    snapshot_path = Path(snapshot_path)
    comparison_path = Path(comparison_path) if comparison_path else None
    manifest_path = Path(manifest_path) if manifest_path else None
    manifest_cache={}

    def manifest_state(snapshot):
        if not manifest_path:return False,None
        expected=object_or_empty(snapshot.get("manifest")).get("sha256",snapshot.get("manifest_sha256"))
        if not expected:return False,None
        try:
            stat=manifest_path.stat();key=(stat.st_mtime_ns,stat.st_size)
            if manifest_cache.get("key")!=key:
                manifest_cache.update(key=key,sha256=hashlib.sha256(manifest_path.read_bytes()).hexdigest())
            if manifest_cache["sha256"]!=expected:
                return False,"Configured manifest hash does not match the runner snapshot; download withheld."
            return True,None
        except OSError as exc:
            return False,"Manifest unavailable: "+str(exc)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            route = self.path.split("?", 1)[0]
            if route in {"/api/status", "/health"}:
                snap, error = read_json(snapshot_path)
                comparison, cmp_error = read_json(comparison_path)
                manifest_ok,manifest_error=manifest_state(snap)
                payload = view(snap, comparison, stale_after=stale_after,load_error=error,
                               comparison_error=cmp_error,snapshot_path=snapshot_path,
                               manifest_available=manifest_ok)
                if manifest_error:payload["warnings"].append(manifest_error)
                if route == "/health":
                    payload = dict(server_ok=True,snapshot_available=payload["snapshot_available"],
                                   stale=payload["stale"],status=payload["status"])
                self.send_bytes(json.dumps(payload,ensure_ascii=False).encode(),"application/json; charset=utf-8")
                return
            routes = {"/":"dashboard.html","/dashboard.css":"dashboard.css","/dashboard.js":"dashboard.js"}
            if route in routes:
                path=BASE/routes[route]
                mime={".html":"text/html",".css":"text/css",".js":"text/javascript"}[path.suffix]
                self.send_bytes(path.read_bytes(),mime+"; charset=utf-8")
                return
            if route == "/manifest" and manifest_path and manifest_state(read_json(snapshot_path)[0])[0]:
                body=manifest_path.read_bytes()
                current=read_json(snapshot_path)[0]
                expected=object_or_empty(current.get("manifest")).get("sha256",current.get("manifest_sha256"))
                if hashlib.sha256(body).hexdigest()!=expected:
                    self.send_error(409,"Manifest changed; no unpinned download served");return
                self.send_bytes(body,"application/json; charset=utf-8",download=True)
                return
            if route == "/favicon.ico":
                self.send_response(204);self.end_headers();return
            self.send_error(404)

        def do_POST(self):
            self.send_error(405,"Read-only dashboard")

        def send_bytes(self,body,mime,download=False):
            self.send_response(200)
            self.send_header("Content-Type",mime)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            if download:self.send_header("Content-Disposition","attachment; filename=structural_manifest.json")
            self.end_headers();self.wfile.write(body)

        def log_message(self,fmt,*args):
            if not self.path.startswith("/api/status"):
                super().log_message(fmt,*args)
    return Handler


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--snapshot",type=Path,default=BASE/"work/status.json")
    ap.add_argument("--comparison",type=Path)
    ap.add_argument("--manifest",type=Path)
    ap.add_argument("--bind",default="127.0.0.1")
    ap.add_argument("--port",type=int,default=8797)
    ap.add_argument("--stale-after",type=float,default=120)
    args=ap.parse_args()
    server=ThreadingHTTPServer((args.bind,args.port),make_handler(args.snapshot,args.comparison,args.manifest,args.stale_after))
    print(json.dumps(dict(url=f"http://{args.bind}:{server.server_port}/",read_only=True,snapshot=str(args.snapshot))),flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()


if __name__ == "__main__":main()
