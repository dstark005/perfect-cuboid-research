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

scan_one(7,2)
scan_one(11,6)
scan_one(14,9)
scan_one(17,4)
scan_one(19,8)
scan_one(21,8)
scan_one(23,6)
scan_one(24,23)
scan_one(26,11)
scan_one(28,1)
scan_one(29,10)
scan_one(30,23)
scan_one(31,30)
scan_one(32,31)
scan_one(34,11)
scan_one(35,16)
scan_one(36,29)
scan_one(37,28)
scan_one(38,25)
scan_one(39,32)
scan_one(40,33)
scan_one(41,28)
scan_one(42,31)
scan_one(43,28)
scan_one(44,19)
scan_one(45,16)
scan_one(46,17)
scan_one(47,6)
scan_one(47,38)
scan_one(48,35)
scan_one(49,26)
scan_one(50,17)
scan_one(51,8)
scan_one(52,5)
scan_one(52,41)
scan_one(53,22)
scan_one(54,1)
scan_one(54,49)
scan_one(55,38)
scan_one(56,25)
scan_one(57,8)
scan_one(58,1)
scan_one(58,35)
scan_one(59,10)
scan_one(59,42)
scan_one(60,29)
scan_one(61,16)
scan_one(61,48)
scan_one(62,19)
scan_one(62,53)
scan_one(63,40)
scan_one(64,19)
scan_one(64,51)
scan_one(65,24)
scan_one(66,5)
scan_one(66,59)
scan_one(67,28)
scan_one(67,60)
scan_one(68,27)
scan_one(68,61)
scan_one(69,38)
scan_one(70,19)
scan_one(70,67)
scan_one(71,30)
scan_one(71,62)
scan_one(72,35)
scan_one(73,8)
scan_one(73,40)
scan_one(73,72)
scan_one(74,31)
scan_one(74,65)
scan_one(75,44)
scan_one(76,15)
scan_one(76,49)
scan_one(77,8)
scan_one(77,50)
scan_one(78,19)
scan_one(78,71)
scan_one(79,28)
scan_one(79,60)
scan_one(80,17)
scan_one(80,57)
scan_one(81,20)
scan_one(81,68)
scan_one(82,23)
scan_one(82,57)
scan_one(83,8)
scan_one(83,40)
scan_one(83,72)
scan_one(84,37)
scan_one(85,6)
scan_one(85,48)
scan_one(86,5)
scan_one(86,37)
scan_one(86,71)
scan_one(87,26)
scan_one(87,76)
scan_one(88,27)
scan_one(88,63)
scan_one(89,10)
scan_one(89,42)
scan_one(89,74)
scan_one(90,31)
scan_one(91,2)
scan_one(91,40)
scan_one(91,82)
scan_one(92,27)
scan_one(92,59)
scan_one(93,2)
scan_one(93,50)
scan_one(94,5)
scan_one(94,37)
scan_one(94,71)
scan_one(95,12)
scan_one(95,54)
scan_one(96,1)
scan_one(96,49)
scan_one(97,2)
scan_one(97,34)
scan_one(97,66)
scan_one(98,1)
scan_one(98,39)
scan_one(98,75)
scan_one(99,20)
scan_one(99,74)
scan_one(100,21)
scan_one(100,61)
quit
