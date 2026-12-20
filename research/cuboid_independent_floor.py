"""Verify rational curves and the two signs directly by Sage group addition."""
from sage.all import QQ, ZZ, EllipticCurve, version
from math import gcd


def height(t):
    return max(abs(t.numerator()), t.denominator())


def check(a,b,use_sage):
    t = QQ(a)/b
    u,v = (2*t*t-1)/3,(2/t**2-1)/3
    br = (b*b-2*a*a)*(2*b*b-a*a)
    assert br%8 not in [0,1,4]
    delta = 3*br*(b*b+a*a)
    f = u**3-u
    assert f>0 and f==t**6*(v**3-v) and (f*delta).is_square()
    x = (t**4-7*t*t+1)/(3*(1-t**4))
    c = lambda t: (t*t+3*t+1)**2/(3*(1+t)**2*(1+t*t))
    p,q = c(t),c(-t)
    assert 0<q<p<1 and x*x==p*q and x>0
    assert not (1-p*p).is_square() and not (1-q*q).is_square()
    assert ((1-p*p)*(1-q*q)).is_square()
    assert (delta*p*(1-p*p)).is_square() and (delta*q*(1-q*q)).is_square()
    assert 6*min(height(u),height(v))>=b**2 and max(height(u),height(v))<=3*b**2
    assert 27*height(p)>=b**4 and max(height(p),height(q),height(x))<=25*b**4
    assert delta<=12*b**6
    if use_sage:
        m = ZZ(delta).squarefree_part()
        E = EllipticCurve(QQ,[-m**2,0])
        y = m*(m*f).sqrt()
        P,Q = E(m*u,y),E(m*v,y/t**3)
        assert (P+Q)[0]==-m*p and (P-Q)[0]==-m*q
        assert 2*P==(P+Q)+(P-Q) and 2*Q==(P+Q)-(P-Q)
        assert all(R[0]!=0 for R in (P,Q,P+Q,P-Q))
    return x


if __name__=='__main__':
    assert __debug__
    print(version())
    rows = set()
    sample = 0
    for b in range(1200,1232):
        for a in range(1,b//10):
            if gcd(a,b)!=1:
                continue
            use = sample<64 and a%7==1
            x = check(a,b,use)
            sample += int(use)
            assert x not in rows
            rows.add(x)
    print(f'distinct projections={len(rows)} Sage full group comparisons={sample}')
    assert sample==64
    print('all independent projection checks passed')
