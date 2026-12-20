from sage.all import *
K=QuadraticField(3,'w');w=K.gen();a=3+2*w
x=-3
c=x*(x*x-a);E=EllipticCurve(K,[-a*c*c,0]);P=E([c*x,c*c]);T=E(0,0)
for p in [13,17,41]:
 rs=[]
 for L in K.primes_above(p):
  F=L.residue_field();red=F.reduction_map();k=red(c);g=red(a)
  G=EllipticCurve(F,[-g*k*k,0]);R=G(k*x,k*k);S=G(0,0)
  print(L,red(w),G.abelian_group(),R.order(),R,S)
  rs.append(R.order())
 n=lcm(rs)
 H=n*P
 for L in K.primes_above(p):
  F=L.residue_field();red=F.reduction_map();k=red(c);g=red(a)
  z=-H[0]/H[1];b=red(z/p)
  print(p,n, 'b',b,'derivative',2*k*b,'at O',1/(b*b*k),'at T',-g*k*b*b)
