"""Exact, small instances of the constructive exceptional-curve search.
Run with Sage Python. The tower and the earlier search intervals are never evaluated.
"""
from collections import Counter
from itertools import product
from math import gcd, isqrt, prod
from pathlib import Path
from sage.all import (ZZ, QQ, PolynomialRing, Zmod, GF, identity_matrix,
                      matrix, vector, next_prime)

R = PolynomialRing(ZZ, names=('x','y'))
x,y = R.gens()
stats = Counter()

def val(F,u,v):
    return sum(c*u**int(i)*v**int(j) for (i,j),c in F.dict().items())

def monomials(e):
    return [(i,t-i) for t in range(e) for i in range(t+1)]

def jet(F,p,alpha,beta,m):
    """Power series for dependent y, with x=alpha+T, mod (p^m,T^m)."""
    p,alpha,beta=map(ZZ,(p,alpha,beta))
    mod=p**m
    assert F(alpha,beta)%p==0 and F.derivative(y)(alpha,beta)%p
    b=beta
    for j in range(1,m):
        q=p**(j+1)
        b=(b-F(alpha,b)*F.derivative(y)(alpha,b).inverse_mod(q))%q
        assert F(alpha,b)%q==0
    S=PolynomialRing(Zmod(mod),'T')
    T=S.gen()
    u,v=T+alpha,S(b)
    inv=F.derivative(y)(alpha,b).inverse_mod(mod)
    for j in range(1,m):
        v -= inv * val(F,u,v)[j]*T**j
    assert val(F,u,v).truncate(m)==0
    return u,v

