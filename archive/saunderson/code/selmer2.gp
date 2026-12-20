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
show(m,n) = {
  my(W,E, s, rk);
  W = ell_from_quartic(quart_uv(m,n));
  E = ellinit(W,1);
  s = ellselmer(E, 2);   /* 2-Selmer group */
  printf("(%d,%d) E_uV: 2-Selmer = %s (dim=%s)  rootno=%s\n", \
    m,n, s[1], s[2], ellrootno(E));
}
default(parisize,"400M");
show(29,6); show(32,21); show(33,32); show(64,45);
quit();
