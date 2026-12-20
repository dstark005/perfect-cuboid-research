#!/usr/bin/env python3
"""Divisor-complexity campaign runner (one lane).

Claims unfinished queue items of one arm, runs the exact scanner, stores the
complete engine record per input and atomically republishes a status snapshot.
An exact zero is a perfect cuboid: it is persisted and fsynced before anything
else happens and the lane stops.
"""
import argparse, json, math, os, subprocess, sys, time, threading
from pathlib import Path

def log2int(n):
    b = n.bit_length()
    if b <= 1023:
        return math.log2(n) if n else float("-inf")
    return (b - 53) + math.log2(n >> (b - 53))

def exact_bits(rec):
    c = int(rec["c"]); d = int(rec["delta"])
    return log2int(c * c) - log2int(d)

class Lane:
    def __init__(self, a):
        self.a = a
        self.out = Path(a.out); (self.out / "results").mkdir(parents=True, exist_ok=True)
        self.items = [json.loads(l) for l in Path(a.queue).read_text().splitlines() if l.strip()]
        self.items = [i for i in self.items if i["arm"] == a.arm]
        self.done = {}
        for f in (self.out / "results").glob("*.json"):
            try:
                self.done[f.stem] = json.loads(f.read_text())
            except Exception:
                pass
        self.active = {}
        self.lock = threading.Lock()
        self.start = time.time()
        self.errors = 0
        self.halt = False
        self.cpus = []
        for part in (a.cpus or "").split(","):
            if not part:
                continue
            if "-" in part:
                lo, hi = part.split("-"); self.cpus += list(range(int(lo), int(hi) + 1))
            else:
                self.cpus.append(int(part))
        self.slot_free = [True] * (len(self.cpus) // max(1, a.threads) if self.cpus else 0)

    def run_one(self, it):
        t0 = time.time()
        with self.lock:
            self.active[it["id"]] = {"id": it["id"], "r": it["r"], "partners": it["partners"],
                                     "threads": self.a.threads, "started": t0}
        cmd = [self.a.bin, it["spec"], "--threads", str(self.a.threads),
               "--top", str(self.a.top), "--tag", it["id"]]
        if self.cpus:
            with self.lock:
                slot = next(i for i in range(len(self.slot_free)) if self.slot_free[i])
                self.slot_free[slot] = False
            cores = self.cpus[slot * self.a.threads:(slot + 1) * self.a.threads]
            cmd = ["taskset", "-c", ",".join(map(str, cores))] + cmd
            self.active[it["id"]]["cores"] = cores
        else:
            slot = None
        rec = {"item": it, "wall_seconds": None, "status": "ERROR"}
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=self.a.timeout)
            rec["wall_seconds"] = time.time() - t0
            if p.returncode == 0 and p.stdout.strip():
                eng = json.loads(p.stdout)
                rec["engine"] = eng
                rec["status"] = "COMPLETE"
                if eng.get("partners") != it["partners"]:
                    rec["status"] = "CENSUS_MISMATCH"
                for t in eng.get("top", []):
                    t["exact_bits"] = exact_bits(t)
                eng["top"].sort(key=lambda t: -t["exact_bits"])
                if eng.get("cuboids"):
                    self.persist_candidate(it, eng)
            else:
                rec["stderr"] = (p.stderr or "")[-800:]
                rec["returncode"] = p.returncode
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
            if slot is not None:
                self.slot_free[slot] = True
            if rec["status"] != "COMPLETE":
                self.errors += 1

    def persist_candidate(self, it, eng):
        path = self.out / f"PERFECT_CUBOID_CANDIDATE_{it['id']}.json"
        body = json.dumps({"status": "EXACT_ZERO_REQUIRES_INDEPENDENT_VERIFICATION",
                           "item": it, "engine": eng}, indent=2)
        sys.stderr.write("EXACT ZERO: " + body + "\n"); sys.stderr.flush()
        with open(path, "w") as f:
            f.write(body); f.flush(); os.fsync(f.fileno())
        self.halt = True

    def snapshot(self):
        comp = [r for r in self.done.values() if r.get("status") == "COMPLETE"]
        best = None
        hist = {}
        for r in comp:
            top = r["engine"].get("top") or []
            if not top:
                continue
            b = top[0]["exact_bits"]
            rr = r["item"]["r"]
            h = hist.setdefault(rr, {"inputs": 0, "max_bits": None, "sum_bits": 0.0, "thresholds": {}})
            h["inputs"] += 1; h["sum_bits"] += b
            h["max_bits"] = b if h["max_bits"] is None else max(h["max_bits"], b)
            for thr in (40, 50, 60, 70, 74.188362, 80, 90, 100):
                key = str(thr)
                h["thresholds"][key] = h["thresholds"].get(key, 0) + (1 if b > thr else 0)
            if best is None or b > best["exact_bits"]:
                best = dict(top[0]); best["id"] = r["item"]["id"]; best["spec"] = r["item"]["spec"]
                best["r"] = rr; best["partners"] = r["item"]["partners"]
        for h in hist.values():
            h["mean_bits"] = h["sum_bits"] / h["inputs"] if h["inputs"] else None
            h.pop("sum_bits")
        steps_done = sum(r["item"]["steps_estimate"] for r in comp)
        cpu = sum((r.get("wall_seconds") or 0) * r["item"]["threads"] for r in comp)
        return {"schema_version": 1, "lane": self.a.arm, "updated_at": int(time.time()),
                "start_epoch": int(self.start), "host": self.a.host,
                "allocated_threads": self.a.budget,
                "total_inputs": len(self.items), "completed": len(comp),
                "errors": self.errors, "pending": len(self.items) - len(self.done),
                "running": len(self.active), "halted_on_candidate": self.halt,
                "workers": sorted(self.active.values(), key=lambda w: w["started"]),
                "steps_completed": steps_done,
                "steps_total": sum(i["steps_estimate"] for i in self.items),
                "ns_per_step_per_core": (cpu / steps_done * 1e9) if steps_done else None,
                "cpu_seconds": cpu, "by_r": hist, "best": best,
                "eta_assumption": "Remaining seconds use the measured ns/step/core of completed inputs in this lane at its allocated thread count; it is not a pooled fleet average.",
                "estimated_seconds_remaining": None if not steps_done else
                    (sum(i["steps_estimate"] for i in self.items) - steps_done) * (cpu / steps_done) / max(1, self.a.budget)}

    def publish(self):
        s = self.snapshot()
        tmp = self.out / "status.json.tmp"
        tmp.write_text(json.dumps(s, sort_keys=True))
        os.replace(tmp, self.out / "status.json")

    def main(self):
        todo = [i for i in self.items if i["id"] not in self.done]
        slots = max(1, self.a.budget // self.a.threads)
        if self.cpus:
            slots = min(slots, len(self.slot_free))
        pool = []
        last = 0.0
        while (todo or pool) and not self.halt:
            while todo and len(pool) < slots and not self.halt:
                it = todo.pop(0)
                t = threading.Thread(target=self.run_one, args=(it,), daemon=True)
                t.start(); pool.append(t)
            pool = [t for t in pool if t.is_alive()]
            if time.time() - last > 3:
                self.publish(); last = time.time()
            time.sleep(0.25)
        for t in pool:
            t.join()
        self.publish()
        print(json.dumps(self.snapshot().get("best"), indent=2))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", required=True); ap.add_argument("--arm", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--bin", required=True)
    ap.add_argument("--budget", type=int, required=True); ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--top", type=int, default=16); ap.add_argument("--timeout", type=float, default=200000)
    ap.add_argument("--host", default=os.uname().nodename)
    ap.add_argument("--cpus", default="", help="explicit logical CPU list; each slot is pinned with taskset")
    Lane(ap.parse_args()).main()
