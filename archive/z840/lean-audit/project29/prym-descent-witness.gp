F1=x^2+x-4;
F2=x^3-4*x+4;
F=F1*F2;
B=[bnfinit(F1),bnfinit(F2)];
th=[Mod(x,F1),Mod(x,F2)];
T=[Mod(F2,F1),Mod(F1,F2)];
mm(a,b)=vector(2,i,a[i]*b[i]);
dd(a,b)=vector(2,i,a[i]/b[i]);
same(a,b,p,P)={
  my(c=dd(a,b));
  for(i=1,2,
    if(p==0, if(vecmin(nfeltsign(B[i],c[i]))<0,return(0)),
      for(j=1,#P[i], if(!nfislocalpower(B[i],P[i][j],c[i],2),return(0)))));
  1;
}
expand(H,g,p,P)={
  for(i=1,#H,if(same(g,H[i],p,P),return(H)));
  concat(H, apply(h->mm(h,g),H));
}
psquare(a,p)={
  if(a==0,return(1));
  if(p==0,return(a>0));
  my(v=valuation(a,p),u=a/p^v);
  if(v%2,return(0));
  if(p==2,lift(Mod(u,8))==1,kronecker(lift(Mod(u,p)),p)==1);
}
locpts(p,P,nlimit,dlimit,sz)={
  my(H=expand([[1,1]],T,p,P),a,z);
  for(d=1,dlimit, for(n=-nlimit,nlimit,
    if(gcd(n,d)>1,next);
    a=n/d; z=subst(F,x,a);
    if(z && psquare(z,p),
      if(#expand(H,[a-th[1],a-th[2]],p,P)>#H,print([p,"degree one",a])); H=expand(H,[a-th[1],a-th[2]],p,P);
      if(#H==sz,return(H))
    )
  ));
  H;
}
quadpts(H,p,P,sz)={
  my(L,LP,A,z,U,alpha);
  fordisc=0;
  for(i=1,9,
    alpha=[-1,2,-2,-3,3,5,-5,6,-6][i];
    L=nfinit(y^2-alpha);
    LP=idealprimedec(L,p);
    if(#LP!=1,next);
    for(b=1,8,for(a=-20,20,for(d=1,8,
      if(gcd(gcd(a,b),d)>1,next);
      A=Mod((a+b*y)/d,y^2-alpha);
      z=subst(F,x,A);
      if(z && nfislocalpower(L,LP[1],z,2),
        U=(x-a/d)^2-alpha*(b/d)^2;
        if(#expand(H,[Mod(U,F1),Mod(U,F2)],p,P)>#H,print([p,"degree two",alpha,a,b,d,U])); H=expand(H,[Mod(U,F1),Mod(U,F2)],p,P);
        if(#H==sz,return(H));
      )
    )))
  );
  H;
}
S=[2,11,17];
pairs=vector(#S,k,vector(2,i,idealprimedec(B[i],S[k])));
scgens(i)={
  my(P=concat(vector(#S,k,pairs[k][i])));
  apply(g->Mod(lift(g),B[i].pol),concat([-1,B[i].fu[1]],bnfsunit(B[i],P)[1]));
}
gens=vector(2,i,scgens(i));
rgs(i)={
  my(g=gens[i],L=[1]);
  for(j=1,#g,L=concat(L,apply(w->w*g[j],L)));
  L
}
globals=vector(2,i,rgs(i));
G=List();
for(i=1,#globals[1],for(j=1,#globals[2],g=[globals[1][i],globals[2][j]];if(issquare(norm(g[1])*norm(g[2])),listput(G,g))));
print("class groups ",[B[1].clgp,B[2].clgp]," certified ",[bnfcertify(B[1]),bnfcertify(B[2])]," generators ",gens);
print("global classes ",#G);
for(k=0,#S, p=if(k,S[k],0); P=if(k,pairs[k],[[],[]]); sz=if(p==0,2,if(p==2,16,4)); H=locpts(p,P,48,8,sz); if(#H<sz&&p,H=quadpts(H,p,P,sz)); print("local ",p," size ",#H," target ",sz); if(#H!=sz,error("incomplete local image")); G=select(g -> sum(j=1,#H,same(g,H[j],p,P))>0,Vec(G));print("survivors ",#G));
print(G);
