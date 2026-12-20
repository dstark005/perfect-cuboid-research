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

scan_one(5,2)
scan_one(10,7)
scan_one(13,12)
scan_one(16,11)
scan_one(18,17)
scan_one(20,17)
scan_one(22,19)
scan_one(24,11)
scan_one(26,3)
scan_one(27,16)
scan_one(29,2)
scan_one(30,11)
scan_one(31,22)
scan_one(32,23)
scan_one(34,3)
scan_one(35,4)
scan_one(36,17)
scan_one(37,20)
scan_one(38,15)
scan_one(39,16)
scan_one(40,23)
scan_one(41,20)
scan_one(42,19)
scan_one(43,20)
scan_one(44,9)
scan_one(45,2)
scan_one(46,9)
scan_one(46,43)
scan_one(47,30)
scan_one(48,23)
scan_one(49,18)
scan_one(50,7)
scan_one(50,47)
scan_one(51,46)
scan_one(52,31)
scan_one(53,14)
scan_one(53,46)
scan_one(54,37)
scan_one(55,28)
scan_one(56,15)
scan_one(56,53)
scan_one(57,46)
scan_one(58,25)
scan_one(59,2)
scan_one(59,34)
scan_one(60,13)
scan_one(61,8)
scan_one(61,40)
scan_one(62,11)
scan_one(62,45)
scan_one(63,26)
scan_one(64,11)
scan_one(64,43)
scan_one(65,14)
scan_one(65,58)
scan_one(66,43)
scan_one(67,20)
scan_one(67,52)
scan_one(68,19)
scan_one(68,53)
scan_one(69,26)
scan_one(70,9)
scan_one(70,53)
scan_one(71,22)
scan_one(71,54)
scan_one(72,23)
scan_one(72,71)
scan_one(73,32)
scan_one(73,64)
scan_one(74,23)
scan_one(74,57)
scan_one(75,28)
scan_one(76,7)
scan_one(76,41)
scan_one(76,75)
scan_one(77,38)
scan_one(78,5)
scan_one(78,55)
scan_one(79,20)
scan_one(79,52)
scan_one(80,7)
scan_one(80,47)
scan_one(81,8)
scan_one(81,56)
scan_one(82,15)
scan_one(82,49)
scan_one(82,81)
scan_one(83,32)
scan_one(83,64)
scan_one(84,23)
scan_one(84,79)
scan_one(85,38)
scan_one(85,82)
scan_one(86,29)
scan_one(86,63)
scan_one(87,14)
scan_one(87,64)
scan_one(88,19)
scan_one(88,53)
scan_one(89,2)
scan_one(89,34)
scan_one(89,66)
scan_one(90,17)
scan_one(90,77)
scan_one(91,32)
scan_one(91,72)
scan_one(92,17)
scan_one(92,51)
scan_one(92,85)
scan_one(93,38)
scan_one(93,88)
scan_one(94,29)
scan_one(94,63)
scan_one(95,2)
scan_one(95,44)
scan_one(95,86)
scan_one(96,37)
scan_one(96,85)
scan_one(97,26)
scan_one(97,58)
scan_one(97,90)
scan_one(98,29)
scan_one(98,67)
scan_one(99,8)
scan_one(99,62)
scan_one(100,11)
scan_one(100,51)
scan_one(100,91)
quit
