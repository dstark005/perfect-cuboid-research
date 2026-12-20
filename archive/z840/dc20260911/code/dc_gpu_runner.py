#!/usr/bin/env python3
"""Divisor-complexity campaign runner for a host's GPUs (one lane per host).

Claims unfinished queue items (optionally filtered by arm, r and a static
shard), runs the exact GPU walk on a pool of devices, splits large edges across
all devices by target range and merges the parts, stores one record per input
in the same schema as the CPU runner, and republishes an atomic status
snapshot that also carries live GPU metrics (utilisation, memory, temperature,
power, clocks) from nvidia-smi.  An exact zero is persisted and fsynced before
anything else and the lane halts.
"""
import argparse, json, os, subprocess, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dc_runner import exact_bits, log2int  # noqa: E402

def nvsmi(devices, smi):
    q = "uuid,name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw,clocks.sm,clocks.mem,fan.speed,pstate"
    try:
        p = subprocess.run([smi, f"--query-gpu={q}", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=8)
    except Exception as e:
        return {"error": repr(e)[:200]}
    out = {}
    for line in p.stdout.strip().splitlines():
        f = [s.strip() for s in line.split(",")]
        if len(f) < 11:
            continue
        def num(v):
            try:
                return float(v)
            except Exception:
                return None
        out[f[0]] = {"uuid": f[0], "name": f[1], "util_pct": num(f[2]), "mem_used_mib": num(f[3]),
                     "mem_total_mib": num(f[4]), "temp_c": num(f[5]), "power_w": num(f[6]),
                     "sm_mhz": num(f[7]), "mem_mhz": num(f[8]), "fan_pct": num(f[9]), "pstate": f[10],
                     "in_pool": f[0] in devices}
    return out

class GpuLane:
    def __init__(self, a):
        self.a = a
        self.out = Path(a.out); (self.out / "results").mkdir(parents=True, exist_ok=True)
        items = [json.loads(l) for l in Path(a.queue).read_text().splitlines() if l.strip()]
        arms = set(a.arms.split(",")) if a.arms else None
        sel = []
        for idx, it in enumerate(items):
            if arms and it["arm"] not in arms: continue
            if a.min_r and it["r"] < a.min_r: continue
            if a.max_r and it["r"] > a.max_r: continue
            if a.shard:
                i, n = map(int, a.shard.split("/"))
                if idx % n != i: continue
            sel.append(it)
        self.items = sel
        self.done = {}
        for d in [self.out / "results"] + [Path(p) for p in (a.done_dirs.split(",") if a.done_dirs else [])]:
            for f in Path(d).glob("*.json"):
                try:
                    r = json.loads(f.read_text())
                    if r.get("status") == "COMPLETE":
                        self.done[f.stem] = r
                except Exception:
                    pass
        self.devices = a.devices.split(",")
        self.free = list(self.devices)
        self.active = {}
        self.lock = threading.Lock()
        self.start = time.time()
        self.errors = 0
        self.halt = False
        self.metrics = {}

    # ---- one engine invocation on one device -------------------------------
    def invoke(self, it, dev, k0=None, k1=None):
        cmd = [self.a.bin, it["spec"], "--top", str(self.a.top), "--tag", it["id"]]
        if k0 is not None:
            cmd += ["--krange", str(k0), str(k1)]
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=dev)
        for attempt in range(4):
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=self.a.timeout, env=env)
            if p.returncode == 0 and p.stdout.strip():
                return json.loads(p.stdout)
            transient = "busy or unavailable" in (p.stderr or "") or "out of memory" in (p.stderr or "")
            if not transient or attempt == 3:
                raise RuntimeError(f"rc={p.returncode} {p.stderr[-400:]}")
            time.sleep(5 * (attempt + 1))

    def run_one(self, it, devs):
        t0 = time.time()
        with self.lock:
            self.active[it["id"]] = {"id": it["id"], "r": it["r"], "partners": it["partners"],
                                     "devices": devs, "threads": len(devs), "started": t0}
        rec = {"item": it, "wall_seconds": None, "status": "ERROR", "devices": devs}
        try:
            n = it["partners"]
            if len(devs) == 1:
                eng = self.invoke(it, devs[0])
            else:
                parts = [None] * len(devs); errs = []
                def part(i):
                    k0 = n * i // len(devs); k1 = n * (i + 1) // len(devs)
                    try:
                        parts[i] = self.invoke(it, devs[i], k0, k1)
                    except Exception as e:
                        errs.append(repr(e)[-300:])
                ts = [threading.Thread(target=part, args=(i,)) for i in range(len(devs))]
                for t in ts: t.start()
                for t in ts: t.join()
                if errs:
                    raise RuntimeError("; ".join(errs))
                eng = dict(parts[0]); eng["parts"] = [{"device": p["device"], "krange": p["krange"], "scan_seconds": p["scan_seconds"]} for p in parts]
                eng["scan_seconds"] = max(p["scan_seconds"] for p in parts)
                eng["total_seconds"] = max(p["total_seconds"] for p in parts)
                eng["steps_estimate"] = sum(p["steps_estimate"] for p in parts)
                eng["cuboids"] = sum((p["cuboids"] for p in parts), [])
                eng["top"] = sum((p["top"] for p in parts), [])
                eng["krange"] = [0, n]
            rec["wall_seconds"] = time.time() - t0
            if eng.get("partners") != n:
                rec["status"] = "CENSUS_MISMATCH"
            else:
                rec["status"] = "COMPLETE"
            for t in eng.get("top", []):
                t["exact_bits"] = exact_bits(t)
            eng["top"].sort(key=lambda t: -t["exact_bits"])
            del eng["top"][self.a.top:]
            eng["backend"] = "gpu"
            rec["engine"] = eng
            if eng.get("cuboids"):
                self.persist_candidate(it, eng)
        except subprocess.TimeoutExpired:
            rec["status"] = "TIMEOUT"; rec["wall_seconds"] = time.time() - t0
        except Exception as e:
            rec["stderr"] = repr(e)[-800:]; rec["wall_seconds"] = time.time() - t0
        tmp = self.out / "results" / (it["id"] + ".json.tmp")
        tmp.write_text(json.dumps(rec, sort_keys=True))
        os.replace(tmp, self.out / "results" / (it["id"] + ".json"))
        with self.lock:
            self.active.pop(it["id"], None)
            self.done[it["id"]] = rec
            if rec["status"] != "COMPLETE":
                self.errors += 1
            self.free.extend(devs)

    def persist_candidate(self, it, eng):
        path = self.out / f"PERFECT_CUBOID_CANDIDATE_{it['id']}.json"
        body = json.dumps({"status": "EXACT_ZERO_REQUIRES_INDEPENDENT_VERIFICATION", "item": it, "engine": eng}, indent=2)
        sys.stderr.write("EXACT ZERO: " + body + "\n"); sys.stderr.flush()
        with open(path, "w") as f:
            f.write(body); f.flush(); os.fsync(f.fileno())
        self.halt = True

    def snapshot(self):
        mine = [r for r in self.done.values() if r.get("status") == "COMPLETE" and r.get("engine", {}).get("backend") == "gpu"]
        best = None; hist = {}
        for r in mine:
            top = r["engine"].get("top") or []
            if not top: continue
            b = top[0]["exact_bits"]; rr = r["item"]["r"]
            h = hist.setdefault(rr, {"inputs": 0, "max_bits": None, "sum_bits": 0.0, "thresholds": {}})
            h["inputs"] += 1; h["sum_bits"] += b
            h["max_bits"] = b if h["max_bits"] is None else max(h["max_bits"], b)
            for thr in (40, 50, 60, 70, 74.188362, 80, 90, 100):
                h["thresholds"][str(thr)] = h["thresholds"].get(str(thr), 0) + (1 if b > thr else 0)
            if best is None or b > best["exact_bits"]:
                best = dict(top[0]); best.update(id=r["item"]["id"], spec=r["item"]["spec"], r=rr, partners=r["item"]["partners"])
        for h in hist.values():
            h["mean_bits"] = h["sum_bits"] / h["inputs"] if h["inputs"] else None; h.pop("sum_bits")
        steps = sum(r["item"]["steps_estimate"] for r in mine)
        gpu_s = sum(r["engine"].get("scan_seconds", 0) * len(r.get("devices", [1])) for r in mine)
        pending = [i for i in self.items if i["id"] not in self.done]
        return {"schema_version": 2, "lane": self.a.lane, "lane_label": self.a.label, "backend": "gpu",
                "updated_at": int(time.time()), "start_epoch": int(self.start), "host": self.a.host,
                "allocated_threads": len(self.devices), "devices": self.devices,
                "total_inputs": len(self.items), "completed": len(mine),
                "completed_elsewhere": len([i for i in self.items if i["id"] in self.done]) - len(mine),
                "errors": self.errors, "pending": len(pending), "running": len(self.active),
                "halted_on_candidate": self.halt,
                "workers": sorted(self.active.values(), key=lambda w: w["started"]),
                "steps_completed": steps, "steps_total": sum(i["steps_estimate"] for i in pending) + steps,
                "ns_per_step_per_core": (gpu_s / steps * 1e9) if steps else None,
                "cpu_seconds": gpu_s, "by_r": hist, "best": best, "gpu_metrics": self.metrics,
                "eta_assumption": "Remaining exact pair-steps of this lane's pending inputs divided by the measured GPU-seconds per step of its completed inputs and its device count.",
                "estimated_seconds_remaining": None if not steps else sum(i["steps_estimate"] for i in pending) * (gpu_s / steps) / max(1, len(self.devices))}

    def publish(self):
        self.metrics = nvsmi(set(self.devices), self.a.smi)
        s = self.snapshot()
        tmp = self.out / "status.json.tmp"; tmp.write_text(json.dumps(s, sort_keys=True)); os.replace(tmp, self.out / "status.json")

    def main(self):
        todo = [i for i in self.items if i["id"] not in self.done]
        # big edges first so the multi-device split is used while small ones backfill
        todo.sort(key=lambda i: -i["partners"])
        pool = []; last = 0.0
        while (todo or pool) and not self.halt:
            with self.lock:
                free = list(self.free)
            if todo and free:
                it = todo[0]
                if it["partners"] >= self.a.split_threshold:
                    if len(free) == len(self.devices):
                        todo.pop(0); devs = list(self.devices)
                        with self.lock: self.free = []
                        t = threading.Thread(target=self.run_one, args=(it, devs), daemon=True); t.start(); pool.append(t)
                else:
                    todo.pop(0); dev = free[0]
                    with self.lock: self.free.remove(dev)
                    t = threading.Thread(target=self.run_one, args=(it, [dev]), daemon=True); t.start(); pool.append(t)
            pool = [t for t in pool if t.is_alive()]
            if time.time() - last > 3:
                self.publish(); last = time.time()
            time.sleep(0.1)
        for t in pool: t.join()
        self.publish()
        print(json.dumps(self.snapshot().get("best"), indent=1))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", required=True); ap.add_argument("--out", required=True); ap.add_argument("--bin", required=True)
    ap.add_argument("--devices", required=True, help="comma list of CUDA_VISIBLE_DEVICES values (UUIDs preferred)")
    ap.add_argument("--lane", required=True); ap.add_argument("--label", default="")
    ap.add_argument("--arms", default=""); ap.add_argument("--min-r", type=int, default=0); ap.add_argument("--max-r", type=int, default=0)
    ap.add_argument("--shard", default=""); ap.add_argument("--done-dirs", default="")
    ap.add_argument("--top", type=int, default=16); ap.add_argument("--timeout", type=float, default=200000)
    ap.add_argument("--split-threshold", type=int, default=400000)
    ap.add_argument("--smi", default="nvidia-smi"); ap.add_argument("--host", default=os.uname().nodename)
    GpuLane(ap.parse_args()).main()
