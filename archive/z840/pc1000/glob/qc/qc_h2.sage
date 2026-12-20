# Quadratic Chabauty on H with a SMALL bielliptic model: the z-sextic has roots ±1, ±s, ±1/s with s = (1-rho)/(1+rho) = n/d, so
# H ~ W^2 = A_sf (z^2-1)(d^2 z^2 - n^2)(n^2 z^2 - d^2), A_sf = squarefree part of rho^3 (rho^2-1)^2 ~ rho.  Coefficients ~ 2 bits(n d) + bits(A_sf).
import sys
load("/home/researcher/pc1000/glob/qc/qc_g2_bielliptic_patched.sage")
m, n = int(sys.argv[1]), int(sys.argv[2]); p = ZZ(int(sys.argv[3])); prec = ZZ(int(sys.argv[4])) if len(sys.argv) > 4 else ZZ(20)
t = QQ(m)/n; a = (1-t^2)/(1+t^2); b = 2*t/(1+t^2); u = a*b; rho = (a+b)/(a-b)
R.<z> = QQ[]
c = 3*rho^4 + 10*rho^2 + 3
g = rho^3*((rho^2-1)^2*z^6 - c*z^4 + c*z^2 - (rho^2-1)^2)          # the model of C381-addendum-2 (verified transform of H)
s = (1-rho)/(1+rho); ns = ZZ(s.numerator()); ds = ZZ(s.denominator())
A = rho^3*(rho^2-1)^2; Asf = ZZ(squarefree_part(A.numerator()*A.denominator()))
f = Asf*(z^2-1)*(ds^2*z^2 - ns^2)*(ns^2*z^2 - ds^2)
# verify: f and g define isomorphic curves: g/f must be a rational square (constant)
ratio = g/f; print("t =", t, " rho =", rho, " s =", s, " Asf =", Asf, " g/f =", ratio, " square:", ratio.is_square() if ratio in QQ else "not constant")
assert ratio in QQ and QQ(ratio).is_square()
a6, a4, a2, a0 = f[6], f[4], f[2], f[0]
print("f =", f); print("bits:", [ZZ(x).nbits() for x in (a6, a4, a2, a0)])
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6^2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0^2*a6])
E1m = E1.minimal_model(); E2m = E2.minimal_model()
print("E1 minimal:", E1m.ainvs(), " N bits", E1m.conductor().nbits()); print("E2 minimal:", E2m.ainvs(), " N bits", E2m.conductor().nbits())
Eab = EllipticCurve([0, -(a^2-b^2), 0, -a^2*b^2, 0]).minimal_model(); Eba = EllipticCurve([0, (a^2-b^2), 0, -a^2*b^2, 0]).minimal_model()
print("quotients match E_ab/E_ba (as sets of minimal models):", {E1m.ainvs(), E2m.ainvs()} == {Eab.ainvs(), Eba.ainvs()}, " j-match:", {E1m.j_invariant(), E2m.j_invariant()} == {Eab.j_invariant(), Eba.j_invariant()})
R1 = E1m.pari_curve().ellrank(); R2 = E2m.pari_curve().ellrank()
print("E1 rank (pari):", R1[0], R1[1], " E2 rank (pari):", R2[0], R2[1])
assert R1[0] == 1 and R1[1] == 1 and R2[0] == 1 and R2[1] == 1, "ranks not both exactly 1"
G1 = E1m.pari_curve().ellsaturation([R1[3][0]], 1000); G2 = E2m.pari_curve().ellsaturation([R2[3][0]], 1000)
PROVIDED_GENS = {E1m.ainvs(): E1m([QQ(G1[0][0]), QQ(G1[0][1])]), E2m.ainvs(): E2m([QQ(G2[0][0]), QQ(G2[0][1])])}
print("saturated generators:", PROVIDED_GENS)
print("good ordinary at p:", E1m.has_good_reduction(p) and E2m.has_good_reduction(p) and E1m.is_ordinary(p) and E2m.is_ordinary(p))
if len(sys.argv) > 5 and sys.argv[5] == "modelonly": sys.exit(0)
sys.stdout.flush()
rat, other = quadratic_chabauty_bielliptic(f, p, prec)
print("RATIONAL POINTS FOUND:", rat)
print("UNRECOGNISED p-ADIC POINTS:", other)
print("DECISIVE:", len(other) == 0)
