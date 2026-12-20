\\ Certified exclusion of the unresolved (q, beta, family) triples of testA2 60/40 using PARI's ECM/MPQS factoring of the primitive
\\ cyclotomic value Phi_n(rho, conj rho): find a primitive prime r (rank exactly n) with ODD valuation.
default(parisize, 2147483648); default(parisizemax, 6000000000);
gp_prime(q) = {my(a,b); for(x=1,sqrtint(q), if(x%2==1 && issquare(q-x^2), a=x; b=sqrtint(q-x^2))); a+b*I};
U(rho,m) = imag(rho^m)/imag(rho);
phival(rho,n) = {my(num=1,den=1,Ud,d); fordiv(n,d, Ud=abs(U(rho,d)); if(moebius(n/d)==1, num*=Ud); if(moebius(n/d)==-1, den*=Ud)); num/den};
check(q,be,fam) = {my(rho=gp_prime(q), n=if(fam=="O",8*be,4*be), F=phival(rho,n), fa, r, e, ok=0, cnt=0);
  fa = factor(F, 10^6); my(cof = 1, rows = List()); for(i=1,#fa~, if(isprime(fa[i,1]), listput(rows,[fa[i,1],fa[i,2]]), cof *= fa[i,1]^fa[i,2]));
  if(cof > 1, my(ff = alarm(3600, factorint(cof))); if(type(ff)=="t_ERROR", print("  factoring timed out for ",q," ",be," ",fam), for(i=1,#ff~, listput(rows,[ff[i,1],ff[i,2]]))));
  fa = matrix(#rows,2,i,j,rows[i][j]);
  for(i=1,#fa~, r=fa[i,1]; e=fa[i,2]; cnt++;
    if(!isprime(r) || r==2 || r==3 || (2*imag(rho)*q)%r==0, next);
    if(U(rho,n)%r!=0, next);
    my(prim=1); foreach(factor(n)[,1], s, if(U(rho,n/s)%r==0, prim=0));
    if(prim && e%2==1, ok=1; print("EXCLUDED ",q," ",be," ",fam," r=",r," v=",e)); if(ok, break));
  if(!ok, print("STILL UNRESOLVED ",q," ",be," ",fam," (factors found: ",cnt,")"))};
{ my(L = readstr("/home/researcher/perfect_cuboid_1000/data/breakthrough/glob/bodydiag/unresolved_200_40.txt"));
  foreach(L, line, my(v = strsplit(line," ")); if(#v>=3, check(eval(v[1]), eval(v[2]), v[3]))); }
print("DONE");
\q
