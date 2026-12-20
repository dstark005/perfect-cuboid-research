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

scan_one(8,5)
scan_one(12,7)
scan_one(15,8)
scan_one(17,14)
scan_one(19,18)
scan_one(22,3)
scan_one(23,16)
scan_one(25,12)
scan_one(26,23)
scan_one(28,13)
scan_one(29,20)
scan_one(31,8)
scan_one(32,9)
scan_one(33,14)
scan_one(34,23)
scan_one(35,32)
scan_one(37,6)
scan_one(38,1)
scan_one(38,35)
scan_one(40,7)
scan_one(41,6)
scan_one(41,38)
scan_one(43,6)
scan_one(43,38)
scan_one(44,29)
scan_one(45,34)
scan_one(46,29)
scan_one(47,16)
scan_one(48,1)
scan_one(49,2)
scan_one(49,38)
scan_one(50,29)
scan_one(51,22)
scan_one(52,17)
scan_one(52,51)
scan_one(53,32)
scan_one(54,17)
scan_one(55,8)
scan_one(55,54)
scan_one(56,37)
scan_one(57,22)
scan_one(58,11)
scan_one(58,45)
scan_one(59,20)
scan_one(59,52)
scan_one(60,47)
scan_one(61,26)
scan_one(61,58)
scan_one(62,29)
scan_one(63,2)
scan_one(63,58)
scan_one(64,29)
scan_one(64,61)
scan_one(65,38)
scan_one(66,23)
scan_one(67,6)
scan_one(67,38)
scan_one(68,3)
scan_one(68,37)
scan_one(69,4)
scan_one(69,56)
scan_one(70,33)
scan_one(71,8)
scan_one(71,40)
scan_one(72,1)
scan_one(72,49)
scan_one(73,18)
scan_one(73,50)
scan_one(74,9)
scan_one(74,43)
scan_one(75,2)
scan_one(75,62)
scan_one(76,27)
scan_one(76,61)
scan_one(77,20)
scan_one(77,62)
scan_one(78,35)
scan_one(79,6)
scan_one(79,38)
scan_one(79,70)
scan_one(80,29)
scan_one(80,69)
scan_one(81,34)
scan_one(82,1)
scan_one(82,33)
scan_one(82,67)
scan_one(83,18)
scan_one(83,50)
scan_one(83,82)
scan_one(84,55)
scan_one(85,18)
scan_one(85,62)
scan_one(86,15)
scan_one(86,49)
scan_one(86,81)
scan_one(87,40)
scan_one(88,3)
scan_one(88,39)
scan_one(88,73)
scan_one(89,20)
scan_one(89,52)
scan_one(89,84)
scan_one(90,49)
scan_one(91,12)
scan_one(91,54)
scan_one(92,3)
scan_one(92,37)
scan_one(92,71)
scan_one(93,16)
scan_one(93,68)
scan_one(94,15)
scan_one(94,49)
scan_one(94,81)
scan_one(95,24)
scan_one(95,66)
scan_one(96,17)
scan_one(96,65)
scan_one(97,12)
scan_one(97,44)
scan_one(97,76)
scan_one(98,13)
scan_one(98,51)
scan_one(98,87)
scan_one(99,38)
scan_one(99,92)
scan_one(100,33)
scan_one(100,73)
quit
