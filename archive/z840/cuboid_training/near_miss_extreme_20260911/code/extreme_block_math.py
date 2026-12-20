"""Exact scoring of an explicitly selected partner set from coprime odd blocks.

Four pairwise coprime odd integer blocks generate 40 valid positive partners
using d=product(block_i**e_i), e_i in{0,1,2}, d<x. No primality or complete
factorization is claimed. COMPLETE always means the 780 selected pairs only.
The arithmetic implementation derives from the frozen GMP scorer; the original
source remains unchanged. Exact-zero positivity proofs use all four squares.
"""
from bisect import bisect_left, bisect_right
import hashlib
import json
import time

import gmpy2

VERSION = "gmp-selected-blocks-v1"
THRESHOLDS = (30, 40, 50, 60, 70, 80, 90, 100)
METRICS = ("absolute_residual", "relative_fracT", "msb_fraction")


def integer(value):
    if isinstance(value, bool):
        raise ValueError("Boolean is not an integer input")
    if isinstance(value, str):
        return gmpy2.mpz(value, 16 if value.lower().lstrip('-').startswith('0x') else 10)
    if not isinstance(value, (int, gmpy2.mpz)):
        raise ValueError("Expected an exact integer or integer string")
    return gmpy2.mpz(value)


def encode(value):
    value = integer(value)
    return ("-0x" if value < 0 else "0x") + abs(value).digits(16)


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def _hash(value):
    return hashlib.sha256(_canonical(value)).hexdigest()


