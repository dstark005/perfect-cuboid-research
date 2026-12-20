from sage.all import *
K=QuadraticField(-1,'i');i=K.gen()
R=PolynomialRing(K,'x');x=R.gen()
a,b,c,d=12+20*i,-10-28*i,-20+12*i,1-4*i
f=x**4+a*x**3+b*x**2+c*x+d
g=x**3+b*x**2+(a*c-4*d)*x+c**2+(a**2-4*b)*d
print("F",f, f.discriminant().factor())
print("G",g,g.factor(),g.discriminant().factor())
E=EllipticCurve(K,[0,b,0,a*c-4*d,c**2+(a**2-4*b)*d])
print(E.j_invariant(),E.global_minimal_model(),E.torsion_subgroup())
pts=[]
for y in [4*i,-4*i]:
 X=2*y+2+a;W=(2*X+2*b-a**2/2)+(a*X/2+c)
 P=E(X,W)
 pts.append(P)
 print(P,P.order(),P.height())
print("det",E.regulator_of_points(pts))
print(E.simon_two_descent(verbose=0,lim1=2,lim3=2,limtriv=2))
