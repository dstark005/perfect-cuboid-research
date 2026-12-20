#!/usr/bin/env python3
"""Proven necessary conditions for a PRIMITIVE PERFECT CUBOID, used to rule out candidates and near-misses.

Only VERIFIED/PROVED results are encoded, each with its source. Irrational constants are rounded in the
SAFE direction (a rule may under-exclude, never over-exclude). No numpy (runs on the Z840 system python).

Edge rules (apply to one edge in its parity role; a primitive perfect cuboid has exactly one odd edge):
  odd edge x:
    R2+Korec  omega(x) >= 3                                  CLAIMS C188/C191 (R2: 3 independent confirmations;
                                                             hostile referee recorded as pending), C319 corollary
    C412      no p || x with x/p <= 3,000,000                CLAIMS C412 VERIFIED certificate (all primes p not dividing x/p)
    C411a     no p^e || x with e >= 2 and p > x/p^e          CLAIMS C411 corollary (a), VERIFIED (referee 3/3)
    C411b     no p || x with p > m and p^2 >= 2 m^2, m=x/p   CLAIMS C411 corollary (b), VERIFIED
    C414      every p^e || x: p^(2e) < 2(1+sqrt2) m^6 and p^(e+1) <= 1.554 x    CLAIMS C414 VERIFIED (3/3)
  even edge x = 2^a * u (u odd):
    ThmE      u has >= 2 distinct odd primes                 CLAIMS C319 VERIFIED (referee: PROOF COMPLETE) + Korec
    E3        x = 2^a m p^e, M = 2^(a-1) m, P = p^e > M: not (e = 1 and 2p^2 >= (M^2+1)^2),
              not (e >= 2 and p^2 > (1+sqrt2) M^2)          CLAIMS C408 VERIFIED (3/3)
Triple congruence rules (edges a, b, c of the candidate):
    exactly one odd edge; both even edges = 0 mod 4; 16 divides an even edge   ledger E1/E4/E8, attempt 0016
    3 divides at least two edges; 9 divides an edge; 5, 11 divide an edge      residue proofs (verify_congruence_rules.py,
                                                                                verify_2adic_9.c: mod 27 for the 9-rule)
    7 and 19 each divide an edge (perfect cuboids only)                        residue proofs, attempt 0015
Family rule:
    no Saunderson brick and no derived brick of one is perfect                 Guy, UPINT D18 (Spohn, Chein, Lagrange)
"""
from fractions import Fraction as Fr
from math import gcd,isqrt
import random

# ---------------- exact factoring for integers up to ~2^128 ----------------
_SMALL=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97]


def is_prime(n):
    if n<2:return False
    for p in _SMALL:
        if n%p==0:return n==p
    d=n-1;s=0
    while d%2==0:d//=2;s+=1
    bases=(2,325,9375,28178,450775,9780504,1795265022) if n<(1<<64) else (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53)
    for a in bases:
        a%=n
        if a==0:continue
        x=pow(a,d,n)
        if x in (1,n-1):continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1:break
        else:return False
    return True


def _rho(n):
    if n%2==0:return 2
    rng=random.Random(n)
    while True:
        y,c,m=rng.randrange(1,n),rng.randrange(1,n),128;g=r=q=1
        while g==1:
            x=y
            for _ in range(r):y=(y*y+c)%n
            k=0
            while k<r and g==1:
                ys=y
                for _ in range(min(m,r-k)):y=(y*y+c)%n;q=q*abs(x-y)%n
                g=gcd(q,n);k+=m
            r*=2
        if g==n:
            g=1
            while g==1:ys=(ys*ys+c)%n;g=gcd(abs(x-ys),n)
        if g!=n:return g


