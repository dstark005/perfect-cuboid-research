from sage.all import *
K=QuadraticField(-1,'i');i=K.gen()
a,b,c=3+2*i,7-4*i,-11+10*i
E=EllipticCurve(K,[0,c,0,b,a]);P=E(1-2*i,8);Q=E(1,2+2*i)
for p in (3,7,11,19,23,31,43,47,59,67):
 F=GF(p*p,'j',modulus=[1,0,1]);j=F.gen()
 def red(t):
  A,B=map(QQ,K(t).list())
  return F(A)+F(B)*j
 E1=EllipticCurve(F,[red(t) for t in E.a_invariants()])
 T=E1(1-2*j,8)
 n=T.order()
 vals=[r for r in range(1,p) if kronecker(1+r,p)>=0 and kronecker(1-r,p)>=0]
 if n>300:continue
 W=n*P
 z=-W[0]/W[1]
 print(p,E1.order(),n,red(z/p),red(z/p)**2,vals)
print('P, Q',P,Q)
for n in range(1,12):
 if n*P in [Q,-Q] or n*Q in [P,-P]: print('linked',n,n*P,n*Q)
