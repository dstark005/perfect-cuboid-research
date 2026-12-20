#!/usr/bin/env python3
"""Build an explicit, deterministic exponent-rich body-cofactor campaign.

This generates tasks, not coverage receipts. No prime or body-size throughput
is inferred from the number of tasks in the manifest.
"""
import argparse
import hashlib
from itertools import combinations
import json
from math import prod
from pathlib import Path

from body_search import describe_task, proven_prime
from cpu_campaign import make_manifest, write_json

HERE = Path(__file__).resolve().parent
PATTERNS = [(8, 8, 8), (8, 9, 10), (16, 16, 16),
            (16, 17, 18), (24, 24, 24), (24, 25, 26)]


def prime_pool(count=24):
    result = []
    p = 1009
    while len(result) < count:
        if proven_prime(p):
            result.append(p)
        p += 4
    return result


def make_tasks(pool):
    tasks = []
    four_prime_stream = iter(combinations(pool[:12], 4))
    five_prime_stream = iter(combinations(pool[:12], 5))

    def append(primes, exponents):
        factors = [list(z) for z in zip(primes, exponents)]
        identifier = "_".join(f"q{p}e{e}" for p, e in factors)
        tasks.append({"id": identifier, "factors": factors,
                      "sample_limit": 3, "max_label_rows": 200000})

    # Each successive six tasks samples the same prime triple at different
    # exponent complexities. Sorting primes and pinning exponent assignments
    # makes every cofactor unique. This is not all exponent permutations.
    for primes in combinations(pool, 3):
        for exponents in PATTERNS:
            append(primes, exponents)
        # Limited broader-support streams keep the experiment from testing
        # only one body prime-support size. Each is a complete cofactor task.
        four = next(four_prime_stream, None)
        five = next(five_prime_stream, None)
        if four is not None:
            append(four, (4, 4, 4, 4))
        if five is not None:
            append(five, (2, 2, 2, 2, 2))
    assert len({task["id"] for task in tasks}) == len(tasks)
    return tasks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "CAMPAIGN_MANIFEST.json")
    parser.add_argument("--seconds", type=int, default=57600)
    parser.add_argument("--workers", type=int, default=44)
    parser.add_argument("--prime-count", type=int, default=24)
    args = parser.parse_args()
    if not 3 <= args.prime_count <= 64:
        parser.error("Prime pool must have 3..64 members")
    if not 1 <= args.workers <= 44 or args.seconds <= 0:
        parser.error("Use 1..44 workers and a positive duration")
    pool = prime_pool(args.prime_count)
    tasks = make_tasks(pool)
    descriptions = [describe_task(task) for task in tasks]
    cofactors = [int(description["m"]) for description in descriptions]
    assert min(cofactors) > 2**53
    assert len(set(cofactors)) == len(tasks)
    scope = {
        "coverage_type": "Complete named body-cofactor families; NOT an odd-edge interval",
        "definition": (
            "For each task with an accepted COMPLETE receipt: every primitive perfect "
            "cuboid with body diagonal D=m*p, p prime, gcd(p,m)=1, where m has the "
            "explicit prime powers in that task. All p, including p<m, are "
            "algebraically resolved; no p-loop cutoff. The factors of m are sorted "
            "triples from the 24-prime pool with six ordered exponent patterns; "
            "also four-prime cofactors with all exponents 4 and five-prime "
            "cofactors with all exponents 2, from the first 12 pool primes. "
            "Only completed receipts count. "
            f"Cofactors have {len(str(min(cofactors)))}–{len(str(max(cofactors)))} "
            "decimal digits; those are NOT odd-edge coverage bounds."
        ).replace("24-prime", f"{args.prime_count}-prime"),
        "omitted": [
            "Unfinished and unlisted cofactors; this manifest is not promised to finish in 16 hours.",
            "Bodies without an exponent-one prime, and all other prime-support/exponent patterns.",
            "Exponent permutations not explicitly listed in the six ordered patterns.",
            "All composite-block allocation patterns are NOT covered; exact composite-norm lifts are extra witness attempts only.",
            "No complete odd-edge interval, distinct newly excluded odd-edge count, or chance-of-discovery estimate follows.",
        ],
        "novelty_note": (
            "A new project run in a high-exponent, large-cofactor domain, using the "
            "historically established Korec-type prime-elimination method. Completed "
            "prime-branch body families are mutually disjoint: each body has a unique "
            "exponent-one prime. Cofactors exceed both 11,000,000 and 2^53. Overlap "
            "with every prior odd-edge theorem/search has NOT been quantified."
        ),
    }
    manifest = make_manifest(
        tasks, HERE, scope, cpus=list(range(args.workers)), seconds=args.seconds,
        kernel="body_search.py", extra_sources=["dashboard.py", "build_manifest.py"],
        run_id="body-correlated-rotation-20260914-v1",
    )
    manifest["experiment"] = {
        "question": "Does a support-compatible, shared rational rotation at one of these cofactors give a positive exact perfect cuboid?",
        "prime_pool": pool,
        "ordered_exponent_patterns": [list(p) for p in PATTERNS],
        "four_prime_stream": {"prime_pool": pool[:12], "exponents": [4]*4},
        "five_prime_stream": {"prime_pool": pool[:12], "exponents": [2]*5},
        "interleaving": "Six three-prime tasks, then one four-prime and one five-prime task while those finite streams last.",
        "distinct_cofactor_tasks": len(tasks),
        "cofactor_min": str(min(cofactors)),
        "cofactor_max": str(max(cofactors)),
        "cofactor_decimal_digits": [len(str(min(cofactors))), len(str(max(cofactors)))],
        "label_count_range": [min(d["gaussian_label_count"] for d in descriptions),
                              max(d["gaussian_label_count"] for d in descriptions)],
        "formal_body_upper_bound": "Each recovered finite-slope body D<4*m^3; this is NOT coverage of every body below that bound.",
        "all_cofactors_exceed_reported_historical_body_bound_2pow53": True,
        "completed_families_required_for_coverage": True,
        "gpu_use": False,
    }
    manifest["counter_labels"] = {
        key: {"label": label, "unit": "completed-task kernel count"}
        for key, label in {
            "quadratics_evaluated": "Exact shared-rotation quadratics (completed tasks)",
            "integer_norm_lifts": "Exact square-norm lifts (completed tasks; not hits)",
            "degenerate_integer_norm_lifts": "Zero-length lifts rejected (completed tasks)",
            "rational_slopes": "Rational slopes (completed tasks; not cuboids)",
        }.items()
    }
    manifest["display_counter_keys"] = [
        "quadratics_evaluated", "rational_slopes", "integer_norm_lifts",
        "degenerate_integer_norm_lifts",
    ]
    write_json(args.output, manifest)
    summary = {
        "status": "MANIFEST_CREATED_NOT_COVERAGE",
        "manifest": str(args.output),
        "manifest_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
        "duration_seconds": args.seconds,
        "workers": args.workers,
        **manifest["experiment"],
    }
    write_json(args.output.with_name("MANIFEST_SUMMARY.json"), summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
