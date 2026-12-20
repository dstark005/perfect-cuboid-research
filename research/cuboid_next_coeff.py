"""Exact replay for the two leading coefficients in the cuboid count.
Small modular controls exercise both quotient cases. No cuboid range scan.
"""
from fractions import Fraction as Q
from itertools import combinations
from math import gcd, prod, factorial
from random import Random
from collections import Counter

rng = Random(281500)


def arithmetic():
    beta,theta,rho=Q(281,500),Q(31,250),Q(11,500)
    assert theta==2*beta-1 and 3*rho==4-7*beta
    assert Q(113,200)-beta==Q(3,1000)
    assert beta+Q(172000,10**10)==Q(1405043,2500000)
    assert Q(3,2)-5*Q(5628,10000)/3==beta
    assert Q(3,2)-2*beta+Q(186,1000)==beta
    tests=[]
    for l,n in [(30,62),(1,7)]:
        columns=[(j,i) for j in range(l+1) for i in range(n+2*j)]
        x=sum(j for j,i in columns)
        y=sum(l-j for j,i in columns)
        t=sum(i for j,i in columns)
        power=sum(min(j,i//2) for j,i in columns)
        assert power==y
        assert (len(columns),x,y,t) in [(2852,47740,37820,134726),(16,9,7,57)]
        minimum=10**8
        for v in [Q(0),rho]:
            for w in [Q(0),Q(1,10**6)]:
                u=w/2
                X=4*u+Q(1,2)-2*theta-2*v
                budget=8*u-theta-2*v
                width=u+v+Q(9,1000)
                margin=(120*Q(9,1000) if l==1 else 0)-(x-y)*X-y*budget-t*width-factorial(len(columns)).bit_length()*u
                assert margin>0
                minimum=min(margin,minimum)
                if l==1:
                    secondary=45*u+(x-y)*(X+128*w)+y*(budget+2*v+256*w-theta)+t*v
                    assert secondary<0
                    tests.append(-secondary)
        print('determinant size',len(columns),'minimum first-stage log margin',minimum)
    print('second-stage log margin',min(tests))
    print('exponent at loglog=10^10',beta+Q(172000,10**10))


def crt(a,b,d,e):
    return (a+d*((b-a)*pow(d,-1,e)%e))%(d*e)


def graphs():
    # Make signed congruences hold as polynomial identities modulo d,e.
    count=Counter()
    for d,e in [(25,49),(81,121),(16,169),(1,289),(361,1)]:
        D=d*e
        for k in [2,3,4,7,8,17,43,123]:
            for _ in range(10):
                P=rng.randrange(1,10000)
                q=rng.randrange(1,1000)
                while gcd(q,D)!=1: q+=1
                c=q*q
                F=[rng.randrange(-250,251) or 1 for i in range(k-1)]
                W=[0]*(k+1)
                for i,f in enumerate(F):
                    W[i]+=P*P*f
                    W[i+1]-=2*P*f
                    W[i+2]+=f
                G=[crt(-w*pow(c,-1,d),w*pow(c,-1,e),d,e)+rng.randrange(1,5)*D for w in W]
                assert all((a+c*b)%d==0 and (a-c*b)%e==0 for a,b in zip(W,G))
                u,v=F[-1],G[-1]
                a,b=F[-2] if k>=3 else 0,G[-2]
                assert W[-1]==u and W[-2]==a-2*P*u
                assert ((a-2*P*u)*v-u*b)%D==0
                assert (q*q*v+u)%d==0 and (q*q*v-u)%e==0
                count['polynomials']+=1
    # Independent check of leading and penultimate interpolation weights.
    for n in [0,1,5,7,19,61,121,123]:
        for _ in range(3):
            nodes=sorted(rng.sample(range(100,5000),n+1))
            gap=min([b-a for a,b in zip(nodes,nodes[1:])] or [1])
            values=[rng.randrange(-10**6,10**6) for _ in nodes]
            lead=second=Q(0)
            for i,x in enumerate(nodes):
                z=Q(values[i],prod(x-y for y in nodes if x!=y))
                lead+=z
                second-=z*(sum(nodes)-x)
            assert abs(lead)*gap**n<=(n+1)*10**6
            assert abs(second)*gap**n<=n*(n+1)*10**6*5000
            count['interpolations']+=1
    print(dict(count))


def centres():
    # q^2+1 is a multiple of 13 but not 13^2. On the line u=v,
    # multiplying the primitive ambient vector by 13 is necessary.
    counts=Counter()
    for d,e,q0 in [(13**2,17**2,5),(13**2,17**2,70),(17**2,29**2,4),
                   (13**2,17**2,8)]:
        q=crt(q0,1,d,e)
        c=q*q
        D=d*e
        a=d//gcd(c+1,d)
        assert a in (1,13,17) and a*(1+c)%d==0 and a*(1-c)%e==0
        if a!=1: counts['nonprimitive generators']+=1
        U=V=3*a
        R=2
        F=U*V
        assert 4*R*F<D
        A=D
        # All legal centres have the displayed small errors on this lattice.
        for n in range(1,4):
            u=v=n*a
            w=u*v
            centres_by_k={}
            for P in range(1,A+1):
                # u' - v' congruent to 2Pu mod D. Choose nearest lift.
                error=(2*P*u+D//2)%D-D//2
                if abs(error)>R*U: continue
                up,vp=error,0
                assert ((up-2*P*u)+c*vp)%d==0 and ((up-2*P*u)-c*vp)%e==0
                k,rem=divmod(up*v-u*vp-2*P*w,n*D)
                assert rem==0
                assert abs(n*D*k+2*P*w)<=2*R*F
                if k==0:
                    assert P*abs(u)<=R*U or P*abs(v)<=R*V
                    counts['zero']+=1
                else:
                    assert abs(k)*n*D<=4*A*w
                    counts['nonzero']+=1
                    centres_by_k.setdefault(k,[]).append(P)
            assert len(centres_by_k)*n*D<=8*A*w
            positions=set()
            for k,group in centres_by_k.items():
                assert (max(group)-min(group))*w<=2*R*F
                positions.update(P-i for P in group for i in range(R))
            assert len(positions)*n*D<=48*A*R*F
    assert counts['zero'] and counts['nonzero'] and counts['nonprimitive generators']
    print('centres',dict(counts))


def orientations():
    count=Counter()
    for r in range(2,400):
        for w in range(1,r):
            if gcd(r,w)!=1: continue
            V=(r,w,r+w,r-w)
            for i,j,k,l in [(0,1,2,3),(2,3,0,1),(0,1,3,2),(2,3,1,0)]:
                sign=1 if k in (0,2) else -1
                assert (V[i]+sign*V[j])%V[k]==0
                assert (V[i]-sign*V[j])%V[l]==0
                count['pairs']+=1
            for i,j,k in combinations(range(4),3):
                x,y,z=[(1,0),(0,1),(1,1),(1,-1)][i],[(1,0),(0,1),(1,1),(1,-1)][j],[(1,0),(0,1),(1,1),(1,-1)][k]
                det=lambda a,b:a[0]*b[1]-a[1]*b[0]
                assert V[i]*det(y,z)+V[j]*det(z,x)+V[k]*det(x,y)==0
                count['triples']+=1
    print('orientation controls',dict(count))


if __name__=='__main__':
    if not __debug__: raise RuntimeError('enable assertions')
    arithmetic()
    graphs()
    centres()
    orientations()
    print('all next-coefficient checks passed')
