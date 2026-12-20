from sage.all import *
K=QuadraticField(3,'w');w=K.gen();a=3+2*w;L=K.ideal(5)
for x in [1,-3]:
 c=x*(x*x-a);B=-a*c*c;E=EllipticCurve(K,[B,0]);P=E([c*x,c*c])
 n=34 if x==1 else 3
 H=n*P;z=-H[0]/H[1]
 print('x',x,'c',c)
 for arg in [z/5, 2*c*z/5, (3*(c*x)**2+B)/c*(z/5)**2,-a*c*(z/5)**2]:
  print([(q.numerator()*inverse_mod(q.denominator(),25))%25 for q in [arg[0],arg[1]]])
