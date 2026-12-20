#!/usr/bin/env python3
"""Exact polynomial partner generator and pure norm-power collision verifier.

This module does not launch jobs or mutate existing campaigns. Coefficients
are ascending integer lists. The native binary protocol is the audited
family_fp_scan protocol: uint64 N, then N pairs (fingerprint, label id).

Every accepted family contains the SAME three through-edge partners. A
nonzero pure norm-power identity is FAMILY_DISCOVERY, never a cuboid.
The scope is explicitly a finite split-anchor / multiplier / target pool;
isolated zeros of nonproportional defects are not searched.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import struct
import sys
import time
from fractions import Fraction


sys.set_int_max_str_digits(0)
MOD = (1 << 61) - 1
LAMBDAS = tuple(map(Fraction, ("1/3", "1/2", "2/3", "1", "3/2", "2", "3")))
COMMON_L = 6
FORMAT_VERSION = 1
MAX_E = 10
MAX_COEFFICIENT_BITS = 256


def trim(a):
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    return tuple(a)


def padd(a, b, sign=1):
    n = max(len(a), len(b))
    return trim([(a[i] if i < len(a) else 0)
                 + sign * (b[i] if i < len(b) else 0) for i in range(n)])


def pscale(a, n):
    return trim([n*x for x in a])


def pmul(a, b):
    if not a or not b:
        return ()
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return trim(out)


def ppow(a, n):
    if type(n) is not int or n < 0:
        raise ValueError("Polynomial power must be a nonnegative integer")
    result = (1,)
    while n:
        if n & 1:
            result = pmul(result, a)
        a = pmul(a, a)
        n //= 2
    return result


def peval(a, t, modulus=None):
    out = 0
    for coefficient in reversed(a):
        out = out*t + coefficient
        if modulus is not None:
            out %= modulus
    return out


def primitive_polynomial(a):
    """Primitive integer associate of a rational coefficient polynomial."""
    a = trim(a)
    if not a:
        return ()
    denominator = math.lcm(*(Fraction(x).denominator for x in a))
    ints = [int(Fraction(x)*denominator) for x in a]
    content = math.gcd(*ints)
    if ints[-1] < 0:
        content = -content
    return tuple(x//content for x in ints)


def polynomial_gcd(a, b):
    a, b = primitive_polynomial(a), primitive_polynomial(b)
    while b:
        remainder = list(map(Fraction, a))
        while len(remainder) >= len(b):
            shift = len(remainder)-len(b)
            coefficient = remainder[-1]/b[-1]
            for j, value in enumerate(b):
                remainder[shift+j] -= coefficient*value
            remainder = list(trim(remainder))
        a, b = b, primitive_polynomial(remainder)
    return a


def pdivide_exact(a, divisor):
    if not divisor:
        raise ZeroDivisionError("Zero polynomial divisor")
    remainder = list(map(Fraction, a))
    quotient = [Fraction(0)] * max(0, len(a)-len(divisor)+1)
    while len(remainder) >= len(divisor):
        shift = len(remainder)-len(divisor)
        coefficient = remainder[-1]/divisor[-1]
        quotient[shift] += coefficient
        for j, value in enumerate(divisor):
            remainder[shift+j] -= coefficient*value
        remainder = list(trim(remainder))
    if remainder or any(x.denominator != 1 for x in quotient):
        raise AssertionError("Claimed common primitive integer polynomial does not divide exactly")
    return trim([x.numerator for x in quotient])


def digest(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as inp:
        for block in iter(lambda: inp.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def write_json_exclusive(path, value):
    path = Path(path)
    with path.open("x", encoding="utf-8") as out:
        json.dump(value, out, sort_keys=True, indent=2)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def _integers(values, name):
    if not isinstance(values, (tuple, list)) or any(type(x) is not int for x in values):
        raise ValueError(name + " must be an integer array")
    if any(abs(x).bit_length() > MAX_COEFFICIENT_BITS for x in values):
        raise ValueError(name + " exceeds explicit 256-bit input coefficient limit")
    return tuple(values)


def normalize_job(job):
    if not isinstance(job, dict):
        raise ValueError("Job must be an object")
    shifts = _integers(job.get("shifts"), "shifts")
    if len(shifts) > MAX_E or shifts != tuple(sorted(set(shifts))):
        raise ValueError("shifts must be sorted, distinct, and have length 0..10")
    E = len(shifts)
    D = job.get("D")
    if type(D) is not int or not E <= D <= 2*E:
        raise ValueError("D must lie between E and 2E inclusive")
    target = job.get("target")
    if not isinstance(target, dict):
        raise ValueError("target must be an object")
    kind = target.get("kind")
    coefficients = _integers(target.get("coefficients"), "target coefficients")
    if kind == "quadratic":
        if len(coefficients) != 3 or coefficients[2] == 0:
            raise ValueError("quadratic needs [constant,linear,nonzero quadratic]")
        c, b, a = coefficients
        discriminant = b*b-4*a*c
        if discriminant <= 0 or math.isqrt(discriminant)**2 == discriminant:
            raise ValueError("quadratic must have positive nonsquare discriminant")
        exponent = D
    elif kind == "linear":
        if len(coefficients) != 2 or not any(coefficients):
            raise ValueError("linear needs nonzero [constant,linear], including [1,0]")
        discriminant = None
        exponent = 2*D
    else:
        raise ValueError("target kind must be quadratic or linear")
    if math.gcd(*coefficients) != 1:
        raise ValueError("target polynomial must be primitive over the integers")
    # Make the highest nonzero coefficient positive, so +/- input targets
    # have a unique accepted orientation and cannot inflate template counts.
    if trim(coefficients)[-1] < 0:
        raise ValueError("target highest nonzero coefficient must be positive")
    return {
        "format_version": FORMAT_VERSION,
        "shifts": list(shifts), "E": E, "D": D,
        "target": {"kind": kind, "coefficients": list(coefficients)},
        "target_exponent": exponent,
        "target_discriminant": discriminant,
        "lambdas": list(map(str, LAMBDAS)), "common_L": COMMON_L,
    }


def target_polynomial(job):
    job = normalize_job(job)
    return ppow(trim(job["target"]["coefficients"]), job["target_exponent"])


def anchor_polynomial(job):
    job = normalize_job(job)
    out = (2*COMMON_L,)
    for shift in job["shifts"]:
        out = pmul(out, (shift, 1))
    return out


def count_rows(job):
    job = normalize_job(job)
    counts = [1]
    for _ in range(job["E"]):
        nxt = [0] * (len(counts)+2)
        for i, count in enumerate(counts):
            for k in range(3):
                nxt[i+k] += count
        counts = nxt
    E, D = job["E"], job["D"]
    allocations = sum(counts[2*E-D:D+1])
    return (7*allocations-1)//2


def label_metadata(job, ident):
    job = normalize_job(job)
    E, D = job["E"], job["D"]
    if type(ident) is not int or not 0 <= ident < 7*3**E:
        raise ValueError("Label id is outside the full allocation range")
    code, index = divmod(ident, 7)
    original = code
    allocations = []
    for _ in range(E):
        code, digit = divmod(code, 3)
        allocations.append(digit)
    if code:
        raise ValueError("Label allocation overflow")
    allocations = tuple(reversed(allocations))
    complement_id = 7*(3**E-1-original)+(6-index)
    if ident >= complement_id:
        raise ValueError("Noncanonical sign duplicate or identically-zero partner")
    degree = max(sum(allocations), 2*E-sum(allocations))
    if degree > D:
        raise ValueError("Label lies outside this degree batch")
    mask = sum(1 << j for j, k in enumerate(allocations) if k == 1)
    return {"id": ident, "allocation": allocations,
            "lambda_index": index, "lambda": str(LAMBDAS[index]),
            "degree": degree, "shared_root_mask": mask}


def iter_metadata(job):
    job = normalize_job(job)
    E, D = job["E"], job["D"]
    maximum = 3**E-1
    for code, allocation in enumerate(itertools.product((0, 1, 2), repeat=E)):
        if code > maximum-code:
            continue
        K = sum(allocation)
        degree = max(K, 2*E-K)
        if degree > D:
            continue
        mask = sum(1 << j for j, k in enumerate(allocation) if k == 1)
        for index, lam in enumerate(LAMBDAS):
            ident = 7*code+index
            if ident >= 7*(maximum-code)+(6-index):
                continue
            yield {"id": ident, "allocation": allocation,
                   "lambda_index": index, "lambda": str(lam),
                   "degree": degree, "shared_root_mask": mask}


def evaluation_points(job):
    job = normalize_job(job)
    phi = target_polynomial(job)
    # Consecutive positive-anchor arguments, avoiding every anchor and target
    # zero modulo MOD. At most E+2 residues are forbidden, so E+4 probes
    # suffice for two good points (all these probes are distinct modulo MOD).
    # Small arguments cause many accidental multiplicative coincidences
    # among split anchors. A larger deterministic base preserves exactly
    # the same necessary-identity proof and reduces verification overhead.
    base = max(1_000_003, 1-min(job["shifts"])) if job["shifts"] else 1_000_003
    result = []
    for value in range(base, base+job["E"]+4):
        if (peval(phi, value, MOD) != 0
                and all((value+shift) % MOD for shift in job["shifts"])):
            result.append(value)
            if len(result) == 2:
                return tuple(result)
    raise AssertionError("Proved evaluation-point bound failed")


def iter_fingerprints(job):
    job = normalize_job(job)
    u, v = evaluation_points(job)
    phi = target_polynomial(job)
    phi_u, phi_v = peval(phi, u, MOD), peval(phi, v, MOD)
    values = [[(at+shift) % MOD for shift in job["shifts"]] for at in (u, v)]
    for row in iter_metadata(job):
        lam = LAMBDAS[row["lambda_index"]]
        coefficient_e = COMMON_L*lam.denominator//lam.numerator
        coefficient_d = COMMON_L*lam.numerator//lam.denominator
        ys = []
        for factors in values:
            d = e = 1
            for factor, k in zip(factors, row["allocation"]):
                d = d*pow(factor, k, MOD) % MOD
                e = e*pow(factor, 2-k, MOD) % MOD
            ys.append((coefficient_e*e-coefficient_d*d) % MOD)
        fingerprint = (ys[1]*ys[1]*phi_u-ys[0]*ys[0]*phi_v) % MOD
        yield fingerprint, row["id"]


def generate_fp(job, path=None, max_seconds=600):
    """Generate immutable native input; with path=None return records too.

    Raises on timeout or existing path. A partial input is preserved on
    failure and must never be assigned coverage by a caller.
    """
    job = normalize_job(job)
    if not isinstance(max_seconds, (float, int)) or not 0 < max_seconds <= 3600:
        raise ValueError("Generation time budget must lie in (0,3600] seconds")
    started = time.monotonic()
    expected = count_rows(job)
    records = [] if path is None else None
    out = Path(path).open("xb") if path is not None else None
    count = 0
    try:
        if out is not None:
            out.write(struct.pack("<Q", expected))
        for fp, ident in iter_fingerprints(job):
            if out is None:
                records.append((fp, ident))
            else:
                out.write(struct.pack("<QQ", fp, ident))
            count += 1
            if count % 1024 == 0 and time.monotonic()-started > max_seconds:
                raise TimeoutError("Fingerprint generation wall limit")
        if count != expected:
            raise AssertionError("Independent combinatorial row count mismatch")
        if time.monotonic()-started > max_seconds:
            raise TimeoutError("Fingerprint generation wall limit")
        if out is not None:
            out.flush()
            os.fsync(out.fileno())
    finally:
        if out is not None:
            out.close()
    if path is not None:
        descriptor = os.open(Path(path).parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    result = {
        "status": "COMPLETE_FINGERPRINT_GENERATION", "parameters": job,
        "N": count, "pairs_expected": count*(count-1)//2,
        "fingerprint_modulus": MOD,
        "evaluation_points": list(evaluation_points(job)),
        "fingerprint_sha256": digest(path) if path is not None else None,
        "engine_sha256": digest(Path(__file__)),
        "elapsed_seconds": time.monotonic()-started,
        "scope": "Necessary projection for same-label pure target-power polynomial identities; no odd-edge interval coverage",
    }
    if records is not None:
        result["records"] = records
    return result


def reconstruct_label(job, ident):
    job = normalize_job(job)
    row = label_metadata(job, ident)
    d = e = (1,)
    for shift, k in zip(job["shifts"], row["allocation"]):
        d = pmul(d, ppow((shift, 1), k))
        e = pmul(e, ppow((shift, 1), 2-k))
    lam = LAMBDAS[row["lambda_index"]]
    coefficient_e = COMMON_L*lam.denominator//lam.numerator
    coefficient_d = COMMON_L*lam.numerator//lam.denominator
    Y = padd(pscale(e, coefficient_e), pscale(d, coefficient_d), -1)
    H = padd(pscale(e, coefficient_e), pscale(d, coefficient_d))
    if not Y or len(H)-1 != row["degree"]:
        raise AssertionError("Partner zero/degree identity failed")
    X = anchor_polynomial(job)
    if padd(pmul(H, H), pmul(Y, Y), -1) != pmul(X, X):
        raise AssertionError("Original through-edge polynomial square failed")
    row.update(Y=Y, H=H, d=d, e=e)
    return row


def _proportional(defect, phi):
    if not defect:
        return Fraction(0)
    if len(defect) != len(phi):
        return None
    coefficient = Fraction(defect[-1], phi[-1])
    if any(Fraction(a) != coefficient*b for a, b in zip(defect, phi)):
        return None
    return coefficient


def _specialization(X, rows, t):
    x = abs(peval(X, t))
    partners = [abs(peval(row["Y"], t)) for row in rows]
    roots = [abs(peval(row["H"], t)) for row in rows]
    if not all(x*x+y*y == h*h for y, h in zip(partners, roots)):
        raise AssertionError("Integer specialization lost an exact through-edge root")
    return {
        "parameter": t, "x": x, "partners": partners, "through_roots": roots,
        "integer_defect": partners[0]**2+partners[1]**2-partners[2]**2,
        "physical_edge_gcd": math.gcd(x, partners[0], partners[1]),
        "positive_nondegenerate": x > 0 and min(partners) > 0,
    }


def _verified_cuboid(sample):
    if sample["integer_defect"] != 0 or not sample["positive_nondegenerate"]:
        return None
    g = sample["physical_edge_gcd"]
    edges = [sample["x"]//g, sample["partners"][0]//g, sample["partners"][1]//g]
    squares = [edges[0]**2+edges[1]**2, edges[0]**2+edges[2]**2,
               edges[1]**2+edges[2]**2, sum(z*z for z in edges)]
    diagonal_roots = [math.isqrt(n) for n in squares]
    if (min(edges) <= 0 or math.gcd(*edges) != 1
            or any(root*root != square for root, square in zip(diagonal_roots, squares))):
        raise AssertionError("Proposed cuboid failed independent original integer identities")
    return {"edges": edges, "diagonals": diagonal_roots,
            "four_original_squared_lengths": squares,
            "positive": True, "primitive": True, "exact_isqrt_verification": True}


def homogeneous_specialization(coordinates, degree, p, q):
    """All seven coordinates at one primitive projective rational input."""
    if len(coordinates) != 7 or math.gcd(p, q) != 1:
        raise ValueError("Need seven coordinates and a primitive projective pair")
    if any(len(c)-1 > degree for c in coordinates):
        raise ValueError("Homogeneous degree is too small")
    values = [abs(sum(coefficient*p**i*q**(degree-i)
                      for i, coefficient in enumerate(poly))) for poly in coordinates]
    x, *others = values
    partners, roots = others[:3], others[3:]
    if not any(values):
        raise AssertionError("Normalized projective map has a basepoint")
    if not all(x*x+y*y == h*h for y, h in zip(partners, roots)):
        raise AssertionError("Homogeneous specialization lost an exact through-edge root")
    return {"parameter_projective": [p, q], "x": x, "partners": partners,
            "through_roots": roots,
            "integer_defect": partners[0]**2+partners[1]**2-partners[2]**2,
            "physical_edge_gcd": math.gcd(x, partners[0], partners[1]),
            "positive_nondegenerate": x > 0 and min(partners) > 0}


def _preserve_candidate(result, cuboid, candidate_path):
    result.update(status="CANDIDATE", reason="FOUR_ORIGINAL_INTEGER_IDENTITIES_VERIFIED", verified_cuboid=cuboid)
    if candidate_path is not None:
        try:
            write_json_exclusive(candidate_path, result)
        except OSError as exc:
            # Preserve candidate status even if evidence storage fails;
            # the controller must stop and retain the complete result.
            result["candidate_evidence_error"] = repr(exc)
    return result


def verify_collision(job, ids, candidate_path=None):
    """Verify one native (first leg, second leg, target) label triple exactly.

    Rejections include a reason. FAMILY_DISCOVERY means an actual nonzero
    polynomial identity of the sought factor type, not a perfect cuboid or
    a completed infinite primitive point classification.
    """
    job = normalize_job(job)
    if not isinstance(ids, (tuple, list)) or len(ids) != 3 or any(type(i) is not int for i in ids):
        raise ValueError("Collision requires three integer label ids")
    base = {"ids": list(ids), "parameters": job}
    if len(set(ids)) != 3:
        return dict(base, status="REJECTED", reason="THREE_DISTINCT_LABELS_REQUIRED")
    metadata = [label_metadata(job, ident) for ident in ids]
    lower_degree = max(row["degree"] for row in metadata) != job["D"]
    joint_mask = metadata[0]["shared_root_mask"] & metadata[1]["shared_root_mask"] & metadata[2]["shared_root_mask"]
    rows = [reconstruct_label(job, ident) for ident in ids]
    X = anchor_polynomial(job)
    defect = padd(padd(pmul(rows[0]["Y"], rows[0]["Y"]),
                       pmul(rows[1]["Y"], rows[1]["Y"])),
                  pmul(rows[2]["Y"], rows[2]["Y"]), -1)
    phi = target_polynomial(job)
    coefficient = _proportional(defect, phi)
    # Preserve any actual zero identity BEFORE applying nonzero-family
    # canonical-batch or common-factor gates. A zero could be a legitimate
    # cuboid identity after division by its common polynomial factor.
    if defect and lower_degree:
        return dict(base, status="REJECTED", reason="LOWER_DEGREE_ASSIGNED_TO_ANOTHER_BATCH")
    if defect and joint_mask:
        return dict(base, status="REJECTED", reason="JOINT_POLYNOMIAL_COMMON_FACTOR", joint_shared_root_mask=joint_mask)
    if coefficient is None:
        return dict(base, status="REJECTED", reason="MODULAR_COLLISION_NOT_EXACT_TARGET_IDENTITY")
    coords = [X] + [r["Y"] for r in rows] + [r["H"] for r in rows]
    joint_gcd = coords[0]
    for coordinate in coords[1:]:
        joint_gcd = polynomial_gcd(joint_gcd, coordinate)
    if coefficient != 0 and joint_gcd != (1,):
        raise AssertionError("Joint-mask test disagrees with exact common polynomial gcd")
    raw_degree = max(len(c)-1 for c in coords)
    if coefficient != 0 and raw_degree != job["D"]:
        raise AssertionError("Maximum coordinate degree does not match homogeneous degree")
    if joint_gcd != (1,):
        coords = [pdivide_exact(coordinate, joint_gcd) for coordinate in coords]
    normalized_degree = max(len(c)-1 for c in coords)
    content = math.gcd(*(value for coordinate in coords for value in coordinate))
    normalized = [[value//content for value in coordinate] for coordinate in coords]
    normalized_coefficient = coefficient/(content*content)
    if normalized_coefficient.denominator != 1:
        raise AssertionError("Primitive target has nonintegral normalized defect coefficient")
    result = dict(base, status="FAMILY_DISCOVERY", reason="EXACT_PURE_TARGET_POWER_IDENTITY",
                  homogeneous_degree=normalized_degree, raw_homogeneous_degree=raw_degree,
                  raw_coefficient=str(coefficient),
                  normalized_coefficient=normalized_coefficient.numerator,
                  raw_defect=list(defect), target_power=list(phi),
                  common_integer_content=content, polynomial_gcd=list(joint_gcd),
                  infinity_basepoint=False, joint_shared_root_mask=joint_mask,
                  canonical_nonzero_family_batch=not lower_degree and not joint_mask,
                  coordinate_order=["x", "y1", "y2", "y3", "h1", "h2", "h3"],
                  normalized_polynomial_coordinates=normalized,
                  anchor=list(X), partners=[{k: list(v) if isinstance(v, tuple) else v
                                             for k, v in row.items()} for row in rows],
                  source_sha256=digest(Path(__file__)), specializations=[],
                  scope="One exact same-point polynomial identity; no unrestricted cuboid coverage or claimed nonzero-defect cuboid")
    if coefficient == 0:
        result["classification"] = "IDENTICALLY_ZERO_CHECK_POSITIVE_SPECIALIZATIONS"
        # The union of zeros of X,Y1,Y2,Y3 has cardinality at most E+3D.
        # Every partner polynomial is nonzero by construction. Therefore
        # E+3D+1 distinct integer inputs include a positive-after-abs point.
        for t in range(1, job["E"]+3*job["D"]+2):
            sample = _specialization(X, rows, t)
            result["specializations"].append(sample)
            cuboid = _verified_cuboid(sample)
            if cuboid is not None:
                return _preserve_candidate(result, cuboid, candidate_path)
        raise AssertionError("Zero identity failed proved finite nondegenerate specialization bound")
    if job["D"] == 0:
        result.update(status="REJECTED", reason="CONSTANT_MAP_NOT_A_NEW_FAMILY", classification="CONSTANT_PROJECTIVE_CASE")
        return result
    if job["target"]["kind"] == "quadratic":
        result["classification"] = "INDEFINITE_QUADRATIC_POWER_PELL_POTENTIAL_REMAINS"
        result["factor_certificate"] = {
            "primitive_quadratic": job["target"]["coefficients"],
            "positive_nonsquare_discriminant": job["target_discriminant"],
            "exponent": job["D"], "irreducible_over_Q": True,
        }
    else:
        result["classification"] = "LINEAR_POWER_POTENTIAL_REMAINS"
        result["factor_certificate"] = {
            "primitive_homogeneous_linear_ascending": job["target"]["coefficients"],
            "exponent": 2*job["D"], "infinity_linear_form": job["target"]["coefficients"][1] == 0,
        }
        # A nonzero linear-power identity has one rational zero, including
        # the infinity root when the affine target is constant. Check it
        # exactly NOW, rather than treating every nonzero family as a miss.
        b, a = job["target"]["coefficients"]
        p, q = (-b, a) if a else (1, 0)
        sample = homogeneous_specialization(normalized, normalized_degree, p, q)
        if sample["integer_defect"] != 0:
            raise AssertionError("Target linear-form root does not annul exact homogeneous defect")
        result["isolated_rational_zero"] = sample
        cuboid = _verified_cuboid(sample)
        if cuboid is not None:
            return _preserve_candidate(result, cuboid, candidate_path)
        result["isolated_rational_zero_exclusion"] = "DEGENERATE_PHYSICAL_EDGE_OR_PARTNER"
    result["unresolved"] = ["Solve relevant norm level / linear level with positivity",
                            "Track primitive integer normalization at those SAME specializations",
                            "A nonzero constant primitive defect is not a cuboid",
                            "Isolated zeros of nonproportional families are outside this search"]
    # Preserve named exact positive controls; these do not certify an
    # infinite norm-level lift, and are never represented as cuboid hits.
    for t in range(1, job["E"]+3*job["D"]+5):
        sample = _specialization(X, rows, t)
        if sample["positive_nondegenerate"]:
            result["specializations"].append(sample)
            if len(result["specializations"]) == 3:
                break
    return result
