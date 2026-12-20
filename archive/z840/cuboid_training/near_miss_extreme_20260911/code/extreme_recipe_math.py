"""Compact exact recipes around the immutable, verified-prime GMP scorer.

This wrapper does not loosen the scorer's external prime-proof requirement.
It only removes redundant serialized coordinates after exact scoring. Every
omitted witness integer is reconstructed from the common input and indices.
"""
import hashlib
from pathlib import Path
import time

import gmpy2
import extreme_math as core

CORE_SHA256 = "1e684a6781452c00fabf97cd3b5453b3337595be898148a968d2620284beaf65"
VERSION = "gmp-prime-recipe-v1"
RECORD_KEYS = ("indices", "geometry_fingerprint", "physical_fingerprint", "divisor_family_fingerprint",
               "matched_leading_bits", "leading_bit_width", "approximate_closeness_bits", "prefix_scope")


def _pin():
    if hashlib.sha256(Path(core.__file__).read_bytes()).hexdigest() != CORE_SHA256:
        raise ValueError("Frozen scientific scorer hash mismatch")


def _x_digest(x):
    return hashlib.sha256(core.encode(x).encode("ascii")).hexdigest()


def decode_recipe(recipe):
    if recipe.get("version") != VERSION:
        raise ValueError("Unknown prime input recipe")
    factors = []
    for term in recipe["factor_terms"]:
        exponent = term["exponent"]
        if type(exponent) is not int or exponent < 1:
            raise ValueError("Invalid recipe exponent")
        if term["kind"] == "hex":
            p = core.integer(term["value"])
        elif term["kind"] == "k_times_power_of_two_minus_one":
            power = term["power"]
            k = core.integer(term["k_hex"])
            if type(power) is not int or not 1 <= power <= 10_000_000 or k < 1:
                raise ValueError("Invalid symbolic prime structure")
            p = (k << power)-1
        else:
            raise ValueError("Unknown prime recipe term")
        if p < 3 or not p & 1:
            raise ValueError("Recipe terms must be odd integers >=3")
        factors.append((p, exponent))
    factors.sort()
    if not factors or any(a[0] == b[0] for a, b in zip(factors, factors[1:])):
        raise ValueError("Recipe factor terms must be distinct")
    x = gmpy2.mpz(1)
    for p, e in factors:
        x *= p**e
    if recipe.get("x_bits") != x.bit_length() or recipe.get("x_hex_sha256") != _x_digest(x):
        raise ValueError("Recipe product fingerprint mismatch")
    return x, factors


def make_recipe(x, factors, symbolic_terms=None):
    x = core.integer(x)
    factors = sorted((core.integer(p), e) for p, e in (factors.items() if isinstance(factors, dict) else factors))
    terms = symbolic_terms if symbolic_terms is not None else [
        {"kind": "hex", "value": core.encode(p), "exponent": e} for p, e in factors]
    recipe = {"version": VERSION, "factor_terms": terms, "x_bits": x.bit_length(), "x_hex_sha256": _x_digest(x),
              "partner_order": "ascending y=(x*x/d-d)/2 for every divisor d<x of x*x",
              "witness_indices": "zero-based sorted partner positions; physical indices i<j and distinct target k",
              "primality": "external certified-prime provenance retained in enclosing receipt; reconstruction alone does not certify primes"}
    actual_x, actual_factors = decode_recipe(recipe)
    if actual_x != x or actual_factors != factors:
        raise ValueError("Symbolic recipe does not describe the supplied factors")
    return recipe


def compact_record(record, *, keep_fraction=False):
    if record is None:
        return None
    value = {k: record[k] for k in RECORD_KEYS if k in record}
    value["absolute_residual_bits"] = core.integer(record["absolute_residual_hex"]).bit_length()
    value["exact_witness_recipe"] = True
    if keep_fraction:
        value["relative_numerator_hex"] = record["relative_numerator_hex"]
        value["relative_denominator_hex"] = record["relative_denominator_hex"]
    return value


def compact_result(result, recipe):
    """Lossless witness recipe plus the exact relative fractions used to rank."""
    excluded = {"x_hex", "factors_hex", "best_by_metric", "best_relative_primitive", "top_prefix"}
    out = {k: v for k, v in result.items() if k not in excluded}
    out.update(recipe_version=VERSION, recipe=recipe, full_partner_set=True,
               complete_scope="FULL_PARTNER_SET_FOR_ONE_SELECTED_ODD_EDGE",
               reconstructed_witnesses_are_exact=True, core_sha256=CORE_SHA256)
    out["best_by_metric"] = {key: compact_record(rec, keep_fraction=key == "relative_fracT")
                             for key, rec in result.get("best_by_metric", {}).items()}
    out["best_relative_primitive"] = compact_record(result.get("best_relative_primitive"), keep_fraction=True)
    out["top_prefix"] = [compact_record(rec) for rec in result.get("top_prefix", [])]
    return out


def reconstruct_witness(recipe, indices):
    """Reconstruct exact GMP coordinates; this does not certify recipe primes."""
    _pin()
    x, factors = decode_recipe(recipe)
    rows, squares = core.build_partners(x, factors)
    if len(indices) != 3 or any(type(i) is not int or not 0 <= i < len(rows) for i in indices):
        raise ValueError("Invalid witness indices")
    i, j, k = indices
    if i >= j or k in (i, j):
        raise ValueError("Witness requires two ordered physical and one distinct target index")
    y, z, c = (rows[t][0] for t in indices)
    norm, target = y*y+z*z, c*c
    delta = norm-target
    fraction_gcd = gmpy2.gcd(abs(delta), target)
    return {"x": x, "y": y, "z": z, "c": c, "indices": list(indices),
            "labels": [rows[t][1] for t in indices], "face_diagonals": [rows[t][2] for t in (i, j)],
            "target_body_diagonal": rows[k][2], "signed_delta": delta, "absolute_residual": abs(delta),
            "target_square": target, "relative_numerator": abs(delta)//fraction_gcd,
            "relative_denominator": target//fraction_gcd}


def score_recipe(x, factors, *, symbolic_terms=None, **kwargs):
    """Same proof requirement and score options as extreme_math.score.

    factors_proven=True must come from the caller's real proof validation; this
    wrapper never inserts it. Exact-zero callbacks pass through unchanged.
    """
    _pin()
    started = time.monotonic()
    factors = list(factors.items()) if isinstance(factors, dict) else list(factors)
    recipe = make_recipe(x, factors, symbolic_terms)
    result = core.score(x, factors, **kwargs)
    out = compact_result(result, recipe)
    out["recipe_total_wall_seconds"] = time.monotonic()-started
    return out
