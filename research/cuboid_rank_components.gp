\\ Local controls only. Compare actual group operations with the predicted
\\ 2-part of the order modulo nonsingular reduction on both models.
default(parisizemax,536870912);
v2(n)=valuation(n,2);
run(signx)={
  my(N=0,counts=vector(3),vmax=0);
  for(side=1,2,
    foreach([3,5,13,17,29],p,
      if(signx<0 && side==2 && p%4!=1,next);
      for(a=2,16,
        my(x=if(side==1,p^a,1),D=if(side==1,1,p^a));
        my(E=ellinit([0,D^2+signx*x^2,0,signx*x^2*D^2,0]));
        for(b=1,a-1,
          my(u=p^(2*(a-b)),v=sqrt(u*(u+signx*x^2)*(u+D^2)+O(p^480)));
          my(P=[u+O(p^480),v],ord=0,Q,t);
          for(i=1,2*a,
            Q=ellmul(E,P,i);
            if(#Q==1,ord=i;break);
            if(padicprec(Q[1],p)<5,error("precision loss"));
            if(valuation(Q[1],p)<=0,ord=i;break)
          );
          if(!ord,error("order missing"));
          t=if(v2(a)==v2(b),0,if(v2(a)<v2(b),1,1+v2(a)-v2(b)));
          if(v2(ord)!=t,error("mismatch ",[side,p,a,b,ord,t]));
          N++;counts[1+min(2,t)]++;vmax=max(vmax,t)
        )
      )
    )
  );
  print("model ",signx," local points ",N," orders odd / twice odd / divisible by four ",counts," max v2 ",vmax)
};
run(-1);
run(1);
