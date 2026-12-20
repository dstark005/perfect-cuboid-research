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

scan_one(9,2)
scan_one(13,2)
scan_one(16,1)
scan_one(18,1)
scan_one(20,3)
scan_one(22,7)
scan_one(23,20)
scan_one(25,16)
scan_one(27,2)
scan_one(28,17)
scan_one(29,24)
scan_one(31,12)
scan_one(32,13)
scan_one(33,20)
scan_one(34,27)
scan_one(36,1)
scan_one(37,10)
scan_one(38,5)
scan_one(39,2)
scan_one(40,11)
scan_one(41,10)
scan_one(42,1)
scan_one(43,10)
scan_one(43,42)
scan_one(44,35)
scan_one(45,44)
scan_one(46,33)
scan_one(47,20)
scan_one(48,7)
scan_one(49,6)
scan_one(49,44)
scan_one(50,33)
scan_one(51,28)
scan_one(52,21)
scan_one(53,4)
scan_one(53,36)
scan_one(54,23)
scan_one(55,14)
scan_one(56,3)
scan_one(56,41)
scan_one(57,28)
scan_one(58,15)
scan_one(58,49)
scan_one(59,24)
scan_one(59,56)
scan_one(60,53)
scan_one(61,30)
scan_one(62,1)
scan_one(62,35)
scan_one(63,8)
scan_one(64,1)
scan_one(64,33)
scan_one(65,2)
scan_one(65,44)
scan_one(66,29)
scan_one(67,10)
scan_one(67,42)
scan_one(68,7)
scan_one(68,41)
scan_one(69,10)
scan_one(69,62)
scan_one(70,39)
scan_one(71,12)
scan_one(71,44)
scan_one(72,7)
scan_one(72,55)
scan_one(73,22)
scan_one(73,54)
scan_one(74,13)
scan_one(74,47)
scan_one(75,8)
scan_one(75,68)
scan_one(76,31)
scan_one(76,65)
scan_one(77,26)
scan_one(77,68)
scan_one(78,41)
scan_one(79,10)
scan_one(79,42)
scan_one(79,74)
scan_one(80,33)
scan_one(80,73)
scan_one(81,40)
scan_one(82,5)
scan_one(82,37)
scan_one(82,71)
scan_one(83,22)
scan_one(83,54)
scan_one(84,5)
scan_one(84,61)
scan_one(85,24)
scan_one(85,66)
scan_one(86,19)
scan_one(86,53)
scan_one(86,85)
scan_one(87,46)
scan_one(88,7)
scan_one(88,43)
scan_one(88,79)
scan_one(89,24)
scan_one(89,56)
scan_one(89,88)
scan_one(90,59)
scan_one(91,18)
scan_one(91,60)
scan_one(92,7)
scan_one(92,41)
scan_one(92,75)
scan_one(93,22)
scan_one(93,74)
scan_one(94,19)
scan_one(94,53)
scan_one(94,85)
scan_one(95,28)
scan_one(95,72)
scan_one(96,23)
scan_one(96,71)
scan_one(97,16)
scan_one(97,48)
scan_one(97,80)
scan_one(98,17)
scan_one(98,55)
scan_one(98,93)
scan_one(99,46)
scan_one(99,98)
scan_one(100,39)
scan_one(100,79)
quit
