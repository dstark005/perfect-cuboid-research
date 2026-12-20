#!/usr/bin/env python3
"""Research-only deterministic window planner; no cuboid arithmetic or services."""
import argparse
import hashlib
import json
from pathlib import Path


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def uniform_draw(protocol, stratum_id, purpose, draw_index, modulus, hash_function=hashlib.sha256):
    if type(modulus) is not int or not 1 <= modulus <= 1 << 256:
        raise ValueError("positive integer modulus no larger than2^256 required")
    limit = (1 << 256) - (1 << 256) % modulus
    for attempt in range(1024):
        payload = dict(scheme=protocol["selection_scheme"], seed=protocol["selection_seed"],
                       stratum_id=stratum_id, purpose=purpose, draw_index=draw_index,
                       modulus=modulus, attempt=attempt)
        value = int.from_bytes(hash_function(encoded(payload)).digest(), "big")
        if value < limit:
            return value % modulus
    raise RuntimeError("unexpected rejection-draw safety limit; do not substitute a biased draw")


def point_count(t, cell_odds, width):
    if not 0 <= t < cell_odds or not 1 <= width <= cell_odds:
        raise ValueError("invalid point/cell/window")
    return max(0, min(t, cell_odds - width) - max(0, t - width + 1) + 1)


def pair_count(t, u, cell_odds, width):
    if not 0 <= t <= u < cell_odds or not 1 <= width <= cell_odds:
        raise ValueError("invalid pair/cell/window")
    return max(0, min(t, cell_odds - width) - max(0, u - width + 1) + 1)


def make_plan(protocol, protocol_bytes):
    cells, width = protocol["cells_per_stratum"], protocol["width_odds"]
    if type(cells) is not int or cells < 1 or protocol["cohorts"] != cells:
        raise ValueError("one cohort per stratum cell required")
    if type(width) is not int or width < 1 or protocol["odd_step"] != 2:
        raise ValueError("positive width and odd-step2 required")
    if len(protocol["selection_seed"]) != 64 or any(c not in "0123456789abcdef" for c in protocol["selection_seed"]):
        raise ValueError("256-bit hexadecimal public seed required")
    if protocol["planned_windows"] != cells * len(protocol["strata"]) or protocol["planned_inputs"] != width * protocol["planned_windows"]:
        raise ValueError("protocol counts disagree")
    permutations = {}
    for stratum in protocol["strata"]:
        lo, hi = stratum["start_odd"], stratum["end_odd_exclusive"]
        if type(lo) is not int or type(hi) is not int or not 3 <= lo < hi <= 1 << 47 or lo % 2 != 1 or hi % 2 != 1:
            raise ValueError("invalid stratum odd-input bounds")
        order = list(range(cells))
        for i in range(cells - 1, 0, -1):
            j = uniform_draw(protocol, stratum["id"], "cell_order", i, i + 1)
            order[i], order[j] = order[j], order[i]
        permutations[stratum["id"]] = order
    windows = []
    for cohort in range(cells):
        for stratum in protocol["strata"]:
            lo, hi = stratum["start_odd"], stratum["end_odd_exclusive"]
            n = (hi - lo) // 2
            cell = permutations[stratum["id"]][cohort]
            begin, end = cell * n // cells, (cell + 1) * n // cells
            m = end - begin
            if m < width:
                raise ValueError("cell smaller than window")
            starts = m - width + 1
            offset = uniform_draw(protocol, stratum["id"], "window_start", cell, starts)
            cell_lo, cell_hi = lo + 2 * begin, lo + 2 * end
            start = cell_lo + 2 * offset
            windows.append(dict(
                id="%s_%s_cell%03d" % (protocol["plan_id"], stratum["id"], cell),
                cohort_id="cohort_%03d" % cohort, cohort_index=cohort,
                stratum_id=stratum["id"], stratum_start_odd=lo, stratum_end_odd_exclusive=hi,
                cell_index=cell, cell_start_odd=cell_lo, cell_end_odd_exclusive=cell_hi, cell_odds=m,
                start_offset=offset, starts_allowed=starts, width_odds=width,
                start_odd=start, end_odd_exclusive=start + 2 * width,
                start_probability_numerator=1, start_probability_denominator=starts,
                inclusion_scope="Conditional on selecting this cell; all cells selected in full plan.",
            ))
    result = dict(
        schema_version=1, plan_id=protocol["plan_id"], protocol_sha256=sha(protocol_bytes),
        protocol_path="audit/protocol.json", protocol=protocol,
        kernel_sha256=protocol["kernel_sha256"], selection_seed=protocol["selection_seed"],
        selection_scheme=protocol["selection_scheme"], planner_sha256=sha(Path(__file__).read_bytes()),
        cell_processing_permutations=permutations, windows=windows,
        planned_windows=len(windows), planned_inputs=width * len(windows),
        production_coverage_credit=False, automatic_model_training=False, automatic_model_scoring=False,
    )
    validate_plan(result)
    return result


