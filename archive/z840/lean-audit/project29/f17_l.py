from sage.all import *
R=PolynomialRing(QQ,'z');z=R.gen()
L=NumberField(z**4-2*z**2+17,'t'); t=L.gen(); i=(1-t**2)/4
a=6*i*t+10*i+6;c=(2*i+4)*t-2*i+9
print('disc',L.discriminant(),'class',L.class_number(), 'units', L.unit_group().gens_values())
for x in [2,17,3,5,7,11,19,23,29,31]:
 print(x,[(p.ramification_index(),p.residue_class_degree()) for p in L.primes_above(x)])
print('coef',a,c,'discs', (a*a-4*c).norm().factor(),c.norm().factor())
print('factor coeff',L.ideal(c).factor(),L.ideal(a*a-4*c).factor())
print('at1',1+a+c, L.ideal(1+a+c).factor())
U=L.unit_group().gens_values()
pi=L.primes_above(2)
print('t roots',L.ideal(1+t).factor(), L.ideal(1-t).factor())
E=EllipticCurve(L,[0,a,0,c,0])
print('curve',E, 'tors',E.torsion_subgroup(),'j', E.j_invariant())
for d in (1,U[0],U[1],U[0]*U[1]):
 print('d:',d, 'squares at 1?', ((1+a+c)*d).is_square())
 B=EllipticCurve(L,[0,a*d,0,c*d**2,0])
 print(B.simon_two_descent(verbose=0,lim1=2,lim3=2,limtriv=2))
