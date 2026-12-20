#!/usr/bin/env python3
"""validate_fiber.py -- differential validation of fibersieve.

For a box of (a,b) and a set of fibers, Python enumerates every coprime opposite-parity pair with
b < a <= A, b <= B and computes P*(a,b), Q*(a,b) EXACTLY.  Then it runs the GPU sieve on the same
box.  The requirement is  {exact solutions}  SUBSET OF  {GPU survivors}: the sieve may keep extra
pairs (it is only a necessary-condition filter) but must never DROP a real one.
"""
import math, subprocess, sys, os, itertools
HERE=os.path.dirname(os.path.abspath(__file__))
def issq(v):
    if v<0: return False
    r=math.isqrt(v); return r*r==v
def Pstar(a,b,U,V): return V*V*b**4 + (4*U*U-2*V*V)*a*a*b*b + V*V*a**4
def Qstar(a,b,U,V,W): return W*W*b**4 + 2*(U*U-V*V)*a*a*b*b + W*W*a**4

def run(fibers, A, B, brick, npr, gpu=0):
    ff=os.path.join("/tmp/claude-1000/-home-researcher/e5d76aa7-60ed-422a-a8cc-5854b44852cf/scratchpad","vf.txt")
    open(ff,"w").write("\n".join(f"{m} {n}" for m,n in fibers)+"\n")
    cmd=[os.path.join(HERE,"fibersieve"),ff,str(A),str(B),str(gpu),"--np",str(npr)]
    if brick: cmd.append("--brick")
    r=subprocess.run(cmd,capture_output=True,text=True)
    out=set()
    for l in r.stdout.splitlines():
        f=l.split()
        if f and f[0]=="S": out.add((int(f[1]),int(f[2]),int(f[3]),int(f[4])))
    return out, r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ""

if __name__=="__main__":
    A=int(sys.argv[1]) if len(sys.argv)>1 else 300
    B=int(sys.argv[2]) if len(sys.argv)>2 else 120
    gpu=int(sys.argv[3]) if len(sys.argv)>3 else 0
    fibers=[(8,5),(5,2),(11,2),(23,22),(35,22),(100,7),(4,3),(9,2)]
    for brick in (True,False):
        exact=set()
        for (m,n) in fibers:
            U,V,W=m*m-n*n,2*m*n,m*m+n*n
            for b in range(1,B+1):
                for a in range(b+1,A+1):
                    if (a-b)%2==0 or math.gcd(a,b)!=1: continue
                    if not issq(Pstar(a,b,U,V)): continue
                    if brick or issq(Qstar(a,b,U,V,W)): exact.add((m,n,a,b))
        surv,stat=run(fibers,A,B,brick,40,gpu)
        missing=exact-surv
        tag="BRICK (P* only)" if brick else "FULL (P* and Q*)"
        print(f"{tag:22s}: exact solutions {len(exact):4d}   GPU survivors {len(surv):6d}   "
              f"MISSING {len(missing)}  {'OK' if not missing else 'FAIL '+str(sorted(missing)[:5])}")
        if brick and exact:
            print(f"   exact brick solutions found: {sorted(exact)[:6]}")
