"""Local tests for cuboid_shared_rank.md. Use Python with Sage and assertions.
These are local configurations or two-face controls, never full rational boxes.
"""
from collections import Counter
from fractions import Fraction
from math import gcd, isqrt
from pathlib import Path
from itertools import product
from sage.all import Qp, GF, EllipticCurve, prime_range

def norms():
    stats=Counter()
    for line in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        z,x,y,D=map(abs,map(int,line.split()[:4]))
        g,f=isqrt(x*x+z*z),isqrt(y*y+z*z)
        t=Fraction(z*D,f*g+x*y)
        r,s=Fraction(z,x+g),Fraction(z,y+f)
        a,b,c,d=r.numerator,r.denominator,s.numerator,s.denominator
        H,J=(a*c)**2+(b*d)**2,(a*d)**2+(b*c)**2
        U,V,Z=gcd(x,D),gcd(y,D),gcd(z,D)
        delta=1+z%2
        L,M=isqrt(H//(delta*U*V)),isqrt(J//(delta*U*V))
        assert gcd(L,M)==1 and t==Fraction(M,L)
        W=D//(U*V*Z)
        r_z=z//(gcd(x,z)*gcd(y,z)*Z)
        eps=2 if (z&-z)>max(x&-x,y&-y) else 1
        assert L*M*eps==Z*Z*r_z*W
        stats[eps,W>1]+=1
    print('98 two-face controls, L*M and t, by (epsilon, W>1)',dict(stats))
    assert sum(stats.values())==98

def pack(F,legs,D):
    fs=[(D*D-i*i).sqrt() for i in legs]
    for signs in product((1,-1),repeat=3):
        signed=[f*e for f,e in zip(fs,signs)]
        t=[]
        for i in range(3):
            j,k=(i+1)%3,(i+2)%3
            a=legs[i]*D
            b=legs[j]*legs[k]
            h=signed[j]*signed[k]
            t.append(a/(h+b))
            assert (a*(1-t[i]**2)-2*b*t[i]).valuation()>18
        u,v,w=t
        assert (u*v+v*w+w*u-1).valuation()>18
        yield t

def dyadic():
    F=Qp(2,prec=130)
    stats=Counter()
    for a in range(2,9):
        for b in range(a+2,a+9):
            for i,j,k in ((1,1,1),(7,3,5),(3,5,7),(11,7,3)):
                legs=[F(i),F(j)*2**a,F(k)*2**b]
                D=sum(l*l for l in legs).sqrt()
                for u,v,w in pack(F,legs,D):
                    t=[(u-1)/(u+1),(v-1)/(v+1),-w]
                    depths=[abs(z.valuation()) for z in t]
                    assert depths==[a+b-1,b-a-1,b-a-1]
                    assert (1-u).valuation()+(1-v).valuation()+(1-w).valuation() in (
                        a+b+b-a, 2, 2+2*a)
                    stats[tuple(int(z.valuation()>0) for z in t)]+=1
    print('2-adic translated sign patterns',dict(stats),'total',sum(stats.values()))

def residual():
    counts=Counter()
    for p in prime_range(5,150):
        if p%4!=1:continue
        F=Qp(p,prec=120)
        for e in range(1,6):
            for b in range(e):
                # z is a unit, y chosen from the body. At b=0 choose
                # a pair of nonzero residues giving a unit third edge.
                D=F(p)**e
                for r in range(1,p):
                    x=F(p)**b*r
                    u=D*D-x*x-1
                    if u.valuation()==0 and u.is_square():break
                else:continue
                y=u.sqrt()
                for ts in pack(F,[x,y,F(1)],D):
                    v=[t.valuation() for t in ts]
                    assert list(map(abs,v))==[e+b,e-b,e-b]
                    poles=sum(z<0 for z in v)
                    assert poles in (1,3)
                    assert sum((1-t).valuation() for t in ts)%2==(e-b)%2
                    counts[b>0,poles]+=1
    print('odd body prime with excess, by (also shared, poles)',dict(counts))
    assert len(counts)==4

def edge_residual():
    counts=Counter()
    for p in prime_range(3,90):
        F=Qp(p,prec=120)
        for e in range(1,5):
            for b in range(e):
                x,y=F(p)**e,F(p)**b
                if b==0:
                    for r in range(1,p):
                        if F(1+r*r).valuation()==0 and F(1+r*r).is_square():
                            y=F(r)
                            break
                    else:continue
                z=F(1)
                D=(x*x+y*y+z*z).sqrt()
                for u,v,w in pack(F,[x,y,z],D):
                    assert abs(u.valuation())==e-b
                    assert (1-v*v).valuation()==e-b and (1-w*w).valuation()==e+b
                    assert v.valuation()==w.valuation()==0
                    assert (v*w-(1 if u.valuation()>0 else -1)).valuation()>0
                    assert sum((1-t).valuation() for t in (u,v,w))%2==0
                    counts[b>0,u.valuation()<0]+=1
    print('odd edge prime with excess, by (also shared, pole)',dict(counts))
    assert len(counts)==4

def cm():
    # Enumerate the actual reduced points using a rational model or its twist.
    # i acts on the twist. No p-adic logarithms or rank computations enter.
    stats=Counter()
    rows=[]
    for p in prime_range(5,252):
        if p%4!=1:continue
        F=GF(p)
        i=F(-1).sqrt()
        nonsquare=F.multiplicative_generator()
        curves={d:EllipticCurve(F,[-d*d,0]) for d in (F(1),nonsquare)}
        row=Counter()
        for r in F:
            if not r or r*r==1:continue
            a=(r+1/r)/2
            b=(r-1/r)/(2*i)
            assert a*a+b*b==1 and b
            t=1/r
            assert r.is_square()==(2*(1+a)).is_square()
            d=F(1) if (t-t**3).is_square() else nonsquare
            E=curves[d]
            P=E(-d*t,(d**3*(t-t**3)).sqrt())
            S,T,U=E(0,0),E(d,0),E(-d,0)
            IP=E(-P[0],i*P[1])
            assert (IP+S)[0]==-d/t and IP[0]==d*t
            order=P.order()
            odd=order//(order & -order)
            Q=odd*P
            ok=Q in (T,U)
            assert not ok or t.is_square()
            if ok:
                assert odd*IP in (T,U) and odd*(P+IP)==S
            row['tested']+=1
            row['square']+=int(t.is_square())
            row['torsion']+=int(ok)
            assert not ok or (P.order()%4==2)
            if p<=29:
                for M,N in product(range(8),repeat=2):
                    hit=M*P+N*IP
                    if (M%2==N%2==1 and hit==S) or ((M+N)%2 and hit in (T,U)):
                        assert ok
                        row['direct positives']+=1
        assert row['tested']==p-3
        stats.update(row)
        rows.append((int(p),row['tested'],row['square'],row['torsion']))
    print('CM triples (p, tested, character, odd multiple T/U)',rows)
    print('CM totals',dict(stats))
    assert 0<stats['torsion']<stats['square']<stats['tested']

def faces():
    # Scale the distinguished edge to 1. The other edges are j and i*j.
    # Negating D or the choice of i permutes the cases or adds a root
    # translation. Loop over both D signs to include all abscissas.
    total=Counter()
    for p in prime_range(5,401):
        if p%4!=1:continue
        F=GF(p)
        i=F(-1).sqrt()
        E=EllipticCurve(F,[-1,0])
        S,T,U=E(0,0),E(1,0),E(-1,0)
        R=E(-i,(2*i).sqrt())
        V=E(i,(-2*i).sqrt())
        assert 2*R==2*V==S and R+V in (T,U) and R-V in (T,U)
        counts=Counter()
        for j in F:
            if not j:continue
            k=i*j
            if not (1+j*j).is_square() or not (1+k*k).is_square():continue
            a,b=(1+j*j).sqrt(),(1+k*k).sqrt()
            assert (a+i*b)**2==(1+i)**2*(a*b-j*k)
            for g in set([a*b,-a*b]):
                for D in (-1,1):
                    t=D/(g+j*k)
                    assert t.is_square() and (t-t**3).is_square()
                    P=E(-t,(t-t**3).sqrt())
                    n=P.order()
                    Q=(n//(n&-n))*P
                    if Q in (T,U):label='TU'
                    elif Q==S or not Q:label='O/S'
                    elif 2*Q==S:label='4S'
                    elif 4*Q==S:label='8S'
                    else:label='other'
                    if p%8==5:assert label in ('O/S','TU')
                    counts[label]+=1
                    total[int(p%8),label]+=1
        if p in (5,13,17,41):assert not counts['TU']
        if p in (5,13,17,29,41):print('primitive face',p,dict(counts))
    print('face reduction totals by (p mod 8, type)',dict(total))

if __name__=='__main__':
    norms()
    dyadic()
    residual()
    edge_residual()
    cm()
    faces()
