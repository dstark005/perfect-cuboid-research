from sage.all import *
K=QuadraticField(-1,'i');i=K.gen()
a,b,c=3+2*i,7-4*i,-11+10*i
E=EllipticCurve(K,[0,b,0,a*c,a*a]);print(E,E.j_invariant(),E.discriminant(),E.torsion_subgroup())
print(E.simon_two_descent())
