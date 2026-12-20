#!/usr/bin/env python3
"""Class-[15] closing-input falsifier scan (C234): for prime q==1 mod 8 in [lo,hi),
test whether sf((q^4+1)/2) < U(q) = (q+8)^4/(32 q^2 (q+4)). Exact for hi <= 3.2e7 with
trial division by primes l==1 mod 8 up to 1e6: if the stripped cofactor is a non-square,
some odd-valuation prime > 1e6 makes d > 1e6 > U(q). Report any falsifier + margin stats."""
import sys
from math import isqrt
from fractions import Fraction as Fr

def small_primes_1mod8(B):
    sv = bytearray([1])*(B+1)
    for i in range(2, isqrt(B)+1):
        if sv[i]: sv[i*i::i] = bytearray(len(sv[i*i::i]))
    return [i for i in range(17, B+1) if sv[i] and i % 8 == 1]

def primes_1mod8(lo, hi):
    B = isqrt(hi)+1
    sv = bytearray([1])*(B+1)
    for i in range(2, isqrt(B)+1):
        if sv[i]: sv[i*i::i] = bytearray(len(sv[i*i::i]))
    base = [i for i in range(2, B+1) if sv[i]]
    seg = 1 << 22; x = max(lo,3)
    while x < hi:
        y = min(x+seg, hi); n = y-x
        a = bytearray([1])*n
        for p in base:
            st = (-x) % p
            if x+st == p: st += p
            a[st::p] = bytearray(len(a[st::p]))
        st = (1 - x) % 8
        for i in range(st, n, 8):
            if a[i]: yield x+i
        x = y

def scan(lo, hi, B=1000000):
    assert hi <= 32*B + 10**6, "exactness bound"
    SP = small_primes_1mod8(B)
    nq = 0; fals = []; minmarg = None
    for q in primes_1mod8(lo, hi):
        nq += 1
        K = (q**4+1)//2
        d = 1; c = K
        for l in SP:
            if l*l > c and c % l: continue
            if c % l == 0:
                e = 0
                while c % l == 0: c //= l; e += 1
                if e & 1: d *= l
        U = Fr((q+8)**4, 32*q*q*(q+4))
        if c > 1:
            rt = isqrt(c)
            if rt*rt != c:
                d_true_min = d * (B+1)  # some prime > B has odd valuation
                if d_true_min < U: fals.append((q,'AMBIG',d,c))
                continue
        # cofactor is 1 or a perfect square: d is exact
        if d < U:
            fals.append((q,'FALSIFIER',d,float(U)))
            print("FALSIFIER", q, d, float(U), flush=True)
        m = Fr(d,1)/U
        if minmarg is None or m < minmarg[0]: minmarg = (m,q,d)
    print(f"C15RANGE {lo} {hi}: {nq} q-primes, {len(fals)} falsifiers/ambig, min d/U = {float(minmarg[0]) if minmarg else 'NA'} at q={minmarg[1] if minmarg else '-'}", flush=True)
    return fals

if __name__ == "__main__":
    scan(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv)>3 else 1000000)
