#!/usr/bin/env python3
"""Independent, restartable verification of a durably retained candidate alert.

Uses only Python integers and math.isqrt. It neither imports the scientific
scorer nor changes a search job. Large coordinates/roots go to the requested
output file, never stdout. The pending input is never modified.
"""
import argparse
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import re
import tempfile
import time


HEX = re.compile(r"-?0x[0-9a-fA-F]+\Z")


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("Duplicate JSON object key")
        obj[key] = value
    return obj


def _coordinate(value):
    if not isinstance(value, str) or HEX.fullmatch(value) is None:
        raise ValueError("Candidate coordinates must be explicit hexadecimal strings")
    return int(value, 16)


def _atomic(path, result):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()
    if path.suffix == ".gz":
        raw = gzip.compress(raw, mtime=0)
    fd, temporary = tempfile.mkstemp(prefix="."+path.name, dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return len(raw), hashlib.sha256(raw).hexdigest()


def verify_pending(pending_path, output_path, *, expected_sha256=None, expected_case_id=None):
    """Produce VERIFIED_PERFECT_CUBOID, REJECTED_NOT_CUBOID, or ERROR.

    Exceptions in reading/parsing/verification become explicit ERROR receipts;
    output write failures propagate. An existing pending alert is never altered.
    ERROR is not a mathematical rejection and can be retried from the same file.
    """
    pending_path, output_path = Path(pending_path), Path(output_path)
    if pending_path.resolve() == output_path.resolve() or (pending_path.exists() and output_path.exists() and os.path.samefile(pending_path, output_path)):
        raise ValueError("Verification output must differ from the pending input")
    started = time.monotonic()
    result = {"schema_version": 1, "status": "ERROR", "verified": False,
              "source_pending_path": str(pending_path.resolve()), "source_pending_sha256": None,
              "case_id": None, "backend": "Independent Python int and math.isqrt", "coverage_credit": False}
    try:
        raw = pending_path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        result["source_pending_sha256"] = digest
        if expected_sha256 is not None and digest != expected_sha256:
            raise ValueError("Pending alert differs from the expected SHA256")
        payload = gzip.decompress(raw) if pending_path.suffix == ".gz" else raw
        pending = json.loads(payload, object_pairs_hook=_unique_object)
        if not isinstance(pending, dict):
            raise ValueError("Pending alert must be a JSON object")
        case_id = pending.get("case_id")
        if not isinstance(case_id, str) or not 1 <= len(case_id) <= 200:
            raise ValueError("Pending alert lacks a valid case identifier")
        result["case_id"] = case_id
        if expected_case_id is not None and case_id != expected_case_id:
            raise ValueError("Pending alert differs from the expected case identifier")
        coordinates = pending.get("coordinates_hex")
        if not isinstance(coordinates, dict) or not all(k in coordinates for k in ("x", "y", "z")):
            raise ValueError("Pending alert lacks all three edge coordinates")
        x, y, z = (_coordinate(coordinates[k]) for k in ("x", "y", "z"))
        targets = [_coordinate(coordinates[k]) for k in ("target", "c") if k in coordinates]
        target_aliases_agree = len(targets) < 2 or targets[0] == targets[1]
        norms = (x*x+y*y, x*x+z*z, y*y+z*z, x*x+y*y+z*z)
        roots = tuple(math.isqrt(n) for n in norms)
        flags = tuple(root*root == norm for root, norm in zip(roots, norms))
        positive = min(x, y, z) > 0
        distinct = len({x, y, z}) == 3
        target_matches = None if not targets else targets[0] > 0 and targets[0]*targets[0] == norms[2]
        # The actual cuboid proof depends only on the three edges and four
        # square equations. Optional target metadata cannot veto that proof.
        verified = positive and distinct and all(flags)
        result.update(status="VERIFIED_PERFECT_CUBOID" if verified else "REJECTED_NOT_CUBOID", verified=verified,
                      positive_edges=positive, distinct_edges=distinct,
                      edges_hex=dict(zip(("x", "y", "z"), (hex(v) for v in (x, y, z)))),
                      square_flags=dict(zip(("xy", "xz", "yz", "xyz"), flags)),
                      floor_roots_hex=dict(zip(("xy", "xz", "yz", "xyz"), (hex(v) for v in roots))),
                      provided_target_matches_face=target_matches,
                      provided_target_aliases_agree=target_aliases_agree,
                      provided_target_hex=None if not targets else hex(targets[0]),
                      gcd_edges_hex=hex(math.gcd(x, math.gcd(y, z))))
    except Exception as exc:
        result.update(status="ERROR", verified=False, error_type=type(exc).__name__, error=str(exc)[:1000],
                      interpretation="Verification did not complete. The pending alert is retained for retry; this is not a mathematical rejection.")
    result["wall_seconds"] = time.monotonic()-started
    result["completed_epoch"] = time.time()
    size, digest = _atomic(output_path, result)
    return {"status": result["status"], "verified": result["verified"], "case_id": result["case_id"],
            "source_pending_sha256": result["source_pending_sha256"], "output": str(output_path.resolve()),
            "output_bytes": size, "output_sha256": digest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pending", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-sha256")
    parser.add_argument("--expected-case-id")
    args = parser.parse_args()
    summary = verify_pending(args.pending, args.output, expected_sha256=args.expected_sha256, expected_case_id=args.expected_case_id)
    print(json.dumps(summary, sort_keys=True))
    if summary["status"] == "ERROR":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
