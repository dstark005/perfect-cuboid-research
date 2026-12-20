from sympy import *
x=Symbol('x',real=True)
A=12+20*I; B=-10-28*I; C=-20+12*I; D=1-4*I
def f(u,v):return u**8+A*u**6*v**2+B*u**4*v**4+C*u**2*v**6+D*v**8
def norm(h):return expand(h*h.conjugate())
print(factor(f(1+x,1-x),extension=I))
print('result', [factor(resultant(f(x,1),g,x)) for g in [f(x,1).conjugate(),f(1,x),f(1,x).conjugate()]])
F=norm(f(x,1))
print('norm discr',factorint(discriminant(F,x)))
print('recip',factorint(resultant(F,expand(x**16*F.subs(x,1/x)),x)))
f2=4*x*(1-x*x)/(1+x*x)**2
f3=x*(3-6*x*x-x**4)**2/(1+6*x*x-3*x**4)**2
f4=cancel(4*f2*(1-f2**2)/(1+f2**2)**2)
f5=cancel(((f3-f2)/(1+f3*f2))**2/x)
N4,D4=fraction(cancel(1-x*f4))
N5,D5=fraction(cancel(1-f3*f5))
print("41",cancel(N4/norm(f(1,x))),factor(D4))
print("53",cancel(N5/((1-x*x)*norm(f(1+x,1-x)*f(1-x,1+x)))),factor(D5))
