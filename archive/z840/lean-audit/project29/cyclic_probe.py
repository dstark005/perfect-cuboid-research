from sympy import *
x=Symbol('x')
D=lambda x: cancel(4*x*(1-x*x)/(1+x*x)**2)
F=[0,x,D(x)]
# i_{n+1}i_{n-1}=(i_n-i)^2/(1+i*i_n)^2
for n in range(2,9):F.append(cancel(((F[n]-x)/(1+x*F[n]))**2/F[n-1]))
def fac(c):
 a,b=fraction(cancel(c));a=Poly(a,x);b=Poly(b,x)
 def reduce(p):
  r,fac=factor_list(p)
  return r*prod(f.as_expr() for f,k in fac if k%2)
 return factor(reduce(a)*reduce(b))
for a in range(2,8):
 for b in range(1,a):
  if gcd(a,b)>1:continue
  h=fac(1-F[a]*F[b]);h=factor(h/(1-x*x)) if (a+b)%2==0 else h
  print(a,b,str(h)[:230],degree(h,x))