def relation(F,p,alpha,beta,swap=False):
    """Lift the residue alone, with no rational point as input.
    The lattice rows are coefficient vectors, not curve points."""
    if swap:
        F=F(y,x)
        alpha,beta=beta,alpha
    e=int(F.total_degree())
    mons=monomials(e)
    m=len(mons)
    assert 2*m==e*(e+1)
    p=ZZ(p)
    u,v=jet(F,p,alpha,beta,m)
    jets=[u**i*v**j for i,j in mons]
    C=matrix(ZZ,[[ZZ(f[j]) for j in range(m)] for f in jets])
    B=identity_matrix(ZZ,m)
    idx=ZZ(1)
    for j in range(m):
        # Intersect the current row lattice with one congruence kernel.
        z=B*C.column(j)
        q=p**(m-j)
        h,k=min((a.gcd(q),i) for i,a in enumerate(z))
        if h==q:
            continue
        step=q//h
        mul=(z[k]//h).inverse_mod(step)
        for i in range(m):
            if i!=k:
                B.add_multiple_of_row(i,k,-((z[i]//h*mul)%step))
        B.rescale_row(k,step)
        idx*=step
    assert abs(B.det())==idx and idx<=p**(m*(m+1)//2)
    C1=B*C
    assert all(a%p**(m-j)==0 for j in range(m) for a in C1.column(j))
    # NTL with fp=None requests integer arithmetic. Verify the output
    # using the original congruences and the actual coefficient size.
    A=B.LLL(delta=0.99,algorithm='NTL:LLL',fp=None)[0]
    assert any(A) and all(a%p**(m-j)==0 for j,a in enumerate(A*C))
    bound=max(map(abs,A))
    assert bound**4 <= 2**m*p**(2*(m+1))
    G=sum(a*x**i*y**j for a,(i,j) in zip(A,mons))
    assert G and G.total_degree()<e
    stats['lattices']+=1
    stats['swapped']+=int(swap)
    stats['max_dimension']=max(m,stats['max_dimension'])
    return (G(y,x) if swap else G),bound

def rational_intersection(F,G):
    """Discard a non-coprime pair. No irreducibility oracle is used."""
    if not G or F.gcd(G).total_degree()>0:
        stats['discarded']+=1
        return set()
    coords=[]
    for v0 in (y,x):
        A=F.resultant(G,v0)
        assert A
        if not A.total_degree():
            return set()
        assert A.total_degree()<=2*F.total_degree()*max(1,G.total_degree())
        coords.append(A.univariate_polynomial().roots(ring=QQ,multiplicities=False))
    stats['coordinate_trials']+=prod(map(len,coords))
    return {(a,b) for a,b in product(*coords) if F(a,b)==0 and G(a,b)==0}

def height(a,b):
    r=QQ(a).denominator().lcm(QQ(b).denominator())
    return max(r,abs(r*a),abs(r*b))

def small_points(F,H):
    pts=set()
    for r in range(1,H+1):
        for u in range(-H,H+1):
            for v in range(-H,H+1):
                if gcd(r,u,v)==1 and F(QQ(u)/r,QQ(v)/r)==0:
                    pts.add((QQ(u)/r,QQ(v)/r))
    return pts

def disks(F,p):
    # Enumerate every affine smooth residue, including vertical tangents.
    K=GF(p)
    S=PolynomialRing(K,'s')
    s=S.gen()
    for a in range(p):
        f=val(F,K(a),s)
        for b in (f.roots(multiplicities=False) if f else K):
            b=int(b)
            if F.derivative(y)(a,b)%p:
                yield a,b,False
            elif F.derivative(x)(a,b)%p:
                yield a,b,True

def prefix(F,p,H):
    # For these tiny controls replace the very large sufficient prime threshold
    # by the exact strict inequality for every computed auxiliary polynomial.
    e=int(F.total_degree()); m=e*(e+1)//2
    pts=set()
    for v0 in (x,y):
        pts |= rational_intersection(F,F.derivative(v0))
    nsing=sum(F.derivative(x)(a,b)==F.derivative(y)(a,b)==0 for a,b in pts)
    nd=0
    for a,b,swap in disks(F,p):
        G,B=relation(F,p,a,b,swap)
        assert m*B*H**(e-1)<ZZ(p)**m
        pts |= rational_intersection(F,G)
        nd+=1
    recovered={(a,b) for a,b in pts if height(a,b)<=H}
    direct=small_points(F,H)
    assert recovered==direct,(F,direct-recovered,recovered-direct)
    print('full affine test',F,'p',p,'height',H,'smooth disks',nd,
          'singular',nsing,'recovered',len(recovered))
    stats['recovered']+=len(recovered)

def decode(a,b):
    # a=x/r, b=z/r with r^2=x^2+y^2. Use only positive roots.
    if not (0<a<1 and b>0):
        return False
    return all(QQ(v).is_square() for v in (1-a*a,1+b*b,a*a+b*b,1-a*a+b*b))

def archived():
    data=Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]
    p=ZZ(next_prime(2**22))
    for i,line in enumerate(data):
        a,b,d,D=map(abs,map(int,line.split()[:4]))
        r=isqrt(a*a+b*b)
        assert r*r==a*a+b*b
        u,v=QQ(a)/r,QQ(d)/r
        assert height(u,v)<=D and not decode(u,v)
        if i>=12:
            continue
        e=2+i%5
        # These deliberately planted graph curves exercise projection and
        # recovery only. They are not claimed to be Vojta exceptions.
        F=r*y-d+(r*x-a)**e
        if i%2:
            F=r*x-a+(r*y-d)**e
        assert F(u,v)==0
        alpha,beta=(n*ZZ(r).inverse_mod(p)%p for n in (ZZ(a),ZZ(d)))
        G,B=relation(F,p,alpha,beta,i%2==1)
        m=e*(e+1)//2
        assert m*B*D**(e-1)<p**m
        assert G(u,v)==0 and (u,v) in rational_intersection(F,G)
        stats['planted']+=1
    print('two-face decodes rejected',len(data),'planted recoveries',stats['planted'],'prime',p)

def bad_prime_and_factors():
    # A cusp, a repeated component and two rational points lost at the
    # first prime. One has a bad denominator and the other a bad gradient.
    F=y**2-x**3
    assert (QQ(0),QQ(0)) in rational_intersection(F,F.derivative(y))
    assert not rational_intersection(F**2,F)
    p=ZZ(65537)
    q=ZZ(next_prime(p))
    for t in (QQ(1)/p,QQ(p)):
        a,b=t**2,t**3
        r=a.denominator().lcm(b.denominator())
        assert r%p==0 or (r*b)%p==0
        assert (r*r*b)%q!=0
        # Use a larger good prime for the strict archimedean gap.
        q=ZZ(next_prime(p**8))
        G,B=relation(F,q,ZZ(a*r)*r.inverse_mod(q)%q,ZZ(b*r)*r.inverse_mod(q)%q)
        assert 6*B*height(a,b)**2<q**6 and (a,b) in rational_intersection(F,G)
        stats['bad_prime_recoveries']+=1
    assert rational_intersection(y**2-x**2-1,y-x)==set()
    assert rational_intersection(x*y-1,x*y-x)=={(QQ(1),QQ(1))}
    print('singularity, repeated component, denominator, gradient and degree-drop checks passed')

def constants():
    # Maxima and exponents only. The conditional tower is never materialized.
    for l in (240,696,1000,10**6):
        assert (l**4+2)*(l+1)**2<=l**7
        assert l**2+l+1 <=2*l**2
        assert l+2*l*l*(l+2)+l<=l**4
        assert 2*(2*l*l)**2<=2**(l.bit_length()*5)
        for e in (2,3,6,l):
            m=e*(e+1)//2
            assert e*(e-1)<=2*m
            assert 5*m<16*(m-2)
            assert 2*(m+1)+m+(m-2)==4*m
            assert e*e+1 < 8*(l*l+1)
    assert 24*29==696
    print('symbolic size and count inequalities passed')

if __name__=='__main__':
    assert __debug__
    constants()
    for F,p,H in [(x*x+y*y-1,101,7),(y*y-x**3,53,9),
                  (y*y-x**3-x*x,59,10),(y-x**4,47,16),(y*y-x**3+25*x,101,12)]:
        prefix(F,p,H)
    bad_prime_and_factors()
    archived()
    print('check totals',dict(stats))
    print('all curve cover checks passed')
