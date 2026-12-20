/* fiber_ranks.gp -- Independent PARI computation of the three elliptic
   quotients' Mordell-Weil rank bounds for a master-tuple fiber (m,n).

   For a master tuple (m,n) with m>n, gcd=1, opposite parity:
       U2 = m^2 - n^2,  V2 = 2mn,  W2 = m^2 + n^2

   The perfect-cuboid condition on the fiber reduces to the genus-3 curve
       H:  y^2 = f(T),   f = P_t * Q_t   (even, degree 8 in T)
   with three Klein-4 involutions giving three elliptic quotients:

     E_PQ : inv s = T^2   ->  Y^2 = (V2^2 s^2+(4U2^2-2V2^2)s+V2^2)
                                       * (W2^2 s^2+2(U2^2-V2^2)s+W2^2)
     E_uV : inv u = T+1/T ->  V^2 = (V2^2 u^2+4(U2^2-V2^2))(W2^2 u^2-4V2^2)
     E_3  : inv w = T-1/T ->  V^2 = (V2^2 w^2+4U2^2)(W2^2 w^2+4U2^2)

   A fiber is ELIMINATED if any quotient has Mordell-Weil rank 0 (and the
   torsion-intersection check confirms only trivial H-points).

   GP SYNTAX NOTE: "return(expr)" is required for a value. Bare "return x"
   returns 0; there is no implicit last-expression return; "return [list]"
   fails to parse (must be "return([list])").
*/

/* Weierstrass coeffs [a1..a6] from a quartic R(x), Rc=[c0,c1,c2,c3,c4]. */
ell_from_quartic(Rc) = {
  my(P = 0, W, i, V);
  for(i=1, #Rc, P += Rc[i]*x^(i-1));
  W = ellfromeqn(y^2 - P);
  V = [W[1], W[2], W[3], W[4], W[5]];
  return(V);
}

/* The three quotient quartics as [Rpq, Ruv, R3]. */
fib(m, n) = {
  my(U2, V2, W2, pA, pB, pC, qA, qB, qC, Rpq, A1, B1, A2, B2, Ruv, C1, D1, C2, D2, R3, R);
  U2 = m^2-n^2;  V2 = 2*m*n;  W2 = m^2+n^2;
  pA = V2^2;  pB = 4*U2^2-2*V2^2;  pC = V2^2;
  qA = W2^2;  qB = 2*(U2^2-V2^2);  qC = W2^2;
  Rpq = [pC*qC, pB*qC+pC*qB, pA*qC+pB*qB+pC*qA, pA*qB+pB*qA, pA*qA];
  A1 = V2^2;  B1 = 4*(U2^2-V2^2);  A2 = W2^2;  B2 = -4*V2^2;
  Ruv = [B1*B2, 0, A1*B2+A2*B1, 0, A1*A2];
  C1 = V2^2;  D1 = 4*U2^2;  C2 = W2^2;  D2 = 4*U2^2;
  R3 = [D1*D2, 0, C1*D2+C2*D1, 0, C1*C2];
  R = [Rpq, Ruv, R3];
  return(R);
}

/* Mordell-Weil rank bounds [lb,ub] via Simon 2-descent (ellrank). */
rkq(Rc) = {
  my(W, E, rk, V);
  W = ell_from_quartic(Rc);
  E = ellinit(W, 1);
  rk = ellrank(E);
  V = [rk[1], rk[2]];
  return(V);
}

/* Print rank bounds for one fiber. */
do_fiber(m, n) = {
  my(R, rp, ru, r3);
  R = fib(m, n);
  rp = rkq(R[1]);  ru = rkq(R[2]);  r3 = rkq(R[3]);
  printf("(%d,%d)  E_PQ=[%d,%d]  E_uV=[%d,%d]  E_3=[%d,%d]\n", \
         m, n, rp[1], rp[2], ru[1], ru[2], r3[1], r3[2]);
}
