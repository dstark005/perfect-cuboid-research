from sympy import *
a,b=symbols('a b')
def O(t):return [t,-1/t,(t-1)/(t+1),-(t+1)/(t-1)]
q=O(a)+O(b)
R=(b-a)/(1+a*b)
def core(f):
 res=1
 for v in fraction(factor(f)):
  c,l=factor_list(v)
  res*=c*prod(t for t,d in l if d%2)
 return factor(res)
L=a*b*(a*a-1)*(b*b-1)
for I in '0125 0135 1235 1257 1356 1567'.split():
 h,k=[q[int(i)] for i in I if i not in '15']
 for s in [-1,1]:
  H=factor(q[1]-q[5]+s*(h-k))
  print(I,s,factor(H))
  z=fraction(H)[0]
  if degree(z,b)==1:
   r=solve(z,b)[0]
   print(' b=',factor(r),'R=',factor(R.subs(b,r)), 'opp',core((1-R**2).subs(b,r)), 'L',core(L.subs(b,r)))
