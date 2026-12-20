\\ Split local controls for the body-prime comparison. All checks are p-adic.
\\ PARI's ellpointtoz computes the Tate lifts directly from the original curve.
default(parisizemax,536870912);
ge(v,p,n,label)={
  if(padicprec(v,p)<n+4,error("low precision ",label));
  if(valuation(v,p)<n,error(label," expected ",n," found ",valuation(v,p)))
};
lifts(p,x,y,z,D,a,b)={
  my(L=(D/x)^2,E=ellinit([0,1+L,0,L,0],O(p^460)),q=E.tate[3]);
  my(W=(z/y)^2,V=(D*z/(x*y))^2);
  my(R=[W,sqrt(W*(W+1)*(W+L))],S=[V,sqrt(V*(V+1)*(V+L))]);
  my(t=ellpointtoz(E,R),u=ellpointtoz(E,S),r=2*(a-b));
  if(valuation(t,p)!=0,t=t/q^(valuation(t,p)/(4*a)));
  u=u/q^floor(valuation(u,p)/(4*a));
  if(valuation(u,p)>2*a,u=q/u);
  if(valuation(u,p)!=r,error("Tate annulus"));
  ge(q*256/L^2-1,p,2*a,"q");
  ge((t-1)^2-4/W,p,3*b,"formal expansion");
  ge(u/(1-u)^2-V/4,p,2*a,"node expansion");
  [q,t,u]
};
pair(p,a,b,x,d,linear)={
  my(y=p^b,D=d*p^a+O(p^520),z=sqrt(D^2-x^2-y^2));
  my(f=sqrt(D^2-x^2),g=sqrt(D^2-y^2),k=sqrt(x^2+y^2+O(p^520)));
  my(A=lifts(p,x,y,z,D,a,b),B=lifts(p,z,y,x,D,a,b));
  ge(A[1]/B[1]-1,p,2*b,"q comparison");
  if(a==b && valuation(A[3]+1,p)>0,return(-1));
  if(a==b && valuation(A[3]/B[3]-1,p)==0,B[3]=1/B[3]);
  ge(A[3]/B[3]-1,p,2*b,"S comparison");
  my(j=2*a/gcd(2*a,a-b),i=(a-b)*j/(2*a));
  ge((A[3]/B[3])^j/(A[1]/B[1])^i-1,p,2*b,"matching powers");
  if(linear,
    my(n=p-1,m=lift((1-A[3]^n)/(A[2]-1))%p^b,m2=lift((1-B[3]^n)/(B[2]-1))%p^b);
    if(m%p==0||m2%p==0,error("trivial linear test"));
    ge(A[2]^m*A[3]^n-1,p,2*b,"R and S product");
    ge(B[2]^m2*B[3]^n-1,p,2*b,"R' and S' product");
    if((m^2+m2^2)%p^b,error("sum of squares"))
  );
  1
};
run()={
  my(count=0,linear=0,exceptional=0);
  foreach([5,13,17,29,37,41],p,
    for(a=1,16,
      for(b=1,a-1,foreach([1,3],x,
        if(pair(p,a,b,x,1,0)!=1,error("unequal"));
        count++
      ));
      my(t=teichmuller(4+O(p^560))*(1+p^a),d=sqrt(-4*t/(1-t)^2));
      if(p!=5,
        if(pair(p,a,a,1,d,1)!=1,error("equal"));
        linear++
      );
      if(pair(p,a,a,1,1+p^(2*a)*2,0)!=-1,error("minus one"));
      exceptional++
    )
  );
  print("paired Tate checks at six split primes through exponent 16");
  print("unequal exponents ",count," equal with two nontrivial local relations ",linear," excluded minus-one residues ",exceptional)
};
run();
