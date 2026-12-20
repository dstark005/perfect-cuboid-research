from sage.all import *
K=QuadraticField(-1,'i');i=K.gen()
R=PolynomialRing(K,'x');x=R.gen()
g=x**3+(-2-6*i)*x**2-8*i*x+16+16*i
for t in [x,-x]:
 for j in [0,2,-2]:
  f=g(t+j).reverse()
  l=f[3]
  for mu in [1,i,1+i,1-i]:
   E=EllipticCurve(K,[0,mu*f[2],0,mu**2*l*f[1],mu**3*l*l*f[0]])
   print(t,j,mu,E.j_invariant(),E.torsion_subgroup().order(),E.simon_two_descent()[:2])
