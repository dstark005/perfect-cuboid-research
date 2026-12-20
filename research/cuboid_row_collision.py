"""Check the endpoint curve, then rebuild three distinct two-face controls.
Only exact arithmetic is used. A finite replay of the controls is not a
search for perfect cuboids.
"""
from itertools import combinations, product
from hashlib import sha256
from cuboid_dependence import (gp, Q, curve, point, independent_basis, decode,
                               profile, recover, sq)

def endpoint():
    E = gp.ellinit([0,3,0,-4,0])
    ranks, torsion = E.ellrank(), E.elltors()
    assert ranks[0] == ranks[1] == 0 and torsion[0] == 4
    assert [int(E.ellcard(p)) for p in (3,7)] == [4,4]
    squares = {t*t % 8 for t in range(8)}
    assert not any((2*x**4+3*x*x*y*y-2*y**4)%8 in squares
                   for x,y in product(range(8),repeat=2) if x%2 or y%2)
    print('endpoint curve rank bounds',ranks,'torsion',torsion,'orders 3,7 = 4,4')
    print('primitive class 2 obstruction modulo 8 verified on the first curve')

def cos(m,P):
    return Q(m*int(P[0].denominator()),int(P[0].numerator()))

def controls():
    rows = []
    lengths = []
    for j,(m,s,G,n) in enumerate([(609,Q(21,29),[-567,5292],8),
                                  (145,Q(20,29),[-144,204],2),
                                  (210,Q(840,841),[-150,1800],20)]):
        E = curve(m)
        G = gp(str(G))
        W = point(m,s)
        A = W if j<2 else gp('[490,9800]')
        if j==2: assert E.ellmul(A,-2)==W
        independent_basis(m,E,A,G)
        R = E.ellmul(G,2*n)
        P = E.elladd(W,R)
        V = E.ellsub(W,R) if j<2 else E.ellmul(R,2)
        assert (E.elladd(P,V) if j<2 else E.ellsub(E.ellmul(P,2),V)) == E.ellmul(W,2)
        c,v = sorted([cos(m,P),cos(m,V)],reverse=True)
        assert s not in (c,v)
        box = decode(c,v)
        role,data = profile(box)
        assert (role,data) == (j,(2,6,1,21,20,1,1,29))
        assert recover(box)==(c,v) and c.denominator*v.denominator==box[-1]**2
        assert c.numerator*v.numerator==box[0]**2
        rows.append((c,v))
        lengths.append(box[-1])
        digest = sha256((','.join(map(str,box))+'\n').encode()).hexdigest()
        print('role','olh'[j],'m',m,'n',n,'depths and gcds',data,
              'body bits',box[-1].bit_length(),'SHA256(x,y,z,D LF)',digest)
    assert len(set(lengths))==3
    count = 0
    for one,two in combinations(rows,2):
        for a,b in product(one,two):
            assert a*a+b*b!=1
            assert b*b!=4*a*a*(1-a*a) and a*a!=4*b*b*(1-b*b)
            count += 1
    print('distinct boxes, no generator present, cross checks passed on',count,'unordered pairs')
    # Both roots of the Gram relation in the double-angle case.
    a,b = Q(21,29),Q(20,29)
    for a,b in ((a,b),(b,a)):
        v = 2*a*b
        for w in (b,b*(4*a*a-1)):
            assert a*a+v*v+w*w-2*a*v*w==1
            assert sq(2*a*v*w) == (w==b)
    print('boundary complementary and triple-angle alternatives checked')
if __name__=='__main__':
    assert __debug__
    endpoint()
    controls()