def _small_int(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(name + " must be an integer >= " + str(minimum))
    return value


def validate_blocks(x, blocks):
    x = integer(x)
    blocks = sorted(integer(v) for v in blocks)
    if len(blocks) != 4 or any(v < 3 or not v & 1 for v in blocks):
        raise ValueError("Exactly four odd blocks >=3 are required")
    for i, a in enumerate(blocks):
        for b in blocks[i+1:]:
            if gmpy2.gcd(a,b) != 1:
                raise ValueError("Blocks must be pairwise coprime")
    product = gmpy2.mpz(1)
    for value in blocks:
        product *= value
    if x != product:
        raise ValueError("Block product does not equal x")
    return x, blocks, 40


def build_partners(x, factors):
    """Enumerate selected block-power divisors after structural validation."""
    divisors = [gmpy2.mpz(1)]
    for p, e in factors:
        powers = [p**k for k in range(2*e+1)]
        divisors = [d*v for d in divisors for v in powers]
    x2 = x*x
    rows = []
    for d in divisors:
        if d >= x:
            continue
        other, remainder = divmod(x2, d)
        if remainder:
            raise ArithmeticError("Divisor does not divide x squared")
        y, diagonal = (other-d)//2, (other+d)//2
        if y <= 0 or y % 4 or x2+y*y != diagonal*diagonal:
            raise ArithmeticError("Pythagorean partner identity failed")
        rows.append((y, d, diagonal))
    rows.sort()
    squares = [(r[0]//4)**2 for r in rows]
    if any(a >= b for a, b in zip(squares, squares[1:])):
        raise ArithmeticError("Partner squares must be strictly increasing")
    return rows, squares


def nearest_indices(squares, norm, i, j):
    at = bisect_left(squares, norm)
    lo, hi = at-1, at
    while lo >= 0 and lo in (i, j):
        lo -= 1
    while hi < len(squares) and hi in (i, j):
        hi += 1
    return tuple(k for k in (lo, hi) if 0 <= k < len(squares))


def comparison(squares, i, j, k):
    norm, target = squares[i]+squares[j], squares[k]
    width = max(norm.bit_length(), target.bit_length())
    return (abs(norm-target), target, width-(norm ^ target).bit_length(), width, i, j, k)


def _positive_fraction_cmp(an, ad, bn, bd):
    # An L-bit positive times an M-bit positive has L+M-1 or L+M
    # bits. Nonoverlapping ranges decide the order without materializing
    # multi-million-bit products. The overlap case still uses exact GMP.
    if an == 0 or bn == 0:
        return (an > bn)-(an < bn)
    left_bits = an.bit_length()+bd.bit_length()
    right_bits = bn.bit_length()+ad.bit_length()
    if left_bits >= right_bits+2:
        return 1
    if right_bits >= left_bits+2:
        return -1
    if max(left_bits, right_bits) > 512:
        # If q=floor(v/2^s), q*2^s <= v < (q+1)*2^s.
        # Products of the four 64-bit heads give rigorous enclosing intervals.
        # No float estimate is used. Overlap goes to the exact fallback.
        vals = (an, bd, bn, ad)
        shifts = tuple(max(0, v.bit_length()-64) for v in vals)
        heads = tuple(int(v >> s) for v, s in zip(vals, shifts))
        llo, lhi = heads[0]*heads[1], (heads[0]+1)*(heads[1]+1)
        rlo, rhi = heads[2]*heads[3], (heads[2]+1)*(heads[3]+1)
        shift = shifts[0]+shifts[1]-shifts[2]-shifts[3]
        if shift >= 0:
            llo <<= shift; lhi <<= shift
        else:
            rlo <<= -shift; rhi <<= -shift
        if lhi <= rlo:
            return -1
        if rhi <= llo:
            return 1
    left, right = an*bd, bn*ad
    return (left > right)-(left < right)


def _fraction_cmp(a, b):
    an, ad, bn, bd = a[0], a[1], b[0], b[1]
    # Ratios extremely near 1 defeat any fixed leading-head interval. For
    # comparable operand bit lengths, try exact offsets from 1 instead:
    # an/ad - bn/bd = (an-ad)/ad - (bn-bd)/bd.
    # This exposes tiny complements in widely separated factor families.
    if an and bn and abs(an.bit_length()-ad.bit_length()) <= 1 and abs(bn.bit_length()-bd.bit_length()) <= 1:
        ac, bc = an-ad, bn-bd
        if (ac < 0) != (bc < 0):
            return -1 if ac < 0 else 1
        if max(abs(ac).bit_length()-an.bit_length(), abs(bc).bit_length()-bn.bit_length()) < -1:
            return _positive_fraction_cmp(abs(ac), ad, abs(bc), bd) * (-1 if ac < 0 else 1)
    return _positive_fraction_cmp(an, ad, bn, bd)


def _prefix_cmp(a, b):
    left, right = a[2]*b[3], b[2]*a[3]
    return (right > left)-(right < left)


def better(a, b, metric):
    if b is None:
        return True
    for ordering in ((0, 1, 2), (1, 0, 2), (2, 1, 0))[metric]:
        cmp = ((a[0] > b[0])-(a[0] < b[0])) if ordering == 0 else _fraction_cmp(a, b) if ordering == 1 else _prefix_cmp(a, b)
        if cmp:
            return cmp < 0
    return a[4:] < b[4:]


def _pair_start(n, i):
    return i*(2*n-i-1)//2


def _pair_at(n, index):
    lo, hi = 0, n-1
    while lo < hi:
        mid = (lo+hi+1)//2
        if _pair_start(n, mid) <= index:
            lo = mid
        else:
            hi = mid-1
    return lo, lo+1+index-_pair_start(n, lo)


def target_census(squares, processed=None):
    """Independent O(n log n) count, also valid for a row-major pair prefix."""
    n = len(squares)
    total = n*(n-1)//2
    processed = total if processed is None else processed
    if n < 3 or not processed:
        return 0
    high_missing = 0
    for i in range(n-1):
        count = min(n-i-1, max(0, processed-_pair_start(n, i)))
        if not count:
            break
        first_missing = max(i+1, bisect_right(squares, squares[-1]-squares[i]))
        high_missing += max(0, i+1+count-first_missing)
    return 2*processed-high_missing-int(squares[0]+squares[1] <= squares[2])


def primitive_pair_census(factors):
    """Primitive census within the selected block-power partner set.

    Every prime of an odd coprime block divides y iff that block has exponent1
    in d. Endpoints0/2 leave one of d,x²/d coprime to the block. Consequently
    disjoint block-interior masks are equivalent to gcd(x,y,z)==1, even when
    blocks are composite. Inclusion-exclusion gives504 for these four blocks;
    independent exact gcd counts are still checked on completed scans.
    """
    terms = [(1, 1)]
    for _, e in factors:
        terms = [(count*factor, sign*sgn) for count, sign in terms for factor, sgn in ((2*e+1, 1), (2*e-1, -1))]
    return sum(sign*((count-1)//2)*((count-1)//2-1)//2 for count, sign in terms)


def verify_candidate(x, y, z):
    x, y, z = map(integer, (x, y, z))
    norms = (x*x+y*y, x*x+z*z, y*y+z*z, x*x+y*y+z*z)
    roots = tuple(gmpy2.isqrt(n) for n in norms)
    flags = tuple(r*r == n for r, n in zip(roots, norms))
    return {"verified": min(x, y, z) > 0 and len({x, y, z}) == 3 and all(flags),
            "edges": (x, y, z), "roots": roots, "square_flags": flags}


def _candidate(x, rows, rec, callback):
    i, j, k = rec[4:]
    y, z, c = (rows[t][0] for t in (i, j, k))
    raw = {"phase": "EXACT_ZERO_PENDING", "x": x, "y": y, "z": z, "target": c,
           "indices": (i, j, k), "coverage_credit": False}
    if callback is not None:
        callback(raw)  # Must durably persist before any formatting/verification.
    checked = verify_candidate(x, y, z)
    raw = {**raw, **checked, "phase": "EXACT_ZERO_VERIFIED" if checked["verified"] else "EXACT_ZERO_VERIFICATION_FAILED"}
    if callback is not None:
        callback(raw)
    return {"phase": raw["phase"], "verified": checked["verified"], "indices": [i, j, k],
            "edges_hex": [encode(v) for v in checked["edges"]], "target_hex": encode(c),
            "roots_hex": [encode(v) for v in checked["roots"]], "square_flags": list(checked["square_flags"])}


def _gcd_all(values):
    result = gmpy2.mpz(0)
    for value in values:
        result = gmpy2.gcd(result, value)
    return result


def format_record(x, rows, rec):
    if rec is None:
        return None
    delta, target, matched, width, i, j, k = rec
    y, z, c = (rows[t][0] for t in (i, j, k))
    labels = tuple(rows[t][1] for t in (i, j, k))
    norm = y*y+z*z
    if abs(norm-c*c) != 16*delta or c*c != 16*target:
        raise ArithmeticError("Winning witness reconstruction failed")
    fraction_gcd = gmpy2.gcd(delta, target)
    physical = (x, y, z)
    geometry = (x, y, z, c)
    physical_gcd, geometry_gcd = _gcd_all(physical), _gcd_all(geometry)
    comparison_gcd, label_gcd = _gcd_all((y, z, c)), _gcd_all(labels)
    primitive_physical = sorted(v//physical_gcd for v in physical)
    primitive_geometry = [x//geometry_gcd, *sorted((y//geometry_gcd, z//geometry_gcd)), c//geometry_gcd]
    normalized_labels = [*sorted((labels[0]//label_gcd, labels[1]//label_gcd)), labels[2]//label_gcd]
    # Only the display estimate uses floating point; GMP logs never choose winners.
    bits = None if delta == 0 else float(gmpy2.log2(target)-gmpy2.log2(delta))
    return {"indices": [i, j, k], "x_hex": encode(x), "y_hex": encode(y), "z_hex": encode(z), "c_hex": encode(c),
            "labels_hex": [encode(v) for v in labels], "signed_delta_hex": encode(norm-c*c),
            "absolute_residual_hex": encode(16*delta), "target_square_hex": encode(16*target),
            "relative_numerator_hex": encode(delta//fraction_gcd), "relative_denominator_hex": encode(target//fraction_gcd),
            "matched_leading_bits": matched, "leading_bit_width": width, "approximate_closeness_bits": bits,
            "physical_gcd_hex": encode(physical_gcd), "primitive_edges_hex": [encode(v) for v in primitive_physical],
            "geometry_gcd_hex": encode(geometry_gcd), "primitive_geometry_hex": [encode(v) for v in primitive_geometry],
            "geometry_fingerprint": _hash(["geometry-v1", *[encode(v) for v in primitive_geometry]]),
            "physical_fingerprint": _hash(["physical-v1", *[encode(v) for v in primitive_physical]]),
            "comparison_gcd_hex": encode(comparison_gcd), "primitive_comparison_residual_hex": encode(16*delta//(comparison_gcd*comparison_gcd)),
            "label_content_hex": encode(label_gcd), "normalized_labels_hex": [encode(v) for v in normalized_labels],
            "divisor_family_fingerprint": _hash(["divisor-family-v1", *[encode(v) for v in normalized_labels]]),
            "prefix_scope": "nearest distinct targets on each side only"}


def _checkpoint(identity, state):
    result = {"version": VERSION, "identity": identity, **state}
    return {**result, "sha256": _hash(result)}


def _score_selected(x, blocks, *, thresholds=THRESHOLDS, top_k=3,
          progress=None, checkpoint=None, checkpoint_pairs=4096, candidate_callback=None,
          max_pairs_this_call=None, pair_cap=10_000_000, partner_cap=20_000):
    """Score the selected block-derived set, or resume a pair-boundary checkpoint.

    progress(event) receives phase, counts, elapsed seconds, and checkpoint;
    False pauses. Persist event['checkpoint'] atomically to resume after restart.
    COMPLETE alone means every SELECTED physical pair was processed. HOLD/PAUSED never
    imply absence. A zero invokes candidate_callback(raw) before serialization.
    """
    started, cpu0 = time.monotonic(), time.process_time()
    x, blocks, n = validate_blocks(x, blocks)
    factors = [(v,1) for v in blocks]  # Block powers, never a claimed prime factorization.
    thresholds = tuple(thresholds)
    for b in thresholds:
        _small_int(b, "threshold", 0)
    if tuple(sorted(set(thresholds))) != thresholds or any(b > 1_000_000 for b in thresholds):
        raise ValueError("thresholds must be distinct, increasing, and <= one million")
    _small_int(top_k, "top_k")
    _small_int(checkpoint_pairs, "checkpoint_pairs", 1)
    _small_int(pair_cap, "pair_cap")
    _small_int(partner_cap, "partner_cap")
    if max_pairs_this_call is not None:
        _small_int(max_pairs_this_call, "max_pairs_this_call")
    pairs = n*(n-1)//2
    identity = _hash({"x_hex": encode(x), "factors": [[encode(p), e] for p, e in factors],
                      "thresholds": thresholds, "top_k": top_k})
    base = {"version": VERSION, "input_fingerprint": identity, "x_hex": encode(x), "x_bits": x.bit_length(),
            "block_powers_hex": [[encode(p), e] for p, e in factors], "construction_verified": True,
            "full_partner_set": False, "complete_scope": "SELECTED_PARTNER_SET",
            "partners": n, "pairs_total": pairs, "thresholds": list(thresholds), "coverage_credit": False,
            "selection_scope": "40 partners from four coprime odd blocks; proper subset possible; no interval coverage"}
    if n > partner_cap or pairs > pair_cap:
        return {**base, "status": "HOLD", "complete": False, "reason": "CAPACITY",
                "limits": {"partners": partner_cap, "pairs": pair_cap}, "pairs_processed": 0}
    rows, squares = build_partners(x, factors)
    if len(rows) != n:
        raise ArithmeticError("Selected partner count disagrees with block-power construction")
    primitive_pairs_total = primitive_pair_census(factors)
    preparation_seconds = time.monotonic()-started
    # Primitive means gcd(x,y,z)==1, a target-independent physical pair filter.
    # Thus the nearest-target minimum proof remains valid in this subset.
    gcd_with_x = [gmpy2.gcd(x, row[0]) for row in rows]
    state = {"next_pair_index": 0, "target_comparisons": 0,
             "pair_tail_counts": {str(b): 0 for b in thresholds},
             "comparison_tail_counts": {str(b): 0 for b in thresholds},
             "pair_tail_counts_primitive": {str(b): 0 for b in thresholds},
             "comparison_tail_counts_primitive": {str(b): 0 for b in thresholds},
             "primitive_pairs_processed": 0,
             "primitive_target_comparisons": 0, "best_primitive_indices": None,
             "best_indices": [None]*3, "top_indices": []}
    best, top, best_primitive = [None]*3, [], None
    if checkpoint is not None:
        supplied = dict(checkpoint)
        digest = supplied.pop("sha256", None)
        if digest != _hash(supplied) or supplied.pop("version", None) != VERSION or supplied.pop("identity", None) != identity:
            raise ValueError("Checkpoint checksum, version, or input identity mismatch")
        if set(supplied) != set(state):
            raise ValueError("Checkpoint schema mismatch")
        state = supplied
        done = state["next_pair_index"]
        _small_int(done, "checkpoint next_pair_index")
        if done > pairs or state["target_comparisons"] != target_census(squares, done):
            raise ValueError("Checkpoint pair/comparison count mismatch")
        _small_int(state["primitive_target_comparisons"], "primitive target count")
        _small_int(state["primitive_pairs_processed"], "primitive pair count")
        if state["primitive_pairs_processed"] > min(done, primitive_pairs_total):
            raise ValueError("Checkpoint primitive pair count too large")
        if state["primitive_target_comparisons"] > state["target_comparisons"]:
            raise ValueError("Checkpoint primitive count too large")
        for key, limit in (("pair_tail_counts", done), ("comparison_tail_counts", state["target_comparisons"]),
                           ("pair_tail_counts_primitive", done), ("comparison_tail_counts_primitive", state["primitive_target_comparisons"])):
            if set(state[key]) != {str(b) for b in thresholds}:
                raise ValueError("Checkpoint thresholds mismatch")
            vals = list(state[key][str(b)] for b in thresholds)
            if any(type(v) is not int or not 0 <= v <= limit for v in vals) or vals != sorted(vals, reverse=True):
                raise ValueError("Checkpoint threshold counts invalid")
        def restore(indices):
            if indices is None:
                return None
            if len(indices) != 3 or any(type(t) is not int or not 0 <= t < n for t in indices):
                raise ValueError("Invalid checkpoint indices")
            i, j, k = indices
            if i >= j or k in (i, j) or _pair_start(n, i)+j-i-1 >= done or k not in nearest_indices(squares, squares[i]+squares[j], i, j):
                raise ValueError("Checkpoint witness outside completed comparisons")
            return comparison(squares, i, j, k)
        if len(state["best_indices"]) != 3 or len(state["top_indices"]) > top_k:
            raise ValueError("Checkpoint minima shape mismatch")
        best = [restore(v) for v in state["best_indices"]]
        top = [restore(v) for v in state["top_indices"]]
        best_primitive = restore(state["best_primitive_indices"])
        if best_primitive is not None and gmpy2.gcd(gcd_with_x[best_primitive[4]], gcd_with_x[best_primitive[5]]) != 1:
            raise ValueError("Checkpoint primitive minimum is not primitive")
        if (state["primitive_target_comparisons"] > 0) != (best_primitive is not None):
            raise ValueError("Checkpoint primitive minimum missing")
        if any(v is None for v in top) or any(better(b, a, 2) for a, b in zip(top, top[1:])):
            raise ValueError("Checkpoint top list invalid")
        if (state["target_comparisons"] > 0) != all(v is not None for v in best):
            raise ValueError("Checkpoint minima missing")
    begin = state["next_pair_index"]
    stop = pairs if max_pairs_this_call is None else min(pairs, begin+max_pairs_this_call)
    candidate = None
    def snapshot(phase):
        state["best_indices"] = [list(v[4:]) if v is not None else None for v in best]
        state["best_primitive_indices"] = list(best_primitive[4:]) if best_primitive is not None else None
        state["top_indices"] = [list(v[4:]) for v in top]
        cp = _checkpoint(identity, state)
        # A detached snapshot prevents callback mutation from altering the scan.
        cp = json.loads(json.dumps(cp))
        return {"phase": phase, "pairs_processed": state["next_pair_index"], "pairs_total": pairs,
                "target_comparisons": state["target_comparisons"], "wall_seconds": time.monotonic()-started,
                "primitive_pairs_processed": state["primitive_pairs_processed"], "primitive_pairs_total": primitive_pairs_total,
                "cpu_seconds": time.process_time()-cpu0, "checkpoint": cp}
    if progress is not None and progress(snapshot("PREPARED")) is False:
        stop = begin
    if begin < stop:
        i, j = _pair_at(n, begin)
        for index in range(begin, stop):
            norm = squares[i]+squares[j]
            pair_hits = [False]*len(thresholds)
            primitive_hits = [False]*len(thresholds)
            physical_common = gmpy2.gcd(gcd_with_x[i], gcd_with_x[j])
            for k in nearest_indices(squares, norm, i, j):
                rec = comparison(squares, i, j, k)
                state["target_comparisons"] += 1
                if rec[0] == 0:
                    candidate = _candidate(x, rows, rec, candidate_callback)
                    best = [rec]*3
                    break
                primitive = physical_common == 1
                if primitive:
                    state["primitive_target_comparisons"] += 1
                    if better(rec, best_primitive, 1):
                        best_primitive = rec
                for metric in range(3):
                    if better(rec, best[metric], metric):
                        best[metric] = rec
                for pos in range(len(top)+1):
                    if pos == len(top) or better(rec, top[pos], 2):
                        top.insert(pos, rec)
                        del top[top_k:]
                        break
                for t, b in enumerate(thresholds):
                    if (rec[0] << b) <= rec[1]:
                        pair_hits[t] = True
                        state["comparison_tail_counts"][str(b)] += 1
                        if primitive:
                            primitive_hits[t] = True
                            state["comparison_tail_counts_primitive"][str(b)] += 1
                    else:
                        break  # Increasing thresholds are nested.
            if candidate is not None:
                break
            for b, hit in zip(thresholds, pair_hits):
                state["pair_tail_counts"][str(b)] += int(hit)
            for b, hit in zip(thresholds, primitive_hits):
                state["pair_tail_counts_primitive"][str(b)] += int(hit)
            state["primitive_pairs_processed"] += int(physical_common == 1)
            state["next_pair_index"] = index+1
            if state["next_pair_index"] % checkpoint_pairs == 0 and progress is not None:
                if progress(snapshot("SCORING")) is False:
                    break
            j += 1
            if j == n:
                i, j = i+1, i+2
    done = state["next_pair_index"]
    status = "CANDIDATE_FOUND" if candidate is not None else "COMPLETE" if done == pairs else "PAUSED"
    if candidate is None and state["target_comparisons"] != target_census(squares, done):
        raise ArithmeticError("Independent target comparison census mismatch")
    if status == "COMPLETE" and state["primitive_pairs_processed"] != primitive_pairs_total:
        raise ArithmeticError("Independent primitive pair census mismatch")
    event = None if candidate is not None else snapshot(status)
    scoring_seconds = time.monotonic()-started-preparation_seconds
    formatted = {name: format_record(x, rows, rec) for name, rec in zip(METRICS, best)}
    result = {**base, "status": status, "complete": status == "COMPLETE", "pairs_processed": done,
              "target_comparisons": state["target_comparisons"], "expected_target_comparisons": target_census(squares),
              "pair_tail_counts": state["pair_tail_counts"], "comparison_tail_counts": state["comparison_tail_counts"],
              "pair_tail_counts_primitive": state["pair_tail_counts_primitive"],
              "comparison_tail_counts_primitive": state["comparison_tail_counts_primitive"],
              "primitive_target_comparisons": state["primitive_target_comparisons"],
              "primitive_pairs_total": primitive_pairs_total, "primitive_pairs_processed": state["primitive_pairs_processed"],
              "primitive_definition": "gcd(x,y,z)==1; target-independent physical pair filter",
              "best_relative_primitive": format_record(x, rows, best_primitive),
              "input_tail_flags_primitive": {str(b): None if best_primitive is None else bool((best_primitive[0] << b) <= best_primitive[1]) for b in thresholds},
              "input_tail_flags": {str(b): None if best[1] is None else bool((best[1][0] << b) <= best[1][1]) for b in thresholds},
              "best_by_metric": formatted, "top_prefix": [format_record(x, rows, rec) for rec in top],
              "prefix_scope": "nearest distinct targets on each side only", "candidate": candidate,
              "checkpoint": None if candidate is not None else event["checkpoint"],
              "timing": {"preparation_seconds": preparation_seconds, "scoring_seconds": scoring_seconds,
                         "total_wall_seconds": time.monotonic()-started, "total_cpu_seconds": time.process_time()-cpu0}}
    if candidate is None and progress is not None:
        progress(event)
    return result


def compact_selected_result(result, x, blocks):
    from extreme_recipe_math import compact_record
    omitted = {"x_hex", "block_powers_hex", "best_by_metric", "best_relative_primitive", "top_prefix"}
    out = {k:v for k,v in result.items() if k not in omitted}
    out.update(full_partner_set=False, complete_scope="SELECTED_PARTNER_SET",
               complete_selected_pairs=bool(result.get("complete")),
               selected_partners=result["partners"], selected_pairs_total=result["pairs_total"],
               factorization_known=False, primality_claim=False,
               recipe={"version":VERSION,"blocks_hex":[encode(v) for v in blocks],
                       "x_bits":x.bit_length(),"x_hex_sha256":hashlib.sha256(encode(x).encode()).hexdigest(),
                       "divisor_scheme":"d=product(B_i**e_i), e_i in{0,1,2}; keep d<x",
                       "partner_order":"ascending y=(x*x/d-d)/2", "full_partner_set":False})
    out["best_by_metric"] = {key:compact_record(rec,keep_fraction=key=="relative_fracT") for key,rec in result.get("best_by_metric",{}).items()}
    out["best_relative_primitive"] = compact_record(result.get("best_relative_primitive"),keep_fraction=True)
    out["top_prefix"] = [compact_record(rec) for rec in result.get("top_prefix",[])]
    return out


def reconstruct_witness(recipe, indices):
    if recipe.get("version")!=VERSION or recipe.get("full_partner_set") is not False:
        raise ValueError("Invalid selected block recipe scope")
    blocks = [integer(v) for v in recipe["blocks_hex"]]
    x = gmpy2.mpz(1)
    for value in blocks:x *= value
    x,blocks,n=validate_blocks(x,blocks)
    if x.bit_length()!=recipe["x_bits"] or hashlib.sha256(encode(x).encode()).hexdigest()!=recipe["x_hex_sha256"]:
        raise ValueError("Block recipe product fingerprint mismatch")
    rows,squares=build_partners(x,[(v,1) for v in blocks])
    if len(indices)!=3 or any(type(i) is not int or not 0<=i<n for i in indices):
        raise ValueError("Invalid selected witness indices")
    i,j,k=indices
    if i>=j or k in(i,j):raise ValueError("Witness indices must be distinct")
    y,z,c=(rows[t][0] for t in indices);delta=y*y+z*z-c*c;g=gmpy2.gcd(abs(delta),c*c)
    return {"x":x,"y":y,"z":z,"c":c,"indices":list(indices),"labels":[rows[t][1] for t in indices],
            "face_diagonals":[rows[t][2] for t in(i,j)],"target_body_diagonal":rows[k][2],
            "signed_delta":delta,"absolute_residual":abs(delta),"target_square":c*c,
            "relative_numerator":abs(delta)//g,"relative_denominator":c*c//g,
            "full_partner_set":False,"complete_scope":"SELECTED_PARTNER_SET"}


def score_blocks(x, blocks, **kwargs):
    """Exhaust the780 selected physical pairs; never claim full Sx coverage.

    No factors_proven argument exists. Validation uses gcd/product identities.
    Candidate callbacks and all exact proof logic are independent of primality.
    """
    started=time.monotonic()
    x,blocks,_=validate_blocks(x,blocks)
    result=_score_selected(x,blocks,**kwargs)
    out=compact_selected_result(result,x,blocks)
    out["recipe_total_wall_seconds"]=time.monotonic()-started
    return out
