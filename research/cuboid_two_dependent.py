"""Exact contact tests on independent sets of two-face examples.
Every candidate here deliberately lacks a face. No full cuboid count is inferred.
"""
from fractions import Fraction as Q
from math import gcd, isqrt
from collections import Counter
import cuboid_dependence as ref

def congruent(x, y, d):
    q = Q(x)-y
    return gcd(q.denominator, d)==1 and q.numerator % d == 0

def multiples(s, limit):
    m=ref.cl(s)
    E=ref.curve(m)
    W=ref.point(m,s)
    return [None]+[ref.cosine(m,E.ellmul(W,n)) for n in range(1,limit+1)]

def at_zero(s, vals, d, count):
    assert s.numerator%d == 0 and gcd(s.denominator,d)==1
    for n,v in enumerate(vals[1:],1):
        assert congruent(v/s,n*n,d*d)
        count["formal expansions"] += 1

def run(lim=13, limit=11):
    count = Counter()
    for i in range(2, lim+1):
        for j in range(1,i):
            if (i-j)%2==0 or gcd(i,j)!=1:
                continue
            B,C,U = i*i-j*j,2*i*j,i*i+j*j
            base = [Q(B,U),Q(C,U),Q(2*B*C,U*U)]
            table = [multiples(w, limit) for w in base]
            count['triangles'] += 1
            for x in [0,1,2]:
                at_zero(base[x],table[x],[B,C,2*B*C][x],count)
            t=1/base[2]
            inv= [None]+[
                (1/v if n%2 else -v) for n,v in enumerate(table[2][1:],1)]
            # inv is an evaluation over the algebraic closure.
            # No real point of the original twist at abscissa m/t is required.
            at_zero(t,inv,U*U,count)
            tests = {0:[],1:[]}
            small = {0:[],1:[]}
            for x,v in enumerate(table):
                for a in range(2,limit+1):
                    for b in range(1,a):
                        if gcd(a,b)!=1 or ((a*b)%2==0) != (x==2):
                            continue
                        k=(a*a+b*b)//(1 if x==2 else 2)
                        box=ref.decode(v[a],v[b])
                        D=box[-1]
                        role,profile=ref.profile(box)
                        assert role==x and profile[2:]==(1,B,C,1,1,U)
                        o,l,h=sorted(box[:3],key=ref.val2)
                        edges=[Q(z,D) for z in (o,l,h)]
                        count['two-face controls']+=1
                        if x<2:
                            d=[C,B][x]
                            w=Q(d,U)
                            face=(1-edges[x]**2)/w**2
                            assert congruent(4*face,4*k,d*d)
                            if x==0:
                                assert congruent(face,k,8)
                                if k%8!=1:
                                    count['odd-row nonresidues at 2']+=1
                            tests[x].append((k,4*face))
                            count['unit coefficients']+=1
                        else:
                            odd=a if a%2 else b
                            coeff=(1-edges[x]**2)*(inv[odd]/t)
                            assert congruent(coeff,k,U**4)
                            assert ref.sq(inv[odd]/t)
                            count['high-row fourth powers']+=1
                            if gcd(odd,U)>1:
                                count['nonunit odd multiplier']+=1
                        for y in (0,1):
                            if x==y:
                                continue
                            d=[C,B][y]
                            w=Q(d,U)
                            face=(1-edges[y]**2)/w**2
                            assert congruent(4*face,4*k*k,d*d)
                            small[y].append((k,4*face))
                            count['zero coefficients']+=1
            for y in (0,1):
                d=[C,B][y]
                for k,g in tests[y]:
                    for jx,gx in small[y]:
                        predicted=4*(jx*jx-k) % (d*d) == 0
                        assert predicted==congruent(g,gx,d*d)
                        count['cross-comparisons']+=1
                        if predicted:
                            count['agree locally']+=1
                            if k<=2*jx+1 and jx>=5:
                                assert U<4*jx*jx
    print('Euclid parameter cap',lim,'index cap',limit)
    for label in sorted(count):
        print(label,count[label])
    assert 0<count['agree locally']<count['cross-comparisons']
    assert count['nonunit odd multiplier'] and count['odd-row nonresidues at 2']
    print('all joint face checks passed')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run()
