from sage.all import *
K=QuadraticField(-1,'i');i=K.gen()
a,b,c=3+2*i,7-4*i,-11+10*i
R=PolynomialRing(K,'x');x=R.gen()
g=1+c*x+b*x*x+a*x**3
for f in (g,g.reverse(),R(sum(g[j]*(1-x)**j for j in range(4))).reverse()):
 print('f',f)
 l=f[3]
 E=EllipticCurve(K,[0,f[2],0,l*f[1],l*l*f[0]])
 print(E.j_invariant(),E.torsion_subgroup().order(),E.simon_two_descent())
