from sage.all import GF,EllipticCurve,prime_range
from collections import Counter
allc=Counter()
for p in prime_range(5,401):
 if p%4!=1:continue
 F=GF(p); i=F(-1).sqrt(); E=EllipticCurve(F,[-1,0])
 S,T,U=E(0,0),E(1,0),E(-1,0)
 c=Counter()
 for j in F:
  if j==0:continue
  k=i*j
  if not (1+j*j).is_square() or not (1+k*k).is_square():continue
  f=(1+j*j).sqrt()*(1+k*k).sqrt()
  for g in set([f,-f]):
   t=1/(g+j*k)
   assert (t-t**3).is_square()
   P=E(-t,(t-t**3).sqrt())
   n=P.order();R=(n//(n&-n))*P
   v='TU' if R in (T,U) else 'S' if R==S else 'O' if R==E(0) else '4S' if 2*R==S else '8S' if 4*R==S else 'etc'
   c[v]+=1
   allc[(p%8,v)]+=1
 if p<102: print(p,c)
print(allc)
