#!/usr/bin/env python3
"""Exact balanced outside-prime search; isolated from every production job.

For supplied factored odd m and L <= p <= H, searches primitive cuboids
with odd edge m*p, p an odd prime not dividing m. Python integers are used
throughout. The optional canonical gate requires p to be the largest
exponent-one prime of the odd edge. It changes the declared domain.

No third-divisor loop, no norm factorization, and no enumeration of p.
Run --help, or import search(). Resource failures never certify a family.
"""
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import hashlib
import json
import os
import sys
import time


class Incomplete(RuntimeError):
    pass


def prime64(n):
    """Same deterministic uint64 Miller--Rabin domain as the native baseline."""
    if not 0 <= n < 1 << 64:
        raise Incomplete('primality outside certified uint64 domain')
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def layout(factors, max_divisors=10000):
    fs = tuple(sorted((int(p), int(e)) for p, e in factors))
    if not fs or len({p for p, _ in fs}) != len(fs):
        raise ValueError('nonempty distinct factorization required')
    if any(p <= 2 or e < 1 or not prime64(p) for p, e in fs):
        raise ValueError('proved odd primes and positive exponents required')
    if prod(2 * e + 1 for _, e in fs) > max_divisors:
        raise Incomplete('divisor-count budget exceeded')
    m = prod(p ** e for p, e in fs)
    rows = [(1, 0)]
    for bit, (p, e) in enumerate(fs):
        rows = [(a * p ** f, mask | ((1 << bit) if 0 < f < 2 * e else 0))
                for a, mask in rows for f in range(2 * e + 1)]
    rows.sort()
    return fs, m, rows


def known_divisors(n, fs):
    """Factor a known divisor of m^2 by the supplied primes, not a factor oracle."""
    values = [1]
    for p, _ in fs:
        powers = [1]
        while n % p == 0:
            n //= p
            powers.append(powers[-1] * p)
        values = [a * b for a in values for b in powers]
    if n != 1:
        raise ArithmeticError('claimed divisor has unknown prime support')
    return sorted(values)


def quadratic_roots(a, b, c):
    """Exact rational roots, including linear and repeated-root controls."""
    if a == 0:
        if b:
            return (Fraction(-c, b),)
        if c:
            return ()
        raise Incomplete('identically zero polynomial needs a separate family')
    d = b * b - 4 * a * c
    if d < 0:
        return ()
    s = isqrt(d)
    if s * s != d:
        return ()
    return tuple(sorted({Fraction(-b - s, 2 * a), Fraction(-b + s, 2 * a)}))


def square_root(n):
    if n < 0:
        return None
    s = isqrt(n)
    return s if s * s == n else None


def verify_edges(x, y, z):
    """Independent positive primitive reconstruction and four original identities."""
    if min(x, y, z) <= 0:
        return None
    g = gcd(gcd(x, y), z)
    x, y, z = x // g, y // g, z // g
    sums = (x*x + y*y, x*x + z*z, y*y + z*z, x*x + y*y + z*z)
    roots = tuple(square_root(n) for n in sums)
    if any(s is None for s in roots):
        return None
    return {'edges': [x, y, z], 'diagonals_xy_xz_yz_body': list(roots)}


