from sage.all import *
X=PolynomialRing(QQ,'x');x=X.gen();f=x*(x**2+10*x+1)*(x**2+2*x+9)
C=HyperellipticCurve(f);J=C.jacobian()(QQ);P=J(C(-1,8));T=J(C(0,0))
for p in [7,11,13,17,19,23]:
 F=GF(p);R=PolynomialRing(F,'x');z=R.gen();M=HyperellipticCurve(f.change_ring(F));G=M.jacobian()(F)
 U=G(M(-1,8));V=G(M(0,0));N=ZZ(M.frobenius_polynomial()(1));m=N
 for l,e in factor(m):
  for i in range(e):
   if (m//l)*U==G(0):m//=l
   else:break
 print('p',p,'N',N,'m',m,'T in',m%2==0 and m//2*U==V,flush=True)
 for i in range(m//2-1,0,-1):
  A=i*U
  if A[0].degree()==2 and A[0].is_squarefree() and not A[0].gcd(A[1]).degree():break
 if m<=80:
  B=i*P;D=(i-m)*P;g=A[0];h=A[1]
  l=((B[0]-D[0])/p).change_ring(F)
  q=(-l*(g.derivative()*2*h).inverse_mod(g))%g
  def tr(q):return 2*q[0]-g[1]*q[1]
  vec=(tr(q),tr(z*q%g));print('i',i,'v',vec,'root',vec[1]/vec[0] if vec[0] else 'infty')
 d={}
 for i in range(m):
  for j in [0,1]:
   Q=i*U+j*V
   if Q[0].degree()==1:d.setdefault(int(-Q[0][0]),[]).append((i,j))
 print('points',M.points(),flush=True)
