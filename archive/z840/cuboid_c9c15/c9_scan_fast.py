#!/usr/bin/env python3
"""Fast pure-python class-[9] r-side Wieferich-window scan (see c9_wieferich_scan.py for reference impl).
For prime r==1 mod 8 in [lo,hi): 4 roots of x^4==-1 mod r^2 via QNR construction + Hensel;
candidate q = root representative in (r/sqrt2, r); q prime (det MR) -> exact C219 chain.
Output: one summary line + any SURVIVOR lines."""
import sys
from math import isqrt

def sieve_1mod8(lo, hi):
    # primes == 1 mod 8 in [lo,hi) via segmented sieve (pure python bytearray)
    if lo < 3: lo = 3
    base = []
    B = isqrt(hi) + 1
    sv = bytearray([1])*(B+1)
    for i in range(2, isqrt(B)+1):
        if sv[i]: sv[i*i::i] = bytearray(len(sv[i*i::i]))
    base = [i for i in range(2, B+1) if sv[i]]
    seg = 1 << 22
    x = lo
    while x < hi:
        y = min(x+seg, hi)
        n = y - x
        a = bytearray([1])*n
        for p in base:
            st = (-x) % p
            if x + st == p: st += p
            a[st::p] = bytearray(len(a[st::p]))
        st = (1 - x) % 8
        for i in range(st, n, 8):
            if a[i]:
                yield x+i
        x = y

_MR = (2,3,5,7,11,13,17,19,23,29,31,37)
def is_prime(n):
    if n < 41: return n in (2,3,5,7,11,13,17,19,23,29,31,37)
    d = n-1; s = 0
    while d % 2 == 0: d//=2; s+=1
    for a in _MR:
        x = pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(s-1):
            x = x*x % n
            if x == n-1: break
        else: return False
    return True

def scan(lo, hi):
    nr = cand = 0; hits = []
    for r in sieve_1mod8(lo, hi):
        nr += 1
        r2 = r*r
        # QNR a -> w=a^((r-1)/8) has w^4 = a^((r-1)/2) = -1 mod r
        a = 2
        while pow(a, (r-1)//2, r) != r-1: a += 1
        w = pow(a, (r-1)//8, r)
        lo_w = int(r / 1.4142135623730954) - 2
        for k in (1,3,5,7):
            x0 = pow(w, k, r)
            # Hensel lift to mod r^2
            f = (pow(x0,4,r2)+1) % r2
            x = (x0 - f * pow(4*pow(x0,3,r2), -1, r2)) % r2
            if lo_w <= x <= r:
                # exact window check on q=x: r/sqrt2 < q < r  <=>  q<r and 2q^2>r^2
                q = x
                if q < r and 2*q*q > r2:
                    cand += 1
                    if is_prime(q):
                        num = q**4+1
                        if num % r2 == 0:
                            n = num//r2; d = q*q-n
                            if 0 < 2*d < q*q and (d*d+1) % n == 0:
                                m = (d*d+1)//n
                                if r2 == q*q+d+m:
                                    print("SURVIVOR", (q,r,n,d,m), flush=True)
                                    hits.append((q,r))
    return nr, cand, hits

if __name__ == "__main__":
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    nr, c, h = scan(lo, hi)
    print(f"C9RANGE {lo} {hi}: {nr} r-primes, {c} candidates, {len(h)} survivors", flush=True)
