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

scan_one(8,7)
scan_one(12,11)
scan_one(15,14)
scan_one(17,16)
scan_one(20,1)
scan_one(22,5)
scan_one(23,18)
scan_one(25,14)
scan_one(26,25)
scan_one(28,15)
scan_one(29,22)
scan_one(31,10)
scan_one(32,11)
scan_one(33,16)
scan_one(34,25)
scan_one(35,34)
scan_one(37,8)
scan_one(38,3)
scan_one(38,37)
scan_one(40,9)
scan_one(41,8)
scan_one(41,40)
scan_one(43,8)
scan_one(43,40)
scan_one(44,31)
scan_one(45,38)
scan_one(46,31)
scan_one(47,18)
scan_one(48,5)
scan_one(49,4)
scan_one(49,40)
scan_one(50,31)
scan_one(51,26)
scan_one(52,19)
scan_one(53,2)
scan_one(53,34)
scan_one(54,19)
scan_one(55,12)
scan_one(56,1)
scan_one(56,39)
scan_one(57,26)
scan_one(58,13)
scan_one(58,47)
scan_one(59,22)
scan_one(59,54)
scan_one(60,49)
scan_one(61,28)
scan_one(61,60)
scan_one(62,33)
scan_one(63,4)
scan_one(63,62)
scan_one(64,31)
scan_one(64,63)
scan_one(65,42)
scan_one(66,25)
scan_one(67,8)
scan_one(67,40)
scan_one(68,5)
scan_one(68,39)
scan_one(69,8)
scan_one(69,58)
scan_one(70,37)
scan_one(71,10)
scan_one(71,42)
scan_one(72,5)
scan_one(72,53)
scan_one(73,20)
scan_one(73,52)
scan_one(74,11)
scan_one(74,45)
scan_one(75,4)
scan_one(75,64)
scan_one(76,29)
scan_one(76,63)
scan_one(77,24)
scan_one(77,64)
scan_one(78,37)
scan_one(79,8)
scan_one(79,40)
scan_one(79,72)
scan_one(80,31)
scan_one(80,71)
scan_one(81,38)
scan_one(82,3)
scan_one(82,35)
scan_one(82,69)
scan_one(83,20)
scan_one(83,52)
scan_one(84,1)
scan_one(84,59)
scan_one(85,22)
scan_one(85,64)
scan_one(86,17)
scan_one(86,51)
scan_one(86,83)
scan_one(87,44)
scan_one(88,5)
scan_one(88,41)
scan_one(88,75)
scan_one(89,22)
scan_one(89,54)
scan_one(89,86)
scan_one(90,53)
scan_one(91,16)
scan_one(91,58)
scan_one(92,5)
scan_one(92,39)
scan_one(92,73)
scan_one(93,20)
scan_one(93,70)
scan_one(94,17)
scan_one(94,51)
scan_one(94,83)
scan_one(95,26)
scan_one(95,68)
scan_one(96,19)
scan_one(96,67)
scan_one(97,14)
scan_one(97,46)
scan_one(97,78)
scan_one(98,15)
scan_one(98,53)
scan_one(98,89)
scan_one(99,40)
scan_one(99,94)
scan_one(100,37)
scan_one(100,77)
quit
