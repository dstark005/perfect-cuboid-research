from sage.all import *
K=QuadraticField(-1,'i');i=K.gen()
E=EllipticCurve(K,[0,-11+10*i,0,7-4*i,3+2*i])
R=PolynomialRing(K,'x');x=R.gen()
g=x**3-(2+6*i)*x**2-8*i*x+16+16*i
for e in (1,-1):
 f=g(e*(x-2)).reverse();l=f[3]; print(e,f,l)
 for u in [1,i,1+i,1-i]:
  F=EllipticCurve(K,[0,u*f[2],0,u**2*l*f[1],u**3*l*l*f[0]])
  if F.is_isomorphic(E):
   h=F.isomorphism_to(E);print('isom',u,h, (u*l*x-h.r)/h.u**2)
