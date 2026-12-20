"""Joint denominator enumeration. Count compatible triples without constructing all triples."""
from collections import defaultdict
from itertools import combinations
from math import comb, gcd, isqrt, lcm
from pathlib import Path
import sys
from time import monotonic


def compatible(rows,limit):
    # D=k*a*b*c, a>b>c>1 the three pairwise coprime row scales.
    # Rows with scale one are handled separately in cuboid_joint_ranks.py.
    by_b = defaultdict(list)
    for A,B in rows:
        by_b[B].append(A)
    hits=[]
    count=patterns=face=0
    # Enumerate the smallest denominator k*b*c by factorization.
    for t in list(by_b):
        for c in range(2,isqrt(t)+1):
            if t%c:
                continue
            u=t//c
            # b is a divisor of u strictly larger than c.
            for small in range(1,isqrt(u)+1):
                if u%small:
                    continue
                for b in {small,u//small}:
                    if b<=c or gcd(b,c)!=1:
                        continue
                    k=u//b
                    for a in range(b+1,limit//(k*b)+1):
                        B2,B3=k*a*c,k*a*b
                        if B2 not in by_b or B3 not in by_b or gcd(a,b*c)!=1:
                            continue
                        D=k*a*b*c
                        patterns+=1
                        for X in by_b[t]:
                            for Y in by_b[B2]:
                                s=(a*X)**2+(b*Y)**2
                                for Z in by_b[B3]:
                                    count+=1
                                    if isqrt(s)**2==s:
                                        face+=1
                                    if s+(c*Z)**2==D*D:
                                        hits.append((a*X,b*Y,c*Z,D))
    return patterns,count,face,hits


def brute(rows):
    count=face=0
    hits=[]
    for (x,a),(y,b),(z,c) in combinations(sorted(rows,key=lambda t:t[1]),3):
        D=lcm(a,b)
        if D<=c or D!=lcm(a,c) or D!=lcm(b,c):
            continue
        count+=1
        X,Y,Z=x*(D//a),y*(D//b),z*(D//c)
        if isqrt(X*X+Y*Y)**2==X*X+Y*Y:
            face+=1
        if X*X+Y*Y+Z*Z==D*D:
            hits.append((X,Y,Z,D))
    return count,face,sorted(hits)


def main(path):
    t=monotonic()
    data=[tuple(map(int,line.split())) for line in Path(path).read_text().splitlines()[1:]]
    assert len(data)==len({r[:2] for r in data})
    assert all(gcd(A,B)==1 and isqrt(B*B-A*A)**2==B*B-A*A for A,B,*_ in data)
    # These are rational unit vectors, not boxes. The positive control
    # deliberately removes complementary faces from the input requirements.
    control=[(7,65),(84,85),(24,221)]
    assert compatible(control,221)==(1,1,0,[(119,1092,120,1105)])
    assert brute(control)==(1,0,[(119,1092,120,1105)])
    print("non-box positive control",compatible(control,221))
    for limit in (625,10000,100000):
        if limit>data[-1][1]+100:
            continue
        rows=[r[:2] for r in data if r[1]<=limit]
        passed=[r[:2] for r in data if r[1]<=limit and r[3]>=2 and r[5]>=1]
        for tag,L in [('all',rows),('rank',passed)]:
            start=monotonic()
            patterns,n,f,hits=compatible(L,limit)
            print(limit,tag,"labels",len(L),"triples",comb(len(L),3),"denominator patterns",patterns,
                  "compatible",n,"first face",f,"body",len(hits),"seconds",round(monotonic()-start,5))
            if limit==625:
                assert brute(L)==(n,f,sorted(hits))
            if hits:
                print("witnesses",hits)
                raise RuntimeError("inspect reconstructed lengths")
    print("elapsed including controls",round(monotonic()-t,3))


if __name__=="__main__":
    main(sys.argv[1])
