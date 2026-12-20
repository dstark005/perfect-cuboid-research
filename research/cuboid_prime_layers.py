"""Finite local controls for powers of the elimination equation."""
from sage.all import GF, matrix, PolynomialRing, binomial, ZZ
from math import factorial


def check_power(p, m):
    # W = (x) in a length-two vector over Fp, P = p.
    # F=x^(mP). Through order P-1 there are no nonconstant translates.
    # Q=Fp[x]/x^(mP) after ignoring the free slot. Every layer gives
    # the full Fp[e]/e^P via reduction of f(x+e) modulo x.
    K = GF(p)
    A = matrix(K,m*p,m*p)
    for j in range(m):
        for r in range(p):
            for k in range(m*p):
                if k >= r and k-r == j*p:
                    A[j*p+r,k] = binomial(k,r)
    assert A.rank() == m*p
    assert all(K(binomial(m*p,r)) == 0 for r in range(1,p))
    # Difference between cutting before P and including weight P.
    assert K(binomial(m*p,p)) == K(m) != 0
    print('translation',p,m,'residual rank',A.rank(),'coefficient at order P',K(m))


def check_embedded(p,t):
    # Derivatives of F = x^(2P) (a^(tP-1) z + x^(tP)).
    # All variables are base slots, so translation is ordinary addition.
    K = GF(p)
    R = PolynomialRing(K,names='x,a,z')
    x,a,z = R.gens()
    f = x**(2*p)*(a**(t*p-1)*z + x**(t*p))
    for b in (1,p+1):
        H = set()
        for i in range(b+1):
            for j in range(b-i+1):
                for l in range(min(b-i-j,1)+1):
                    D = R.zero()
                    for (m,n,r),c in f.dict().items():
                        if m>=i and n>=j and r>=l:
                            D += c*binomial(m,i)*binomial(n,j)*binomial(r,l)*x**(m-i)*a**(n-j)*z**(r-l)
                    if D:
                        H.add(D)
        X = 2*p if b == 1 else p
        assert x**X*a**(t*p-1) in {h.lc()**(-1)*h for h in H}
        assert min(min(k[0] for k in h.dict()) for h in H) == X
        spec = [h(x,0,0) for h in H if h(x,0,0)]
        assert min(min(k[0] for k in h.dict()) for h in spec) == (t+X//p)*p
        assert f-z*(x**(2*p)*a**(t*p-1)) == x**((t+2)*p)
        print('embedded p,t,order',p,t,b,'generic x order',X,'after a=z=0',min(min(k[0] for k in h.dict()) for h in spec))


def simplex(p,n,weights):
    P = p**(n-1)
    table = [1]+[0]*(P-1)
    product = 1
    for i in weights:
        w = p**i
        product *= w
        for j in range(w,P):
            table[j] += table[j-w]
    assert sum(table)*factorial(len(weights))*product >= P**len(weights)
    print('strict simplex',p,n,weights,sum(table))


if __name__ == '__main__':
    assert __debug__
    for p in (7,11,17):
        check_power(p,4)
        check_embedded(p,3)
        simplex(p,4,[0,0,1,2,3])
    for n,u in ((11,6999950000),(12,447968000000000000)):
        c = 2*n
        print('n',n,'maximum exponent multiplier bits',ZZ(factorial(c)*u**c).nbits())
    print('all layer checks passed')