def validate_plan(plan):
    windows = plan["windows"]
    if len({w["id"] for w in windows}) != len(windows):
        raise ValueError("duplicate window ids")
    intervals = sorted((w["start_odd"], w["end_odd_exclusive"]) for w in windows)
    if any(right > next_left for (_, right), (next_left, _) in zip(intervals, intervals[1:])):
        raise ValueError("windows overlap")
    for w in windows:
        assert w["end_odd_exclusive"] - w["start_odd"] == 2 * w["width_odds"]
        assert w["cell_start_odd"] <= w["start_odd"] < w["end_odd_exclusive"] <= w["cell_end_odd_exclusive"]
        assert (w["cell_end_odd_exclusive"] - w["cell_start_odd"]) // 2 == w["cell_odds"]
        assert w["starts_allowed"] == w["cell_odds"] - w["width_odds"] + 1
        first = (w["start_odd"] - w["cell_start_odd"]) // 2
        last = first + w["width_odds"] - 1
        assert point_count(first, w["cell_odds"], w["width_odds"]) > 0
        assert point_count(last, w["cell_odds"], w["width_odds"]) > 0
        assert pair_count(first, last, w["cell_odds"], w["width_odds"]) == 1


def self_test(protocol, protocol_bytes):
    point_checks = pair_checks = count_sum_checks = 0
    for m in range(1, 15):
        for width in range(1, m + 1):
            starts = range(m - width + 1)
            assert sum(point_count(t, m, width) for t in range(m)) == width * len(starts)
            count_sum_checks += 1
            for lag in range(m):
                total = sum(pair_count(t, t + lag, m, width) for t in range(m - lag))
                assert total == max(0, width - lag) * len(starts)
                count_sum_checks += 1
            for t in range(m):
                brute = sum(s <= t < s + width for s in starts)
                assert point_count(t, m, width) == brute
                point_checks += 1
                for u in range(t, m):
                    brute = sum(s <= t <= u < s + width for s in starts)
                    assert pair_count(t, u, m, width) == brute
                    pair_checks += 1
    calls = []
    class FakeDigest:
        def __init__(self, payload):
            self.payload = json.loads(payload)
            calls.append(self.payload)
        def digest(self):
            return ((1 << 256) - 1 if self.payload["attempt"] == 0 else 8).to_bytes(32, "big")
    assert uniform_draw(protocol, "control", "rejection", 0, 3, FakeDigest) == 2
    assert [p["attempt"] for p in calls] == [0, 1]
    plan = make_plan(protocol, protocol_bytes)
    assert encoded(plan) == encoded(make_plan(protocol, protocol_bytes))
    for stratum in protocol["strata"]:
        subset = [w for w in plan["windows"] if w["stratum_id"] == stratum["id"]]
        assert sorted(w["cell_index"] for w in subset) == list(range(protocol["cells_per_stratum"]))
        assert len({w["cohort_id"] for w in subset}) == protocol["cohorts"]
    return dict(status="PASS", research_only=True, no_exact_cuboid_math_run=True,
                point_inclusion_cases=point_checks, pair_inclusion_cases=pair_checks,
                point_and_lag_count_sum_checks=count_sum_checks,
                rejection_path_checked=True, deterministic_reproduction=True,
                planned_windows=len(plan["windows"]), planned_inputs=plan["planned_inputs"],
                protocol_sha256=sha(protocol_bytes), planner_sha256=sha(Path(__file__).read_bytes()),
                manifest_sha256=sha(encoded(plan) + b"\n"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test-output", type=Path)
    args = parser.parse_args()
    raw = args.protocol.read_bytes()
    protocol = json.loads(raw)
    if args.self_test_output:
        result = self_test(protocol, raw)
        args.self_test_output.parent.mkdir(parents=True, exist_ok=True)
        args.self_test_output.write_bytes(encoded(result) + b"\n")
        print(json.dumps(result), flush=True)
    if args.output:
        plan = make_plan(protocol, raw)
        data = encoded(plan) + b"\n"
        args.output.parent.mkdir(parents=True, exist_ok=True)
        if args.output.exists() and args.output.read_bytes() != data:
            raise ValueError("refuse to overwrite a different immutable plan")
        args.output.write_bytes(data)
        print(json.dumps(dict(status="PLAN_WRITTEN", output=str(args.output), sha256=sha(data),
                              windows=plan["planned_windows"], inputs=plan["planned_inputs"])), flush=True)
    if not args.output and not args.self_test_output:
        parser.error("provide --output and/or --self-test-output")


if __name__ == "__main__":
    main()
