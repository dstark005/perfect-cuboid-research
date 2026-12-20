"""Exact checks for the two-step square-divisor grid. This never scans body ranges."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import prod, gcd, lcm, factorial
from random import Random
from sympy import Poly, Symbol, Matrix, QQ, factorint
from cypari2 import Pari
from cuboid_moment_checks import rows as old_rows

rng=Random(248437)
gp=Pari()
X=Symbol("t")


def crt(u,d,v,e):
    return (u+d*((v-u)*pow(d,-1,e)%e))%(d*e)


def determinants():
    nonzero=0
    # Exercise both congruences, variable offset and column order, including
    # non-prime-power moduli, negative coefficients and exact coprimalities.
    for d,e in [(3**2,5**2),(8**2,9**2),(25**2,14**2),(33**2,35**2)]:
        for q in [1,1+d*e,1+2*d*e,1+7*d*e]:
            for attempt in range(4):
                p=rng.randrange(10000,30000)
                M=[]
                for t in rng.sample(range(200),16):
                    a=rng.randrange(-6000,6000) or 1
                    pp=a*(p-t)**2
                    b=crt(-pp*pow(q*q,-1,d),d,pp*pow(q*q,-1,e),e)
                    b+=rng.randrange(-4,5)*d*e
                    assert (pp+q*q*b)%d==(pp-q*q*b)%e==0
                    M.append([a*t**j for j in range(9)]+[b*t**j for j in range(7)])
                det=int(gp.matrix(16,16,sum(M,[])).matdet())
                assert det%(d*e)**7==0
                nonzero+=int(bool(det))
                for sign,divisor in [(1,d),(-1,e)]:
                    T=[x[:] for x in M]
                    for j in range(8,1,-1):
                        for row in T:
                            row[j]+=p*p*row[j-2]-2*p*row[j-1]+sign*q*q*row[9+j-2]
                            assert row[j]%divisor==0
                    assert int(gp.matrix(16,16,sum(T,[])).matdet())==det
    assert nonzero==64
    print("nonzero 16-column determinants",nonzero,"exact column transformations",2*nonzero)


def simultaneous():
    # Integer-valued polynomials on sparse and clustered progressions.
    # The common denominator must include the two quotients, even if
    # both initial polynomials already have integral coefficients.
    seen=0
    for k in range(2,9):
        for step in (6,35,72):
            t0=11
            p,q=50337,17
            d,e=25,49
            n=24*k
            def binomial_polynomial(j):
                return prod((X-t0-i*step for i in range(j)),start=Q(1,step**j*factorial(j)))
            # A(x) = (x-p)^2 F(x). Choose the sign of G separately modulo d,e.
            m=crt(-pow(q*q,-1,d),d,pow(q*q,-1,e),e)
            F=binomial_polynomial(k-2)+1
            G=(p-X)**2*F*m+d*e*(binomial_polynomial(k)+1)
            polys=[Poly(t,X,domain=QQ) for t in
                   (F,G,((p-X)**2*F+q*q*G)/d,((p-X)**2*F-q*q*G)/e)]
            den=lcm(*(int(v.q) for poly in polys for v in poly.all_coeffs()))
            nums=[t0+i*step for i in range(n)]
            for t in nums:
                assert all(pv.eval(t).q==1 for pv in polys)
            A=int(den*polys[0].nth(k-2))
            B=int(den*polys[1].nth(k))
            assert (A+q*q*B)%d==(A-q*q*B)%e==0 and (A or B)
            vdm=prod(b-a for a,b in combinations(nums,2))
            assert vdm%pow(den,n*(n-k)//(2*k))==0
            seen+=1
    print("simultaneous rational coefficient denominators",seen)


def local_mass():
    # Exhaust all minimizing sets in the short samples and check the
    # lower bound using different choices for each prime.
    cases=0
    for p in (2,3,5,7):
        def v(x):
            e=0
            while x and x%p==0:
                x//=p
                e+=1
            return e
        for k in range(1,5):
            for _ in range(4):
                S=set(rng.sample(range(1,400),3*k))
                def mass(t):
                    return sum(v(b-a) for a,b in combinations(t,2))
                # This minimum is the strongest admissible local cost.
                e=min(max(sum(v(a-b) for b in t) for a in t)
                      for t in combinations(S,k+1))
                assert mass(S)>=3*k*e
                while len(S)>k:
                    t=min(combinations(S,k+1),key=mass)
                    z=max(t,key=lambda a: sum(v(a-b) for b in t))
                    core=set(t)-{z}
                    assert all(sum(v(a-b) for b in core)>=e for a in S-core)
                    S-=core
                cases+=1
    print("prime-specific minimum-weight group checks",cases)


def two_stages():
    # Model collisions deliberately at relaxed heights. Interpolate both
    # coordinates from the actual rows. Here the terminal small-size
    # condition is intentionally false, so nonzero final pairs exist.
    seen=0
    for d,e in ((25,49),(16,81),(9,121)):
        lam=crt(-1,d,1,e)
        grid=[]
        for u in range(18):
            q=900-u
            a,b=1+2*X,1-X+X**2
            lead=(q*q*b*lam+d*e*a).expand()
            # Leading in t is itself a polynomial of u, with a q^2
            # on the opposite coefficient in the next step.
            A=int(lead.subs(X,u))
            B=int(b.subs(X,u))
            assert (A+q*q*B)%d==(A-q*q*B)%e==0
            observations=[]
            for t in range(18):
                m=200-t
                xi=A*(1+t)+d*e
                yi=B*(1+t)*m*m+d*e*(2+t)
                assert (xi*m*m+q*q*yi)%d==(xi*m*m-q*q*yi)%e==0
                observations.append((t,xi,yi))
            def interpolate(vals,i,j):
                c=Matrix([[t**l for l in range(j+1)] for t,*_ in vals[:j+1]])
                coeffs=c.inv()*Matrix([r[i] for r in vals[:j+1]])
                assert all(sum(coeffs[l]*r[0]**l for l in range(j+1))==r[i] for r in vals)
                return int(coeffs[j])
            A1,B1=interpolate(observations,1,1),interpolate(observations,2,3)
            assert (A1,B1)==(A,B)
            grid.append((u,B1,A1))
            seen+=len(observations)
        A2,B2=interpolate(grid,1,2),interpolate(grid,2,4)
        assert (A2+B2)%d==(A2-B2)%e==0 and abs(A2)+abs(B2)>=min(d,e)
    print("two-stage leading-coefficient samples",seen)


def cells():
    limit=1750
    h=[0]+[prod(p**(a//2) for p,a in factorint(n).items()) for n in range(1,2*limit+1)]
    cnt=0
    for r in range(2,limit+1):
        for w in range(1,r):
            if gcd(r,w)!=1:continue
            ds=tuple(h[n] for n in (r,w,r+w,r-w))
            # Uniqueness is tested only beyond the determinant threshold.
            if prod(ds)<=limit: continue
            assert all(gcd(a,b)==1 for a,b in combinations(ds,2))
            p,q,f,g=ds
            a,b=r//p**2,w//q**2
            assert gcd(a,b)==1 and (a*p*p+b*q*q)%f**2==(a*p*p-b*q*q)%g**2==0
            assert ds not in tuples
            tuples[ds]=r,w
            cnt+=1
    assert cnt>50
    for s in (1,2,4,8,16):
        blocks=defaultdict(lambda:defaultdict(set))
        for p,q,f,g in tuples:
            blocks[((p-1)//s,(q-1)//s,f,g)][q].add(p)
        for grid in blocks.values():
            for E in range(1,6):
                if sum(len(col)>E for col in grid.values())<=E:
                    assert sum(map(len,grid.values()))<=2*s*E
    print("small primitive pairs in unique-divisor range",cnt,"cell sides",5)


def arithmetic():
    beta=Q(248,437)
    assert beta>Q(9,16) and beta<Q(41,72)
    assert 4*(1-beta)/3-beta==Q(4,437)
    assert 2*beta-1==Q(59,437) and Q(5,2)-4*beta==Q(201,874)
    assert 16*Q(201,874)+11*Q(4,437)==14*Q(118,437)
    assert sum(range(9))+sum(range(7))==57
    for k in range(1,9):
        n=840000
        assert n%k==0
        assert Q(k*(n-1),n-k) <= k+Q(1,1000)
    print("base exponent",beta,"gain over 41/72",Q(41,72)-beta)


if __name__=="__main__":
    if not __debug__:
        raise ValueError("enable assertions")
    tuples={}
    arithmetic()
    determinants()
    local_mass()
    simultaneous()
    two_stages()
    cells()
    old_rows()
    print("all grid checks passed")
