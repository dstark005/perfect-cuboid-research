#!/usr/bin/env python3
"""validate_dump.py -- differential validation of the GPU leg enumeration and per-leg residue
computation against exact Python integers.  Any mismatch is a hard failure.

For each test x:  ugsieve --dump x   emits every leg of S_x with its packed residues; Python
recomputes S_x = {(v-u)/2 : uv=x^2, u<v} exactly and compares as SETS (order-independent),
plus every residue field.
"""
import subprocess, sys, os, random
QS=[107,83,79,103,47,71,43,101,109]; MS=[5,7,11]; QB=19; QB2=23
HERE=os.path.dirname(os.path.abspath(__file__))
EXE=os.path.join(HERE,"ugsieve")

def factor(x):
    fs={}; d=3
    while d*d<=x:
        while x%d==0: fs[d]=fs.get(d,0)+1; x//=d
        d+=2
    if x>1: fs[x]=fs.get(x,0)+1
    return fs

def S_all(x):
    fs=factor(x); ps=list(fs.items()); legs=[]
    def rec(i,u):
        if i==len(ps):
            v=x*x//u
            if u<v: legs.append((v-u)//2)
            return
        p,e=ps[i]; pw=1
        for f in range(2*e+1): rec(i+1,u*pw); pw*=p
    rec(0,1); return legs

def check(x, gpu=0):
    r=subprocess.run([EXE,"1","3",str(gpu),"--dump",str(x)],capture_output=True,text=True)
    if r.returncode!=0: return f"x={x}: dump failed rc={r.returncode} {r.stderr.strip()[:200]}"
    legs_gpu={}
    n=None; nq=None
    for line in r.stdout.splitlines():
        f=line.split()
        if f[0]=="DUMP": raw=int(f[2]); n=raw&0xffffff; nq=raw>>24
        elif f[0]=="L":
            lo,hi,pk,bm=int(f[1]),int(f[2]),int(f[3]),int(f[4])
            legs_gpu[(hi<<64)|lo]=(pk,bm>>16,bm&0xffff)
    exp=S_all(x)
    if n!=len(exp): return f"x={x}: leg COUNT mismatch gpu={n} exact={len(exp)}"
    if set(exp)!=set(legs_gpu): 
        miss=set(exp)-set(legs_gpu); extra=set(legs_gpu)-set(exp)
        return f"x={x}: leg SET mismatch missing={len(miss)} extra={len(extra)} e.g.{list(miss)[:2]}{list(extra)[:2]}"
    for leg,(pk,bkt,msk) in legs_gpu.items():
        for i,q in enumerate(QS[:nq]):
            want=(leg%q)**2%q; got=(pk>>(7*i))&127
            if want!=got: return f"x={x} leg={leg}: q={q} sq-residue gpu={got} exact={want}"
        want_b = ((((leg%QB)**2)%QB)<<5) | (((leg%QB2)**2)%QB2)
        if bkt != want_b: return f"x={x} leg={leg}: bucket gpu={bkt} exact={want_b}"
        m=0
        if nq>=5:
            for i,q in enumerate(MS):
                if leg%q==0: m|=1<<i
        for j,pp in enumerate(sorted(factor(x).keys())[:13]):   # primitivity bits, primes ascending
            if leg%pp==0: m|=1<<(3+j)
        if m!=msk: return f"x={x} leg={leg}: mask gpu={msk} exact={m} (nq={nq})"
    return None

if __name__=="__main__":
    gpu=int(sys.argv[1]) if len(sys.argv)>1 else 0
    N=int(sys.argv[2]) if len(sys.argv)>2 else 60
    random.seed(20260901)
    xs=[117,45045,931395465,1412926920405]
    # random x across the production range, plus deliberately composite ones
    xs += [random.randrange(25240000000001,25250000000001,2) for _ in range(N)]
    xs += [3**a*5**b*7*11*13*17*19 for a,b in ((2,1),(1,2),(3,1))]
    xs += [random.randrange(10**6,10**7,2) for _ in range(10)]
    bad=0; tot=0; totlegs=0
    for x in xs:
        if x%2==0: x+=1
        e=check(x,gpu); tot+=1
        if e: print("FAIL:",e); bad+=1
        else: totlegs+=len(S_all(x))
    print(f"\nvalidate_dump: {tot-bad}/{tot} x verified exactly ({totlegs} legs, all residues) -- {'ALL MATCH' if bad==0 else str(bad)+' MISMATCHES'}")
    sys.exit(1 if bad else 0)
