from sage.all import *
from itertools import product
K=QuadraticField(3,'w');w=K.gen();a=3+2*w;pi=1+w
D=[(-1)**e*(2+w)**f*pi**g*w**h for e,f,g,h in product((0,1),repeat=4)]
def poss(b,d,p):
 I=K.ideal(p)
 a=I.valuation if False else None
 def v(x):return x.valuation(I) if x else 9999
 def sq(x):
  if not x:return True
  n=v(x)
  if n%2:return False
  y=x/p**n
  return any(v(y-r*r)>2*v(K(2)) for r in residues)
 residues=[K(1),K(-1)] if p==w else [K(1)+i*pi+j*pi**2 for i,j in product((0,1),repeat=2)]
 if sq(d) or sq(b/d):return True
 k=v(b)-2*v(d)
 for e in range((k-2*v(K(2))+3)//4,(k+2*v(K(2)))//4+1):
  tt=[p**e*r for r in residues]
  if p==pi:tt=[x*(1+i*pi**3+j*pi**4) for x in tt for i,j in product((0,1),repeat=2)]
  if any(sq(d*t**4+b/d) for t in tt):return True
 return False
for t in [K(1),K(-3)]:
 c=t*(t*t-a)
 print('x',t,'c',c)
 for b in [-a*c*c,4*a*c*c]:
  ds=[d for d in D if all(v(b)<0 or v(d)>0 for v in K.real_embeddings())]
  print('real',len(ds))
  for p in [w,pi]:
   ds=[d for d in ds if poss(b,d,p)]
   print(p,len(ds),ds)
