from sage.all import *
K=QuadraticField(-1,'i');i=K.gen()
R=PolynomialRing(K,'z');z=R.gen()
a,b,c,d=12+20*i,-10-28*i,-20+12*i,1-4*i
f=z**4+a*z**3+b*z**2+c*z+d
for h in [d,i*d,-i*d,2*d,2*i*d]:
 L=K.extension(z**2-h,'t');t=L.gen()
 print(h, f.change_ring(L).factor())
 print(f(z**2).change_ring(L).factor())
