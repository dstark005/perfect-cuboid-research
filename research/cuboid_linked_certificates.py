"""Exact Gaussian resultant controls plus an audit on the saved rank table.

The small modular examples test implications between local equations.
They do not purport to be global points. No new ranks are computed.
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import gcd
from pathlib import Path

from sympy import I, Poly, ZZ_I, primerange, sqrt_mod, symbols

from cuboid_twin_join import check, divisors
from cuboid_rank_fork_join import project

T = symbols("T")
P = lambda expr: Poly(expr, T, domain=ZZ_I)


def norm(z):
    a, b = z.as_real_imag()
    return int(a*a+b*b)


def cleared(terms, sign):
    left, right = P(1), P(1)
    for num, den, e in terms:
        if e < 0:
            num, den, e = den, num, -e
        left *= num**(3*e)
        right *= den**(3*e)
    h = left - right*sign
    assert not h.is_zero
    for root in [0, 1, -1, I, -I]:
        while h.eval(root) == 0:
            h = h.exquo(P(T-root))
    return h


def certificate(coeff):
    a, b, c, e, f, g = coeff
    assert a*e*f+b*c*g
    u, v, w = [(-P(T-s)**2, P(T+s)**2) for s in [I, 1]] + [(-P(1), P(T)**2)]
    p = cleared([(*v,a), (*w,b)], -1)
    q = cleared([(*u,c), (*w,e)], -1)
    r = cleared([(*u,f), (*v,g)], 1)
    if p.degree() == 0:
        return norm(p.LC()), 0
    for k in range(p.degree()+1):
        h = q+r*k
        if not h.is_zero and (z := norm(p.resultant(h))):
            return z, k
    raise AssertionError("unexpected common zero")


def solve(p, r, s, sign):
    for a,b in product([1,-1,3,-3,5,-5], [0,2,-2,4,-4,6,-6]):
        if pow(r,3*a,p)*pow(s,3*b,p)%p == sign%p:
            return a,b


def unshared():
    count = Counter()
    pair_count = Counter()
    for p in primerange(5,500):
        if p%4!=1:
            continue
        i = int(sqrt_mod(-1,p))
        for t in range(2,p):
            if (t*t-1)*(t*t+1)%p == 0:
                continue
            def ratio(s):
                return -pow((t-s)*pow(t+s,-1,p),2,p)%p
            u,v,w = ratio(i),ratio(1),-pow(t,-2,p)%p
            row1,row2 = solve(p,v,w,-1),solve(p,u,w,-1)
            if row1 and row2 and not pair_count[p]:
                a,b = row1
                c,e = row2
                one = cleared([((-P(T-1)**2),P(T+1)**2,a),(-P(1),P(T)**2,b)],-1)
                two = cleared([((-P(T-I)**2),P(T+I)**2,c),(-P(1),P(T)**2,e)],-1)
                z = norm(one.resultant(two))
                assert z and z%p==0
                pair_count[p]=1
            row3 = solve(p,u,v,1) or (solve(p,v,u,1) or ())[::-1]
            if not row1 or not row2 or not row3:
                continue
            args = row1+row2+row3
            a,b,c,e,f,g = args
            delta = a*e*f+b*c*g
            assert p%8 == 1 and delta and delta%2 == 0 and pow(w,3*delta,p)==p-1
            z,k = certificate(args)
            assert z and z%p==0
            assert z.bit_length() <= 7500*max(map(abs,args))**2
            count["checked"] += 1
            count["zero entry"] += 0 in args
            count["needed third polynomial"] += k>0
            if p in (41,73):
                print("unshared",p,t,args,"delta",delta,"linear coefficient",k,"norm bits",z.bit_length())
            break
    print("unshared resultant controls",dict(count))
    print("two-row resultants with a local root, one per prime",len(pair_count),
          "including primes 5 mod 8",sum(p%8==5 for p in pair_count))
    assert count["checked"] >= 10 and count["zero entry"]


def shared():
    count=Counter()
    for p in primerange(5,150):
        if p%4!=1:
            continue
        i = int(sqrt_mod(-1,p))
        for t in range(2,p):
            if pow(t,33,p)!=1 and not any(pow(t,3*j,p)==1 for j in (1,3,5,7,9)):
                continue
            roots = sqrt_mod((t+1)**2*pow(4*t,-1,p)%p,p,all_roots=True)
            if not roots:
                continue
            q = int(roots[0])
            n = next(j for j in (1,3,5,7,9,11) if pow(t,3*j,p)==1)
            h = P(sum(T**j for j in range(3*n)))
            # A nonzero m,r both odd in row one. The second may drop Y.
            for N in (0,2*n,n):
                m,r = 1,3
                S = 1
                M = (-(m+r*q)*N*pow(i*n,-1,p)-S*q)%p
                if M%2==0:
                    M+=p
                A,B = m*N+I*M*n,r*N+I*S*n
                z=norm(h.resultant(P(B**2*(T+1)**2-4*A**2*T)))
                assert z and z%p==0
                count["checked"]+=1
                count["zero coefficient"]+=N==0
                count["nonreal quotient"]+=m*S!=M*r and N!=0
    print("shared resultant controls",dict(count))
    assert count["zero coefficient"] and count["nonreal quotient"]


def table():
    data=defaultdict(list)
    for line in Path("cuboid_twin_ranks_100000.txt").read_text().splitlines()[1:]:
        a,b,_,u,_,v,_,w=map(int,line.split())
        if min(u,v)>=2 and w>=1:
            data[b].append((a,u))
    count=Counter()
    print("prior individual labels by first rank upper bound",sorted(Counter(
        u for rows in data.values() for a,u in rows).items()))
    for i,j in combinations(sorted(data),2):
        g=gcd(i,j)
        a,b=j//g,i//g
        if b==1 or g==1:
            continue
        D=i*a
        for c in divisors(g):
            if c<=1 or c>=b or gcd(c,a*b)!=1 or D//c not in data:
                continue
            for (X,U),(Y,V),(Z,W) in product(data[i],data[j],data[D//c]):
                count["input"]+=1
                legs=(a*X,b*Y,c*Z)
                caps=(U,V,W)
                bad=any(cap<3 and gcd(scale,num*den)>1 for scale,num,den,cap in
                        ((a,X,i,U),(b,Y,j,V),(c,Z,D//c,W)))
                count["unequal test alone"]+=bad
                if check(legs,D,(a,b,c),caps)!=7:
                    continue
                if any(caps[q]<3 and project((*legs,D),q,3) for q in range(3)):
                    continue
                count["previous survivors"]+=1
                count["new eliminations"]+=bad
                count["still open before body"]+=not bad
    print("saved three-nonunit-scale join",dict(count))
    assert count["input"]==4570 and count["previous survivors"]==38


if __name__=="__main__":
    unshared()
    shared()
    table()
