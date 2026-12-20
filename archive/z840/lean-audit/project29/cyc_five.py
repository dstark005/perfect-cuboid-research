from sympy import *
x,z=symbols('x z',real=True)
d=4*x*(1-x*x)/(1+x*x)**2
t=x*(3-6*x*x-x**4)**2/(1+6*x*x-3*x**4)**2
f=cancel((t-d)**2/(1+t*d)**2/x)
P=cancel(1-f*x)
C=factor(fraction(P)[0]/(1-x*x))
print(str(C)[:380])
def rec(F):
 p=Poly(F,x);n=p.degree()//2
 c=[2,z]
 for k in range(2,n+1):c.append(expand(c[k-1]*z-c[k-2]))
 return expand(p.nth(n)+sum(p.nth(n+k)*c[k] for k in range(1,n+1)))
L=rec(C)
print('z=',L)
print(factor(L,extension=I))
print(factor(L.subs(z,2/z),extension=I))
