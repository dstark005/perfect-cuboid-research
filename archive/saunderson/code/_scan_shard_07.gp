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

scan_one(6,5)
scan_one(11,4)
scan_one(14,5)
scan_one(17,2)
scan_one(19,6)
scan_one(21,4)
scan_one(23,4)
scan_one(24,19)
scan_one(26,9)
scan_one(27,26)
scan_one(29,8)
scan_one(30,19)
scan_one(31,28)
scan_one(32,29)
scan_one(34,9)
scan_one(35,12)
scan_one(36,25)
scan_one(37,26)
scan_one(38,23)
scan_one(39,28)
scan_one(40,31)
scan_one(41,26)
scan_one(42,29)
scan_one(43,26)
scan_one(44,17)
scan_one(45,14)
scan_one(46,15)
scan_one(47,4)
scan_one(47,36)
scan_one(48,31)
scan_one(49,24)
scan_one(50,13)
scan_one(51,4)
scan_one(52,3)
scan_one(52,37)
scan_one(53,20)
scan_one(53,52)
scan_one(54,47)
scan_one(55,36)
scan_one(56,23)
scan_one(57,4)
scan_one(57,56)
scan_one(58,33)
scan_one(59,8)
scan_one(59,40)
scan_one(60,23)
scan_one(61,14)
scan_one(61,46)
scan_one(62,17)
scan_one(62,51)
scan_one(63,38)
scan_one(64,17)
scan_one(64,49)
scan_one(65,22)
scan_one(66,1)
scan_one(66,53)
scan_one(67,26)
scan_one(67,58)
scan_one(68,25)
scan_one(68,59)
scan_one(69,34)
scan_one(70,17)
scan_one(70,61)
scan_one(71,28)
scan_one(71,60)
scan_one(72,31)
scan_one(73,6)
scan_one(73,38)
scan_one(73,70)
scan_one(74,29)
scan_one(74,63)
scan_one(75,38)
scan_one(76,13)
scan_one(76,47)
scan_one(77,6)
scan_one(77,48)
scan_one(78,17)
scan_one(78,67)
scan_one(79,26)
scan_one(79,58)
scan_one(80,13)
scan_one(80,53)
scan_one(81,16)
scan_one(81,64)
scan_one(82,21)
scan_one(82,55)
scan_one(83,6)
scan_one(83,38)
scan_one(83,70)
scan_one(84,31)
scan_one(85,4)
scan_one(85,46)
scan_one(86,3)
scan_one(86,35)
scan_one(86,69)
scan_one(87,22)
scan_one(87,74)
scan_one(88,25)
scan_one(88,61)
scan_one(89,8)
scan_one(89,40)
scan_one(89,72)
scan_one(90,29)
scan_one(90,89)
scan_one(91,38)
scan_one(91,80)
scan_one(92,25)
scan_one(92,57)
scan_one(92,91)
scan_one(93,46)
scan_one(94,3)
scan_one(94,35)
scan_one(94,69)
scan_one(95,8)
scan_one(95,52)
scan_one(95,94)
scan_one(96,47)
scan_one(96,95)
scan_one(97,32)
scan_one(97,64)
scan_one(97,96)
scan_one(98,37)
scan_one(98,73)
scan_one(99,16)
scan_one(99,70)
scan_one(100,19)
scan_one(100,59)
scan_one(100,99)
quit
