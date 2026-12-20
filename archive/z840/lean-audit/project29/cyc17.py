from sage.all import *
K=QuadraticField(-1,'i');i=K.gen();R=PolynomialRing(K,'x');x=R.gen()
g=(1-4*i)*(x**4+(-4-4*i)*x**3+(6-4*i)*x**2+(-4+4*i)*x)+1
print(g)
a,b,c,d,e=g.list()[::-1]
print('disc',g.discriminant().factor())
# y^2=g, e=1, W=2(y+1)/x²+d/x ; (W²-4a)x²-(2Wd+4b)x+d²-4W-4c=0
# Y²=(Wd+2b)^2/4-(W²-4a)*(d²/4-W-c)
E=EllipticCurve(K,[0,c,b*d-4*a,b*b+a*d*d-4*a*c,0]) if False else EllipticCurve(K,[0,c,0,b*d-4*a,b*b+a*d*d-4*a*c])
print(E,E.j_invariant(),E.discriminant().factor(),E.torsion_subgroup().order(),E.simon_two_descent())
