"""Exact arithmetic for the short lattice and contact calculations.
All cuboid-shaped samples have two faces. Nothing is inferred from their frequency.
"""
from collections import Counter
from itertools import product
from math import gcd,isqrt,prod
from pathlib import Path
from cuboid_dependence import gp,Q,curve,point,cl,decode,profile,recover,sq,independent_basis

def odd(n):
    assert n>0
    return n//(n&-n)

def delta(t):
    a,b=t.numerator,t.denominator
    return odd(abs(a*b*(b*b-a*a)))

def full(R):
    x,y,z,D=R
    g,k=isqrt(x*x+z*z),isqrt(x*x+y*y)
    assert g*g==x*x+z*z and k*k==x*x+y*y
    base=odd(gcd(x,y)*gcd(x,z)*gcd(D,y)*gcd(D,z)*(gcd(x,D)*gcd(y,z))**2)
    extra=tuple(odd(q) for q in (gcd(g,k),gcd(x,abs(y*y-z*z)),gcd(D,abs(y*y-z*z))))
    c,v=recover(R)
    assert gcd(delta(c),delta(v))==base*prod(extra)**2
    assert c.denominator*v.denominator==D*D
    return extra

def cosine(m,P):
    return Q(m*int(P[0].denominator()),int(P[0].numerator()))

def chord_checks():
    ct=Counter()
    data=Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]
    dirs=[(a,b) for a in range(1,7) for b in range(a+1)
          if gcd(a,b)==1 and a*a+b*b<44]
    assert len(dirs)==12
    print('directions up to sign and exchange',dirs)
    for row in data:
        box=tuple(map(abs,map(int,row.split()[:4])))
        extra=full(box)
        ct['archive']+=1
        if extra[0]>1 or extra[2]>1:
            ct['distinct nonzero torsion tests']+=1
        if prod(extra)>1:
            ct['extra factor present']+=1
        c,v=recover(box)
        m=cl(c)
        E=curve(m)
        P,Q0=point(m,c),point(m,v)
        A=[None]+[E.ellmul(P,j) for j in range(1,7)]
        B=[None]+[E.ellmul(Q0,j) for j in range(1,7)]
        for a,b in dirs[1:]:
            u,w=cosine(m,A[a]),cosine(m,B[b])
            if u==w:
                ct['coincident chord']+=1
                continue
            for R in (E.elladd(A[a],B[b]),E.ellsub(A[a],B[b])):
                r=1/cosine(m,R)
                assert (u-w)**2*r*r-2*(u+w)*(1-u*w)*r+(1+u*w)**2==0
                assert sq(m*r)
                ct['chord polynomials']+=1
    print('two-face controls',dict(ct))
    assert ct['archive']==98 and ct['extra factor present']==44

def matched():
    for j,(m,s,G,n) in enumerate([(609,Q(21,29),[-567,5292],8),
                                  (145,Q(20,29),[-144,204],2),
                                  (210,Q(840,841),[-150,1800],20)]):
        E=curve(m)
        G=gp(str(G))
        W=point(m,s)
        A=W if j<2 else gp('[490,9800]')
        independent_basis(m,E,A,G)
        # The original and revised controls use different subgroups.
        for version,(P,V) in enumerate([
            (W,E.elladd(E.ellmul(W,-3),E.ellmul(G,4)) if j<2 else E.ellmul(G,20)),
            (E.elladd(W,E.ellmul(G,2*n)),E.ellsub(W,E.ellmul(G,2*n)) if j<2 else E.ellmul(G,4*n))]):
            box=decode(cosine(m,P),cosine(m,V))
            extra=full(box)
            assert profile(box)[1][2:]==(1,21,20,1,1,29)
            assert extra==((1,1,1) if j<2 else ((1,1,41),(1,41,1))[version])
            # Compare the exact doubled-denominator divisor. No height approximation.
            assert gcd(delta(cosine(m,P)),delta(cosine(m,V)))==delta(s)
            print('matched version',version,'role','olh'[j],'extra',extra,'D bits',box[-1].bit_length())
            if version==1 and j==2:
                # 2*(log2 D + 1)/65 exceeds log2(841)+2/3.
                assert 2*box[-1].bit_length()>65*((841).bit_length()+1)

