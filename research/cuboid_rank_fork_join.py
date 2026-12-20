"""Evaluate the new rank constraints only on compatible prior labels.
No new rank computations. No face or body equation used to count survivors.
"""
from collections import Counter,defaultdict
from itertools import combinations,product
from math import gcd
from pathlib import Path
from cuboid_twin_join import check,divisors,prime_powers,square


def vp(v,p):
    e=0
    while v%p==0:
        e+=1
        v//=p
    return e


def project(v,i,stage):
    x,y,z,D=v[i],v[(i+1)%3],v[(i+2)%3],v[3]
    b,c=gcd(x*D,y),gcd(x*D,z)
    if (x&-x)>max(y&-y,z&-z):
        if y%2==0:b*=2
        else:c*=2
    ker={m for m,t in enumerate((1,x*D,b,x*D*b,c,x*D*c,b*c,x*D*b*c)) if m and square(t)}
    def add(v):
        return {m for m in ker if (m&v).bit_count()%2==0}
    if x%2 and stage>=1:ker=add(3 if (y&-y)>(z&-z) else 5)
    for p,_ in prime_powers(x*D):
        X,Y,Z,A=[vp(t,p) for t in (x,y,z,D)]
        if X and A:
            if X!=A and stage>=2:ker=add(1)
            continue
        if Y and Z:continue
        a=X+A
        d,t=(Y,2) if Y else (Z,4)
        if not d:ker=add(1)
        elif d>=a:ker=add(1|t)
        elif p>2 and stage>=3:
            ker=add(1 if (d&-d)>(a&-a) else (t if (d&-d)<(a&-a) else 1|t))
    return not ker


def main():
    data=defaultdict(list)
    for line in Path("cuboid_twin_ranks_100000.txt").read_text().splitlines()[1:]:
        a,b,_,u,_,v,_,w=map(int,line.split())
        if min(u,v)>=2 and w>=1:data[b].append((a,u))
    count=Counter()
    for i,j in combinations(sorted(data),2):
        g=gcd(i,j)
        a,b=j//g,i//g
        if b==1 or g==1:continue
        D=i*a
        for c in divisors(g):
            if c<=1 or c>=b or gcd(c,a*b)!=1 or D//c not in data:continue
            for (X,U),(Y,V),(Z,W) in product(data[i],data[j],data[D//c]):
                count["compatible"]+=1
                legs=a*X,b*Y,c*Z
                caps=U,V,W
                if max(caps)<3:count["below three"]+=1
                if check(legs,D,(a,b,c),caps)!=7:continue
                count["previous"]+=1
                v=(*legs,D)
                assert not any(caps[q]<3 and project(v,q,0) for q in range(3))
                for stage,key in enumerate(("odd 2-adic","unequal shared","partial odd"),1):
                    if any(caps[q]<3 and project(v,q,stage) for q in range(3)):break
                    count[key]+=1
                else:
                    if max(caps)>=3:count["rank-three requirement"]+=1
    print(dict(count))
    assert count["compatible"]==4570 and count["previous"]==38


if __name__=="__main__":main()
