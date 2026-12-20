/* The fixed curves from the 3-, 4- and 8-torsion equations.
   Every polynomial here has a smooth rational point. For the quartics
   the negative leading coefficients exclude rational points at infinity. */
check(c,msg)=if(!c,error(msg));
cert(F,pts)={
  my(E=ellinit(ellfromeqn(y^2-F)),r=ellrank(E),T=elltors(E));
  check(poldisc(F)!=0 && #Set(pts)==#pts,"smooth, distinct");
  for(i=1,#pts,check(subst(F,x,pts[i][1])==pts[i][2]^2,"point"));
  if(poldegree(F)==4,check(pollead(F)<0,"no extra infinity point"));
  check(r[2]==0 && T[1]==#pts+(poldegree(F)==3),"exact count");
  print(F," upper ",r[2]," torsion ",T[1]," affine ",pts)
};
runall()={
  cert(x*(x-1)*(x+3),[[-3,0],[-1,2],[-1,-2],[0,0],[1,0],[3,6],[3,-6]]);
  cert((1+x)*(2-x^2),[[-1,0]]);
  cert((1+x)*(x^2-2),[[-1,0]]);
  cert((1-x)*(x^3-x^2+x+1),[[0,1],[0,-1],[1,0]]);
  cert(-(x+1)*(3*x^3+x^2+x-1),[[0,1],[0,-1],[-1,0]]);
  cert(-7*x^4-12*x^3-6*x^2-4*x+1,[[-1,2],[-1,-2],[0,1],[0,-1]]);
  cert(-(x^2-2*x-1)*(3*x^2+2*x+1),[[0,1],[0,-1]]);
};
iferr(runall(),E,print(E);quit(1));
