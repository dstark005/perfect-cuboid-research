"""Fixed-degree disk tests for the conditional cover. Run in Sage Python.
Small controls only. Neither a transfer proof nor a global range scan."""
from fractions import Fraction as Q
from math import isqrt
from collections import Counter
from pathlib import Path
from sage.all import ZZ, QQ, matrix, identity_matrix, next_prime
from cuboid_curve_cover import (x,y,jet,monomials,disks,height,
                               small_points,rational_intersection)

counts=Counter()


def parameters():
    b=2**25
    n=6000
    j=b*(n+300)*364*1001
    u=5*j
    assert j==77023970485862400 and u==385119852429312000
    assert j<=u and b+60<=u and u+9<=386*10**15
    assert 386*10**15+47<390*10**15<4*10**17
    assert 48*4*10**9+4<b*n
    assert b*(n+4)<b*10**17
    k=2**48
    m=(k+1)*(k+2)//2
    assert 10**6<k and k*(k+1)<2*m
    assert 4*k*k<=8*m
    assert 5*m<16*(m-2)
    assert 24*2**41<2**46 and Q(24,2**46)==Q(3,2**43)
    print('log2(B)',j,'log2(log2(K))',u,'coefficient margin in bits',b*n-48*4*10**9)
    print('fixed degree',k,'lattice dimension',m,'record exponent',Q(24,2**46))
    dim=257*258//2
    assert dim==33153 and 2*256*513==262656
    assert 5*dim+4*262656<20*(2*dim-2)
    assert 29*16<512 and 1026<2**25
    assert (2**512+1)**512<=2**(512*513)
    print('smaller lattice dimension',dim,'record exponent',Q(29,512))
    # Smaller integer analogues independently check the floor-root conversion.
    for r in [1,2,3,4,5,6]:
        for a in [2,3,11,104]:
            for H in [a**(2**r),a**(2**r)+1,(a+1)**(2**r)-1]:
                Y=H
                for _ in range(r): Y=isqrt(Y)
                assert Y**(2**r)<=H<(Y+1)**(2**r)
                assert H**2<=Y**(4*2**r)
                counts['floor tests']+=1


def capped_relation(F,p,alpha,beta,swap,k):
    # The number of monomials depends on the degree cap, not deg(F).
    assert k<F.total_degree()
    if swap:
        F=F(y,x)
        alpha,beta=beta,alpha
    p=ZZ(p)
    mons=monomials(k+1)
    m=(k+1)*(k+2)//2
    assert m==len(mons)
    u,v=jet(F,p,alpha,beta,m)
    powers=[u**i*v**j for i,j in mons]
    C=matrix(ZZ,[[ZZ(f[j]) for j in range(m)] for f in powers])
    B=identity_matrix(ZZ,m)
    idx=ZZ(1)
    for j in range(m):
        z=B*C.column(j)
        q=p**(m-j)
        h,pivot=min((g.gcd(q),i) for i,g in enumerate(z))
        if h==q: continue
        step=q//h
        inv=(z[pivot]//h).inverse_mod(step)
        for i in range(m):
            if i!=pivot:
                B.add_multiple_of_row(i,pivot,-((z[i]//h*inv)%step))
        B.rescale_row(pivot,step)
        idx*=step
    assert abs(B.det())==idx and idx<=p**(m*(m+1)//2)
    a=B.LLL(delta=0.99,algorithm='NTL:LLL',fp=None)[0]
    assert any(a)
    assert all(h%p**(m-j)==0 for j,h in enumerate(a*C))
    bound=max(map(abs,a))
    assert bound**4<=2**m*p**(2*(m+1))
    G=sum(t*x**i*y**j for t,(i,j) in zip(a,mons))
    assert G and G.total_degree()<=k
    counts['lattices']+=1
    counts['swapped']+=int(swap)
    counts['degree gap at least two']+=int(F.total_degree()>k+1)
    return (G(y,x) if swap else G),bound


def exhaustive(F,k,p,H):
    assert [(g.total_degree(),e) for g,e in F.factor()]==[(F.total_degree(),1)]
    m=(k+1)*(k+2)//2
    seen=set()
    for coord in (x,y): seen.update(rational_intersection(F,F.derivative(coord)))
    for a,b,swap in disks(F,p):
        G,B=capped_relation(F,p,a,b,swap,k)
        assert m*B*H**k<ZZ(p)**m
        seen.update(rational_intersection(F,G))
    direct=small_points(F,H)
    assert {P for P in seen if height(*P)<=H}==direct
    counts['prefix rational points']+=len(direct)
    print('recovered all',len(direct),'at height',H,'for',F,'degree cap',k,'prime',p)


def squared_ratios():
    for i,s in enumerate(Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:13]):
        a,b,c,D=map(abs,map(int,s.split()[:4]))
        assert a*a+b*b+c*c==D*D
        assert isqrt(b*b+c*c)**2!=b*b+c*c
        u,v=QQ(a*a)/c**2,QQ(b*b)/c**2
        h=height(u,v)
        assert h<=D**2
        k=2+i%2
        F=(c*c*y-b*b)-(c*c*x-a*a)**(k+2)
        assert F(u,v)==0
        p=ZZ(next_prime(h**8))
        aa=ZZ(a*a)*ZZ(c*c).inverse_mod(p)%p
        bb=ZZ(b*b)*ZZ(c*c).inverse_mod(p)%p
        G,B=capped_relation(F,p,aa,bb,False,k)
        m=(k+1)*(k+2)//2
        assert m*B*h**k<p**m and (u,v) in rational_intersection(F,G)
        squares=(u/(1+u+v),v/(1+u+v),1/(1+u+v))
        assert squares==tuple(QQ(r*r)/D**2 for r in (a,b,c))
        assert not (squares[1]+squares[2]).is_square()
        counts['two-face ratio recoveries']+=1


if __name__=='__main__':
    if not __debug__: raise RuntimeError('enable assertions')
    parameters()
    for F,k in [(y**2-x**3,2),(x**5+y**3-1,2),(y**2-x**5,3),(y-x**6,3),
                (x-y**5,2),(y**2-x**3-2*x**2,2)]:
        exhaustive(F,k,43,7)
    squared_ratios()
    print('tests',dict(counts))
    print('all relative Witt cover checks passed')
