from sage.all import *
K=QuadraticField(3,'w');w=K.gen();a=3+2*w
for x in [1,-3]:
 c=x*(x*x-a);E=EllipticCurve(K,[-a*c*c,0]);P=E([c*x,c*c]);T=E(0,0)
 print("x",x)
 for p in prime_range(5,95):
  if kronecker(3,p)==1:continue
  L=K.ideal(p); F=K.residue_field(L);red=L.residue_field().reduction_map()
  u=red(c);A=red(-a*c*c)
  G=EllipticCurve(F,[A,0]);R=G([red(c*x),red(c*c)]);S=G(0,0)
  n=G.order();r=R.order();s=R if r%2==0 else S
  groupset={(i*R+j*S) for i in range(r) for j in range(2)}
  cand=[i for i in range(p) if G.is_x_coord(u*i) and kronecker(i*x,p)>=0]
  if n//len(groupset)<=5 or p<16:print(p,n,r,n//len(groupset),cand)
