"""Inverse enumeration from ONE outgoing circle coordinate, using integer arithmetic.
For perfect inputs both required factors are squares. The relaxed runs keep
the exact squarefree parts of those factors to test nonperfect Euler bricks.
"""
from collections import Counter
from fractions import Fraction as F
from math import gcd, isqrt
from sympy import divisors, sqrt_mod
from cuboid_rotation_ranks import (circle, controls, check_square, root, sf,
                                   I, Brick, move, seeds, sign, square)


def mul(z, w):
    a,b = z
    c,d = w
    return a*c-b*d, a*d+b*c


def conj(z):
    return z[0],-z[1]


def norm(z):
    return z[0]**2+z[1]**2


def exact_div(z,w):
    p,q=mul(z,conj(w))
    n=norm(w)
    assert p%n==q%n==0
    return p//n,q//n


def check_theta(points,B,g,K,L):
    pi=g_gcd((g,0),points[0][:2])
    assert norm(pi)==g
    A=[exact_div((P,S),mul(pi,pi)) for P,S,q in points]
    assert all(norm(a)==(q//g)**2 for a,(_,_,q) in zip(A,points))
    theta=(0,0)
    for j in range(3):
        theta=add(theta,mul(conj(A[j]),mul(A[j-2],A[j-1])))
    beta=exact_div(theta,conj(pi))
    assert norm(beta)==B and mul(pi,beta)==(K,-2*L)
    assert mul(conj(theta),mul(beta,beta))==(B*K,-2*B*L)
    assert norm(theta)==K*K+4*L*L


def associates(z):
    a,b = z
    yield a,b
    yield -b,a
    yield -a,-b
    yield b,-a


def g_gcd(z, w):
    while w != (0,0):
        n = norm(w)
        u,v = mul(z,conj(w))
        a,b = mul(w, ((u+n//2)//n, (v+n//2)//n))
        z,w = w,(z[0]-a,z[1]-b)
    return z


def first_quadrant(n):
    # One element of each unit orbit of norm n. Only used in relaxed tests.
    for a in range(1,isqrt(n)+1):
        b = isqrt(n-a*a)
        if a*a+b*b==n:
            yield a,b


def little_squares(g,C,h):
    # alpha = a+ib up to units, r = a²+b². B=C*h*r², B^5 < g.
    for a in range(1, isqrt(g)+1):
        if (C*h*a**4)**5 >= g:
            return
        b=0
        while (C*h*(a*a+b*b)**2)**5 < g:
            if gcd(a,b)==1 and (a+b)%2:
                yield a,b
            b+=1


def brute_candidates(g,C,h,k,P,S,counts):
    Qp=g//C
    rho = g_gcd((Qp,0),(P,S))
    assert norm(rho)==Qp
    for alpha in little_squares(g,C,h):
        r=norm(alpha)
        B=C*h*r*r
        counts['small Gaussian factors'] += 1
        for eta in first_quadrant(h):
            base=mul(conj(rho),mul(eta,mul(alpha,alpha)))
            for M,two_u in associates(base):
                if M<=0 or not two_u or two_u%2 or gcd(M,two_u)!=1:
                    continue
                counts['primitive candidates'] += 1
                if M%k or not square(M//k):
                    continue
                counts['square tests passed'] += 1
                yield B,M,two_u


def add(z,w):
    return z[0]+w[0],z[1]+w[1]


def scale(c,z):
    return c*z[0],c*z[1]


def shortest(gamma,lam,H):
    """Complex Gauss reduction with exact weight H on the first coordinate."""
    a,b = (conj(gamma),(0,0)), ((lam,0),(1,0))
    def length(v):
        return H*norm(v[0])+norm(v[1])
    while True:
        if length(a)>length(b):
            a,b=b,a
        L=length(a)
        u,v=add(scale(H,mul(b[0],conj(a[0]))),mul(b[1],conj(a[1])))
        # Subtract the nearest Gaussian multiple of the shorter vector.
        t=(-((2*u+L)//(2*L)),-((2*v+L)//(2*L)))
        b=tuple(add(z,mul(t,w)) for z,w in zip(b,a))
        if length(b)>=L:
            assert norm(add(mul(a[0],b[1]),scale(-1,mul(a[1],b[0]))))==norm(gamma)
            return a,L


def lattice_candidates(g,C,h,k,P,S,counts):
    """h=k=1 in the proof. The other cases are known-source controls."""
    Qp=g//C
    rho=g_gcd((Qp,0),(P,S))
    assert norm(rho)==Qp
    n=Qp*h
    assert n>64
    if gcd(k,n)!=1:
        return
    H=isqrt(n)+1
    for eta in first_quadrant(h):
        # Make the real part odd. Moving a factor -1 into alpha^2
        # makes alpha's real part odd, fixing the sign by reduction mod 4.
        gamma=next(z for z in associates(mul(conj(rho),eta)) if z[0]%4==k%4)
        a,b=gamma
        if gcd(a,b)!=1:
            continue
        counts['modular equations']+=1
        for lam in sqrt_mod(k*pow(a,-1,n)%n,n,all_roots=True):
            # Opposite roots exchange alpha and -alpha with the same square.
            if 2*lam > n:
                continue
            counts['lattices reduced']+=1
            (z,w),length=shortest(gamma,int(lam),H)
            if length**2>=H*n or w==(0,0) or z==(0,0):
                continue
            for alpha,(m,e) in zip(associates(z),associates(w)):
                if e or m<=0 or alpha[0]%2==0:
                    continue
                r=norm(alpha)
                B=C*h*r*r
                if B**5>=g:
                    continue
                M,two_u=mul(gamma,mul(alpha,alpha))
                if M!=k*m*m or not two_u or two_u%2 or gcd(M,two_u)!=1:
                    continue
                counts['lattice square tests passed']+=1
                yield B,M,two_u


def preimages(P,S,q,counts,h=1,k=1,compare=False):
    """Yield B, K, L, old retained cosine and the multiset of edges.
    h = sf(Q_i), k = sf(M_i) are 1 in the actual forcing problem.
    The final square tests enforce the chosen squared body and face equations.
    """
    assert P*P+S*S==q*q and 0<P<q and S and gcd(P,S)==1
    for g in divisors(q):
        if g <= 8*25:
            continue
        counts['candidate common divisors'] += 1
        bj=q//g
        for C in divisors(g):
            if (C*h)**5>=g:
                break
            hits=set(lattice_candidates(g,C,h,k,P,S,counts))
            if compare:
                brute=set(brute_candidates(g,C,h,k,P,S,counts))
                assert hits==brute,(P,S,q,g,C,h,k,hits,brute)
                counts['identical candidate sets']+=1
            for B,M,two_u in sorted(hits):
                K,L=C*M,C*(two_u//2)
                if K<25 or K<B**3 or K%bj or 2*K*K<L*L:
                    continue
                if gcd(g,K)!=C or gcd(B,K)!=C or g*B != K*K+4*L*L:
                    continue
                # The initial factors cannot include two 1s.
                if B==bj==1 or K==bj:
                    counts['degenerate denominators'] += 1
                    continue
                assert (K*S+2*L*P)%g==0
                assert g**3>K**5 and g>8*K
                # Remove the rotation by (K+2iL)/(K-2iL).
                X,Y=mul(mul((K,2*L),(K,2*L)),(P,S))
                V,W=F(X,q*B*g),F(Y,q*B*g)
                if V<=0 or V>=1 or V.denominator!=B*bj:
                    continue
                t=F(L,K)
                b=V+2*t*W
                disc=b*b-4*t*t
                counts['retained cosine discriminants'] += 1
                if not check_square(disc):
                    continue
                for c in {(b+root(disc))/2,(b-root(disc))/2}:
                    if not 0<c<1 or c==V or c.denominator!=K//bj:
                        continue
                    if not check_square(1-c*c):
                        continue
                    # y+z and y-z are known up to signs. Only the
                    # unordered absolute edge pair is needed.
                    N=B*K
                    x2=N*c*V
                    plus,minus=N*(1-c*V+c-V),N*(1-c*V-c+V)
                    if not all(t.denominator==1 and check_square(t)
                               for t in (x2,plus,minus)):
                        continue
                    a,d=root(plus),root(minus)
                    ee=(root(x2),(a+d)/2,abs(a-d)/2)
                    if not all(v and v.denominator==1 for v in ee):
                        continue
                    e=tuple(map(int,ee))
                    if gcd(*e)!=1 or not all(square(N-v*v) for v in e):
                        continue
                    # Check the signed sum, direction, and requested
                    # outgoing coordinate independently of the inverse.
                    f=tuple(isqrt(N-v*v) for v in e)
                    A=Brick(e,f)
                    for i in I:
                        if A.B[i]!=B or B!=min(A.B) or abs(A.T[i])!=B*abs(L):
                            continue
                        D=move(A,i)
                        if not all(D.E):
                            continue
                        E=[sign(i,j)*v for j,v in enumerate(D.E)]
                        p,s,l=circle(E,D.F,0,True)
                        if (p,abs(s),l)!=(P,abs(S),q):
                            continue
                        counts['verified inverse matches'] += 1
                        yield B,K,abs(L),c,tuple(sorted(e))


def controls_test():
    total=Counter()
    for d,a,b,xx in controls:
        for m,u in zip((5,15,6),xx):
            c=F(u)/(m*d)
            P,q=c.numerator,c.denominator
            S=isqrt(q*q-P*P)
            counts=Counter()
            origins=list(preimages(P,S,q,counts,compare=True))
            print('delta',d,'base',m,'q',q,'small factors',counts['small Gaussian factors'],
                  'primitive',counts['primitive candidates'],'origins',len(origins))
            assert not origins
            total.update(counts)
    print('twelve independent inverse searches', sorted(total.items()))


def known_sources():
    total=Counter()
    for e in seeds(100000):
        n=sum(a*a for a in e)
        A=Brick(e,tuple(isqrt(n-a*a) for a in e))
        for i in I:
            B=A.B[i]
            if B!=min(A.B):
                continue
            D=move(A,i)
            E=[sign(i,j)*x for j,x in enumerate(D.E)]
            points=[circle(E,D.F,j,True) for j in range(3)]
            check_theta(points,B,D.B[i],n//B,A.T[i]//B)
            total['common Gaussian factorizations']+=1
            h,k=sf(A.Q[i]),sf(n//A.H[i])
            for j in range(3):
                P,S,q=points[j]
                result=set(preimages(P,abs(S),q,total,h,k,compare=True))
                assert any(v[-1]==e for v in result), (e,i,j,h,k,result)
                total['inputs recovered'] += 1
                total['multiple verified origins'] += int(len(result)>1)
    print('relaxed checks on nonperfect Euler sources',sorted(total.items()))


def scale_controls():
    """Planted lattice vectors only. No cuboid, rank or primality claim."""
    for j,offset in ((4,36),(8,111),(16,38),(32,248)):
        alpha=(10**j+1,2)
        r=norm(alpha)
        a,b=mul(alpha,alpha)
        m=r**3+2
        u=m*m*b*pow(2*a,-1,r*r)%(r*r)+offset*r*r
        s,t=mul((m*m,2*u),(a,-b))
        assert s%(r*r)==t%(r*r)==0 and gcd(m,u)==1
        gamma=s//(r*r),t//(r*r)
        g=norm(gamma)
        P,S=mul(conj(gamma),conj(gamma))
        if P<0:
            P,S=-P,-S
        assert P*P+S*S==g*g and gcd(P,S)==1
        counts=Counter()
        got=list(lattice_candidates(g,1,1,1,P,S,counts))
        assert got==[(r*r,m*m,2*u)]
        print('planted input, digits of g',len(str(g)), 'recovered norm',r,
              'lattices reduced',counts['lattices reduced'])


if __name__=='__main__':
    controls_test()
    known_sources()
    scale_controls()
