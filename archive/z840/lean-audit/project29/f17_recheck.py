from sage.all import *
Z=PolynomialRing(QQ,'z');z=Z.gen()
L=NumberField(z**4-2*z**2+17,'t');t=L.gen();i=(1-t*t)/4;u=(1-t)*i/2;pi=1+i
A=6*i*t+10*i+6;C=(2*i+4)*t-2*i+9
P=L.primes_above(2)[0]
O=L.ring_of_integers();M=O.quotient(P**5,'v')
I=P**5
xs=[sum(d*pi**j for j,d in enumerate(v)) for v in Tuples([L(0),L(1),u,u+1],5) if v[0]!=0]
sq={I.reduce(x*x) for x in xs}
print(len(xs),len(sq))
print((1+A+C).valuation(P))
S=next(p for p in L.primes_above(17) if p.ramification_index()==2)
print(S.residue_field()(i))
