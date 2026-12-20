import faulthandler
faulthandler.dump_traceback_later(32)
import sys
load("face_qc_coeff_filter.sage")
R.<T> = QQ[]
p, q, prime, precision = map(ZZ, sys.argv[1:])
A, B, L = (p^2-q^2)^2, (p^2+q^2)^2, q^4
f = (1-T^2)*(A-L*T^2)*(B-L*T^2)
a6,a4,a2,a0 = f[6],f[4],f[2],f[0]
E = EllipticCurve([0,a4,0,a2*a6,a0*a6^2]).minimal_model()
other = EllipticCurve([0,a2,0,a0*a4,a0^2*a6]).minimal_model()
assert E.rank(proof=True) == other.rank(proof=True) == 1
print("RATIO", p/q, "prime", prime, "precision", precision, "generators", E.gens(proof=True), other.gens(proof=True), flush=True)
assert f.discriminant() % prime != 0 and E.is_ordinary(prime) and other.is_ordinary(prime)
rational, unresolved = quadratic_chabauty_bielliptic(f, prime, precision)
print("RATIONAL", rational)
print("UNRESOLVED", len(unresolved))
for P in unresolved:
    print(P)
