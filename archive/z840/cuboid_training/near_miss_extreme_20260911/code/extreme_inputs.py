"""Selected balanced squarefree input banks with independently checkable proofs.

All accepted primes have recursive Pocklington certificates. GMP's probable-
prime test is a rejection filter only. No collection services are accessed.
Integers on disk use hexadecimal, avoiding Python's decimal conversion limit.
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
from itertools import combinations
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import hashlib
import json
import multiprocessing
import os
import tempfile
import time

import gmpy2

VERSION = "extreme-balanced-pocklington-v2"
BANK_SIZE = 14
_VERIFIED = {}


def encode(n):
    return hex(int(n))


def decode(n):
    if not isinstance(n, str) or not n.startswith("0x"):
        raise ValueError("Expected unsigned hexadecimal integer")
    return int(n, 16)


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode()


def atomic(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="."+path.name, dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(canonical(obj)); stream.flush(); os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def bounded(deadline):
    if deadline is not None and time.monotonic() >= deadline:
        raise TimeoutError("Prime construction budget exhausted; no replacement input")


def trial_prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n)+1))


def verify_certificate(cert):
    """Exact proof verification; never calls a probable-prime routine."""
    n = decode(cert["n"])
    kind = cert["kind"]
    if kind == "trial":
        if not 2 <= n < 100000000 or not trial_prime(n):
            raise ValueError("Invalid exhaustive trial-division leaf")
        return n
    if kind != "pocklington":
        raise ValueError("Unknown certificate kind")
    q = verify_certificate(cert["q_certificate"])
    r = decode(cert["r"])
    a = decode(cert["witness"])
    if not (r > 0 and 1 < a < n and n == 2*r*q+1 and q*q > n):
        raise ValueError("Pocklington structural condition failed")
    nn = gmpy2.mpz(n)
    if gmpy2.powmod(a, n-1, nn) != 1:
        raise ValueError("Pocklington Fermat condition failed")
    if gmpy2.gcd(gmpy2.powmod(a, (n-1)//q, nn)-1, nn) != 1:
        raise ValueError("Pocklington order condition failed")
    return n


def _offset(seed, count):
    size = (count.bit_length()+7)//8+16
    return int.from_bytes(hashlib.shake_256(seed.encode()).digest(size), "big") % count


def _prime(digits, seed, cache, deadline, progress=None):
    bounded(deadline)
    ident = hashlib.sha256((VERSION+":"+str(digits)+":"+seed).encode()).hexdigest()
    final = Path(cache)/"certificates"/(ident+".json")
    state_path = Path(cache)/"construction"/(ident+".json")
    if final.exists():
        cert = json.loads(final.read_bytes())
        verify_certificate(cert)
        return cert
    low = 8*10**(digits-1)
    high = 95*10**(digits-2) if digits >= 2 else 10
    if digits <= 8:
        odd_low = low + (low % 2 == 0)
        count = (high-1-odd_low)//2+1
        start = _offset(seed, count)
        for attempt in range(count):
            bounded(deadline)
            n = odd_low + 2*((start+attempt) % count)
            if trial_prime(n):
                cert = dict(kind="trial", n=encode(n))
                atomic(final, cert)
                return cert
        raise RuntimeError("No prime in the frozen leaf interval")
    qcert = _prime(digits//2+1, seed+"/q", cache, deadline, progress)
    q = decode(qcert["n"])
    rlo = (low-1+2*q-1)//(2*q)
    rhi = (high-2)//(2*q)
    count = rhi-rlo+1
    if count <= 0: raise ValueError("Empty candidate construction interval")
    start = _offset(seed+"/r", count)
    attempt = 0
    if state_path.exists():
        old = json.loads(state_path.read_bytes())
        if old.get("version") != VERSION or old.get("seed") != seed:
            raise ValueError("Construction state identity mismatch")
        attempt = int(old["next_attempt"])
    wall0, cpu0 = time.monotonic(), time.process_time()
    while attempt < count:
        bounded(deadline)
        r = rlo+(start+attempt) % count
        n = 2*r*q+1
        assert low <= n < high and q*q > n
        if attempt % 16 == 0:
            event = dict(version=VERSION, seed=seed, prime_digits=digits,
                         next_attempt=attempt, status="CONSTRUCTING",
                         wall_seconds=time.monotonic()-wall0)
            atomic(state_path, event)
            if progress: progress(event)
        attempt += 1
        nn = gmpy2.mpz(n)
        if not gmpy2.is_prime(nn, 25):
            continue
        # This probable-prime result is never accepted without the proof below.
        for a in range(2, 66):
            bounded(deadline)
            if gmpy2.powmod(a, n-1, nn) != 1:
                break
            if gmpy2.gcd(gmpy2.powmod(a, (n-1)//q, nn)-1, nn) == 1:
                cert = dict(kind="pocklington", n=encode(n), r=encode(r),
                            witness=encode(a), q_certificate=qcert)
                assert verify_certificate(cert) == n
                atomic(final, cert)
                event = dict(version=VERSION, seed=seed, prime_digits=digits,
                             next_attempt=attempt, status="PROVED",
                             wall_seconds=time.monotonic()-wall0,
                             cpu_seconds=time.process_time()-cpu0,
                             certificate_sha256=hashlib.sha256(canonical(cert)).hexdigest())
                atomic(state_path, event)
                if progress: progress(event)
                return cert
    raise RuntimeError("Exhausted the frozen candidate interval; no redraw")


def bank_path(height, seed, cache):
    tag = hashlib.sha256((VERSION+":"+str(height)+":"+seed).encode()).hexdigest()[:24]
    return Path(cache)/"banks"/(f"height_{height}_{tag}.json")


def build_bank_prime(height, index, seed, cache, max_seconds=120, progress=None,
                     deadline_monotonic=None):
    if height < 16 or height % 4 or not 0 <= index < BANK_SIZE:
        raise ValueError("Height must be a multiple of four >=16; prime index0..13")
    wall0, cpu0 = time.monotonic(), time.process_time()
    deadline = wall0+max_seconds if max_seconds is not None else None
    if deadline_monotonic is not None:
        deadline = min(deadline, deadline_monotonic) if deadline is not None else deadline_monotonic
    cert = _prime(height//4, f"{seed}/height={height}/prime={index}", cache, deadline, progress)
    return dict(index=index, prime=cert["n"], certificate=cert,
                certificate_sha256=hashlib.sha256(canonical(cert)).hexdigest(),
                wall_seconds=time.monotonic()-wall0, cpu_seconds=time.process_time()-cpu0)


def _pool_prime(args):
    try:
        return dict(status="COMPLETE", result=build_bank_prime(*args))
    except (TimeoutError, RuntimeError) as exc:
        return dict(status="HOLD", index=args[1], reason=str(exc))


def verify_bank(bank):
    if bank.get("version") != VERSION or bank.get("status") != "COMPLETE":
        raise ValueError("Incomplete or incompatible bank")
    height = bank["height"]
    rows = bank["primes"]
    if [r["index"] for r in rows] != list(range(BANK_SIZE)):
        raise ValueError("Bank index census disagrees")
    primes = []
    for r in rows:
        cert = r["certificate"]
        if hashlib.sha256(canonical(cert)).hexdigest() != r["certificate_sha256"]:
            raise ValueError("Certificate digest mismatch")
        p = verify_certificate(cert)
        if p != decode(r["prime"]): raise ValueError("Prime field disagrees with certificate")
        d = height//4
        if not 8*10**(d-1) <= p < 95*10**(d-2):
            raise ValueError("Prime outside frozen balanced interval")
        primes.append(p)
    if len(set(primes)) != BANK_SIZE:
        raise ValueError("Duplicate primes: bank held rather than replacement sampling")
    return primes


def ensure_bank(height, seed, cache, workers=1, max_seconds=None, progress=None,
                time_budget_s=1800):
    path = bank_path(height, seed, cache)
    if path.exists():
        bank = json.loads(path.read_bytes())
        if bank.get("status") == "COMPLETE":
            verify_bank(bank)
            return bank
    start = time.monotonic()
    results = []
    deadline = start+time_budget_s if time_budget_s is not None else None
    args = [(height, i, seed, str(cache), max_seconds, None, deadline) for i in range(BANK_SIZE)]
    if workers == 1:
        for arg in args:
            result = _pool_prime(arg); results.append(result)
            if progress: progress(result)
    else:
        with ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context("spawn")) as pool:
            for future in as_completed([pool.submit(_pool_prime, arg) for arg in args]):
                result = future.result(); results.append(result)
                if progress: progress(result)
    complete = sorted([r["result"] for r in results if r["status"] == "COMPLETE"], key=lambda r:r["index"])
    bank = dict(version=VERSION, height=height, seed=seed,
                status="COMPLETE" if len(complete) == BANK_SIZE else "HOLD",
                primes=complete, unresolved=[r for r in results if r["status"] != "COMPLETE"],
                wall_seconds=time.monotonic()-start,
                sampling="Selected balanced four-prime families from a reused14-prime Pocklington bank; not uniform odd edges or independent cases")
    if bank["status"] == "COMPLETE": verify_bank(bank)
    atomic(path, bank)
    return bank


def generate_case(height, index, seed, cache, progress=None):
    """Return an integer case from a previously prepared, certified bank.

    Call ensure_bank explicitly first. Cases0..999 select the first1000 distinct
    lexicographic four-subsets of14 primes; the final1001st subset is omitted.
    """
    if not 0 <= index < 1000: raise ValueError("Case index must be0..999")
    path = bank_path(height, seed, cache)
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest not in _VERIFIED:
        bank = json.loads(raw)
        if bank["height"] != height or bank["seed"] != seed:
            raise ValueError("Bank identity mismatch")
        _VERIFIED[digest] = (bank, verify_bank(bank))
    bank, primes = _VERIFIED[digest]
    indices = list(combinations(range(BANK_SIZE), 4))[index]
    factors = [(primes[i], 1) for i in indices]
    x = prod(p for p, e in factors)
    assert x % 2 and 10**(height-1) <= x < 10**height
    return dict(height=height, index=index, x=x, factors=factors,
                certificate_refs=[bank["primes"][i]["certificate_sha256"] for i in indices],
                prime_bank_indices=list(indices), bank_sha256=digest,
                expected_partners=40, expected_pairs=780,
                primitive_physical_pairs=504,
                sampling=bank["sampling"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--height", type=int, required=True)
    parser.add_argument("--seed", default="extreme-20260911-v1")
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--seconds", type=float, default=120)
    parser.add_argument("--prime-index", type=int)
    args = parser.parse_args()
    def progress(row):
        print(json.dumps({k:v for k,v in row.items() if k not in ("result",)},sort_keys=True),flush=True)
    if args.prime_index is not None:
        result = build_bank_prime(args.height, args.prime_index, args.seed, args.cache, args.seconds, progress)
        print(json.dumps({k:v for k,v in result.items() if k not in ("certificate", "prime")}))
    else:
        result = ensure_bank(args.height,args.seed,args.cache,args.workers,args.seconds,progress)
        print(json.dumps(dict(status=result["status"],height=args.height,proved=len(result["primes"]),wall_seconds=result["wall_seconds"])))


if __name__ == "__main__": main()
