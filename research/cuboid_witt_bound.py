"""Check numerical subclaims of the Asiryan v2 height argument.
Run with Python 3 and gmpy2. No cuboid search or proof of the geometric inputs.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, factorial
from gmpy2 import mpz, version

s = 12
m = s-1
d = 2*m+1
A = 10**15
t = 10**12
r = 64*A
lam, delta = F(7, 50), F(t, A)
h = sum(F(1, i) for i in range(1, m+1))
hh = sum(F(1, i*i) for i in range(1, m+1))


def partial(k, b):
    """Compute the truncated simplex moments twice, by different recursions."""
    c = F(factorial(k)*factorial(b-1), factorial(b+k-1))
    direct = c*sum((-1)**(j-1)*comb(m, j)*j**(b-1)*(F(1, j)-lam)**(b+k-1)
                   for j in range(1, m+1) if F(1, j) > lam)
    z = [F(0)]*(b-m) + [F(1, j) for j in reversed(range(1, m+1))]
    row = [max(F(0), a-lam)**(b+k-1) for a in z]
    for i in range(1, b):
        # All repeated knots are zero, strictly below the truncation point.
        row = [(row[j+1]-row[j])/(z[j+i]-z[j]) if z[j+i] != z[j] else F(0)
               for j in range(b-i)]
    assert direct == c*row[0]
    return direct


def floor_scaled(x, n):
    return x*10**n // 1


def positive_section():
    p, q, v = partial(1, d), partial(2, d), partial(1, d+1)
    assert [floor_scaled(z, 10) for z in (p, q, v)] == [142811438, 10490663, 118516543]
    assert h == F(83711, 27720) and hh == F(239437889, 153679680)
    m1, m1plus = lam-h/d+p, lam-h/(d+1)+v
    m2 = lam**2-2*lam*h/d+(h*h+hh)/(d*(d+1))-q
    q8 = 8*((h*h-9*hh)/(d*(d+1))-2*delta*h/d+delta**2)
    j48 = 48*(m2+2*h/d*m1plus-2*lam*m1)
    assert -73146 < 10**6*q8 < -73145 and 73418 < 10**6*j48 < 73419
    gap = F(2*m*m, A)
    error = 2000*gap + 4000*((1+gap)**(2*m)-1) + F(8, A)
    h2 = 500*(F(1, 2)+gap)**(2*m)
    assert F(1+t, A) < F(5, 12*2*m)
    assert q8+j48-error > F(27, 10**5) and h2 < F(12, 10**5)
    margin = q8+j48-error-h2
    assert margin > F(15, 10**5)
    print("floors times 10^12 (8Q,48J,error,h2,remaining lower bound)",
          *(floor_scaled(x, 12) for x in (q8, j48, error, h2, margin)))


def contact():
    forms = [(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1),(1,1,1)]
    for a, b in combinations(forms, 2):
        assert any(abs(a[i]*b[j]-a[j]*b[i]) == 1 for i,j in combinations(range(3), 2))
    distinguished = {tuple(sorted((i, j, k))) for i, j, k in
                     [(0,1,3),(0,2,4),(1,2,5),(0,5,6),(1,4,6),(2,3,6)]}
    observed, tested = set(), 0
    for p in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]:
        for x in product(range(p), repeat=3):
            if x == (0,0,0) or (p == 2 and sum(x) > 1):
                continue
            zero = tuple(i for i, a in enumerate(forms) if sum(u*v for u,v in zip(a, x)) % p == 0)
            assert len(zero) <= 2 or zero in distinguished
            if len(zero) == 3:
                observed.add(zero)
            tested += 1
    assert observed == distinguished
    assert 7+21+3*len(distinguished) == 46
    assert t > (s+2)*(6*s+1) and 7*r < 2*t*10**12
    assert 64*t*F(99,100)-7*t-F(7*r,10**12) > 40*t
    print("unimodular pairs=21 contact triples=6 test vectors=", tested)


def degree():
    a = 7*r-32*t
    assert 4 <= a < 2**59
    assert 59*3**11+10 < 10500000
    u = mpz(a)
    lengths = [u.bit_length()]
    for _ in range(s-1):
        u *= ((u+1)*(u+2))//2
        lengths.append(u.bit_length())
    restored = s*s*(u+2)+max(a, 3*s)
    assert restored.bit_length() < 10500000
    print("a=", a, "degree bit lengths=", lengths, "restored=", restored.bit_length())


def thresholds():
    b, n0, W, L0, Us = 10500000, 2000003000, comb(s+2, 3), 4*s*s, 3*s**3*2**s
    assert W == 364 and 4*s*s < b
    assert max(92*6*r, 2**92*s, (2*Us)**s, 2160*s*L0*Us, 8*10**12).bit_length() < b
    assert 10*(2*10**9) <= 2000*b and 10*(4*10**16) <= b*(2*10**16)
    assert 2*10**9+2000+16+1 == 2000002017 < n0
    assert 60000000000000000+1 <= 10**17
    # log_2 Cdim <= b*(n0+222)*W. This is much smaller than R=2^rb.
    rb = b*(n0+300)
    assert (b*(n0+222)*W).bit_length() < rb
    assert n0+221+5 < n0+300 and (128*s*W).bit_length() < b
    # Exact index checks only. Do not construct K, X, V or a search array.
    jb = rb*W*1001
    for name, j, u, N, top in [
            ("published lemma", jb, 4*jb+1, 31*10**21, 75),
            ("modified proof", 16*rb, 18*rb, 4*10**17, 59)]:
        assert j <= u and b+60 <= u and u+9 <= N and N+8 < 2**top
        assert (100*rb).bit_length() < u
        print(name, "j=", j, "u=", u, "N=", N, "T5 input=", top)
    assert 31*10**21+8 < 2**80 and 3**29 < 2**48
    assert 2**8 > 87+48
    assert F(41,72)+F(836, 2**32) < F(569445, 10**6)
    assert 6006*(5*10**9+300)*W < 2**54
    print("published proof R bits exponent=", rb*W, "modified proof R bits exponent=", rb)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable Python assertions")
    print("gmpy2", version())
    positive_section()
    contact()
    degree()
    thresholds()
    print("all Witt numerical checks passed")