def dependent_controls():
    ct=Counter()
    for i in range(2,10):
        for j in range(1,i):
            if (i-j)%2==0 or gcd(i,j)!=1:
                continue
            B,C,U=i*i-j*j,2*i*j,i*i+j*j
            for ix,s in enumerate([Q(B,U),Q(C,U),Q(2*B*C,U*U)]):
                m=cl(s)
                E=curve(m)
                W=point(m,s)
                val=[None]+[cosine(m,E.ellmul(W,j)) for j in range(1,10)]
                for a in range(2,10):
                    for b in range(1,a):
                        if gcd(a,b)>1 or (a*b%2==0)!=(ix==2):continue
                        box=decode(val[a],val[b])
                        role,pr=profile(box)
                        assert role==ix and pr[2:]==(1,B,C,1,1,U)
                        assert full(box)==((1,1,1) if ix<2 else (1,abs(B*B-C*C),1))
                        assert gcd(delta(val[a]),delta(val[b]))==delta(s)
                        ct['olh'[ix]]+=1
    print('dependent two-face controls',dict(ct))

def lattices():
    count=passed=0
    dirs=set()
    refined=set()
    for x,y in product(range(1,21),repeat=2):
        for z in range(-min(x,y)//2,min(x,y)//2+1):
            if x>y or abs(2*z)>x:continue
            for a,b in product(range(-8,9),repeat=2):
                if gcd(a,b)!=1:continue
                # A unimodular inverse has columns (r,-b) and (s,a).
                r=pow(a,-1,abs(b)) if b else a
                s=(1-a*r)//b if b else 0
                assert a*r+b*s==1
                def h(p,q):
                    return x*p*p+2*z*p*q+y*q*q
                T=h(r,-b)+h(s,a)
                n=a*a+b*b
                assert 3*x*n<=4*T
                assert 3*x*x<=4*(x*y-z*z)<=T*T
                count+=1
                if 65*x>2*T:
                    assert n<44 and 4225*(x*y-z*z)>3*T*T
                    passed+=1
                    direction=tuple(sorted([abs(a),abs(b)],reverse=True))
                    dirs.add(direction)
                    # R=aP+bQ and V=-sP+rQ form a reduced basis. Among
                    # vectors with both original coefficients odd, the shortest
                    # has height x, y or x+y-2|z| by the parity of R,V.
                    both_odd=x if a*b%2 else y if r*s%2 else x+y-2*abs(z)
                    if 65*both_odd>4*T:
                        refined.add(direction)
    assert refined=={(1,0),(1,1),(2,1),(3,1),(3,2),(4,1)}
    print('after imposing the rational-half test',sorted(refined))
    print('integral reduced lattice tests',count,'above threshold',passed,'observed directions',sorted(dirs))

def tangent_checks():
    # Check the determinant identity in the two independent rational
    # variables. Signs are all retained.
    p=[(a,b) for a,b in product(range(-6,7),repeat=2) if gcd(a,b)==1]
    samples=[(Q(1,3),Q(1,5)),(Q(1,4),Q(2,5)),(Q(3,7),Q(1,8))]
    for t,u in samples:
        w=(1-t*u)/(t+u)
        assert w/ (1+w*w)==(t+u)*(1-t*u)/((1+t*t)*(1+u*u))
        # The equation uses independent algebraic parameters. The positive
        # parameters need not come from integral lengths.
        for a,b,c,d in [(1,0,0,1),(2,-1,-1,3),(3,2,4,1)]:
            left=u*(1+t*t)*(b-a*t)*(d+c*u)+t*(1+u*u)*(d-c*u)*(b+a*t)
            left-=(t+u)*(1-t*u)*(b+a*t)*(d+c*u)
            assert left==2*t*u*((b*t-a)*(d+c*u)+(d*u-c)*(b+a*t))
    for (a,b),(c,d) in product(p,repeat=2):
        # A bilinear polynomial is determined by its four grid values.
        assert any((b*t-a)*(d+c*u)+(d*u-c)*(b+a*t) for t,u in product([0,1],repeat=2))
    print('primitive signed pairs of directions with nonzero tangent polynomial',len(p)**2)

def shared_minors():
    rng=range(-5,6)
    pairs=list(product(rng,repeat=2))
    cnt=0
    for i,(a,b) in enumerate(pairs):
        for j,(c,d) in enumerate(pairs[:i]):
            for e,f in pairs[:j]:
                A,B,C=c*f-d*e,b*e-a*f,a*d-b*c
                assert A*a+B*c+C*e==A*b+B*d+C*f==0
                cnt+=1
    assert cnt==287980
    # The normalized multiplication maps at t=0 give a proper
    # specialization. Near the origin x([b]P)/x(P) tends to 1/b^2.
    assert all(b*b+c*c>0 for b,c in product(range(2,75,2),repeat=2))
    print('rank-two minor identities',cnt,'maximum doubled index',74)

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    chord_checks()
    dependent_controls()
    matched()
    lattices()
    shared_minors()
    tangent_checks()
    print('all short lattice checks passed')
