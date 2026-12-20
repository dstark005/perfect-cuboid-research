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

scan_one(4,1)
scan_one(10,1)
scan_one(13,8)
scan_one(16,7)
scan_one(18,11)
scan_one(20,11)
scan_one(22,15)
scan_one(24,5)
scan_one(25,24)
scan_one(27,10)
scan_one(28,25)
scan_one(30,1)
scan_one(31,18)
scan_one(32,19)
scan_one(33,32)
scan_one(34,33)
scan_one(36,11)
scan_one(37,16)
scan_one(38,11)
scan_one(39,10)
scan_one(40,19)
scan_one(41,16)
scan_one(42,13)
scan_one(43,16)
scan_one(44,5)
scan_one(44,41)
scan_one(46,5)
scan_one(46,39)
scan_one(47,26)
scan_one(48,17)
scan_one(49,12)
scan_one(50,1)
scan_one(50,41)
scan_one(51,40)
scan_one(52,27)
scan_one(53,10)
scan_one(53,42)
scan_one(54,31)
scan_one(55,24)
scan_one(56,11)
scan_one(56,47)
scan_one(57,40)
scan_one(58,21)
scan_one(58,55)
scan_one(59,30)
scan_one(60,7)
scan_one(61,4)
scan_one(61,36)
scan_one(62,7)
scan_one(62,41)
scan_one(63,20)
scan_one(64,7)
scan_one(64,39)
scan_one(65,8)
scan_one(65,54)
scan_one(66,37)
scan_one(67,16)
scan_one(67,48)
scan_one(68,13)
scan_one(68,47)
scan_one(69,20)
scan_one(70,1)
scan_one(70,47)
scan_one(71,18)
scan_one(71,50)
scan_one(72,17)
scan_one(72,65)
scan_one(73,28)
scan_one(73,60)
scan_one(74,19)
scan_one(74,53)
scan_one(75,22)
scan_one(76,3)
scan_one(76,37)
scan_one(76,71)
scan_one(77,34)
scan_one(77,76)
scan_one(78,49)
scan_one(79,16)
scan_one(79,48)
scan_one(80,1)
scan_one(80,41)
scan_one(81,2)
scan_one(81,50)
scan_one(82,11)
scan_one(82,45)
scan_one(82,77)
scan_one(83,28)
scan_one(83,60)
scan_one(84,17)
scan_one(84,71)
scan_one(85,32)
scan_one(85,76)
scan_one(86,25)
scan_one(86,59)
scan_one(87,8)
scan_one(87,56)
scan_one(88,15)
scan_one(88,49)
scan_one(88,85)
scan_one(89,30)
scan_one(89,62)
scan_one(90,11)
scan_one(90,71)
scan_one(91,24)
scan_one(91,66)
scan_one(92,13)
scan_one(92,47)
scan_one(92,81)
scan_one(93,32)
scan_one(93,82)
scan_one(94,25)
scan_one(94,59)
scan_one(94,91)
scan_one(95,36)
scan_one(95,82)
scan_one(96,31)
scan_one(96,79)
scan_one(97,22)
scan_one(97,54)
scan_one(97,86)
scan_one(98,25)
scan_one(98,61)
scan_one(99,2)
scan_one(99,56)
scan_one(100,7)
scan_one(100,47)
scan_one(100,87)
quit
