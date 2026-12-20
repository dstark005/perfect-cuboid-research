from sage.all import factor
from cuboid_projection_chabauty import *
h=(x**2-24*x+72)*(x**3-24*x**2+288*x-864)
C=HyperellipticCurve(h);J=C.jacobian()(QQ);P=J(C(4,16));T=J([x**2-24*x+72,R(0)])
for p in [5,7,13,17,19,23,29,31]:
 F=GF(p);M=HyperellipticCurve(h.change_ring(F));G=M.jacobian()(F);U=G(M(4,16));V=G([T[0].change_ring(F),T[1].change_ring(F)])
 N=ZZ(M.frobenius_polynomial()(1));m=N
 for l,e in factor(m):
  for i in range(e):
   if (m//l)*U==G(0):m//=l
   else:break
 print('p',p,'N',N,'m',m,'T in',m%2==0 and m//2*U==V,flush=True)
 for i in range(m//2-1,0,-1):
  A=i*U
  if A[0].degree()==2 and A[0].is_squarefree() and not A[0].gcd(A[1]).degree():break
 if m<=110:
  B=i*P;D=(i-m)*P;g=A[0];r=A[1]
  l=((B[0]-D[0])/p).change_ring(F)
  q=(-l*(g.derivative()*2*r).inverse_mod(g))%g
  def tr(q):return 2*q[0]-g[1]*q[1]
  vec=(tr(q),tr(g.parent().gen()*q%g));print('i',i,'v',vec,'root',vec[1]/vec[0] if vec[0] else 'infty')
 print('points',M.points() if p<20 else '')
 def tests(y):
  if not y[2]:return True
  a=y[0]-12;b=y[0]
  return all(t.is_square() for t in (b*b-2*a*b-a*a, 3*(a*a-b*b),-(a+b)*(a**3+2*a*a*b+b**3),(a+b)*(a**3+a*a*b-a*b*b+b**3)))
 print('after',list(filter(tests,M.points())))
