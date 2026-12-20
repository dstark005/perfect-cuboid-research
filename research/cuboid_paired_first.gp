\\ Independent local checks of the first-curve comparison at shared body primes.
default(parisizemax,536870912);
ge(v,p,n,label)={
  if(padicprec(v,p)<n+5,error("precision ",label));
  if(valuation(v,p)<n,error(label," need ",n," found ",valuation(v,p)))
};
tparam(E,w,l,p)={
  my(t=ellpointtoz(E,[w,sqrt(w*(w+1)*(w-l))]),q=E.tate[3]);
  t=t/q^floor(valuation(t,p)/valuation(q,p));
  if(2*valuation(t,p)>valuation(q,p),t=q/t);
  t
};
lifts(p,a,b,x,y,z,D,g,k)={
  my(l=(D/x)^2,E=ellinit([0,1-l,0,-l,0],O(p^580)),q=E.tate[3]);
  my(t=tparam(E,(y/x)^2,l,p),u=tparam(E,(x/D)^2,l,p),v=tparam(E,(k/g)^2,l,p));
  if(valuation(t,p)!=2*b,error("annulus"));
  ge((u-1)^2-4*(D/x)^2,p,3*a,"P");
  ge((v-1)^2-4*(g/k)^2,p,3*b,"Z");
  ge(t+q/t-((y/x)^2-l/2)/4,p,4*b,"first two terms");
  [q,t,u,v]
};
run()={
  my(total=0,close=0);
  foreach([5,13,17,29,37,41],p,for(a=2,16,for(b=1,a-1,foreach([1,3],x,
    my(y=p^b,D=p^a+O(p^650),z=sqrt(D^2-x^2-y^2));
    my(f=sqrt(D^2-x^2),g=sqrt(D^2-y^2),k=sqrt(x^2+y^2+O(p^650)));
    my(A=lifts(p,a,b,x,y,z,D,g,k),B=lifts(p,a,b,z,y,x,D,g,f));
    ge(A[1]/B[1]-1,p,2*b,"q ratio");
    ge(A[2]/B[2]+1,p,2*b,"Y lift ratio");
    ge(((A[4]-1)/(B[4]-1))^2+1,p,b,"other lift ratio");
    my(j=2*a/gcd(2*a,b),i=b*j/(2*a));
    ge((A[2]/B[2])^(2*j)/(A[1]/B[1])^(2*i)-1,p,2*b,"common power");
    total++;if(2*b>a,close++)
  ))));
  print("first curve split Tate comparisons ",total," including 2b>a ",close)
};
run();
