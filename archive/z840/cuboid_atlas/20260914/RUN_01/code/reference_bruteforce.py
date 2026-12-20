#!/usr/bin/env python3
"""Independent reference for atlas.c on small x: no divisor logic, no residue filters.

P_x is found by scanning every y <= (x^2-1)/2 (x^2+y^2 = (y+k)^2 forces
y <= (x^2-1)/2); every unordered pair is tested with exact math.isqrt.
Compares the complete primitive hit set and per-x pair/partner counts.
"""
import csv,json,sys
from math import gcd,isqrt
try:
    import numpy as np
except ImportError:
    np=None


def partners(x):
    if np is None:
        return [y for y in range(1,(x*x-1)//2+1) if isqrt(x*x+y*y)**2==x*x+y*y]
    ys=np.arange(1,(x*x-1)//2+1,dtype=np.int64)
    v=x*x+ys*ys
    r=np.floor(np.sqrt(v.astype(np.float64))).astype(np.int64)
    cand=ys[(r*r==v)|((r+1)*(r+1)==v)|((r-1)*(r-1)==v)]
    out=[int(y) for y in cand if isqrt(x*x+int(y)*int(y))**2==x*x+int(y)*int(y)]
    return sorted(out)


def done_xshift(prefix):return json.load(open(prefix+'.done.json'))['x_shift']>0


def sq(n):return n>=0 and isqrt(n)**2==n


def main(xlo,xhi,prefix):
    hits=set();xsum={}
    for x in range(xlo,xhi):
        P=partners(x);h=[0,0,0,0];nn=[0,0,0,0]
        for i,y in enumerate(P):
            for z in P[i+1:]:
                t=[sq(y*y+z*z),sq(x*x+y*y+z*z),sq(x*x+z*z-y*y),x*x+y*y!=z*z and sq(abs(x*x+y*y-z*z))]
                prim=gcd(gcd(x,y),z)==1
                if t[0] and t[1]:hits.add(('P',x,y,z))
                if t[2] and sq(z*z-y*y):hits.add(('P',x,y,z))
                for k,c in enumerate('BFEI'):
                    if t[k]:
                        if prim:hits.add((c,x,y,z));h[k]+=1
                        else:nn[k]+=1
        if len(P)>=2:xsum[x]=(len(P),h,nn)
    got=set()
    with open(prefix+'.hits.csv') as f:
        for r in csv.DictReader(f):got.add((r['type'],int(r['x']),int(r['y']),int(r['z'])))
    gx={}
    with open(prefix+'.xsum.csv') as f:
        for r in csv.DictReader(f):
            gx[int(r['x'])]=(int(r['np']),[int(r[f'h{k}']) for k in range(1,5)],[int(r[f'n{k}']) for k in range(1,5)])
    if done_xshift(prefix):xsum={k:v for k,v in xsum.items() if k in gx or any(v[1])}
    neg_ok=None
    done=json.load(open(prefix+'.done.json'))
    if done['sample_shift']==0 and done['x_shift']==0:
        ref={}
        for x in range(xlo,xhi):
            P=partners(x)
            for i,y in enumerate(P):
                for z in P[i+1:]:
                    v4=x*x+y*y-z*z
                    ref[(x,y,z)]=tuple(v-isqrt(v)**2 for v in (y*y+z*z,x*x+y*y+z*z,x*x+z*z-y*y))+(abs(v4)-isqrt(abs(v4))**2,)
        seen={}
        with open(prefix+'.neg.csv') as f:
            for row in csv.DictReader(f):
                seen[(int(row['x']),int(row['y']),int(row['z']))]=tuple(int(row[f'g{k}']) for k in range(1,5))
        neg_ok=(seen==ref)
    ok=(got==hits and gx==xsum and neg_ok is not False)
    print({'range':[xlo,xhi],'reference_hits':len(hits),'atlas_hits':len(got),
           'missing':sorted(hits-got)[:10],'extra':sorted(got-hits)[:10],
           'xsum_equal':gx==xsum,'all_pairs_gaps_equal':neg_ok,'by_type':{c:sum(1 for h in hits if h[0]==c) for c in 'BFEIP'},'PASS':ok})
    return 0 if ok else 1


if __name__=='__main__':sys.exit(main(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]))
