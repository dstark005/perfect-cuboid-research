# Quadratic Chabauty on the bielliptic genus-2 quotient H of C_u (C381-addendum-2 recipe) via Bianchi–Padurariu's QC_bielliptic.
import sys
load("/home/researcher/pc1000/glob/qc/qc_g2_bielliptic_patched.sage")
m, n = int(sys.argv[1]), int(sys.argv[2]); p = ZZ(int(sys.argv[3])); prec = ZZ(int(sys.argv[4])) if len(sys.argv) > 4 else ZZ(25)
t = QQ(m)/n; a = (1-t^2)/(1+t^2); b = 2*t/(1+t^2); u = a*b; rho = (a+b)/(a-b)
R.<z> = QQ[]
c = 3*rho^4 + 10*rho^2 + 3
g = rho^3*((rho^2-1)^2*z^6 - c*z^4 + c*z^2 - (rho^2-1)^2)
# verify: H: Y^2 = x(x^2-1)(x^2-rho^4) with x = rho(1+z)/(1-z) equals g(z) times a square in Q(z)
S.<zz> = FractionField(QQ['zz'])
xx = rho*(1+zz)/(1-zz)
ratio = (xx*(xx^2-1)*(xx^2-rho^4)) / g(zz)
print("t =", t, " rho =", rho, " transform ratio (must be a square in Q(z)):", ratio.factor())
# integral model: f = d^2 g
d = lcm([QQ(cf).denominator() for cf in g.list()]); d = ZZ(d)
f = (d^2*g).change_ring(ZZ) if all((d^2*cf) in ZZ for cf in g.list()) else None
if f is None:
    dd = d; 
    while True:
        dd *= 2
        if all((dd^2*cf) in ZZ for cf in g.list()): f = (dd^2*g).change_ring(ZZ); break
# strip common fourth powers of the content to keep numbers small: f -> f/e^4 with z -> z (y -> y/e^2)
cont = gcd([ZZ(cf) for cf in f.list()]); e = 1
for q, k in factor(cont):
    e *= q^(k//4)
f = (f/e^4).change_ring(ZZ)
a6, a4, a2, a0 = f[6], f[4], f[2], f[0]
print("f =", f)
print("bits of coefficients:", [ZZ(x).nbits() for x in (a6, a4, a2, a0)])
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6^2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0^2*a6])
E1m = E1.minimal_model(); E2m = E2.minimal_model()
print("E1 minimal:", E1m.ainvs(), " conductor bits", E1m.conductor().nbits()); print("E2 minimal:", E2m.ainvs(), " conductor bits", E2m.conductor().nbits())
R1 = E1m.pari_curve().ellrank(); R2 = E2m.pari_curve().ellrank()
print("E1 rank (pari):", R1, " E2 rank (pari):", R2)
assert R1[0] == 1 and R1[1] == 1 and R2[0] == 1 and R2[1] == 1, "ranks not both exactly 1"
G1 = E1m.pari_curve().ellsaturation([R1[3][0]], 1000); G2 = E2m.pari_curve().ellsaturation([R2[3][0]], 1000)
PROVIDED_GENS = {E1m.ainvs(): E1m([QQ(G1[0][0]), QQ(G1[0][1])]), E2m.ainvs(): E2m([QQ(G2[0][0]), QQ(G2[0][1])])}
print("saturated generators (index <= 1000 checked):", PROVIDED_GENS)
for q in [E1m.j_invariant() == E2m.j_invariant()]: print("same j:", q)
print("good ordinary at p:", E1m.has_good_reduction(p) and E2m.has_good_reduction(p) and E1m.is_ordinary(p) and E2m.is_ordinary(p))
sys.stdout.flush()
rat, other = quadratic_chabauty_bielliptic(f, p, prec)
print("RATIONAL POINTS FOUND:", rat)
print("UNRECOGNISED p-ADIC POINTS:", other)
print("DECISIVE:", len(other) == 0)
