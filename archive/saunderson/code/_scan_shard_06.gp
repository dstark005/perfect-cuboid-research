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

scan_one(6,1)
scan_one(11,2)
scan_one(14,3)
scan_one(16,15)
scan_one(19,4)
scan_one(21,2)
scan_one(23,2)
scan_one(24,17)
scan_one(26,7)
scan_one(27,22)
scan_one(29,6)
scan_one(30,17)
scan_one(31,26)
scan_one(32,27)
scan_one(34,7)
scan_one(35,8)
scan_one(36,23)
scan_one(37,24)
scan_one(38,21)
scan_one(39,22)
scan_one(40,29)
scan_one(41,24)
scan_one(42,25)
scan_one(43,24)
scan_one(44,15)
scan_one(45,8)
scan_one(46,13)
scan_one(47,2)
scan_one(47,34)
scan_one(48,29)
scan_one(49,22)
scan_one(50,11)
scan_one(51,2)
scan_one(52,1)
scan_one(52,35)
scan_one(53,18)
scan_one(53,50)
scan_one(54,43)
scan_one(55,34)
scan_one(56,19)
scan_one(57,2)
scan_one(57,52)
scan_one(58,31)
scan_one(59,6)
scan_one(59,38)
scan_one(60,19)
scan_one(61,12)
scan_one(61,44)
scan_one(62,15)
scan_one(62,49)
scan_one(63,34)
scan_one(64,15)
scan_one(64,47)
scan_one(65,18)
scan_one(65,64)
scan_one(66,49)
scan_one(67,24)
scan_one(67,56)
scan_one(68,23)
scan_one(68,57)
scan_one(69,32)
scan_one(70,13)
scan_one(70,59)
scan_one(71,26)
scan_one(71,58)
scan_one(72,29)
scan_one(73,4)
scan_one(73,36)
scan_one(73,68)
scan_one(74,27)
scan_one(74,61)
scan_one(75,34)
scan_one(76,11)
scan_one(76,45)
scan_one(77,4)
scan_one(77,46)
scan_one(78,11)
scan_one(78,61)
scan_one(79,24)
scan_one(79,56)
scan_one(80,11)
scan_one(80,51)
scan_one(81,14)
scan_one(81,62)
scan_one(82,19)
scan_one(82,53)
scan_one(83,4)
scan_one(83,36)
scan_one(83,68)
scan_one(84,29)
scan_one(85,2)
scan_one(85,44)
scan_one(86,1)
scan_one(86,33)
scan_one(86,67)
scan_one(87,20)
scan_one(87,70)
scan_one(88,23)
scan_one(88,59)
scan_one(89,6)
scan_one(89,38)
scan_one(89,70)
scan_one(90,23)
scan_one(90,83)
scan_one(91,36)
scan_one(91,76)
scan_one(92,21)
scan_one(92,55)
scan_one(92,89)
scan_one(93,44)
scan_one(94,1)
scan_one(94,33)
scan_one(94,67)
scan_one(95,6)
scan_one(95,48)
scan_one(95,92)
scan_one(96,43)
scan_one(96,91)
scan_one(97,30)
scan_one(97,62)
scan_one(97,94)
scan_one(98,33)
scan_one(98,71)
scan_one(99,14)
scan_one(99,68)
scan_one(100,17)
scan_one(100,57)
scan_one(100,97)
quit
