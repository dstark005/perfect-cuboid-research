"""Exact independent tests. No genuine cuboid assumed or searched for."""
from collections import defaultdict
from itertools import combinations, combinations_with_replacement, product
from math import gcd, prod
from pathlib import Path
from sage.all import EllipticCurve, MixedIntegerLinearProgram, QQ, ZZ, matrix


def direction(g, d):
    return min(tuple(sorted(min((i*x) % d, (-i*x) % d) for x in g))
               for i in range(1, d) if gcd(i, d) == 1)


def minimum(g, d):
    # In numerator coordinates, L=d Z^3+Zg. Include every nonzero vector
    # with infinity norm <= d. K includes 2L and d(1,1,1)+2L.
    lp = MixedIntegerLinearProgram(solver="PPL", maximization=False)
    h = lp.new_variable(real=True, nonnegative=False)

    def Q(a, b, c):
        return (a*a*h[0]+b*b*h[1]+c*c*h[2] +
                2*(a*b*h[3]+a*c*h[4]+b*c*h[5]))

    kernel = {tuple((2*k*x+s*d) % (2*d) for x in g)
              for k in range(d) for s in range(2)}
    for k in range(d):
        slots = [[t for t in range(-d, d+1) if (t-k*x) % d == 0] for x in g]
        for r in product(*slots):
            if r <= (0, 0, 0):
                continue
            mult = 1 + int(tuple(x % (2*d) for x in r) in kernel)
            lp.add_constraint(Q(*r) >= mult*d*d)
    for b, c in product([-1, 1], repeat=2):
        lp.add_constraint(Q(1,b,c) <= h[6])
    # Omit positive definiteness. This can only reduce the minimum.
    lp.set_objective(h[6])
    return lp.solve()


def lattices():
    for d in (2,3,4,5,7,8,11,13,17,19,23):
        dirs = {direction(g,d) for g in combinations_with_replacement(range(1+d//2),3)
                if gcd(d,*g)==1}
        mins = {g:minimum(g,d) for g in sorted(dirs)}
        if d == 4:
            assert [g for g in mins if mins[g]<10] == [(0,1,2)]
            assert mins[0,1,2] == 8
        if d not in (2,4):
            assert min(mins.values())>=10
        print("order", d, "directions",len(dirs),"LP minimum",min(mins.values()),
              mins if d<=8 else "")
    # Exact examples at the boundary and at the allowed quarter.
    for d, basis, gram, cap in [
        (3,[(1,1,0),(2,-1,0),(0,0,1)], [(1,0,0),(0,1,0),(0,0,1)],10),
        (4,[(2,0,0),(-1,2,0),(0,0,1)], [(1,QQ(1)/2,0),(QQ(1)/2,1,0),(0,0,1)],8)]:
        B=matrix(ZZ,basis)
        A=matrix(QQ,gram)
        assert abs(B.det())==d and B.elementary_divisors()[-1]==d
        C=B*A*B.transpose()
        vals=[(matrix(QQ,[t])*C*matrix(QQ,[t]).transpose())[0,0]
              for t in product([1,-1],repeat=3)]
        assert max(vals)==cap
        # K requires x=z mod 2 and y even. z^2 >= 1 if x is odd.
        assert all(sum(B.column(i))%2==r for i,r in enumerate([1,0,1]))
        print("abstract index",d,"signed costs",vals[:4])



def sf(q):
    return ZZ(q).squarefree_part()


def test_curve():
    # Find three free classes independent modulo 2, on a single twist.
    # The points in this control need not obey the face equations.
    by_label=defaultdict(list)
    for q in range(2,181):
        for p in range(1,q):
            if gcd(p,q)>1:
                continue
            n=sf(p*q*(q*q-p*p))
            x=-QQ(p)*n/q
            vals=by_label[n]
            for a,b in combinations(vals,2):
                triple=(a,b,x)
                if all(sf(prod(z.numerator()*z.denominator() for z in sub)) not in
                       (1,-1,n,-n) for size in range(1,4)
                       for sub in combinations(triple,size)):
                    E=EllipticCurve(QQ,[-n*n,0])
                    return n,E,[E(z,(z**3-n*n*z).sqrt()) for z in triple]
            vals.append(x)
    raise AssertionError("no triple")


def divisions():
    n,E,(A,B,C)=test_curve()
    shifts=(E(0),E(0,0),E(n,0),E(-n,0))
    print("independent rational control N",n,"abscissas",A[0],B[0],C[0])
    def get_half(P):
        for T in shifts:
            R=P+T
            if R.is_zero() or R[1]==0:
                assert False
            if all((R[0]+r).is_square() for r in (0,n,-n)):
                Q=R.division_points(2)[0]
                assert 2*Q==R
                return Q
        return None

    for target, base in [(1,(A,B,C)),(2,(2*A,B,C)),(4,(2*A,2*B,C)),
                         (4,(2*A,2*B-A,C)),(2,(A,B,A+B+2*C))]:
        ker=[]
        for bits in product((0,1),repeat=3):
            if not any(bits):
                continue
            P=sum((base[i] for i in range(3) if bits[i]),E(0))
            H=get_half(P)
            if H is not None:
                ker.append((bits,H))
        slots=[]
        if len(ker)==1 and sum(ker[0][0])==1:
            bits,H=ker[0]
            slots=[j for j in range(3) if not bits[j] and get_half(H+base[j]) is not None]
        assert target==(len(ker)+1)*(1+len(slots))
        print("2-part",target,"halves",[k for k,H in ker],"quarter partners",slots)


def exceptional():
    # Odd valuations at W and each residual edge only. A shift by S has
    # no effect on these four bits. T and U flip all four together.
    for m in range(1,8):
        x,y,z=((m>>i)&1 for i in range(3))
        chars=(0,y^z,z^x,x^y)
        assert (len(set(chars))==1)==(m==7)
    print("six nonconstant first-class patterns, one triple requiring square W")


def archive():
    from math import isqrt
    from sage.all import QuadraticField
    total=0
    for line in Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]:
        x,y,z,D=map(abs,map(int,line.split()[:4]))
        g,h=isqrt(x*x+z*z),isqrt(x*x+y*y)
        a=y*y+z*z
        assert x*x+y*y+z*z==D*D and isqrt(a)**2 != a
        assert g*g==x*x+z*z and h*h==x*x+y*y
        K=QuadraticField(a,"f")
        f=K.gen()
        n=ZZ(x*y*z*D//2)
        E=EllipticCurve(K,[-n*n,0])
        def point(i,j,k,F,G):
            t=K(i*D)/(F*G+j*k)
            return E(-n*t,2*n*n*t/(i*D))
        A,B,C=point(x,y,z,g,h),point(y,z,x,h,f),point(z,x,y,f,g)
        for sign in (-1,1):
            actual={(A+sign*B+eps*C+E(0,0))[0]/n for eps in (-1,1)}
            formula={D*(f+sign*g+eps*h)**2/(2*x*y*z) for eps in (-1,1)}
            assert actual==formula and len(actual)==2
            total+=2
    assert total==392
    print("quadratic signed-sum checks",total,"on 98 two-face controls")


if __name__=="__main__":
    archive()
    lattices()
    divisions()
    exceptional()
    print("all shared index controls passed")
