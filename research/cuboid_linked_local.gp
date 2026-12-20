\\ p-adic positive controls on local boxes, no global cuboid assumed.
default(parisizemax,536870912);
check(v,p,n,name)={
  if(padicprec(v,p)<n+4,error("precision ",name));
  if(valuation(v,p)<n,error(name," need ",n," got ",valuation(v,p)))
};
tor(E,P,p)={
  if(!ellisoncurve(E,P),error("point not on curve"));
  my(t=ellpointtoz(E,P),q=E.tate[3]);
  t/=q^floor(valuation(t,p)/valuation(q,p));
  if(valuation(t,p)!=0,error("singular reduction"));
  t
};
node(P)=(P[2]-P[1])/(P[2]+P[1]);
row(p,a,ii,x,y,z,D,f,g,k,sh)={
  my(L=(D/x)^2,E=ellinit([0,1-L,0,-L,0],O(p^240)));
  my(P=[(f/x)^2,D*f/(ii*x^2)],Y=[(y/x)^2,y*g*k/(ii*x^3)],Z=[(z/x)^2,z*g*k/(ii*x^3)]);
  if(sh,Y=elladd(E,Y,[0,0]));
  my(t=tor(E,P,p),u=tor(E,Y,p),v=tor(E,Z,p),T=node(P),U=node(Y),V=node(Z));
  if(valuation(u-U,p)<2*a||valuation(v-V,p)<2*a||valuation(t-T,p)<2*a,t=1/t;u=1/u;v=1/v);
  check(t-T,p,2*a,"P oriented");check(u-U,p,2*a,"Y oriented");check(v-V,p,2*a,"Z oriented");
  check(t+1,p,a,"P signed");
  if(sh,
    my(b=if(valuation(k/x-1,p)>0,1,-1),w=(ii*g-y)/(ii*g+y));
    check(u-w^b,p,2*a,"Y translate");
    check(D^2*(w+1)^2-4*g^2*w,p,4*a,"trace");
    check((t+1)^2-4*(D/x)^2,p,3*a,"flat linear");
    check((v+1)^2-4*(g/x)^2,p,3*a,"other linear");
    check(t^3*v^5-1+3*(t+1)+5*(v+1),p,2*a,"linear combination");
    if(valuation(y,p)>a,
      my(b0=valuation(y,p));
      check(u-1,p,b0-a,"deep translate");
      if(valuation(u-1,p)!=b0-a,error("deep exactness"));
      my(plus=valuation(t*v-1,p),minus=valuation(t/v-1,p));
      if(min(plus,minus)!=a||max(plus,minus)!=2*b0-a,error("deep cancellation"))
    ),
    my(b=if(valuation(g*k/(ii^2*y*z)-1,p)>0,1,-1));
    check(u-((z+ii*x)/(z-ii*x))^b,p,2*a,"same sign Y");
    check(v-((y+ii*x)/(y-ii*x))^b,p,2*a,"same sign Z")
  );
  [t,u,v]
};
unequal(p,a,b)={
  my(D=p^a+O(p^240),x=p^b,y=1,z=sqrt(D^2-x^2-y^2),f=sqrt(D^2-x^2),g=sqrt(D^2-y^2),k=sqrt(x^2+y^2+O(p^240)));
  my(u=p^min(a,b),A=x/u,B=D/u,E=ellinit([0,B^2-A^2,0,-A^2*B^2,0],O(p^190)));
  my(P=[-(f/u)^2,x*D*f/u^3],Y=[-(y/u)^2,y*g*k/u^3],Z=[-(z/u)^2,z*g*k/u^3]);
  foreach([P,Y,Z],T,if(!ellisoncurve(E,T),error("unequal point")));
  check(P[1]-if(a>b,A^2,-B^2),p,2*abs(a-b),"smooth root");
  check(P[2],p,abs(a-b),"smooth ordinate");
  if(valuation(P[1],p)!=0||valuation(Y[1],p)!=-2*min(a,b)||valuation(Z[1],p)!=-2*min(a,b),error("reduction"))
};
run()={
  my(un=0,shared=0,une=0,extra=0,deep=0);
  foreach([5,13,17,29,37,41,73,97],p,
    my(ii=sqrt(-1+O(p^320)));
    for(a=1,10,
      for(b=1,10,if(a!=b,unequal(p,a,b);une++));
      my(D=p^a+O(p^320));
      for(b=a+1,2*a+3,
        my(y=p^b+O(p^320),g=sqrt(D^2-y^2),x=1,z=sqrt(g^2-1));
        my(f=sqrt(D^2-1),k=sqrt(1+y^2));
        row(p,a,ii,x,y,z,D,f,g,k,1);
        row(p,a,ii,z,y,x,D,k,g,f,1);
        deep++
      );
      for(j=1,7,
        my(t=j+O(p^320));
        if(valuation(t,p)>0||valuation(t^2+1,p)>0,next);
        my(x=1,y=D*2*t/(1+t^2),g=D*(1-t^2)/(1+t^2));
        if(j==1,t=1+p^(a+1)+O(p^320);y=D*2*t/(1+t^2);g=D*(1-t^2)/(1+t^2);extra++);
        my(z=sqrt(g^2-x^2),f=sqrt(D^2-x^2),k=sqrt(x^2+y^2));
        my(A=row(p,a,ii,x,y,z,D,f,g,k,1),B=row(p,a,ii,z,y,x,D,k,g,f,1));
        if(max(valuation(A[2]-B[2],p),valuation(A[2]*B[2]-1,p))<2*a,error("shared comparison"));
        shared++;
        if(valuation(t^2-1,p)>0,next);
        x=ii*(t^2+1)/(2*t);y=(t^2-1)/(2*t);z=sqrt(D^2-x^2-y^2);
        if(valuation(z-1,p)==0,z=-z);
        for(s=0,7,
          f=(-1)^bittest(s,0)*sqrt(D^2-x^2);g=(-1)^bittest(s,1)*sqrt(D^2-y^2);k=(-1)^bittest(s,2)*sqrt(D^2-z^2);
          row(p,a,ii,x,y,z,D,f,g,k,0);row(p,a,ii,y,x,z,D,g,f,k,0);row(p,a,ii,z,x,y,D,k,f,g,0);
          check((z+ii*y)/(z-ii*y)+((t-ii)/(t+ii))^2,p,2*a,"u");
          check((z+ii*x)/(z-ii*x)+((t-1)/(t+1))^2,p,2*a,"v");
          check((y+ii*x)/(y-ii*x)+1/t^2,p,2*a,"w");
          un++
        )
      )
    )
  );
  print("split primes 5 13 17 29 37 41 73 97, exponents 1..10");
  print("unequal reduction checks ",une,", shared two-row comparisons ",shared,", including extra face valuation ",extra);
  print("unshared three-row comparisons with all eight face signs ",un,", rows ",3*un);
  print("deeper edge, two-row exact depth checks ",deep)
};
run();
