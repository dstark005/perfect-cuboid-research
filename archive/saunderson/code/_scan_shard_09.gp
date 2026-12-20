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

scan_one(7,4)
scan_one(11,8)
scan_one(14,11)
scan_one(17,6)
scan_one(19,10)
scan_one(21,10)
scan_one(23,8)
scan_one(25,2)
scan_one(26,15)
scan_one(28,3)
scan_one(29,12)
scan_one(30,29)
scan_one(32,1)
scan_one(33,2)
scan_one(34,13)
scan_one(35,18)
scan_one(36,31)
scan_one(37,30)
scan_one(38,27)
scan_one(39,34)
scan_one(40,37)
scan_one(41,30)
scan_one(42,37)
scan_one(43,30)
scan_one(44,21)
scan_one(45,22)
scan_one(46,19)
scan_one(47,8)
scan_one(47,40)
scan_one(48,37)
scan_one(49,30)
scan_one(50,19)
scan_one(51,10)
scan_one(52,7)
scan_one(52,43)
scan_one(53,24)
scan_one(54,5)
scan_one(54,53)
scan_one(55,42)
scan_one(56,27)
scan_one(57,10)
scan_one(58,3)
scan_one(58,37)
scan_one(59,12)
scan_one(59,44)
scan_one(60,31)
scan_one(61,18)
scan_one(61,50)
scan_one(62,21)
scan_one(62,55)
scan_one(63,44)
scan_one(64,21)
scan_one(64,53)
scan_one(65,28)
scan_one(66,7)
scan_one(66,61)
scan_one(67,30)
scan_one(67,62)
scan_one(68,29)
scan_one(68,63)
scan_one(69,40)
scan_one(70,23)
scan_one(70,69)
scan_one(71,32)
scan_one(71,64)
scan_one(72,37)
scan_one(73,10)
scan_one(73,42)
scan_one(74,1)
scan_one(74,33)
scan_one(74,67)
scan_one(75,46)
scan_one(76,17)
scan_one(76,51)
scan_one(77,10)
scan_one(77,52)
scan_one(78,23)
scan_one(78,73)
scan_one(79,30)
scan_one(79,62)
scan_one(80,19)
scan_one(80,59)
scan_one(81,22)
scan_one(81,70)
scan_one(82,25)
scan_one(82,59)
scan_one(83,10)
scan_one(83,42)
scan_one(83,74)
scan_one(84,41)
scan_one(85,8)
scan_one(85,52)
scan_one(86,7)
scan_one(86,39)
scan_one(86,73)
scan_one(87,28)
scan_one(87,80)
scan_one(88,29)
scan_one(88,65)
scan_one(89,12)
scan_one(89,44)
scan_one(89,76)
scan_one(90,37)
scan_one(91,4)
scan_one(91,44)
scan_one(91,86)
scan_one(92,29)
scan_one(92,61)
scan_one(93,4)
scan_one(93,52)
scan_one(94,7)
scan_one(94,39)
scan_one(94,73)
scan_one(95,14)
scan_one(95,56)
scan_one(96,5)
scan_one(96,53)
scan_one(97,4)
scan_one(97,36)
scan_one(97,68)
scan_one(98,3)
scan_one(98,41)
scan_one(98,79)
scan_one(99,26)
scan_one(99,76)
scan_one(100,23)
scan_one(100,63)
quit
