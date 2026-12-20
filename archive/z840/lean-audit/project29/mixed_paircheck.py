from sage.all import *
from itertools import product
for m,d,a,p1,p2 in [(609,58,1,(-567,5292),(-441,8820)),(145,29,1,(-144,204),(-100,1050)),(210,1,21,(-150,1800),(-90,1800))]:
 E=EllipticCurve(QQ,[-m*m,0])
 def cl(n):return n.squarefree_part()
 def cls(P):return (cl(P[0]),cl(P[0]+m))
 pts={}
 for i,j in product(range(-4,5),repeat=2):
  if i==0 and j==0:continue
  for T in [E(0),E(0,0),E(m,0),E(-m,0)]:
   P=i*E(p1)+j*E(p2)+T
   pts.setdefault(cls(P),[]).append((P[0].height(),P,i,j))
 b=cl(ZZ(m*d))
 for key in [(-1,b)]:
  print(m,'C',key,sorted(pts.get(key,[]))[:2])
 arr=[]
 for (r,s),u in pts.items():
  if r!=a:continue
  for h,U,i,j in u:
   for k,V,l,t in pts.get((-a,cl(s*m*d)),[]):
    if i*t==j*l or U[0]*V[0]+m*m<=0:continue
    arr.append((h+k,s,U,V))
 if not arr:print(m,'no choices');continue
 _,s,U,V=min(arr,key=lambda r:r[0])
 print(m,'ab',a,s,U,V,'R', (m*m+U[0]*V[0])/(m*(U[0]-V[0])),'P',U+V,U-V)
