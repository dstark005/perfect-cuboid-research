/* Odd degree split two-descent with the conventions of critical_four_blocks_prym.gp.
   Includes the sign for a complementary factor of odd degree. */
check(c,message)=if(!c,error(message));
same(a,b,p,places)={
  for(i=1,nfactors,
    my(c=a[i]/b[i]);
    if(!p,
      if(#nfeltsign(B[i],c) && vecmin(nfeltsign(B[i],c))<0,return(0)),
      for(j=1,#places[i],if(!nfislocalpower(B[i],places[i][j],c,2),return(0)))
    )
  );1;
};
inside(a,G,p,places)={
  for(i=1,#G,if(same(a,G[i],p,places),return(1)));0;
};
adjoin(G,a,p,places)={
  if(inside(a,G,p,places),return(G));
  concat(G,apply(v->vector(nfactors,i,v[i]*a[i]),G));
};
issq(a,p)={
  if(!a,return(0));
  if(!p,return(a>0));
  my(v=valuation(a,p),u=a/p^v);
  if(v%2,return(0));
  if(p==2,lift(Mod(u,8))==1,kronecker(lift(Mod(u,p)),p)==1);
};
globalclasses(i)={
  my(S=concat(vector(#bad,j,idealprimedec(B[i],bad[j]))),
     generators=concat(concat([-1],B[i].fu),bnfsunit(B[i],S)[1]),
     C=[Mod(1,F[i])]);
  for(j=1,#generators,my(g=Mod(lift(generators[j]),F[i]));C=concat(C,apply(h->h*g,C)));
  C
};
tors(j)=vector(nfactors,i,if(i==j,Mod((-1)^(5-poldegree(F[j]))*(f\F[j]),F[i]),Mod((-1)^poldegree(F[j])*F[j],F[i])));
go(factors,disc,extra=0)={
  bad=if(extra,[2,3,11],[2,3]);
  F=factors;nfactors=#F;f=prod(i=1,nfactors,F[i]);
  check(poldisc(f)==disc,"discriminant");
  B=vector(nfactors,i,bnfinit(F[i]));
  for(i=1,nfactors,check(bnfcertify(B[i])&&B[i].no==1&&B[i].tu[1]==2,"field certification"));
  my(C=vector(nfactors,i,globalclasses(i)),candidates=List());
  forvec(v=vector(nfactors,i,[1,#C[i]]),
    my(t=vector(nfactors,i,C[i][v[i]]));
    if(issquare(prod(i=1,nfactors,norm(t[i]))),listput(candidates,t)));
  candidates=Vec(candidates);
  print("model ",f," square-norm classes ",#candidates);
  for(k=1,if(extra,4,2),
    my(p=[0,2,3,11][k],places=vector(nfactors,i,if(p,idealprimedec(B[i],p),[])),
       size=if(!p,2,2^(sum(i=1,nfactors,#places[i])-1+2*(p==2))),
       G=[vector(nfactors,i,Mod(1,F[i]))]);
    for(j=1,nfactors-1,G=adjoin(G,tors(j),p,places));
    print("place ",p," starting subgroup ",#G," expected ",size);
    for(m=-50,50,
      if(#G==size,break);
      if(issq(subst(f,x,m),p),
        my(H=adjoin(G,vector(nfactors,i,Mod(m-x,F[i])),p,places));
        if(#H>#G,print("add local x ",m," size ",#H);G=H)));
    check(#G==size,"local dimension");
    candidates=select(t->inside(t,G,p,places),candidates);
    print("remaining ",#candidates)
  );
  check(#candidates==2^nfactors,"rank upper one");
  print("rank upper one, global two-torsion dimension ",nfactors-1);
};
iferr(go([x+2,x^4+8*x^3-64*x-128],-2^32*3^5),E,print(E);quit(1));
iferr(go([x,x^2+10*x+1,x^2+2*x+9],-2^26*3^7),E,print(E);quit(1));
iferr(go([x^2-24*x+72,x^3-24*x^2+288*x-864],-2^33*3^20*11,1),E,print(E);quit(1));
