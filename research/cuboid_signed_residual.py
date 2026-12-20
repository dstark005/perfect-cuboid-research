"""Independent finite-field and integer checks of cuboid_signed_residual.md.
Run in research/ with SymPy. No assumption that a finite-field sample lifts.
"""
from itertools import combinations_with_replacement, product
from collections import Counter
from math import prod, gcd, isqrt
from sympy import primerange


def add(P,Q,n,p):
    if P is None:return Q
    if Q is None:return P
    x,y=P
    u,v=Q
    if x==u:
        if (y+v)%p==0:return None
        assert y==v
        m=(3*x*x-n*n)*pow(2*y,-1,p)%p
    else:m=(v-y)*pow(u-x,-1,p)%p
    X=(m*m-x-u)%p
    Y=(m*(x-X)-y)%p
    assert (X*(X*X-n*n)-Y*Y)%p==0
    return X,Y


def field(p,counts):
    rt={x*x%p:x for x in range(p)}
    candidates=sorted(x for x in rt if x and (1-x)%p in rt)
    stats=Counter()
    for A,B,C in combinations_with_replacement(candidates,3):
        if (A+B+C-1)%p:continue
        x,y,z=rt[A],rt[B],rt[C]
        f,g,h=(rt[(1-a)%p] for a in (A,B,C))
        W=(1+f)*(1+g)*(1+h)%p
        assert W
        for signs in product((1,-1),repeat=3):
            F,G,H=(w*t%p for w,t in zip((f,g,h),signs))
            s=(F+G+H)%p
            assert (W*(1+F)*(1+G)*(1+H))%p in rt
            for j in (-1,1):
                assert W*(s*s+j*2*x*y*z)%p in rt
            t=[l*pow(b*c+v*w,-1,p)%p for l,b,c,v,w in
               ((x,G,H,y,z),(y,F,H,x,z),(z,F,G,x,y))]
            assert (prod(1+i for i in t)*W)%p in rt
            stats[W in rt,sum(i in rt for i in t)]+=1
            # Twist with n=xyz/2 and D=1, so the area-class square multiplier is 1.
            n=x*y*z*pow(2,-1,p)%p
            P=[(-n*i%p,2*n*n*i*pow(l,-1,p)%p) for i,l in zip(t,(x,y,z))]
            assert all((Y*Y-X**3+n*n*X)%p==0 for X,Y in P)
            for j in (1,-1):
                Q=add(P[0],(P[1][0],j*P[1][1]%p),n,p)
                if Q is None:counts['intermediate infinity']+=1
                got=[]
                for k in (1,-1):
                    R=add(Q,add((P[2][0],k*P[2][1]%p),(0,0),n,p),n,p)
                    assert R is not None
                    got.append(4*R[0]%p)
                    counts['signed group sums']+=1
                    if R[1]==0:counts['sum at two-torsion']+=1
                assert sorted(got)==sorted([(F+j*G+k*H)**2%p for k in (1,-1)])
            counts['signed unit triples']+=1
    return stats


def shifts():
    # Check the dyadic correction and each exact primitive hypotenuse split
    # independently on all individual edge/body triangles in the controls.
    total=0
    for row in open('cuboid_joint_controls_500000.txt').read().splitlines()[1:]:
        x,y,z,D=map(abs,map(int,row.split()[:4]))
        for j in (y,z):
            f=isqrt(D*D-j*j)
            assert f*f+j*j==D*D
            u=gcd(D,j)
            scale=2-j%2
            for n in (D-f,D+f):
                assert n%(u*scale)==0 and isqrt(n//(u*scale))**2*u*scale==n
                total+=1
    print('integer hypotenuse shifts on two-face controls',total)


if __name__=='__main__':
    assert __debug__
    shifts()
    counts=Counter()
    no_core=[]; nonresidue=[]; extra=[]
    for p in primerange(3,160):
        st=field(p,counts)
        if not st:no_core.append(p)
        elif not any(w for w,k in st):nonresidue.append(p)
        elif not any(w and k>=2 for w,k in st):extra.append(p)
        if p in (17,23,43,53):print('p',p,'(W square, number of square t)',dict(st))
    assert no_core==[3,5,7,11,13,19]
    assert nonresidue==[17,23,43]
    assert extra==[29,37,53,61]
    print('odd primes through 159, no unit core',no_core)
    print('only nonsquare W on unit cores',nonresidue)
    print('no unit core with W square and two square parameters, extra',extra)
    print('prime products',prod(no_core+nonresidue),prod(no_core+nonresidue+extra))
    print('exact field comparisons',dict(counts))
