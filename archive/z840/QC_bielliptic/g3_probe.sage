# Can Sage 10.9 do the genus-3 Coleman/QC primitives on OUR curve H?
# H : y^2 = P(t)Q(t), degree 8 -> genus 3.
import sys
m,n = 32,7
U=m*m-n*n; V=2*m*n; W=m*m+n*n; D=U*U-V*V
R.<x> = PolynomialRing(QQ)
P = V^2*x^4 + (4*U^2-2*V^2)*x^2 + V^2
Q = W^2*x^4 + 2*D*x^2 + W^2
f = P*Q
print("fiber (%d,%d): deg f =" % (m,n), f.degree())
H = HyperellipticCurve(f)
print("genus =", H.genus())
# find a good ordinary prime
from sage.all import primes
disc = ZZ(f.discriminant())
good=[]
for p in primes(5, 120):
    if disc % p != 0:
        good.append(p)
    if len(good) >= 6: break
print("good primes (f disc-coprime):", good)
for p in good[:3]:
    try:
        K = Qp(p, 8)
        HK = H.change_ring(K)
        print("  p=%d: change_ring OK; has coleman_integrals_on_basis =" % p,
              hasattr(HK, "coleman_integrals_on_basis"))
        # try the Frobenius matrix -- the core QC primitive
        from sage.schemes.hyperelliptic_curves.monsky_washnitzer import matrix_of_frobenius_hyperelliptic
        try:
            Mf = matrix_of_frobenius_hyperelliptic(HK)
            print("     matrix_of_frobenius: OK, dim", Mf[0].nrows() if isinstance(Mf,tuple) else Mf.nrows())
        except Exception as e:
            print("     matrix_of_frobenius FAILED:", type(e).__name__, str(e)[:120])
    except Exception as e:
        print("  p=%d FAILED:" % p, type(e).__name__, str(e)[:120])
