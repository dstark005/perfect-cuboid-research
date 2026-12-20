from sage.all import *
R=PolynomialRing(QQ,'x');x=R.gen()
f=(x**3-11*x**2+7*x+3)**2+(10*x**2-4*x+2)**2
L=NumberField(f,'t');t=L.gen()
i=-(t**3-11*t**2+7*t+3)/(10*t**2-4*t+2)
pi=1+i
P=L.primes_above(2)[0]
print('disc,prim',L.discriminant(),P,pi.valuation(P))
print('theta max',[(j,max((t-sum(b*pi**k for k,b in enumerate(v))).valuation(P) for v in Tuples([0,1],j))) for j in range(1,5)])
U=L.unit_group(proof=True).gens_values()
print('U',U)
for u in U:
 print('norm?',u.norm())
for e in range(1,9):
 A=L.quotient_ring(P**e,'a') if False else L.ring_of_integers().quotient(P**e,'a')
 print('mod',e,'order',A.cardinality())
