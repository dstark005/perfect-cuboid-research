"""Independent rotation-index tests, executed with Sage's Python on Z840.

The small boxes in the archive are controls. Each one lacks a face.
"""
from collections import Counter
from fractions import Fraction as Fr
from itertools import product
from pathlib import Path
from math import gcd, isqrt
from sage.all import EllipticCurve, QQ, ZZ, prime_range


def sf(x):
    return ZZ(x).squarefree_part()


def half_test(t, m):
    assert t > 1
    return ((m*t).is_square() and (m*(t+1)).is_square()
            or t.is_square() and ((t+1)/2).is_square())


def halve(R, m, test):
    E = R.curve()
    # R is on the identity component. Only O and (m,0) can be the shift.
    answers = []
    for T in (E(0), E(m,0)):
        roots = (R+T).division_points(2)
        assert len(roots) in (0,4)
        assert all(2*r == R+T for r in roots)
        answers += roots
    assert len(answers) == (4 if test else 0)
    return answers[0] if answers else None


def point(E, t, m):
    X = m*t
    return E(X,(X**3-m**2*X).sqrt())


def rotation(x,y,z,D,check):
    x,y,z,D = map(ZZ,(x,y,z,D))
    g,k = ZZ(isqrt(x*x+z*z)), ZZ(isqrt(x*x+y*y))
    assert g*g == D*D-y*y and k*k == D*D-z*z
    assert not (y*y+z*z).is_square()
    c,v = (g*k+y*z)/D**2,(g*k-y*z)/D**2
    u,w = (D+k)/(x+g),(x+g)/(D-k)
    m = sf(g*k+y*z)
    E = EllipticCurve(QQ,[-m*m,0])
    A,B = point(E,u,m),point(E,w,m)
    P,Q = A+B,A-B
    assert sorted([P[0]/m,Q[0]/m]) == sorted([1/c,1/v])
    assert c.denominator()*v.denominator()==D**2
    ay,az = sf((D+g)*(x+k)),sf((D+k)*(x+g))
    assert gcd(ay,az)==1 and ay*az==m
    assert (A[0]/ay).is_square() and (B[0]/ay).is_square()
    a,b = x//gcd(x,D),D//gcd(x,D)
    d = (1+a%2)*gcd(m,b)
    assert P[0].is_square() and Q[0].is_square()
    assert ((P[0]+m)/d).is_square() and ((Q[0]+m)/d).is_square()
    ha,hb,hp = half_test(u,m),half_test(w,m),d==1
    assert hp==half_test(1/c,m)==half_test(1/v,m)
    assert not (ha or hb) or min(ay,az)==1
    J = 1+int(ha)+int(hb)+int(hp)
    assert J in [1,2,4]
    if check:
        U,V,W = [halve(R,m,t) for R,t in [(A,ha),(B,hb),(P,hp)]]
        if J==4: basis=(U,V)
        elif ha: basis=(U,B)
        elif hb: basis=(A,V)
        elif hp: basis=(A,W)
        else: basis=(A,B)
    else: basis=()
    if m**15 > 2**46*D**6:
        assert not (ha and hb) or m**6 <= 2**19*D**3
        assert not (ha or hb) or m**3 <= 2**10*D**2
        assert not hp or m**3 <= 2**11*D**3
        return int(2*J),int(m),basis
    return 0,int(m),basis


