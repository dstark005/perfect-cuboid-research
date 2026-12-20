\\ Test v2 of the order of R modulo nonsingular reduction at 2.
\\ Work with U on the original curve, or equivalently U/4 on the
\\ nodal model. No global square conditions are assumed here.
default(parisizemax,536870912);
nodecheck(B)={
  my(counts=vector(3),N=0);
  for(J=4,B,for(j=2,J-2,
    foreach([1,3,5],k,
      my(x=k*2^J,D=1,u=(x/2^j)^2);
      my(E=ellinit([0,D^2+x^2,0,D^2*x^2,0]));
      my(P=[u+O(2^600),sqrt(u*(u+x^2)*(u+D^2)+O(2^600))]);
      my(ord=0,Q,e);
      for(i=1,2*(J-2),
        Q=ellmul(E,P,i);
        if(#Q==1,ord=i;break);
        if(padicprec(Q[1],2)<10,error("precision"));
        if(valuation(Q[1],2)<=2,ord=i;break)
      );
      if(ord==0,error("no component order"));
      e=max(0,1+valuation(J-2,2)-valuation(J-j-1,2));
      if(valuation(ord,2)!=e,error("order ",[J,j,k,ord,e]));
      if(e==0 && (J-j)%2==0,error("parity"));
      N++;counts[1+min(e,2)]++
    )
  ));
  print("nodal model, J up to ",B," local tests ",N," orders odd / twice odd / divisible by four ",counts)
};
nodecheck(40);