def factorize(n):
    """Exact prime factorization {p: e}."""
    f={}
    for p in _SMALL:
        while n%p==0:f[p]=f.get(p,0)+1;n//=p
    p=101
    while p<2000 and p*p<=n:
        while n%p==0:f[p]=f.get(p,0)+1;n//=p
        p+=2
    stack=[n] if n>1 else []
    while stack:
        m=stack.pop()
        if m==1:continue
        if is_prime(m):f[m]=f.get(m,0)+1;continue
        d=_rho(m);stack+= [d,m//d]
    return f


# ---------------- edge rules ----------------
def odd_edge_excluded(x,f=None):
    f=f or factorize(x)
    if len(f)<3:return 'R2_omega_lt_3'
    for p,e in f.items():
        pe=p**e;m=x//pe
        if e==1 and m<=3_000_000:return 'C412_exp1_prime_cofactor_le_3e6'
        if e>=2 and p>m:return 'C411a_prime_power_above_cofactor'
        if e==1 and p>m and p*p>=2*m*m:return 'C411b_exp1_prime_ge_sqrt2_cofactor'
        if 10000*p**(2*e)>=48285*m**6:return 'C414_prime_power_too_large'          # 2(1+sqrt2)=4.828427... < 4.8285 (safe)
        if 1000*p**(e+1)>1555*x:return 'C414_p_e_plus_1_bound'                      # theorem constant 1.554 < 1.555 (safe)
    return None


def even_edge_excluded(x,f=None):
    f=f or factorize(x)
    a=f.get(2,0)
    odd={p:e for p,e in f.items() if p!=2}
    if len(odd)<2:return 'ThmE_even_edge_lt_2_odd_primes'
    for p,e in odd.items():
        pe=p**e;m=x//(pe*2**a);M=2**(a-1)*m
        if pe>M:
            if e==1 and 2*p*p>=(M*M+1)**2:return 'E3_dominant_prime'
            if e>=2 and 10000*p*p>24143*M*M:return 'E3_dominant_prime_power'           # 1+sqrt2=2.414213... < 2.4143 (safe)
    return None


_EDGE_CACHE={}


def edge_excluded(x,f=None):
    if x in _EDGE_CACHE:return _EDGE_CACHE[x]
    why=odd_edge_excluded(x,f) if x%2 else even_edge_excluded(x,f)
    if len(_EDGE_CACHE)<500000:_EDGE_CACHE[x]=why
    return why


# ---------------- triple congruence rules (squared edges allow an irrational third edge in a near-miss) ----------------
def congruence_excluded(e2):
    """e2: the three squared edges of a would-be perfect cuboid (integers; a perfect cuboid has all three square).
    Divisibility of an edge e by p (prime) <=> p | e^2; 9 | e <=> 81 | e^2; 4 | e <=> 16 | e^2; 16 | e <=> 256 | e^2."""
    odd=[v for v in e2 if v%2]
    if len(odd)!=1:return 'E1_not_exactly_one_odd_edge'
    even=[v for v in e2 if v%2==0]
    if any(v%16 for v in even):return 'E4_even_edge_not_0_mod_4'
    if not any(v%256==0 for v in even):return 'E8_no_edge_divisible_by_16'
    if sum(v%3==0 for v in e2)<2:return 'three_divides_fewer_than_two_edges'
    if not any(v%81==0 for v in e2):return 'nine_divides_no_edge'
    for p in (5,7,11,19):
        if not any(v%p==0 for v in e2):return f'{p}_divides_no_edge'
    return None


# ---------------- Saunderson family ----------------
def _canonical(edges):
    v=tuple(abs(int(a)) for a in edges)
    g=gcd(*v)
    return tuple(sorted(a//g for a in v))


def _rsqrt(v):
    if v<0:return None
    a,b=isqrt(v.numerator),isqrt(v.denominator)
    return Fr(a,b) if a*a==v.numerator and b*b==v.denominator else None


def saunderson(edges):
    """Exact membership in Saunderson's parametric Euler-brick family (from brick_families_frozen.py)."""
    for i,C in enumerate(edges):
        A,B=[edges[j] for j in range(3) if j!=i]
        H=isqrt(A*A+B*B)
        if H*H!=A*A+B*B or C>=2*H:continue
        plus=_rsqrt(1+Fr(C,2*H))
        if plus is None:continue
        minus=_rsqrt(1-Fr(C,2*H))
        if minus is None:continue
        u=(plus+minus)/2;v=(plus-minus)/2
        if not (u>0 and v>0):continue
        if sorted([abs(u*(4*v*v-1)),abs(v*(4*u*u-1))])==sorted([Fr(A,H),Fr(B,H)]):return True
    return False


def family_excluded(kind,sq):
    if kind!='B':return None
    e=tuple(isqrt(v) for v in sq)
    if saunderson(e):return 'saunderson_family'
    if saunderson(_canonical((e[0]*e[1],e[0]*e[2],e[1]*e[2]))):return 'derived_saunderson_family'
    return None


# ---------------- object-level judge ----------------
def excluded(kind,sq):
    """Near-miss object (kind, sorted squared edges; an edge-cuboid 'edge' square may be a non-square or negative).
    Excluded if no perfect cuboid could share its edges: congruence rules on the edge squares, edge rules on
    the integer edges in their parity roles, or a proven-dead family."""
    why=family_excluded(kind,sq)
    if why:return why
    if kind=='I':return None    # imaginary edge: no real completion; only family/edge rules would apply, keep neutral
    why=congruence_excluded([abs(v) for v in sq])
    if why:return why
    for v in sq:
        r=isqrt(v)
        if r*r==v and r>1:
            why=edge_excluded(r)
            if why:return why+(':odd' if r%2 else ':even')
    return None
