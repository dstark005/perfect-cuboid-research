from sage.all import *
R=PolynomialRing(QQ,'x');x=R.gen()
f=-(x+1)*(x-3)*(x**4-6*x*x+24*x-3)
F=R((f((1-x)/x)*x**6))
print(F.factor())
for p in prime_range(5,70):
 C=HyperellipticCurve(F.change_ring(GF(p)));J=C.jacobian();G=J(GF(p))
 def pt(t,y):return G(C(GF(p)(1)/(t+1),GF(p)(y)/(t+1)**3))
 P=pt(1,8);Q=pt(-3,24);T=pt(3,0)
 n=ZZ(C.frobenius_polynomial()(1));h=n
 for l,k in factor(n):
  for i in range(k):
   if (h//l)*P==G(0):h//=l
   else:break
 rel=[(i,j) for i in range(-8,9) for j in range(2) if i*P+j*T==Q]
 print(p,n,h,rel)
