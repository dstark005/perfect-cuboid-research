#!/usr/bin/env python3
"""Authenticated, durable queue for disjoint odd-edge GPU work intervals.

Ranges are [x0,x1), with both endpoints odd. Only validated complete records
credit coverage. No GPU execution or host polling occurs in this service.
"""
from __future__ import annotations
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import secrets
import signal
import sqlite3
import threading
import time

MAX_BODY = 2 * 1024 * 1024
HASH_KEYS = ("config_hash", "exe_sha256", "source_sha256")
PUBLISHED = 25_000_000_000_000


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def utc(value):
    return datetime.fromtimestamp(value, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def stamp(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        result = float(value)
    else:
        date = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if date.tzinfo is None:
            raise ValueError("timestamp needs an explicit UTC offset")
        result = date.timestamp()
    if not math.isfinite(result):
        raise ValueError("invalid timestamp")
    return result


def uint(value, name):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and value.isascii() and value.isdecimal() and len(value) <= 1024:
        return int(value)
    raise ValueError(name + " must be a nonnegative integer")


def positive(value, name):
    if isinstance(value, bool):
        raise ValueError(name + " must be positive")
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError(name + " must be positive and finite")
    return value


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp." + secrets.token_hex(8))
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "w") as output:
            output.write(encoded(value) + "\n")
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if temporary.exists():
            temporary.unlink()


def verify_record(record):
    """Independent exact check; no trust in worker booleans or claimed roots."""
    try:
        if not isinstance(record, dict) or len(record.get("edges", [])) != 3:
            raise ValueError("three edges required")
        edges = [uint(v, "edge") for v in record["edges"]]
        if min(edges) <= 0:
            raise ValueError("edges must be positive")
        x, y, z = edges
        squares = [x*x+y*y, x*x+z*z, y*y+z*z, x*x+y*y+z*z]
        roots = [math.isqrt(v) for v in squares]
        if any(a*a != b for a, b in zip(roots, squares)):
            raise ValueError("not all four diagonal radicands are squares")
        if [uint(v, "diagonal") for v in record.get("diagonals", [])] != roots:
            raise ValueError("claimed diagonals disagree with exact roots")
        divisor = math.gcd(x, math.gcd(y, z))
        primitive = sorted(v // divisor for v in edges)
        return dict(perfect_cuboid=True, edges=list(map(str, edges)),
                    diagonals=list(map(str, roots)), primitive_edges=list(map(str, primitive)),
                    fingerprint=hashlib.sha256(encoded(primitive).encode()).hexdigest())
    except (ValueError, TypeError, OverflowError) as exc:
        return dict(perfect_cuboid=False, error=str(exc))


class Coordinator:
    def __init__(self, config, clock=time.time):
        self.config, self.clock = dict(config), clock
        self.campaign_id = str(config["campaign_id"])
        self.start = uint(config["start_odd"], "start_odd")
        self.end = uint(config["end_odd"], "end_odd")
        if not 3 <= self.start < self.end <= 1 << 47 or not self.start % 2 or not self.end % 2:
            raise ValueError("campaign requires increasing odd endpoints below 2^47")
        self.started, self.deadline = stamp(config["started_at"]), stamp(config["deadline_at"])
        if self.deadline <= self.started:
            raise ValueError("deadline must follow start")
        self.token = str(config["api_token"])
        if len(self.token) < 24:
            raise ValueError("api_token needs at least 24 characters")
        self.devices = {str(d["id"]): dict(d) for d in config["devices"]}
        if not self.devices or "" in self.devices or len(self.devices) != len(config["devices"]) or len(self.devices) > 64:
            raise ValueError("device IDs must be nonempty and unique; at most 64")
        for device in self.devices.values():
            for key in (*HASH_KEYS, "gpu_uuid", "name", "host"):
                if not isinstance(device.get(key), str) or not device[key]:
                    raise ValueError("missing device " + key)
            positive(device["initial_rate"], "initial_rate")
        self.ttl = positive(config.get("lease_ttl_seconds", 600), "lease_ttl_seconds")
        # A retry retains its original range. Admit it only on devices expected
        # to finish within this budget (1200s versus the deployed 1800s watchdog).
        # This is a conservative rate estimate, not a runtime guarantee.
        self.retry_budget = positive(config.get("retry_budget_seconds", 1200), "retry_budget_seconds")
        self.work = Path(config["work_dir"]).resolve()
        self.work.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.lockfile = (self.work / "coordinator.lock").open("a")
        fcntl.flock(self.lockfile, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.lock = threading.RLock()
        self.db = sqlite3.connect(self.work / "coordinator.sqlite3", check_same_thread=False, isolation_level=None)
        os.chmod(self.work / "coordinator.sqlite3", 0o600)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute("PRAGMA busy_timeout=10000")
        self.db.executescript("""
          CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS devices(id TEXT PRIMARY KEY,last_seen REAL,state TEXT,rate REAL,metrics TEXT,last_error TEXT);
          CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY,x0 TEXT NOT NULL,x1 TEXT NOT NULL,status TEXT NOT NULL,
            device_id TEXT,lease_token TEXT,heartbeat REAL,attempts INTEGER NOT NULL DEFAULT 0,
            completed_at REAL,seconds REAL,completion_json TEXT);
          CREATE TABLE IF NOT EXISTS attempts(lease_token TEXT PRIMARY KEY,job_id INTEGER NOT NULL,device_id TEXT NOT NULL,
            started_at REAL,last_heartbeat REAL,finished_at REAL,state TEXT NOT NULL,payload_json TEXT);
          CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,created_at REAL,kind TEXT,payload_json TEXT);
          CREATE TABLE IF NOT EXISTS alerts(id TEXT PRIMARY KEY,created_at REAL,effective_status TEXT,
            verified INTEGER,fingerprint TEXT,payload_json TEXT,verification_json TEXT);
          CREATE INDEX IF NOT EXISTS job_status ON jobs(status,id);
        """)
        identity = dict(campaign_id=self.campaign_id, start_odd=self.start, end_odd=self.end,
                        started_at=self.started, deadline_at=self.deadline,
                        devices=[{k: d[k] for k in ("id", "gpu_uuid", *HASH_KEYS)} for d in config["devices"]])
        with self.transaction():
            prior = self.meta("identity")
            if prior is not None and prior != identity:
                raise ValueError("persistent campaign identity/pinned binaries do not match config")
            if prior is None:
                self.setmeta("identity", identity)
                self.setmeta("next_odd", self.start)
                self.setmeta("mode", "running")
                self.event("campaign_created", identity)
            for ident, device in self.devices.items():
                self.db.execute("INSERT OR IGNORE INTO devices VALUES (?,NULL,'waiting',?, '{}',NULL)",
                                (ident, float(device["initial_rate"])))

    @contextmanager
    def transaction(self):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                yield
            except BaseException:
                self.db.execute("ROLLBACK")
                raise
            else:
                self.db.execute("COMMIT")

    def meta(self, key):
        row = self.db.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else None

    def setmeta(self, key, value):
        self.db.execute("INSERT INTO meta VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, encoded(value)))

    def event(self, kind, value):
        self.db.execute("INSERT INTO events(created_at,kind,payload_json) VALUES (?,?,?)", (self.clock(), kind, encoded(value)))

    def known(self, payload):
        ident = str(payload.get("device_id", ""))
        if ident not in self.devices:
            raise ValueError("unknown device_id")
        return ident

    def stopped_claims(self):
        mode = self.meta("mode")
        if mode != "running":
            return mode
        if self.clock() < self.started:
            return "scheduled"
        return "deadline" if self.clock() >= self.deadline else None

    def expire(self):
        rows = self.db.execute("SELECT * FROM jobs WHERE status='leased' AND heartbeat<?", (self.clock() - self.ttl,)).fetchall()
        for job in rows:
            self.requeue(job, "lease_expired")

    def requeue(self, job, reason):
        blocked = job["attempts"] >= 3
        self.db.execute("UPDATE attempts SET state=?,finished_at=? WHERE lease_token=? AND state='leased'",
                        (reason, self.clock(), job["lease_token"]))
        self.db.execute("UPDATE jobs SET status=?,lease_token=NULL,device_id=NULL,heartbeat=NULL WHERE id=?",
                        ("blocked" if blocked else "pending", job["id"]))
        if blocked:
            if self.meta("mode") == "running":
                self.setmeta("mode", "paused")
            self.event("retry_limit", dict(job_id=job["id"], reason=reason, error="Three unsuccessful attempts; campaign paused."))
        self.event(reason, dict(job_id=job["id"], device_id=job["device_id"], attempt=job["attempts"]))

    @staticmethod
    def job_result(job):
        return dict(id=job["id"], x0=int(job["x0"]), x1=int(job["x1"]), lease_token=job["lease_token"])

    def claim(self, payload):
        ident = self.known(payload)
        with self.transaction():
            self.expire()
            self.db.execute("UPDATE devices SET last_seen=? WHERE id=?", (self.clock(), ident))
            reason = self.stopped_claims()
            if reason:
                return dict(status="wait" if reason in ("paused", "scheduled") else "stop", reason=reason)
            current = self.db.execute("SELECT * FROM jobs WHERE status='leased' AND device_id=?", (ident,)).fetchone()
            if current:
                return dict(status="work", job=self.job_result(current))
            measured = self.db.execute("SELECT rate FROM devices WHERE id=?", (ident,)).fetchone()[0]
            retry_size = int(min(1_000_000_000, measured * self.retry_budget))
            # Endpoints are below 2^47, so their exact difference fits SQLite's
            # signed 64-bit INTEGER. Do not split or rewrite historical jobs.
            job = self.db.execute(
                "SELECT * FROM jobs WHERE status='pending' "
                "AND CAST(x1 AS INTEGER)-CAST(x0 AS INTEGER)<=? ORDER BY id LIMIT 1",
                (2 * retry_size,)).fetchone()
            if job is None:
                x0 = self.meta("next_odd")
                if x0 >= self.end:
                    unfinished = self.db.execute("SELECT count(*) FROM jobs WHERE status!='complete'").fetchone()[0]
                    return dict(status="wait" if unfinished else "stop", reason="draining" if unfinished else "complete")
                size = int(min(1_000_000_000, max(100_000, measured * 60)))
                x1 = min(self.end, x0 + 2 * size)
                cursor = self.db.execute("INSERT INTO jobs(x0,x1,status) VALUES (?,?,'pending')", (str(x0), str(x1)))
                self.setmeta("next_odd", x1)
                job = self.db.execute("SELECT * FROM jobs WHERE id=?", (cursor.lastrowid,)).fetchone()
            token, now = secrets.token_urlsafe(32), self.clock()
            self.db.execute("UPDATE jobs SET status='leased',device_id=?,lease_token=?,heartbeat=?,attempts=attempts+1 WHERE id=?",
                            (ident, token, now, job["id"]))
            self.db.execute("INSERT INTO attempts VALUES (?,?,?,?,?,NULL,'leased',NULL)", (token, job["id"], ident, now, now))
            self.db.execute("UPDATE devices SET state='starting',last_error=NULL WHERE id=?", (ident,))
            self.event("claim", dict(job_id=job["id"], device_id=ident, x0=job["x0"], x1=job["x1"]))
            return dict(status="work", job=dict(id=job["id"], x0=int(job["x0"]), x1=int(job["x1"]), lease_token=token))

    def recover(self, payload):
        ident = self.known(payload)
        with self.transaction():
            jobs = self.db.execute("SELECT * FROM jobs WHERE status='leased' AND device_id=?", (ident,)).fetchall()
            for job in jobs:
                self.requeue(job, "worker_recovery")
            self.db.execute("UPDATE devices SET last_seen=?,state='waiting' WHERE id=?", (self.clock(), ident))
            reason = self.stopped_claims()
            return dict(accepted=True, recovered=len(jobs), stop=reason not in (None, "paused", "scheduled"))

    def active_lease(self, payload, ident):
        job_id = uint(payload.get("job_id"), "job_id")
        job = self.db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        token = payload.get("lease_token")
        good = job and job["status"] == "leased" and job["device_id"] == ident and isinstance(token, str)
        good = good and hmac.compare_digest(job["lease_token"], token)
        return job if good else None

    def heartbeat(self, payload):
        ident = self.known(payload)
        with self.transaction():
            self.expire()
            job = self.active_lease(payload, ident)
            if job is None:
                return dict(accepted=False, stop=True, reason="invalid_or_expired_lease")
            now = self.clock()
            metrics = payload.get("gpu_metrics", {})
            if not isinstance(metrics, dict):
                raise ValueError("gpu_metrics must be an object")
            state = str(payload.get("state", "running"))[:80]
            self.db.execute("UPDATE jobs SET heartbeat=? WHERE id=?", (now, job["id"]))
            self.db.execute("UPDATE attempts SET last_heartbeat=? WHERE lease_token=?", (now, job["lease_token"]))
            self.db.execute("UPDATE devices SET last_seen=?,state=?,metrics=? WHERE id=?", (now, state, encoded(metrics), ident))
            return dict(accepted=True, stop=self.meta("mode") == "stopped")

    def reject_completion(self, payload, reason):
        if self.meta("mode") == "running":
            self.setmeta("mode", "paused")
        self.event("completion_rejected", dict(error=reason, payload=payload))
        return dict(_http_status=409, accepted=False, stop=True, error=reason)

    def complete(self, payload):
        ident = self.known(payload)
        wire = encoded(payload)
        with self.transaction():
            attempt = self.db.execute("SELECT * FROM attempts WHERE lease_token=? AND device_id=?", (str(payload.get("lease_token", "")), ident)).fetchone()
            if attempt and attempt["payload_json"] is not None:
                if attempt["payload_json"] == wire:
                    return dict(accepted=True, idempotent=True, stop=self.stopped_claims() not in (None, "paused"))
                return self.reject_completion(payload, "completed attempt was replayed with different content")
            self.expire()
            job = self.active_lease(payload, ident)
            if job is None:
                return dict(_http_status=409, accepted=False, stop=True, error="invalid_or_expired_lease")
            try:
                for key in HASH_KEYS:
                    if payload.get(key) != self.devices[ident][key]:
                        raise ValueError(key + " differs from the pinned build")
                x0, x1 = uint(payload.get("x0"), "x0"), uint(payload.get("x1"), "x1")
                if (x0, x1) != (int(job["x0"]), int(job["x1"])):
                    raise ValueError("completion endpoints differ from lease")
                count = uint(payload.get("count"), "count")
                seconds = positive(payload.get("seconds"), "seconds")
                for key in ("probes", "flagged", "fallbacks"):
                    uint(payload.get(key), key)
                digest = payload.get("log_sha256", "")
                if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                    raise ValueError("log_sha256 must be 64 lowercase hexadecimal characters")
                if not isinstance(payload.get("log_path"), str) or not payload["log_path"]:
                    raise ValueError("log_path required")
                status = payload.get("status")
                if status not in ("complete", "failed"):
                    raise ValueError("completion status must be complete or failed")
                if status == "complete" and count != (x1 - x0) // 2:
                    raise ValueError("completed count does not equal exact lease size")
                if status == "failed" and count != 0:
                    raise ValueError("failed work must credit zero completed inputs")
                if status == "complete" and not math.isfinite(count / seconds):
                    raise ValueError("reported completion produces a non-finite rate")
                if status == "complete" and (uint(payload["flagged"], "flagged") or uint(payload["fallbacks"], "fallbacks")):
                    raise ValueError("unhandled flagged/fallback work cannot credit complete coverage")
            except (ValueError, TypeError, OverflowError) as exc:
                return self.reject_completion(payload, str(exc))
            now = self.clock()
            self.db.execute("UPDATE attempts SET finished_at=?,state=?,payload_json=? WHERE lease_token=?", (now, status, wire, job["lease_token"]))
            if status == "complete":
                self.db.execute("UPDATE jobs SET status='complete',completed_at=?,seconds=?,completion_json=? WHERE id=?", (now, seconds, wire, job["id"]))
                old_rate = self.db.execute("SELECT rate FROM devices WHERE id=?", (ident,)).fetchone()[0]
                ema = 0.75 * old_rate + 0.25 * (count / seconds)
                self.db.execute("UPDATE devices SET rate=?,last_seen=?,state='waiting',last_error=NULL WHERE id=?", (ema, now, ident))
            else:
                self.requeue(job, "worker_failed")
                self.db.execute("UPDATE devices SET last_seen=?,state='failed',last_error=? WHERE id=?", (now, str(payload.get("error", "worker failed"))[:1000], ident))
            self.event("completion", dict(job_id=job["id"], device_id=ident, status=status, count=count))
            return dict(accepted=True, status=status, stop=self.stopped_claims() not in (None, "paused"))

    def alert(self, payload):
        wire = encoded(payload)
        alert_id = hashlib.sha256(wire.encode()).hexdigest()
        # SQLite stores the complete payload even when candidate fields are malformed.
        with self.transaction():
            prior = self.db.execute("SELECT effective_status FROM alerts WHERE id=?", (alert_id,)).fetchone()
            if prior:
                return dict(accepted=True, idempotent=True, stop=True, effective_status=prior[0], alert_id=alert_id)
            record = payload.get("record")
            checked = verify_record(record)
            ident = str(payload.get("device_id", ""))
            try:
                job = self.active_lease(payload, ident) if ident in self.devices else None
            except ValueError:
                job = None
            provenance = bool(job and isinstance(record, dict) and record.get("campaign_id") == self.campaign_id
                              and all(record.get(key) == self.devices[ident][key] for key in HASH_KEYS))
            if checked["perfect_cuboid"] and job:
                x = int(checked["edges"][0])
                provenance = provenance and int(job["x0"]) <= x < int(job["x1"]) and x % 2 == 1
            checked["lease_and_build_match"] = provenance
            requested = payload.get("status")
            verified = bool(requested == "VERIFIED" and checked["perfect_cuboid"] and provenance
                            and record.get("independently_verified") is True)
            effective = "VERIFIED" if verified else "DISAGREEMENT" if requested in ("VERIFIED", "DISAGREEMENT") else "CANDIDATE_PENDING"
            self.db.execute("INSERT INTO alerts VALUES (?,?,?,?,?,?,?)", (alert_id, self.clock(), effective,
                            int(verified), checked.get("fingerprint") if verified else None, wire, encoded(checked)))
            self.setmeta("mode", "alert")
            self.event("candidate_alert", dict(alert_id=alert_id, effective_status=effective, device_id=ident))
        atomic_json(self.work / "alerts" / (alert_id + ".json"), dict(payload=payload, server_verification=checked, effective_status=effective))
        return dict(accepted=True, stop=True, effective_status=effective, alert_id=alert_id, server_verification=checked)

    def control(self, payload):
        action = payload.get("action")
        if action not in ("pause", "resume", "stop"):
            raise ValueError("control action must be pause, resume or stop")
        with self.transaction():
            if action == "pause" and self.meta("mode") in ("alert", "stopped"):
                return dict(_http_status=409, accepted=False, error="pause cannot clear an alert or terminal stop")
            if action == "resume" and self.meta("mode") in ("alert", "stopped"):
                return dict(_http_status=409, accepted=False, error="alert/stopped campaigns require explicit operator review and a new campaign")
            if action == "resume" and self.db.execute("SELECT 1 FROM jobs WHERE status='blocked' LIMIT 1").fetchone():
                return dict(_http_status=409, accepted=False, error="retry-limit jobs remain blocked; operator review required")
            self.setmeta("mode", {"pause": "paused", "resume": "running", "stop": "stopped"}[action])
            self.event("control", dict(action=action))
            return dict(accepted=True, mode=self.meta("mode"))

    def alerts(self):
        with self.transaction():
            output = []
            for row in self.db.execute("SELECT * FROM alerts ORDER BY created_at DESC,id DESC LIMIT 20"):
                record = dict(id=row["id"], effective_status=row["effective_status"],
                              created_at=utc(row["created_at"]), payload=json.loads(row["payload_json"]),
                              server_verification=json.loads(row["verification_json"]))
                if len(encoded(dict(alerts=output + [record])).encode()) > MAX_BODY:
                    break
                output.append(record)
            return dict(alerts=output)

    def status(self):
        with self.transaction():
            self.expire()
            now = self.clock()
            jobs = self.db.execute("SELECT * FROM jobs ORDER BY id").fetchall()
            completed, beyond, probes, frontier, furthest = 0, 0, 0, self.start, None
            per_device = {key: 0 for key in self.devices}
            for job in jobs:
                if job["status"] != "complete":
                    continue
                x0, x1 = int(job["x0"]), int(job["x1"])
                size = (x1 - x0) // 2
                completed += size
                per_device[job["device_id"]] += size
                probes += uint(json.loads(job["completion_json"])["probes"], "probes")
                low = max(x0, PUBLISHED + 1)
                beyond += max(0, (x1 - low) // 2)
                furthest = x1 - 2 if furthest is None else max(furthest, x1 - 2)
                if x0 == frontier:
                    frontier = x1
            devices = []
            for row in self.db.execute("SELECT * FROM devices ORDER BY id"):
                device = self.devices[row["id"]]
                metrics = json.loads(row["metrics"] or "{}")
                def metric(*names):
                    for name in names:
                        if name in metrics:
                            return metrics[name]
                    return None
                state = row["state"] if row["last_seen"] is not None else "missing"
                active = self.db.execute("SELECT 1 FROM jobs WHERE device_id=? AND status='leased'", (row["id"],)).fetchone()
                if not active and state not in ("failed", "missing"):
                    state = "waiting"
                devices.append(dict(id=row["id"], name=device["name"], host=device["host"], gpu_uuid=device["gpu_uuid"],
                    status=state, updated_at=utc(row["last_seen"]) if row["last_seen"] is not None else None,
                    rate_odd_inputs_s=row["rate"] if active else 0, completed_odd_inputs=per_device[row["id"]],
                    utilization_percent=metric("utilization_percent"), temperature_c=metric("temperature_c", "temperature_C"),
                    memory_used_mib=metric("memory_used_mib", "memory_used_MiB"),
                    memory_total_mib=metric("memory_total_mib", "memory_total_MiB") or device.get("memory_total_mib"),
                    errors=[row["last_error"]] if row["last_error"] else []))
            errors = [json.loads(row[0]).get("error", "Coordinator event requires review") for row in self.db.execute(
                "SELECT payload_json FROM events WHERE kind IN ('completion_rejected','retry_limit') ORDER BY id DESC LIMIT 8")]
            verified = self.db.execute("SELECT count(DISTINCT fingerprint) FROM alerts WHERE verified=1").fetchone()[0]
            pending = self.db.execute("SELECT count(*) FROM alerts WHERE verified=0").fetchone()[0]
            if pending:
                errors.insert(0, f"{pending} pending/disagreement alert records: new claims are stopped for review.")
            mode = self.meta("mode")
            total = (self.end - self.start) // 2
            if completed == total:
                display_status = "completed"
            elif mode == "running" and now < self.started:
                display_status = "scheduled"
            elif mode == "running" and now >= self.deadline:
                display_status = "deadline; draining existing leases"
            else:
                display_status = mode
            return dict(schema_version=1, campaign_id=self.campaign_id, updated_at=utc(now), status=display_status,
                started_at=utc(self.started), deadline_at=utc(self.deadline), planned_odd_inputs=total,
                completed_odd_inputs=completed, published_odd_frontier=PUBLISHED,
                completed_beyond_published_odd_inputs=beyond,
                planned_beyond_published_odd_inputs=max(0, (self.end - max(self.start, PUBLISHED + 1)) // 2),
                contiguous_odd_frontier=frontier - 1, furthest_completed_odd=furthest,
                frontier_definition="All odd inputs from campaign start through this even upper bound are complete; gaps stop it.",
                campaign_start_odd=self.start, campaign_end_odd=self.end - 2,
                campaign_end_exclusive_odd=self.end, modular_probes=probes,
                modular_probes_definition="Observed probe records in accepted completed chunks; not raw pair tests.",
                verified_cuboids=verified, pending_alert_records=pending, errors=errors, devices=devices,
                percent_planned_completed=100 * completed / total,
                percent_beyond_published_bound=100 * (frontier - 1 - PUBLISHED) / PUBLISHED,
                jobs_complete=sum(j["status"] == "complete" for j in jobs), jobs_allocated=len(jobs))

    def close(self):
        self.db.close()
        self.lockfile.close()


class Handler(BaseHTTPRequestHandler):
    server_version = "CuboidCoordinator/1"
    def log_message(self, *_):
        pass

    def respond(self, code, result):
        raw = encoded(result).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def authorized(self):
        value = self.headers.get("Authorization", "")
        return hmac.compare_digest(value.encode(), ("Bearer " + self.server.coordinator.token).encode())

    def do_GET(self):
        if not self.authorized():
            return self.respond(401, dict(accepted=False, error="authentication required"))
        if self.path == "/health":
            return self.respond(200, dict(status="ok", campaign_id=self.server.coordinator.campaign_id, updated_at=utc(time.time())))
        if self.path == "/status":
            return self.respond(200, self.server.coordinator.status())
        if self.path == "/alerts":
            return self.respond(200, self.server.coordinator.alerts())
        self.respond(404, dict(error="unknown endpoint"))

    def do_POST(self):
        if not self.authorized():
            return self.respond(401, dict(accepted=False, error="authentication required"))
        try:
            size = int(self.headers.get("Content-Length", "-1"))
            if not 0 <= size <= MAX_BODY:
                return self.respond(413, dict(accepted=False, error="bounded Content-Length required"))
            self.connection.settimeout(15)
            payload = json.loads(self.rfile.read(size), parse_constant=lambda _: (_ for _ in ()).throw(ValueError("non-finite JSON")))
            if not isinstance(payload, dict):
                raise ValueError("JSON body must be an object")
            if len(encoded(payload).encode()) > MAX_BODY - 16384:
                return self.respond(413, dict(accepted=False, error="payload exceeds canonical JSON size limit"))
            routes = {"/claim": "claim", "/recover": "recover", "/heartbeat": "heartbeat", "/complete": "complete", "/alert": "alert", "/control": "control"}
            if self.path not in routes:
                return self.respond(404, dict(accepted=False, error="unknown endpoint"))
            result = getattr(self.server.coordinator, routes[self.path])(payload)
            code = result.pop("_http_status", 200)
            self.respond(code, result)
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            self.respond(400, dict(accepted=False, error=str(exc)))
        except (OSError, sqlite3.Error):
            self.respond(503, dict(accepted=False, error="durable coordinator operation unavailable"))


class Server(ThreadingHTTPServer):
    # Finish bounded in-flight HTTP requests before closing their database.
    daemon_threads = False
    allow_reuse_address = True
    def __init__(self, address, coordinator):
        self.coordinator = coordinator
        super().__init__(address, Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    coordinator = Coordinator(config)
    server = Server((config.get("bind", "127.0.0.1"), int(config.get("port", 8765))), coordinator)
    stop = threading.Event()
    default_snapshot = Path(__file__).resolve().parents[3] / "data/gpu_campaign/status.json"
    snapshot_path = Path(config.get("snapshot_path", default_snapshot))
    def snapshot_loop():
        while not stop.is_set():
            try:
                atomic_json(snapshot_path, coordinator.status())
            except Exception as exc:
                print("snapshot failed: " + type(exc).__name__ + ": " + str(exc), flush=True)
            stop.wait(5)
    writer = threading.Thread(target=snapshot_loop, daemon=True)
    writer.start()
    def finish(*_):
        stop.set()
        threading.Thread(target=server.shutdown, daemon=True).start()
    signal.signal(signal.SIGTERM, finish)
    signal.signal(signal.SIGINT, finish)
    print(encoded(dict(event="coordinator_started", campaign_id=coordinator.campaign_id, bind=server.server_address)), flush=True)
    try:
        server.serve_forever(poll_interval=0.5)
    finally:
        stop.set()
        writer.join(timeout=10)
        server.server_close()
        atomic_json(snapshot_path, coordinator.status())
        coordinator.close()


if __name__ == "__main__":
    main()
