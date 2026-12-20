"""Exact witnesses and adversarial checks for the seven-cover argument.
No scan of cuboids, previous ratio intervals or generators is performed.
"""
from collections import Counter,defaultdict
from math import gcd,isqrt,prod
from fractions import Fraction as Q
from itertools import combinations,product
from pathlib import Path
from sympy import factorint,integer_nthroot

def sf(n):
    assert n>0
    return prod(p for p,e in factorint(n).items() if e%2)

def controls():
    stats=Counter()
    for line in Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]:
        x,y,z,D=map(abs,map(int,line.split()[:4]))
        g,k=isqrt(D*D-y*y),isqrt(D*D-z*z)
        assert g*g==x*x+z*z and k*k==x*x+y*y
        m=sf(g*k+y*z)
        for flip in (0,1):
            if flip:y,z,g,k=z,y,k,g
            s,t=Q(D+k,x+g).as_integer_ratio()
            p,q=Q(D-k,x+g).as_integer_ratio()
            assert s>t>0 and q>p>0
            l=Q(D+k,s*q)
            assert l.denominator==1 and l in (1,2)
            assert (D-k,x+g,g-x)==(l*t*p,l*t*q,l*s*p)
            norms=(s*s+t*t,p*p+q*q)
            assert l*l*prod(norms)==4*(D*D+x*x) and min(norms)<=3*D
            assert sf(s*t*(s*s-t*t))==sf(p*q*(q*q-p*p))==m
            stats['orders']+=1
            stats['smaller first']+=int(norms[0]<=norms[1])
            stats['smaller second']+=int(norms[0]>norms[1])
            stats['lambda two']+=int(l==2)
            # Verify the shared point with the two available faces.
            a=Q(x*D,g*k+y*z)
            N=sf(2*x*y*z*D)
            X=-N*a
            h=X**3-N*N*X
            assert h>0 and isqrt(h.numerator)**2==h.numerator and isqrt(h.denominator)**2==h.denominator
            assert 1/a-a==Q(2*y*z,x*D)
            stats['shared points']+=1
            c,v=Q(g*k+y*z,D*D),Q(g*k-y*z,D*D)
            e=[Q(t*t,D*D) for t in (x,y,z)]
            assert e[0]==c*v
            for root in e[1:]:
                assert root**2-(1-c*v)*root+(c-v)**2/4==0
            for t in e:
                i,j,l=e.index(t),(e.index(t)+1)%3,(e.index(t)+2)%3
                assert (1-e[j])*(1-e[l])==e[i]+prod(e)/e[i]
                stats['projected identities']+=1
            assert e[0]+prod(e)/e[0]==Q(g*k,D*D)**2
            assert c==Q(g*k,D*D)+Q(y*z,D*D)
    print('two-face checks',dict(stats))

def local():
    count=0
    for a,b,c,d in product(range(10),repeat=4):
        if sum(n>0 for n in [a,b,c,d])>2:continue
        for i,j,k in product(range(2),repeat=3):
            if i and not (a+d and b+c):continue
            if j and not (b+d and a+c):continue
            if k and not (c+d and a+b):continue
            assert i+j+k+(a+b+c+d)%2<=a+b+c+d
            count+=1
    print('admissible odd-prime valuation patterns',count)

