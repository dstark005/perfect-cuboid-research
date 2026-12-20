#!/usr/bin/env python3
"""fiber_leg_yield.py -- how often does a leg of S_x fall on a fiber (m,n) with m <= 100?

For a leg from the divisor pair u*v = x^2 (u<v), the canonical primitive Pythagorean triple is
    d = gcd(u,v),   u = d(m-n)^2,   v = d(m+n)^2,   leg = (v-u)/2 = 2 d m n,  x = d(m^2-n^2).
So m = (sqrt(v/d)+sqrt(u/d))/2 exactly.  A leg whose fiber (m,n) is CERTIFIED ELIMINATED can be
dropped from S_x entirely (the fiber elimination says no perfect cuboid has that (m,n) at all).
This measures the fraction of legs reachable by the project's m<=100 fiber ledger.
"""
import sys, math, random
def factor(x):
    fs={};d=3
    while d*d<=x:
        while x%d==0: fs[d]=fs.get(d,0)+1;x//=d
        d+=2
    if x>1: fs[x]=fs.get(x,0)+1
    return fs
def legs_with_fiber(x):
    fs=factor(x); ps=list(fs.items()); out=[]
    def rec(i,u):
        if i==len(ps):
            v=x*x//u
            if u>=v: return
            d=math.gcd(u,v); su=math.isqrt(u//d); sv=math.isqrt(v//d)
            assert su*su*d==u and sv*sv*d==v, (x,u,v,d)
            m=(sv+su)//2; n=(sv-su)//2
            out.append(((v-u)//2, m, n))
            return
        p,e=ps[i]; pw=1
        for f in range(2*e+1): rec(i+1,u*pw); pw*=p
    rec(0,1); return out
if __name__=="__main__":
    X0=int(float(sys.argv[1])); N=int(sys.argv[2]) if len(sys.argv)>2 else 25
    random.seed(11)
    tot=0; le100=0; hist={}
    for _ in range(N):
        x=random.randrange(X0|1, X0+2*10**9, 2)
        L=legs_with_fiber(x)
        tot+=len(L)
        for (leg,m,n) in L:
            if m<=100: le100+=1; hist[(m,n)]=hist.get((m,n),0)+1
    print(f"legs sampled: {tot}   with fiber m<=100: {le100}  ({100*le100/tot:.4f}%)")
    print("most common small fibers:", sorted(hist.items(), key=lambda kv:-kv[1])[:8])
