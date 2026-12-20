from cuboid_rank_fork import local, qr
from math import gcd,isqrt
from collections import Counter
from pathlib import Path
from time import monotonic
import sys
from functools import lru_cache


def trial(n):
    k=2
    while k*k<=n:
        if n%k==0:
            yield k
            while n%k==0:n//=k
        k=3 if k==2 else k+2
    if n>1:yield n


@lru_cache(None)
def signatures(p,a2,f2):
    squares={i*i%p for i in range(p)}
    sig=set()
    for t in range(2,p-1):
        h2=a2*(1+t*t)**2
        if ((h2+f2*(1-t*t)**2)%p in squares and (h2+f2*4*t*t)%p in squares
                and (f2!=0 or (1+t*t)%p==0)):
            sig.add((t in squares,(1+t)%p in squares,(1-t)%p in squares))
    return sig


def test(a,b,bound):
    f=isqrt(b*b-a*a)
    checks=[]
    for p in range(3,bound+1,2):
        if a%p==0 or any(p%d==0 for d in range(3,isqrt(p)+1,2)):continue
        ss=signatures(p,a*a%p,f*f%p)
        if not ss:return p,[]
        if len(ss)<8:checks.append((p,ss))
    ps=[p for p in trial(a) if p!=2]
    sk=list(local(a,ps,tuple(trial(f))+tuple(trial(b))))
    if not sk:return -1,[]
    for p,ss in checks:
        sk=[v for v in sk if tuple(qr(v[0]*w,p) for w in v[1:4]) in ss]
        if not sk:return -p,[]
    return 0,sk




def big(limit,bound):
    start=monotonic()
    counts=Counter()
    live=[]
    with Path(f"cuboid_rank_fork_faces_{limit}.txt").open("w") as out:
        print("A B F M N P Q j",file=out)
        for r in range(2,isqrt(limit)+1):
            for s in range(1+(r&1),r,2):
                t=r*r+s*s
                if t>limit:break
                if gcd(r,s)!=1:continue
                counts["square denominator even numerator"]+=1
                a=4*r*s*(r*r-s*s)
                if a%70224:continue
                counts["forced divisors"]+=1
                m,n=r*r-s*s,2*r*s
                if any(p%8!=1 for v in (abs(m-n),m+n) for p in trial(v)):continue
                f=abs(m*m-n*n)
                b=t*t
                assert a*a+f*f==b*b and gcd(a,b)==1
                counts["split face"]+=1
                failure,sk=test(a,b,bound)
                if failure>0:continue
                counts["face tests"]+=1
                if failure==-1:continue
                counts["parameter tests"]+=1
                if not sk:continue
                for v in sk:print(a,b,f,*v,file=out)
                live.append((a,b))
                counts["class assignments"]+=len(sk)
    print("root",limit,"bound",limit*limit,"primes through",bound)
    print(dict(counts),"surviving labels",len(live),"seconds",round(monotonic()-start,3))
    print("first ten",sorted(live,key=lambda v:v[1])[:10])


def audit():
    stats=Counter()
    for s in Path("cuboid_rank_fork_1000000.txt").read_text().splitlines()[1:]:
        a,b,*r=map(int,s.split())
        p,sk=test(a,b,500)
        stats[p]+=1
        assert p not in (0,-1) and not sk
    print("faces on 411 prior class survivors",sorted(stats.items()))
    assert sum(stats.values())==411


if __name__=="__main__":
    if len(sys.argv)==1:audit()
    else:big(int(sys.argv[1]),int(sys.argv[2]))
