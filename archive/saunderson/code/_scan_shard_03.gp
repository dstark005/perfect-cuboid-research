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

scan_one(4,3)
scan_one(10,3)
scan_one(13,10)
scan_one(16,9)
scan_one(18,13)
scan_one(20,13)
scan_one(22,17)
scan_one(24,7)
scan_one(26,1)
scan_one(27,14)
scan_one(28,27)
scan_one(30,7)
scan_one(31,20)
scan_one(32,21)
scan_one(34,1)
scan_one(35,2)
scan_one(36,13)
scan_one(37,18)
scan_one(38,13)
scan_one(39,14)
scan_one(40,21)
scan_one(41,18)
scan_one(42,17)
scan_one(43,18)
scan_one(44,7)
scan_one(44,43)
scan_one(46,7)
scan_one(46,41)
scan_one(47,28)
scan_one(48,19)
scan_one(49,16)
scan_one(50,3)
scan_one(50,43)
scan_one(51,44)
scan_one(52,29)
scan_one(53,12)
scan_one(53,44)
scan_one(54,35)
scan_one(55,26)
scan_one(56,13)
scan_one(56,51)
scan_one(57,44)
scan_one(58,23)
scan_one(58,57)
scan_one(59,32)
scan_one(60,11)
scan_one(61,6)
scan_one(61,38)
scan_one(62,9)
scan_one(62,43)
scan_one(63,22)
scan_one(64,9)
scan_one(64,41)
scan_one(65,12)
scan_one(65,56)
scan_one(66,41)
scan_one(67,18)
scan_one(67,50)
scan_one(68,15)
scan_one(68,49)
scan_one(69,22)
scan_one(70,3)
scan_one(70,51)
scan_one(71,20)
scan_one(71,52)
scan_one(72,19)
scan_one(72,67)
scan_one(73,30)
scan_one(73,62)
scan_one(74,21)
scan_one(74,55)
scan_one(75,26)
scan_one(76,5)
scan_one(76,39)
scan_one(76,73)
scan_one(77,36)
scan_one(78,1)
scan_one(78,53)
scan_one(79,18)
scan_one(79,50)
scan_one(80,3)
scan_one(80,43)
scan_one(81,4)
scan_one(81,52)
scan_one(82,13)
scan_one(82,47)
scan_one(82,79)
scan_one(83,30)
scan_one(83,62)
scan_one(84,19)
scan_one(84,73)
scan_one(85,36)
scan_one(85,78)
scan_one(86,27)
scan_one(86,61)
scan_one(87,10)
scan_one(87,62)
scan_one(88,17)
scan_one(88,51)
scan_one(88,87)
scan_one(89,32)
scan_one(89,64)
scan_one(90,13)
scan_one(90,73)
scan_one(91,30)
scan_one(91,68)
scan_one(92,15)
scan_one(92,49)
scan_one(92,83)
scan_one(93,34)
scan_one(93,86)
scan_one(94,27)
scan_one(94,61)
scan_one(94,93)
scan_one(95,42)
scan_one(95,84)
scan_one(96,35)
scan_one(96,83)
scan_one(97,24)
scan_one(97,56)
scan_one(97,88)
scan_one(98,27)
scan_one(98,65)
scan_one(99,4)
scan_one(99,58)
scan_one(100,9)
scan_one(100,49)
scan_one(100,89)
quit
