default(parisize, "40M")
/* fiber_scan.gp -- Batch scanner: read (m,n) pairs, emit rank bounds + torsion
   for the three elliptic quotients of the genus-3 fiber H_{m,n}.

   Reads from a file given as first GP argument (one "m n" per line, or
   "m,n"). Emits tab-separated:
     m n  pq_lb pq_ub pq_tors  uv_lb uv_ub uv_tors  t3_lb t3_ub t3_tors
   where *_tors is the torsion subgroup order (or -1 if not computed).

   This is the INDEPENDENT reproduction of the reference scan (no L-ratio
   refinement here; that is added separately in Sage). */

ell_from_quartic(Rc) = {
  my(P = 0, W, i, V);
  for(i=1, #Rc, P += Rc[i]*x^(i-1));
  W = ellfromeqn(y^2 - P);
  V = [W[1], W[2], W[3], W[4], W[5]];
  return(V);
}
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
/* rank bounds [lb,ub] and torsion order for a quartic */
rkt(Rc) = {
  my(W, E, rk, t, V);
  W = ell_from_quartic(Rc);
  E = ellinit(W, 1);
  rk = ellrank(E, 2);
  t = elltors(E);
  V = [rk[1], rk[2], t[1]];   /* t[1] = order of torsion subgroup */
  return(V);
}
scan_one(m, n) = {
  my(R, rp, ru, r3);
  R = fib(m, n);
  rp = rkt(R[1]);  ru = rkt(R[2]);  r3 = rkt(R[3]);
  printf("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n", \
    m, n, rp[1], rp[2], rp[3], ru[1], ru[2], ru[3], r3[1], r3[2], r3[3]);
}

scan_one(2,1)
scan_one(9,4)
scan_one(13,4)
scan_one(16,3)
scan_one(18,5)
scan_one(20,7)
scan_one(22,9)
scan_one(23,22)
scan_one(25,18)
scan_one(27,4)
scan_one(28,19)
scan_one(29,26)
scan_one(31,14)
scan_one(32,15)
scan_one(33,26)
scan_one(34,29)
scan_one(36,5)
scan_one(37,12)
scan_one(38,7)
scan_one(39,4)
scan_one(40,13)
scan_one(41,12)
scan_one(42,5)
scan_one(43,12)
scan_one(44,1)
scan_one(44,37)
scan_one(46,1)
scan_one(46,35)
scan_one(47,22)
scan_one(48,11)
scan_one(49,8)
scan_one(49,46)
scan_one(50,37)
scan_one(51,32)
scan_one(52,23)
scan_one(53,6)
scan_one(53,38)
scan_one(54,25)
scan_one(55,16)
scan_one(56,5)
scan_one(56,43)
scan_one(57,32)
scan_one(58,17)
scan_one(58,51)
scan_one(59,26)
scan_one(59,58)
scan_one(60,59)
scan_one(61,32)
scan_one(62,3)
scan_one(62,37)
scan_one(63,10)
scan_one(64,3)
scan_one(64,35)
scan_one(65,4)
scan_one(65,46)
scan_one(66,31)
scan_one(67,12)
scan_one(67,44)
scan_one(68,9)
scan_one(68,43)
scan_one(69,14)
scan_one(69,64)
scan_one(70,41)
scan_one(71,14)
scan_one(71,46)
scan_one(72,11)
scan_one(72,59)
scan_one(73,24)
scan_one(73,56)
scan_one(74,15)
scan_one(74,49)
scan_one(75,14)
scan_one(75,74)
scan_one(76,33)
scan_one(76,67)
scan_one(77,30)
scan_one(77,72)
scan_one(78,43)
scan_one(79,12)
scan_one(79,44)
scan_one(79,76)
scan_one(80,37)
scan_one(80,77)
scan_one(81,44)
scan_one(82,7)
scan_one(82,39)
scan_one(82,73)
scan_one(83,24)
scan_one(83,56)
scan_one(84,11)
scan_one(84,65)
scan_one(85,26)
scan_one(85,72)
scan_one(86,21)
scan_one(86,55)
scan_one(87,2)
scan_one(87,50)
scan_one(88,9)
scan_one(88,45)
scan_one(88,81)
scan_one(89,26)
scan_one(89,58)
scan_one(90,1)
scan_one(90,61)
scan_one(91,20)
scan_one(91,62)
scan_one(92,9)
scan_one(92,43)
scan_one(92,77)
scan_one(93,26)
scan_one(93,76)
scan_one(94,21)
scan_one(94,55)
scan_one(94,87)
scan_one(95,32)
scan_one(95,74)
scan_one(96,25)
scan_one(96,73)
scan_one(97,18)
scan_one(97,50)
scan_one(97,82)
scan_one(98,19)
scan_one(98,57)
scan_one(98,95)
scan_one(99,50)
scan_one(100,1)
scan_one(100,41)
scan_one(100,81)
quit
