ell_from_quartic(Rc) = {
  my(P=0, W, i, V);
  for(i=1, #Rc, P += Rc[i]*x^(i-1));
  W = ellfromeqn(y^2 - P);
  V=[W[1],W[2],W[3],W[4],W[5]]; return(V);
}
quart_uv(m, n) = {
  my(U2,V2,W2,A1,B1,A2,B2,V);
  U2=m^2-n^2; V2=2*m*n; W2=m^2+n^2;
  A1=V2^2; B1=4*(U2^2-V2^2); A2=W2^2; B2=-4*V2^2;
  V=[B1*B2,0,A1*B2+A2*B1,0,A1*A2]; return(V);
}
check(m,n) = {
  my(W,E, r2, r3, t, msg);
  W = ell_from_quartic(quart_uv(m,n));
  E = ellinit(W,1);
  r2 = ellrank(E,2);
  r3 = ellrank(E,3);
  t = elltors(E);
  if(r3[1]==0 && r3[2]==0, msg="RANK-0 CONFIRMED (independent of L-ratio)", msg="not sharp");
  printf("(%d,%d) E_uV: ellrank2=[%s,%s] ellrank3=[%s,%s] tors=%s  %s\n", \
    m,n, r2[1],r2[2], r3[1],r3[2], t[1], msg);
}
default(parisize,"400M");
check(29,6);
check(32,21);
check(33,32);
quit();
