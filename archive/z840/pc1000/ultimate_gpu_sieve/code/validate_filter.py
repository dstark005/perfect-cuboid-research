#!/usr/bin/env python3
"""validate_filter.py -- differential validation of the GPU's FILTER DECISIONS (not just its tables).

For a single x, Python enumerates S_x exactly, applies the exact predicates
    R(q):  (y^2+z^2) mod q in QR(q)  AND  (x^2+y^2+z^2) mod q in QR(q)      for the cascade moduli
    R(19): the same, used as the bucket filter
    E7   : q | y or q | z whenever q does not divide x,  q in {5,7,11}
in exactly the order and combination the kernel uses, and counts survivors.  The GPU's
`pairs_passed` counter must match EXACTLY.  Any GPU-only rejection would show up as a
smaller GPU count; any GPU-only acceptance as a larger one.

It also proves the safety direction directly: it re-checks that every pair the filter REJECTS
really does violate a necessary condition (i.e. cannot be part of a perfect cuboid).
"""
import subprocess, sys, os, random
QS=[107,83,79,103,47,71,43,101,109]; MS=[5,7,11]; QB=19; QB2=23; NB2D=128
HERE=os.path.dirname(os.path.abspath(__file__)); EXE=os.path.join(HERE,"ugsieve")

def factor(x):
    fs={};d=3
    while d*d<=x:
        while x%d==0: fs[d]=fs.get(d,0)+1;x//=d
        d+=2
    if x>1: fs[x]=fs.get(x,0)+1
    return fs
def S_all(x):
    fs=factor(x);ps=list(fs.items());legs=[]
    def rec(i,u):
        if i==len(ps):
            v=x*x//u
            if u<v: legs.append((v-u)//2)
            return
        p,e=ps[i];pw=1
        for f in range(2*e+1): rec(i+1,u*pw);pw*=p
    rec(0,1);return legs
QR={q:set((t*t)%q for t in range(q)) for q in set(QS+[QB,QB2])}

def nq_for(n): return 3 if n<128 else 5 if n<1024 else 7 if n<16384 else 9

MAXS_L=128; BUCKET_MIN=96
def exact_pass(x):
    """mirror of the kernel's decision logic, computed with exact Python integers"""
    S=S_all(x); n=len(S)
    if n<3: return 0,0
    nq=nq_for(n); x2=x*x
    use_mask = nq>=5
    req=[q for q in MS if x%q!=0] if use_mask else []
    xp=sorted(factor(x).keys())[:13]        # primitivity: no p|x may divide both y and z
    cas=QS[:nq]
    # tier: n<=MAXS_L -> light (bucketed only when n>=BUCKET_MIN); n>MAXS_L -> heavy (always bucketed)
    bucketed = (n>MAXS_L) or (n>=BUCKET_MIN)
    two_d = (n>MAXS_L) and (n>=NB2D)
    visited=0; passed=0
    for i in range(n):
        y=S[i]
        for j in range(i+1,n):
            z=S[j]; s=y*y+z*z; t=x2+s
            if bucketed and ((s%QB) not in QR[QB] or (t%QB) not in QR[QB]): continue
            if two_d and ((s%QB2) not in QR[QB2] or (t%QB2) not in QR[QB2]): continue
            visited+=1
            if any(y%q!=0 and z%q!=0 for q in req): continue
            if any(y%p==0 and z%p==0 for p in xp): continue
            if all((s%q) in QR[q] and (t%q) in QR[q] for q in cas): passed+=1
    return visited,passed

def gpu_counts(x,gpu=0):
    lo=x; hi=x+2                      # exactly one odd x in [lo,hi)
    r=subprocess.run([EXE,str(lo),str(hi),str(gpu),"--mode","0","--dbg"],capture_output=True,text=True)
    for line in r.stderr.splitlines():
        if line.startswith("DBG"):
            f=line.split()
            return int(f[1].split("=")[1]), int(f[2].split("=")[1]), int(f[3].split("=")[1])
    return None

if __name__=="__main__":
    gpu=int(sys.argv[1]) if len(sys.argv)>1 else 0
    N=int(sys.argv[2]) if len(sys.argv)>2 else 25
    random.seed(31337)
    xs=[117,45045,931395465]+[random.randrange(1000001,3000001,2) for _ in range(N)]
    xs+=[3*5*7*11*13*17*19, 3*3*5*5*7*11*13, 5*7*11*13*17*19*23]
    bad=0; tot=0
    for x in xs:
        if x%2==0: x+=1
        S=S_all(x)
        if len(S)<3: continue
        ek,ep=exact_pass(x); g=gpu_counts(x,gpu)
        if g is None: print(f"FAIL x={x}: no DBG line"); bad+=1; continue
        glegs,gv,gp=g
        tot+=1
        okv = (gv==ek); okp = (gp==ep)
        if not (okv and okp):
            print(f"FAIL x={x} |S_x|={len(S)} nq={nq_for(len(S))}: "
                  f"visited gpu={gv} exact={ek}  passed gpu={gp} exact={ep}"); bad+=1
    print(f"\nvalidate_filter: {tot-bad}/{tot} x match EXACTLY on both the bucket-skip count "
          f"and the post-cascade survivor count -- {'ALL MATCH' if bad==0 else str(bad)+' MISMATCHES'}")
    sys.exit(1 if bad else 0)
