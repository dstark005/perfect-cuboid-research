"""Construct all elliptic quotients of the product of four distinct forms.
Represent isomorphic curves by a sorted, translated and square-primitive root triple.
"""
from itertools import combinations
from math import gcd,isqrt,prod
from collections import defaultdict,Counter
from pathlib import Path
from functools import cache
import sys
from sympy import factorint


@cache
def core(n):
    return prod(int(p) for p,e in factorint(n).items() if e%2)


def forms(A,B):
    return ((1,0),(0,1),(1,1),(1,-1),(A,-B),(B,A),(A+B,A-B),(A-B,-B-A))


def det(u,v):
    return u[0]*v[1]-u[1]*v[0]


def rowdata(A,B):
    f=forms(A,B)
    d=[[det(u,v) for v in f] for u in f]
    return [(i,j,k,l,-d[k][j]*d[i][l],-d[l][j]*d[i][k])
            for i,j,k,l in combinations(range(8),4)]


def squareclass_product(vals):
    # The input class representatives need not be reduced at 2.
    n=1
    for v in vals:
        if v%4==0:v//=4
        g=gcd(n,v)
        n=n//g*(v//g)
    return n


def normroots(r,s,sc):
    lo,mid,hi=sorted((0,r,s))
    a,b=mid-lo,hi-lo
    # gcd of the untwisted root differences can itself contain square factors
    g=gcd(a,b)
    a//=g;b//=g
    g=core(g)
    t=gcd(sc,g)
    C=sc//t*(g//t)
    if C<0:return (b-a)*(-C),b*(-C)
    return a*C,b*C


def curves(A,B,cs,info=None):
    data={}
    if info is None:info=rowdata(A,B)
    for i,j,k,l,r,s in info:
        C=squareclass_product((cs[i],cs[j],cs[k],cs[l]))
        p,q=normroots(r,s,C)
        assert 0<p<q
        data.setdefault((p,q),[]).append((i,j,k,l))
    return data


def rows(path='cuboid_mixed_allocations.txt'):
    for line in Path(path).read_text().splitlines():
        a,b,*cs=map(int,line.split())
        yield a,b,tuple(cs)


def main(n):
    allcurves=Counter();mult=Counter()
    for idx,(a,b,c) in enumerate(rows()):
        if idx>=n:break
        d=curves(a,b,c)
        mult[len(d)]+=1
        allcurves.update(d.keys())
    print("unique curves",len(allcurves),"per label",mult,"samples",allcurves.most_common(5))


if __name__=='__main__':main(int(sys.argv[1]))
