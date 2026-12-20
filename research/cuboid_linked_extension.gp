\\ Further local checks for the two lower rows when U_* = 1.
\\ Strict partial powers and odd roots on the scaled curve.
default(parisizemax,536870912);
default(parisize,64000000);
divs(r)={
  my(X=-6*r,A=81*(r-1)-27*r^2,B=54*r^3-243*r*(r-1),F=4*729*r*(1-r),d=vector(24));
  d[1]=1;d[2]=1;
  d[3]=3*X^4+6*A*X^2+12*B*X-A^2;
  d[4]=2*(X^6+5*A*X^4+20*B*X^3-5*A^2*X^2-4*A*B*X-A^3-8*B^2);
  for(n=5,24,
    my(j=n\2);
    if(n%2,
      d[n]=if(j%2,1,F^2)*d[j+2]*d[j]^3-if(j%2,F^2,1)*d[j-1]*d[j+1]^3,
      d[n]=d[j]*(d[j+2]*d[j-1]^2-d[j-2]*d[j+1]^2)
    )
  );
  d
};
ge(v,p,n,label)={
  if(padicprec(v,p)<n+5,error("precision ",label));
  if(valuation(v,p)<n,error(label," need ",n," found ",valuation(v,p)))
};
near(p,a,x,y,D)={
  my(l=(D/x)^2,E=ellinit([0,1-l,0,-l,0],O(p^400)),q=E.tate[3],w=(y/x)^2);
  my(t=ellpointtoz(E,[w,sqrt(w*(w+1)*(w-l))]));
  t=t/q^floor(valuation(t,p)/valuation(q,p));
  if(valuation(t,p)>2*a,t=q/t);
  if(valuation(t,p)!=valuation(w,p),error("wrong depth"));
  ge(t-w/4+w^2/8,p,min(3*valuation(w,p),2*a),"extra term");
  [t,q]
};
run()={
  my(low=0,high=0,roots=0,comparisons=0,nonunits=0);
  my(dp=divs('r),nr=0);
  for(j=1,4,
    my(W=dp[6*j],deg=poldegree(W));
    if(deg>10*(6*j)^3||log(sum(k=0,deg,abs(polcoef(W,k))))/log(2)>10*(6*j)^3,error("majorant"));
    my(H=numerator(subst(W,'r,('t+1)^2/(4*'t))));
    forstep(n=1,17,2,
      if(!polresultant(H,sum(k=0,3*n-1,'t^k)),error("common root"));
      nr++
    );
    foreach([3,4,7,13,17],c,
      my(E2=ellinit([81*(c-1)-27*c^2,54*c^3-243*c*(c-1)]));
      if(subst(elldivpol(E2,6*j),'x,-6*c)!=4*729*c*(1-c)*subst(W,'r,c),error("PARI polynomial"))
    )
  );
  print("exact odd-root resultants ",nr,", exact PARI polynomial comparisons 20");
  foreach([5,13,17,29,37,41,73,97],p,
    for(a=2,14,for(b=1,a-1,
      if(2*b>=a,next);
      my(y=p^b,D=p^a+O(p^480),x=2,z=sqrt(D^2-x^2-y^2));
      my(A=near(p,a,x,y,D),B=near(p,a,z,y,D));
      ge(B[1]/A[1]+1,p,min(4*b,2*a-2*b),"ratio");
      ge(B[2]/A[2]-1+2*(y/x)^2,p,min(4*b,2*a),"q linear");
      if(valuation(B[2]/A[2]-1,p)!=2*b,error("q precision"));
      low++
    ));
    for(a=1,6,
      my(ii=sqrt(-1+O(p^150)));
      for(j=2,p-2,
        my(t=teichmuller(j+O(p^150))*(1+p^a),N=znorder(Mod(j,p)));
        if(N%2==0,next);
        my(c=(t+1)^2/(4*t),s=1-c,E=ellinit([0,c,0,-s,0],O(p^110)));
        my(Y=sqrt(c*s),P=[-c,Y],X=-6*c,Y1=27*Y,A=81*(c-1)-27*c^2,B=54*c^3-243*c*(c-1));
        if(!ellisoncurve(E,P),error("flat"));
        ge(Y1^2-X^3-A*X-B,p,2*a,"short");
        my(E1=ellinit([A,B],O(p^100)));
        if(valuation(1+s,p)>0,nonunits++);
        for(m=1,4,
          my(M=ellmul(E1,[X,Y1],6*m),W=subst(dp[6*m],'r,c));
          if(#M!=2,error("torsion control"));
          if(valuation(M[1],p)<0,
            if(valuation(W,p)<-valuation(M[1],p)/2,error("division polynomial"));
            high++
          );
          comparisons++
        );
        roots++
      )
    )
  );
  print("strict 2b<a lifted comparisons ",low);
  print("odd-root specializations ",roots,", including singular fibers mod p ",nonunits);
  print("PARI multiplication comparisons ",comparisons,", of which formal ",high)
};
run();