def finite_witnesses(basis,m,ct):
    # For every projective coefficient direction mod ell, find at least one
    # good reduction for each allowed rational 2-torsion shift where division fails.
    # This is independent of the matrix enumeration and halving test.
    def add(P,Q,p):
        if P is None: return Q
        if Q is None: return P
        x,y=P
        X,Y=Q
        if x==X:
            if (y+Y)%p==0: return None
            h=(3*x*x-m*m)*pow(2*y,-1,p)%p
        else:
            h=(Y-y)*pow(X-x,-1,p)%p
        s=(h*h-x-X)%p
        return (s,(h*(x-s)-y)%p)
    def mul(n,P,p):
        R=None
        while n:
            if n%2: R=add(R,P,p)
            n//=2
            P=add(P,P,p)
        return R
    def reduce(P,p):
        x,y=P.xy()
        if not x.denominator()%p: return None
        return tuple(int(t.numerator())*pow(int(t.denominator()),-1,p)%p for t in (x,y))
    need = {(l,a,b) for l in [2,3,5] for a,b in [(0,1)]+[(1,j) for j in range(l)]}
    shifts={e:set(range(4)) for e in need if e[0]==2}
    for pp in prime_range(3,2000):
        p=int(pp)
        if m%p==0: continue
        N = p+1
        if p%4==1:
            squares={j*j%p for j in range(1,p)}
            for j in range(p):
                y=(j*j-m*m)*j%p
                if y: N += 1 if y in squares else -1
        assert N%4==0
        X,Y = [reduce(P,p) for P in basis]
        assert mul(N//2,X,p) is None and mul(N//2,Y,p) is None
        for l in {e[0] for e in need}:
            if l==2:
                # Track the same rational torsion shift at all primes, using
                # the three shifted squares, valid also at a root of order 2.
                tors = [None,(0,0),(m%p,0),(-m%p,0)]
                squares = {i*i%p for i in range(p)}
                def image(R):
                    if R is None: return True
                    x=R[0]
                    deltas=[(x-v)%p for v in [0,m,-m]]
                    return all(v in squares for v in deltas)
                for e in list(need):
                    k,a,b=e
                    if k!=2: continue
                    R=add(mul(a,X,p),mul(b,Y,p),p)
                    shifts[e] &= {j for j,T in enumerate(tors) if image(add(R,T,p))}
                    if not shifts[e]:
                        need.remove(e)
                        ct['test directions']+=1
                        ct['max witness prime']=max(ct['max witness prime'],p)
                continue
            if N%(4*l): continue
            H=N//(2*l)
            Z,W=mul(H,X,p),mul(H,Y,p)
            for e in list(need):
                k,a,b=e
                if k==l and add(mul(a,Z,p),mul(b,W,p),p) is not None:
                    need.remove(e)
                    ct['test directions']+=1
                    ct['max witness prime']=max(ct['max witness prime'],p)
        if not need: return
    raise AssertionError((m,need))


def matrix_controls():
    # No choice of signs or vertex ordering from the Lean check is reused.
    # Try both boundaries of the allowed scalar product for each vertex.
    ct=Counter()
    best={}
    for a,b,c,d in product(range(-6,7), repeat=4):
        j=abs(a*d-b*c)
        if not j: continue
        even = lambda x,y: x%2==y%2==0
        count=sum([even(a,b),even(c,d),even(a+c,b+d)])
        x,y = (a+c)%2,(b+d)%2
        costs=[]
        for t,u in ((1,1),(1,2),(2,2)):
            if x and not y and t<2 or y and not x and u<2: continue
            w=min(t,t+u-2) if x and y else t
            for z in (-w,w):
                costs.append(t*(a*a+c*c)+u*(b*b+d*d)+z*(a*b+c*d))
        h=min(costs)
        key=(j,gcd(a,b,c,d))
        best[key]=min(h,best.get(key,10**9))
        if h>=10: continue
        assert max(map(abs,[a,b,c,d]))<=3
        assert j==count+1 and j in (1,2,4)
        ct['index '+str(j)]+=1
    assert best[3,1]==best[4,1]==best[5,1]==10
    assert best[4,2]==8
    print('signed matrices with strict cost below 10',dict(ct))
    print('minimum costs for small Smith data',sorted((k,v) for k,v in best.items() if k[0]<=5))



def local_example():
    # Rational point from the independent two-face example at D=428521.
    m=ZZ(24521)
    E=EllipticCurve(QQ,[-m*m,0])
    P=E(29929,2968680)
    assert P[0].is_square() and ((P[0]+m)/2).is_square()
    assert not half_test(P[0]/m,m)
    assert m%8 in (1,7) and all(p%8 in (1,7) for p in m.prime_divisors())
    sets={}
    common={'O','S','T','U'}
    tors = {'O': E(0), 'S':E(0,0), 'T':E(m,0),'U':E(-m,0)}
    for R in tors.values():
        assert not (P+R).division_points(2)
    for p in prime_range(3,500):
        if m%p==0: continue
        from sage.all import GF
        F=E.change_ring(GF(p))
        # The actual finite doubling image, without descent formulas.
        image={2*R for R in F.points()}
        shifts = {tag for tag,R in tors.items() if F(P)+F(R) in image}
        assert shifts
        sets[int(p)]=sorted(shifts)
        common &= shifts
    pair=next((p,q) for p in sets for q in sets if p<q and
              not set(sets[p]).intersection(sets[q]))
    assert not common
    print('every good prime below 500 has a shift',len(sets),
          'disjoint witness shifts',[(p,sets[p]) for p in pair])


def character_basis(m):
    odd=[int(p) for p in ZZ(m).prime_divisors() if p!=2]
    columns=[-1,2]+odd
    span={}
    bound=8
    for p in odd: bound*=p
    for pp in prime_range(3,min(bound,2000)):
        p=int(pp)
        if m%p==0: continue
        vec=sum((1<<j) for j,e in enumerate(columns) if pow(e%p,(p-1)//2,p)!=1)
        while vec:
            i=vec.bit_length()-1
            if i not in span:
                span[i]=(p,vec)
                break
            vec ^= span[i][1]
        if len(span)==len(columns): break
    assert len(span)==len(columns)
    return max(p for p,v in span.values())


def main():
    matrix_controls()
    local_example()
    ct,large=Counter(),Counter()
    for row in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        x,y,z,D=map(abs,map(int,row.split()[:4]))
        I,m,basis=rotation(x,y,z,D,True)
        assert (I,m)==rotation(x,z,y,D,False)[:2]
        ct['two-face controls']+=1
        ct['max basis prime']=max(ct['max basis prime'],character_basis(m))
        if I:
            large[I]+=1
            finite_witnesses(basis,m,ct)
    assert ct['test directions']==13*sum(large.values())
    print('archive diagnostics',dict(ct),'cosine indices above trigger',dict(large))
    for q,w in [(21,809),(41,902),(144,972)]:
        g=Fr(q-4,q)-Fr(7*q-6,100000*q)
        assert g>Fr(w,1000)
        print('q',q,'tower input',65536*q+2,'log growth floor',g)
    print('all rotation index controls passed')


if __name__=='__main__':
    main()
