exec(open('f17_l.py').read().split("print('disc'")[0])
E=EllipticCurve(L,[0,a,0,c,0]);G=E(1,(1+a+c).sqrt())
print('G',G, 'rad', (1+a+c).sqrt())
for p in [3,7,11,23,31]:
 P=L.primes_above(p)[0]
 k=P.residue_field()
 print("p",p,k.degree(),[j for j in range(p) if GF(p)(j).is_square() and k(j*j+j*a+c).is_square()])
 e=E.reduction(P)
 print("order",e.cardinality(),e(G).order())
