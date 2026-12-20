#!/usr/bin/env python3
"""pcenum.py -- ENUMERATING search in the loop's (m,n,c,r,s) reformulation.

KEY IDEA (this session).  The loop uses condition (4) as a FILTER applied to solutions of (1).
But (4) is DIRECTLY ENUMERABLE, and (1) is not.  Inverting the order turns an O(A^2) scan of the
(r,s) box into an O(A polylog) enumeration.

PROVED NECESSITY (rederived here, not taken on trust):
  (2) <=> R*Q = N^2  with R = r^2+s^2, Q = A^2+B^2 = c^2 R + 4mnrs
      => sf(R) = sf(Q) = d, so d | gcd(R,Q)
      = gcd(R, c^2 R + 4mnrs) = gcd(R, 4mnrs) = gcd(R,4mn)     [gcd(R,rs)=1 since gcd(r,s)=1]
      => d = sf(R) is a squarefree divisor of 4mn, hence  sf(r^2+s^2) | rad(2mn).
  Also r^2+s^2 with gcd(r,s)=1 has v_2 <= 1 and every odd prime factor = 1 mod 4.
So: R = d*u^2 with d a squarefree divisor of rad(2mn) whose odd primes are 1 mod 4 and v_2(d)<=1.
ENUMERATE (d,u), factor R, list its primitive representations r^2+s^2, then test (1) exactly.
"""
import math, sys, time
from sympy import factorint

def issq(v):
    if v<0: return False
    t=math.isqrt(v); return t*t==v

def spf_sieve(N):
    s=list(range(N+1))
    i=2
    while i*i<=N:
        if s[i]==i:
            for j in range(i*i,N+1,i):
                if s[j]==j: s[j]=i
        i+=1
    return s

def fac_with_spf(v,spf):
    f={}
    while v>1:
        p=spf[v]; e=0
        while v%p==0: v//=p; e+=1
        f[p]=e
    return f

def prim_reps(fac):
    """all (r,s) with r>s>0, gcd(r,s)=1, r^2+s^2 = prod fac, via Gaussian integers.
       Requires v2<=1 and every odd prime == 1 mod 4."""
    if fac.get(2,0)>1: return []
    for p in fac:
        if p!=2 and p%4!=1: return []
    # one Gaussian prime per rational prime, all exponent on ONE side (primitivity)
    gs=[(1,1)] if fac.get(2,0)==1 else [(1,0)]
    reps=[(gs[0][0],gs[0][1])]
    for p,e in fac.items():
        if p==2: continue
        # find a+bi with a^2+b^2=p
        a=None
        for x in range(1,int(math.isqrt(p))+1):
            y2=p-x*x
            if y2>0 and issq(y2): a=(x,math.isqrt(y2)); break
        if a is None: return []
        new=[]
        for (cr,ci) in reps:
            for (pr,pi) in ((a[0],a[1]),(a[0],-a[1])):
                xr,xi=cr,ci
                for _ in range(e):
                    xr,xi = xr*pr-xi*pi, xr*pi+xi*pr
                new.append((xr,xi))
        reps=new
    out=set()
    for (xr,xi) in reps:
        r,s=abs(xr),abs(xi)
        if r<s: r,s=s,r
        if s>0 and r>s and math.gcd(r,s)==1: out.add((r,s))
    return sorted(out)

def sqfree_divisors(rad_primes):
    ds=[1]
    for p in rad_primes:
        ds=ds+[d*p for d in ds]
    return ds

def enumerate_dir(m,n,c,A,spf):
    """all (r,s), r<=A, r>s>0, gcd(r,s)=1, satisfying the PROVED condition sf(r^2+s^2)|rad(2mn)"""
    radp=sorted(set(factorint(2*m*n)))
    allowed=[p for p in radp if p==2 or p%4==1]
    out=[]
    for d in sqfree_divisors(allowed):
        if d%4==0: continue
        umax=math.isqrt((2*A*A)//d) if d<=2*A*A else 0
        for u in range(1,umax+1):
            R=d*u*u
            if R<2: continue
            f=fac_with_spf(u,spf) if u>1 else {}
            fac={}
            for p,e in f.items(): fac[p]=2*e
            for p,e in factorint(d).items(): fac[p]=fac.get(p,0)+e
            for (r,s) in prim_reps(fac):
                if r<=A: out.append((r,s))
    return sorted(set(out))

if __name__=="__main__":
    A=int(sys.argv[1]) if len(sys.argv)>1 else 500
    UMAX=int(sys.argv[2]) if len(sys.argv)>2 else 35
    spf=spf_sieve(int(A*1.4143)+3)
    dirs=[]
    for u in range(2,UMAX+1):
        for v in range(1,u):
            if (u-v)%2==0 or math.gcd(u,v)!=1: continue
            dirs.append((u*u-v*v,2*u*v,u*u+v*v))
    # ---- validation: brute force vs enumeration on the first few directions
    print("== VALIDATION: enumeration vs brute-force scan of the (r,s) box ==")
    for (m,n,c) in dirs[:6]:
        bf=set()
        for r in range(2,min(A,220)+1):
            for s in range(1,r):
                if math.gcd(r,s)!=1: continue
                R=r*r+s*s
                d=1
                for p,e in factorint(R).items():
                    if e%2: d*=p
                from sympy import factorint as fi
                radmn=1
                for p in fi(2*m*n): radmn*=p
                if radmn%d==0: bf.add((r,s))
        en=set(x for x in enumerate_dir(m,n,c,min(A,220),spf))
        print(f"   (m,n,c)={(m,n,c)}: brute {len(bf)}  enum {len(en)}  "
              f"missing {len(bf-en)}  extra {len(en-bf)}  {'OK' if bf==en else 'MISMATCH'}")
    # ---- the payoff
    print(f"\n== REACH: r <= {A}, {len(dirs)} directions ==")
    t0=time.time(); tot=0; hits=[]
    for (m,n,c) in dirs:
        cand=enumerate_dir(m,n,c,A,spf); tot+=len(cand)
        for (r,s) in cand:
            P=r*s*(m*r+n*s)*(n*r+m*s)
            if issq(P):
                R=r*r+s*s; Q=(m*r+n*s)**2+(n*r+m*s)**2
                hits.append((m,n,c,r,s,math.isqrt(P),issq(R*Q)))
    box=len(dirs)*sum(1 for r in range(2,A+1) for s in range(1,r) if math.gcd(r,s)==1) if A<=600 else None
    dt=time.time()-t0
    print(f"   candidates enumerated: {tot}   (full box would be ~{box if box else int(len(dirs)*3*A*A/math.pi**2)})")
    print(f"   reduction factor: {(box if box else int(len(dirs)*3*A*A/math.pi**2))/max(tot,1):.1f}x")
    print(f"   solutions of (1) among them: {len(hits)}   cuboids (R*Q square): {sum(1 for h in hits if h[6])}")
    print(f"   time: {dt:.1f}s")
