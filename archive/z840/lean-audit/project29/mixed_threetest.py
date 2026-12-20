from sage.all import *
K=QuadraticField(3,'w')
w=K.gen()
a=3+2*w
for x in [1,-3]:
 c=x*(x*x-a)
 E=EllipticCurve(K,[-a*c*c,0])
 P=E([c*x,c*c])
 print(x,c,E,P,P.order(),flush=True)
 print(E.simon_two_descent(),flush=True)
