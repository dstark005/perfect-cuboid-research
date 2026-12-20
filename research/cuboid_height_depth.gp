\\ Local examples over Q_p only, not global cuboids.
depthcheck(E,V,p,d)={
  if(!ellisoncurve(E,V),error("not on curve"));
  foreach([1,2,p,p^2],k,
    my(T=ellmul(E,V,k));
    if(#T<2||padicprec(T[1],p)<10,error("precision"));
    if(valuation(T[1],p)!=-2*(d+valuation(k,p)),error("formal depth"))
  )
};
run()={
  my(first=0,second=0);
  foreach([3,5,7,13,17,29],p,
    for(side=1,2,
      if(side==2 && p%4!=1,next);
      for(a=2,12,for(b=1,a-1,
        my(x=if(side==1,p^a,1),D=if(side==2,p^a,1),y=p^b);
        my(Z=D^2-y^2-x^2,ep=O(p^400));
        my(z=sqrt(Z+ep),f=sqrt(D^2-x^2+ep),g=sqrt(D^2-y^2+ep),h=sqrt(x^2+y^2+ep));
        my(E=ellinit([0,D^2-x^2,0,-x^2*D^2,0]));
        my(P=[-f^2,x*D*f],W=[-z^2,z*g*h],T=if(side==1,[-D^2,0],[x^2,0]));
        depthcheck(E,elladd(E,P,T),p,a);
        depthcheck(E,elladd(E,W,T),p,b);
        first++;
        if(side==1,
          my(U=ellinit([0,D^2+y^2,0,D^2*y^2,0]));
          my(R=[(y*z/x)^2,(y*z/x)*(y*g/x)*(g*h/x)]);
          my(S=[(D*z/x)^2,(D*z/x)*(f*g/x)*(D*g/x)]);
          depthcheck(U,R,p,a-b);
          depthcheck(U,S,p,a);
          second++
        )
      ))
    )
  );
  print("first-curve depth pairs ",first," second-curve depth pairs ",second," total multiple checks ",8*(first+second))
};
run();
