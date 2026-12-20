from sage.all import *
K=QuadraticField(3,'w');w=K.gen();a=3+2*w
L=K.ideal(5);F=L.residue_field();red=F.reduction_map()
for x in [1,-3]:
 c=x*(x*x-a);E=EllipticCurve(K,[-a*c*c,0]);P=E([c*x,c*c]);T=E(0,0)
 print("x",x)
 H=(34 if x==1 else 3)*P
 z=-H[0]/H[1];print(z.valuation(L))
 b=red(z/5);k=red(c);g=red(a)
 print('b',b,'derivative',2*k*b,'at O',1/(b*b*k),'at T',-g*k*b*b)
for j in range(1,6):
 Q=(1+3*j)*P
 q=Q[0]/c
 print(j, q[1].valuation(5),q[1]%125 if q[1].denominator()==1 else (q[1].numerator()*inverse_mod(q[1].denominator(),125))%125)
print('x=1 same E?',E.is_x_coord(c))
