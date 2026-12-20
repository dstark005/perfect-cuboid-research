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

scan_one(8,3)
scan_one(12,5)
scan_one(15,4)
scan_one(17,12)
scan_one(19,16)
scan_one(22,1)
scan_one(23,14)
scan_one(25,8)
scan_one(26,21)
scan_one(28,11)
scan_one(29,18)
scan_one(31,6)
scan_one(32,7)
scan_one(33,10)
scan_one(34,21)
scan_one(35,26)
scan_one(37,4)
scan_one(37,36)
scan_one(38,33)
scan_one(40,3)
scan_one(41,4)
scan_one(41,36)
scan_one(43,4)
scan_one(43,36)
scan_one(44,27)
scan_one(45,32)
scan_one(46,27)
scan_one(47,14)
scan_one(47,46)
scan_one(48,47)
scan_one(49,36)
scan_one(50,27)
scan_one(51,20)
scan_one(52,15)
scan_one(52,49)
scan_one(53,30)
scan_one(54,13)
scan_one(55,6)
scan_one(55,52)
scan_one(56,33)
scan_one(57,20)
scan_one(58,9)
scan_one(58,43)
scan_one(59,18)
scan_one(59,50)
scan_one(60,43)
scan_one(61,24)
scan_one(61,56)
scan_one(62,27)
scan_one(62,61)
scan_one(63,52)
scan_one(64,27)
scan_one(64,59)
scan_one(65,36)
scan_one(66,19)
scan_one(67,4)
scan_one(67,36)
scan_one(68,1)
scan_one(68,35)
scan_one(69,2)
scan_one(69,52)
scan_one(70,31)
scan_one(71,6)
scan_one(71,38)
scan_one(71,70)
scan_one(72,47)
scan_one(73,16)
scan_one(73,48)
scan_one(74,7)
scan_one(74,41)
scan_one(74,73)
scan_one(75,58)
scan_one(76,25)
scan_one(76,59)
scan_one(77,18)
scan_one(77,60)
scan_one(78,31)
scan_one(79,4)
scan_one(79,36)
scan_one(79,68)
scan_one(80,27)
scan_one(80,67)
scan_one(81,32)
scan_one(81,80)
scan_one(82,31)
scan_one(82,65)
scan_one(83,16)
scan_one(83,48)
scan_one(83,80)
scan_one(84,53)
scan_one(85,16)
scan_one(85,58)
scan_one(86,13)
scan_one(86,47)
scan_one(86,79)
scan_one(87,38)
scan_one(88,1)
scan_one(88,37)
scan_one(88,71)
scan_one(89,18)
scan_one(89,50)
scan_one(89,82)
scan_one(90,47)
scan_one(91,10)
scan_one(91,50)
scan_one(92,1)
scan_one(92,35)
scan_one(92,67)
scan_one(93,14)
scan_one(93,64)
scan_one(94,13)
scan_one(94,45)
scan_one(94,79)
scan_one(95,22)
scan_one(95,64)
scan_one(96,13)
scan_one(96,61)
scan_one(97,10)
scan_one(97,42)
scan_one(97,74)
scan_one(98,11)
scan_one(98,47)
scan_one(98,85)
scan_one(99,34)
scan_one(99,86)
scan_one(100,31)
scan_one(100,71)
quit
