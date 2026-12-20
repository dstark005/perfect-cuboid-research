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

scan_one(3,2)
scan_one(9,8)
scan_one(13,6)
scan_one(16,5)
scan_one(18,7)
scan_one(20,9)
scan_one(22,13)
scan_one(24,1)
scan_one(25,22)
scan_one(27,8)
scan_one(28,23)
scan_one(29,28)
scan_one(31,16)
scan_one(32,17)
scan_one(33,28)
scan_one(34,31)
scan_one(36,7)
scan_one(37,14)
scan_one(38,9)
scan_one(39,8)
scan_one(40,17)
scan_one(41,14)
scan_one(42,11)
scan_one(43,14)
scan_one(44,3)
scan_one(44,39)
scan_one(46,3)
scan_one(46,37)
scan_one(47,24)
scan_one(48,13)
scan_one(49,10)
scan_one(49,48)
scan_one(50,39)
scan_one(51,38)
scan_one(52,25)
scan_one(53,8)
scan_one(53,40)
scan_one(54,29)
scan_one(55,18)
scan_one(56,9)
scan_one(56,45)
scan_one(57,34)
scan_one(58,19)
scan_one(58,53)
scan_one(59,28)
scan_one(60,1)
scan_one(61,2)
scan_one(61,34)
scan_one(62,5)
scan_one(62,39)
scan_one(63,16)
scan_one(64,5)
scan_one(64,37)
scan_one(65,6)
scan_one(65,48)
scan_one(66,35)
scan_one(67,14)
scan_one(67,46)
scan_one(68,11)
scan_one(68,45)
scan_one(69,16)
scan_one(69,68)
scan_one(70,43)
scan_one(71,16)
scan_one(71,48)
scan_one(72,13)
scan_one(72,61)
scan_one(73,26)
scan_one(73,58)
scan_one(74,17)
scan_one(74,51)
scan_one(75,16)
scan_one(76,1)
scan_one(76,35)
scan_one(76,69)
scan_one(77,32)
scan_one(77,74)
scan_one(78,47)
scan_one(79,14)
scan_one(79,46)
scan_one(79,78)
scan_one(80,39)
scan_one(80,79)
scan_one(81,46)
scan_one(82,9)
scan_one(82,43)
scan_one(82,75)
scan_one(83,26)
scan_one(83,58)
scan_one(84,13)
scan_one(84,67)
scan_one(85,28)
scan_one(85,74)
scan_one(86,23)
scan_one(86,57)
scan_one(87,4)
scan_one(87,52)
scan_one(88,13)
scan_one(88,47)
scan_one(88,83)
scan_one(89,28)
scan_one(89,60)
scan_one(90,7)
scan_one(90,67)
scan_one(91,22)
scan_one(91,64)
scan_one(92,11)
scan_one(92,45)
scan_one(92,79)
scan_one(93,28)
scan_one(93,80)
scan_one(94,23)
scan_one(94,57)
scan_one(94,89)
scan_one(95,34)
scan_one(95,78)
scan_one(96,29)
scan_one(96,77)
scan_one(97,20)
scan_one(97,52)
scan_one(97,84)
scan_one(98,23)
scan_one(98,59)
scan_one(98,97)
scan_one(99,52)
scan_one(100,3)
scan_one(100,43)
scan_one(100,83)
quit