def search(factors, lo=None, hi=None, ratio=2, canonical=False, audit=False,
           max_divisors=10000, max_work=20_000_000, max_seconds=120):
    start = time.perf_counter()
    fs, m, rows = layout(factors, max_divisors)
    M = m * m
    if ratio < 1:
        raise ValueError('ratio must be positive')
    lo = max(3, (m + ratio - 1) // ratio if lo is None else int(lo))
    requested_hi = isqrt(2 * M - 1) if hi is None else int(hi)
    if requested_hi < lo:
        raise ValueError('empty or reversed requested prime interval')
    if canonical:
        lo = max(lo, 1 + max((p for p, e in fs if e == 1), default=1))
    hi = min(requested_hi, isqrt(2 * M - 1))
    if hi >= 1 << 64:
        raise Incomplete('outside-prime interval exceeds certified prime domain')
    counts = Counter()
    audit_rows = {'A_templates': [], 'A_rational_roots': [],
                  'B_ratio_prime_seeds': [], 'D_ratio_prime_seeds': [],
                  'mixed_content_seeds': []} if audit else None
    hits, prime_cache = [], {}
    B = [b for b, _ in rows]
    masks = [mask for _, mask in rows]
    squares = [b*b for b in B]
    constants = [M // b for b in B]
    by_constant = {a: i for i, a in enumerate(constants)}
    middle = {(M // b - b) ** 2: b for b in B if b < m}
    lower2, upper2 = lo * lo, hi * hi

    def visit(key, amount=1):
        counts[key] += amount
        counts['work'] += amount
        if counts['work'] > max_work:
            raise Incomplete('work budget exceeded')
        if counts['work'] % 1024 < amount and time.perf_counter() - start > max_seconds:
            raise Incomplete('time budget exceeded')

    def eligible(p):
        if not lo <= p <= hi or p % 2 == 0 or m % p == 0:
            return False
        if p not in prime_cache:
            visit('primality_tests')
            prime_cache[p] = prime64(p)
        return prime_cache[p]

    def save_hit(p, y, z, w, source):
        if min(y, z, w) <= 0 or len({y, z, w}) != 3:
            raise ArithmeticError('generated degenerate putative hit')
        if y*y + z*z != w*w:
            raise ArithmeticError('same-point partner equation failed')
        if gcd(gcd(m*p,y),z) != 1:
            raise ArithmeticError('structural primitive normalization failed')
        v = verify_edges(m*p, y, z)
        if v is None:
            raise ArithmeticError('root failed original four square identities')
        v.update(m=m, p=p, source=source)
        # Persist before any later budget check or exception can interrupt the job.
        record = dict(v, source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
        with Path(__file__).with_name('VERIFIED_CANDIDATES.jsonl').open('a') as out:
            out.write(json.dumps(record,sort_keys=True)+'\n')
            out.flush()
            os.fsync(out.fileno())
        print('VERIFIED_CANDIDATE '+json.dumps(record,sort_keys=True),file=sys.stderr,flush=True)
        hits.append(v)

    def mixed_join(kind, p, r, s, h):
        # A_i=h*r and A_j=h*s are the SAME actual constant divisors.
        a, b = h*r, h*s
        i, j = by_constant[a], by_constant[b]
        if masks[i] & masks[j]:
            raise ArithmeticError('unitary content failed pair primitivity')
        visit('mixed_content_joins')
        if audit:
            audit_rows['mixed_content_seeds'].append((kind, p, a, b))
        E, F = M*p*p//a-a, M*p*p//b-b  # signed doubled endpoint lengths
        norm = E*E+F*F if kind == 'D' else abs(E*E-F*F)
        if norm % (p*p):
            raise ArithmeticError('forced prime-square divisibility failed')
        K = norm // (p*p)
        label = middle.get(K)
        if label is None:
            return
        k = by_constant[label]
        if masks[k] & (masks[i] | masks[j]):
            return
        if K == 0:
            return
        visit('exact_middle_label_joins')
        G = p * (M//label-label)
        if kind == 'D':
            save_hit(p, abs(E)//2, abs(F)//2, G//2, [kind,a,b,label])
        elif E*E < F*F:
            save_hit(p, abs(E)//2, G//2, abs(F)//2, [kind,a,b,label])
        else:
            save_hit(p, abs(F)//2, G//2, abs(E)//2, [kind,a,b,label])

    alpha_bounds = None
    if lo <= hi:
        # At a root, gamma is strictly between -M^2 and 2M^2.
        # T<=2M, so 2M/T-2M^2/T^2 increases with T; the upper envelope decreases.
        amin = (2*M*lower2-2*M*M)//(lower2*lower2)+1
        amax = (2*M*lower2+M*M-1)//(lower2*lower2)
        alpha_bounds = [amin, amax]
        for i, j in combinations(range(len(B)), 2):
            visit('A_pair_slots')
            if masks[i] & masks[j]:
                continue
            visit('A_compatible_pairs')
            total = squares[i]+squares[j]
            left = bisect_left(squares, total-amax)
            right = bisect_right(squares, total-amin)
            for k in range(left, right):
                visit('A_interval_targets')
                if k in (i, j) or masks[k] & (masks[i] | masks[j]):
                    continue
                a = total-squares[k]
                c = constants[i]**2+constants[j]**2-constants[k]**2
                if audit:
                    audit_rows['A_templates'].append((i,j,k,a,-2*M,c))
                visit('A_quadratics')
                for T in quadratic_roots(a, -2*M, c):
                    if not lower2 <= T <= upper2:
                        continue
                    rn, rd = square_root(T.numerator), square_root(T.denominator)
                    if rn is None or rd is None:
                        continue
                    if audit:
                        audit_rows['A_rational_roots'].append((i,j,k,str(Fraction(rn,rd))))
                    if rd != 1 or not eligible(rn):
                        continue
                    p = rn
                    E = [abs(B[t]*p*p-constants[t])//2 for t in (i,j,k)]
                    save_hit(p,*E,['A',B[i],B[j],B[k]])

        # B: r>p^2, hence the divisor complement d=M/r is SMALL.
        for d in B[:bisect_left(B, (M+lower2-1)//lower2)]:
            if d*lower2 >= M:
                continue
            visit('B_small_complements')
            r = M//d
            for s in known_divisors(d, fs):
                visit('B_ratio_slots')
                if s >= r or gcd(r,s) != 1:
                    continue
                ps = set()
                for norm in ((r-s)//2, (r+s)//2):
                    kmin = max(1, (norm+upper2-1)//upper2)
                    kmax = norm//lower2
                    for k in range(kmin,kmax+1):
                        visit('B_quotients')
                        if norm % k:
                            continue
                        visit('B_integer_square_roots')
                        p = square_root(norm//k)
                        if p is not None and eligible(p):
                            ps.add(p)
                for p in sorted(ps):
                    if audit:
                        audit_rows['B_ratio_prime_seeds'].append((r,s,p))
                    visit('B_prime_seeds')
                    C = d//s
                    for h in known_divisors(C, fs):
                        visit('B_content_slots')
                        if gcd(h,C//h) == 1:
                            mixed_join('B',p,r,s,h)

        # D: p<r<M/p. Even norm quotient is bounded independently of m in a fixed band.
        for r in B[bisect_right(B,lo):bisect_left(B,(M+lo-1)//lo)]:
            if r*lo >= M:
                continue
            visit('D_band_divisors')
            d = M//r
            for s in known_divisors(d, fs):
                visit('D_ratio_slots')
                if s >= r or gcd(r,s) != 1:
                    continue
                norm = (r*r+s*s)//2
                kmin = max(1,(norm+upper2-1)//upper2)
                kmax = norm//lower2
                for k in range(kmin,kmax+1):
                    visit('D_quotients')
                    if norm % k:
                        continue
                    visit('D_integer_square_roots')
                    p = square_root(norm//k)
                    if p is None or not eligible(p) or not p < r or not r*p < M:
                        continue
                    if audit:
                        audit_rows['D_ratio_prime_seeds'].append((r,s,p))
                    visit('D_prime_seeds')
                    C = d//s
                    # ell=C/h < M/(r*p); generate only tiny complements.
                    for ell in range(1,(M-1)//(r*p)+1):
                        visit('D_small_content_slots')
                        if C % ell == 0 and gcd(ell,C//ell) == 1:
                            mixed_join('D',p,r,s,C//ell)

    if time.perf_counter()-start > max_seconds:
        raise Incomplete('time budget exceeded')
    return {'complete': True, 'coverage_type': 'structural_domain',
            'domain': {'m':m,'factors':fs,'p_min':lo,'p_max_requested':requested_hi,
                       'p_max_after_proved_bound':hi,'odd_prime_outside_m':True,
                       'canonical_largest_exponent_one_prime':canonical},
            'divisors':len(B),'alpha_bounds':alpha_bounds,'counts':dict(counts),
            'seconds':time.perf_counter()-start,'hits':hits,'audit':audit_rows,
            'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--factors',required=True,help='comma-separated proved primes and exponents, e.g. 3:2,5:1,7:1')
    ap.add_argument('--lo',type=int)
    ap.add_argument('--hi',type=int)
    ap.add_argument('--ratio',type=int,default=2,help='default lower bound ceil(m/ratio)')
    ap.add_argument('--canonical',action='store_true')
    ap.add_argument('--audit',action='store_true')
    ap.add_argument('--max-divisors',type=int,default=10000)
    ap.add_argument('--max-work',type=int,default=20_000_000)
    ap.add_argument('--max-seconds',type=float,default=120)
    args=vars(ap.parse_args())
    args['factors']=[tuple(map(int,s.split(':'))) for s in args['factors'].split(',')]
    try:
        result=search(**args)
    except (Incomplete,ValueError,ArithmeticError) as exc:
        print(json.dumps({'complete':False,'error':str(exc)}))
        raise SystemExit(2)
    print(json.dumps(result,sort_keys=True))
    if result['hits']:
        raise SystemExit(42)


if __name__ == '__main__':
    main()