def count_checks(M=900):
    # Inspect primitive pairs of four forms. No Euclid hypotenuse or
    # perfect cuboid is tested. H is chosen minimally for each such pair.
    split=[(0,0)]+[(sf(j),isqrt(j//sf(j))) for j in range(1,2*M+1)]
    # Coefficients for the unique relation when one of four forms is omitted.
    relations=[(0,2,-1,1),(2,0,-1,-1),(1,-1,0,-1),(1,1,-1,0)]
    cases=Counter()
    buckets={}
    conics=defaultdict(list)
    for p in range(2,M+1):
        for q in range(1,p):
            if gcd(p,q)>1:continue
            forms=(p,q,p+q,p-q)
            a,d=zip(*(split[f] for f in forms))
            assert all(gcd(d[i],d[j])==1 for i,j in combinations(range(4),2))
            D=prod(d)
            k=gcd(a[2],a[3])
            assert k in (1,2)
            m=prod(a)//k**2
            assert m*(D*k)**2==prod(forms)
            H=(p*p+q*q+2)//3
            if m**7>H**8:continue
            cases['pairs']+=1
            if k==2:cases['extra 2']+=1
            ids=sorted(range(4),key=lambda i:-d[i])
            if D**7<=4**7*H**4:
                got=tuple(range(4))
                assert (p*min(q,p-q))**2<=prod(forms)
                cases['full']+=1
            elif (d[ids[0]]*d[ids[1]])**7>=H**3:
                got=tuple(sorted(ids[:2]))
                cases['two']+=1
            elif prod(d[i] for i in ids[:3])**7<=H**4:
                got=tuple(sorted(ids[:3]))
                cases['three']+=1
            else:
                cases['conic']+=1
                i,j,l,o=ids
                coeff=relations[o]
                assert sum(t*r for t,r in zip(coeff,forms))==0
                if coeff[i]*coeff[l]>0:i,j=j,i
                assert coeff[i]*coeff[l]<0
                A=abs(coeff[i])*a[i]
                B=(-1 if coeff[j]*coeff[l]>0 else 1)*abs(coeff[j])*a[j]
                N=abs(coeff[l])*forms[l]
                u,v=d[i],d[j]
                assert A*u*u+B*v*v==N
                assert (a[i]*a[j]*a[l]*d[l])**42<=64**42*H**23
                N0=N//gcd(4,N)
                assert gcd(u*v,N0)==1
                key=(A,B,N,u*pow(v,-1,N0)%N0 if N0>1 else 0)
                for U,V in conics[key]:
                    assert (u*V-v*U)%N0==0
                conics[key].append((u,v))
                cases['indefinite']+=int(B<0)
                continue
            h=prod(d[i] for i in got)
            assert h**7<=4**7*H**4
            if len(got)<4:assert h**7>=H**3
            key=(got,tuple(d[i] for i in got))
            if key in buckets:
                z,w=buckets[key]
                assert (p*w-q*z)%(h*h)==0 and p*w!=q*z
                cases['det comparisons']+=1
            buckets[key]=p,q
    print('four-form controls',M,dict(cases))

def targeted():
    # Three exact squares in the four forms force the exceptional case
    # for suitable H. Include both choices of a leg of a Euclidean triple.
    hist=Counter()
    for k in range(2,36):
        for l in range(1,k):
            if gcd(k,l)>1 or (k-l)%2==0:continue
            hyp=k*k+l*l
            for leg in (2*k*l,k*k-l*l):
                p,q=hyp**2,leg**2
                forms=(p,q,p+q,p-q)
                a=[sf(x) for x in forms]
                d=[isqrt(x//s) for x,s in zip(forms,a)]
                i,j,t,o=sorted(range(4),key=lambda i:-d[i])
                H=max((p*p+q*q+2)//3,int(integer_nthroot((d[i]*d[j])**7,3)[0])+1)
                if prod(d)**7<=4**7*H**4 or (d[i]*d[j]*d[t])**7<=H**4:continue
                assert (d[i]*d[j])**7<H**3
                assert (prod(a)//gcd(a[2],a[3])**2)**7<=H**8
                assert (a[i]*a[j]*a[t]*d[t])**42<=64**42*H**23
                coeff=[(0,2,-1,1),(2,0,-1,-1),(1,-1,0,-1),(1,1,-1,0)][o]
                assert sum(x*y for x,y in zip(forms,coeff))==0
                n=abs(coeff[t])*forms[t]
                assert gcd(d[i]*d[j],n//gcd(4,n))==1
                hist['definite' if coeff[i]*coeff[j]>0 else 'indefinite']+=1
                if (p,q)==(42025,24336):print('conic witness',forms,'square roots',d,'H',H)
    assert sum(hist.values())>0
    print('targeted conics',dict(hist))

if __name__=="__main__":
    assert __debug__
    local()
    controls()
    count_checks()
    targeted()
