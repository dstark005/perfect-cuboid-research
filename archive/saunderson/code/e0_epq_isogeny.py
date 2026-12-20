"""0023 closure: a_p comparison E0 vs E_PQ (isogeny check), light Sage."""
from sage.all import *
pari.allocatemem(4*2**30)
d,e,ep = 502076, 4737440, 644960
a = 353085440000
RX = PolynomialRing(QQ,'X'); X = RX.gen()
Q0 = ((X**2+a)*(X-e)*(X-ep)).list()
E0 = EllipticCurve([0, Q0[2], 0, Q0[1], Q0[0]])
F4 = (336400*X**4 + 843524*X**3 + 751848*X**2 + 843524*X + 336400).list()
EPQ = EllipticCurve([0, F4[2], 0, F4[1], F4[0]])
print("E0  : cond", E0.conductor(), "tors", E0.torsion_subgroup().order())
print("E_PQ: cond", EPQ.conductor(), "tors", EPQ.torsion_subgroup().order())
print("a_p check (good primes):")
ok = True
for p in [17,23,29,31,37,43,53,61,67,71,79,83]:
    if E0.conductor() % p == 0 or EPQ.conductor() % p == 0: continue
    ap0 = p + 1 - len(E0.reduction(p)())
    app = p + 1 - len(EPQ.reduction(p)())
    tag = "match" if ap0==app else "DIFF"
    ok &= (ap0==app)
    print(f"  p={p:3d}  E0={ap0:5d}  EPQ={app:5d}  {tag}")
print("VERDICT: a_p equal at all tested good primes ->" , "ISOGNOUS-CONSISTENT" if ok else "NOT ISOGNOUS")
