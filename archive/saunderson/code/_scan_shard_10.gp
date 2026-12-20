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

scan_one(7,6)
scan_one(11,10)
scan_one(14,13)
scan_one(17,8)
scan_one(19,12)
scan_one(21,16)
scan_one(23,10)
scan_one(25,4)
scan_one(26,17)
scan_one(28,5)
scan_one(29,14)
scan_one(31,2)
scan_one(32,3)
scan_one(33,4)
scan_one(34,15)
scan_one(35,22)
scan_one(36,35)
scan_one(37,32)
scan_one(38,29)
scan_one(39,38)
scan_one(40,39)
scan_one(41,32)
scan_one(42,41)
scan_one(43,32)
scan_one(44,23)
scan_one(45,26)
scan_one(46,21)
scan_one(47,10)
scan_one(47,42)
scan_one(48,41)
scan_one(49,32)
scan_one(50,21)
scan_one(51,14)
scan_one(52,9)
scan_one(52,45)
scan_one(53,26)
scan_one(54,7)
scan_one(55,2)
scan_one(55,46)
scan_one(56,29)
scan_one(57,14)
scan_one(58,5)
scan_one(58,39)
scan_one(59,14)
scan_one(59,46)
scan_one(60,37)
scan_one(61,20)
scan_one(61,52)
scan_one(62,23)
scan_one(62,57)
scan_one(63,46)
scan_one(64,23)
scan_one(64,55)
scan_one(65,32)
scan_one(66,13)
scan_one(66,65)
scan_one(67,32)
scan_one(67,64)
scan_one(68,31)
scan_one(68,65)
scan_one(69,44)
scan_one(70,27)
scan_one(71,2)
scan_one(71,34)
scan_one(71,66)
scan_one(72,41)
scan_one(73,12)
scan_one(73,44)
scan_one(74,3)
scan_one(74,35)
scan_one(74,69)
scan_one(75,52)
scan_one(76,21)
scan_one(76,53)
scan_one(77,12)
scan_one(77,54)
scan_one(78,25)
scan_one(78,77)
scan_one(79,32)
scan_one(79,64)
scan_one(80,21)
scan_one(80,61)
scan_one(81,26)
scan_one(81,74)
scan_one(82,27)
scan_one(82,61)
scan_one(83,12)
scan_one(83,44)
scan_one(83,76)
scan_one(84,43)
scan_one(85,12)
scan_one(85,54)
scan_one(86,9)
scan_one(86,41)
scan_one(86,75)
scan_one(87,32)
scan_one(87,82)
scan_one(88,31)
scan_one(88,67)
scan_one(89,14)
scan_one(89,46)
scan_one(89,78)
scan_one(90,41)
scan_one(91,6)
scan_one(91,46)
scan_one(91,88)
scan_one(92,31)
scan_one(92,63)
scan_one(93,8)
scan_one(93,56)
scan_one(94,9)
scan_one(94,41)
scan_one(94,75)
scan_one(95,16)
scan_one(95,58)
scan_one(96,7)
scan_one(96,55)
scan_one(97,6)
scan_one(97,38)
scan_one(97,70)
scan_one(98,5)
scan_one(98,43)
scan_one(98,81)
scan_one(99,28)
scan_one(99,80)
scan_one(100,27)
scan_one(100,67)
quit
