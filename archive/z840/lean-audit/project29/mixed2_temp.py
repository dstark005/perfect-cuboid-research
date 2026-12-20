from fractions import Fraction as F
from math import gcd,isqrt
from itertools import combinations
from collections import Counter,defaultdict
def v2(n):
 n=abs(n)
 return (n&-n).bit_length()-1
def v(q):return v2(q.numerator)-v2(q.denominator) if q else 999
def qs(x,y,z,D):
 g=isqrt(D*D-y*y);k=isqrt(D*D-z*z)
 s,t=D+k,x+g;S,T=k-D,t
 return [-F(t,s),F(s,t),F(s-t,s+t),-F(s+t,s-t),-F(T,S),F(S,T),F(S-T,S+T),-F(S+T,S-T)]
def dbl(Q):
 a,b,c,d=Q
 h=[a-d,b-d,c-d]
 m=min(map(v,h));r,s,t=[i/F(2)**m for i in h]
 A=-(r*s+r*t+s*t);B=r*s*t*(r+s+t);C=-(r*s*t)**2
 X=F(0);Y=r*s*t
 C=Y**2
 B=B
 A=-A
 for i in range(1,5):
  if Y==0:return 'tors'+str(i)
  l=(3*X**2+2*A*X+B)/(2*Y);X1=l*l-A-2*X;Y=l*(X-X1)-Y;X=X1
  if v(X)<0:return i
 return 0
def controls():
 for l in open('cuboid_joint_controls_500000.txt').readlines()[1:]:
  x,y,z,D=map(int,l.split()[:4])
  yield (x,y,z,D),qs(x,y,z,D)
if __name__=='__main__':
 C=Counter()
 for (x,y,z,D),q in controls():
  if sorted([v2(x),v2(y),v2(z)])[0]!=0 or len(set((v2(x),v2(y),v2(z))))<3:continue
  m=Counter();rest=[]
  for I in combinations(range(8),4):
   Q=[q[i] for i in I];d=dbl(Q);m[d]+=1
   if d==0:rest.append(''.join(map(str,I)))
  C[tuple(sorted(m.items()))]+=1
  if D<7000:print((x,y,z),[v2(i) for i in (x,y,z)],list(map(v,q)),m,rest)
 print(C)
