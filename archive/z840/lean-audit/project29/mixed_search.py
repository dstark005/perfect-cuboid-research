from sage.all import ZZ,QQ,EllipticCurve
from itertools import product
from math import isqrt,gcd,prod
from collections import Counter
def val(i):return (i&-i).bit_length()-1
def run(m,p1,p2,role,n=7):
 E=EllipticCurve(QQ,[-m*m,0]);P=E(p1);Q=E(p2)
 primes=ZZ(2*m).prime_divisors()
 def cls(q):
  t=abs(int(q.numerator())*int(q.denominator()))
  g=prod(int(p) for p in primes if q.valuation(p)%2)
  assert isqrt(t//g)**2*g==t
  return g
 L=[];N=[]
 for i in range(n+1):
  for j in range(-n if i else 1,n+1):
   W=i*P+j*Q
   for T in (E(0),E(0,0),E(m,0),E(-m,0)):
    R=W+T;t=R[0]/m
    a,b=int(t.numerator()),int(t.denominator())
    if role==2 and (a*a+b*b)%29:continue
    z=(a,b,cls(R[0]),cls(R[0]+m),i,j)
    (L if a>0 else N).append(z)
 print(role,len(L),len(N),flush=True)
 found={}
 for (a,b,ca,ha,i,j),(c,d,cb,hb,k,l) in product(L,N):
  if ca!=cb or i*l==j*k:continue
  if ca != [1,1,21][role]:continue
  w=m*[58,29,1][role]*ha*hb
  if isqrt(w)**2!=w:continue
  D=a*d-b*c;x=a*c+b*d
  if x<=0:continue
  y=isqrt((a*a-b*b)*(d*d-c*c));z=2*isqrt(-a*b*c*d)
  div=gcd(x,y,z,D);x,y,z,D=x//div,y//div,z//div,D//div
  legs=[y,z];legs.insert(role,x)
  u,v,w=legs
  if val(u) or val(v)<2 or val(w)<val(v)+2:continue
  if [gcd(r,D) for r in legs]!=[1,1,29]:continue
  if [gcd(u,v),gcd(u,w),gcd(v,w)]!=[1,21,5*2**val(v)]:continue
  tag=val(v),val(w)
  if tag not in found or D<found[tag][0]:found[tag]=(D,*legs,i,j,k,l)
 print('found',role,{t:(len(str(z[0])),z[-4:]) for t,z in sorted(found.items())[:20]},flush=True)
 return found
if __name__=='__main__':
 data=[(609,(-567,5292),(-441,8820)),(145,(-144,204),(-100,1050)),(210,(-150,1800),(-90,1800))]
 ar=[run(*t,i,10) for i,t in enumerate(data)]
 print('common',set.intersection(*[set(c) for c in ar]))
 for a in ar:
  for tag,z in sorted(a.items())[:4]:print(tag,z)
