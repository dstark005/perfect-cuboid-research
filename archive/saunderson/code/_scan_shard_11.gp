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

scan_one(8,1)
scan_one(12,1)
scan_one(15,2)
scan_one(17,10)
scan_one(19,14)
scan_one(21,20)
scan_one(23,12)
scan_one(25,6)
scan_one(26,19)
scan_one(28,9)
scan_one(29,16)
scan_one(31,4)
scan_one(32,5)
scan_one(33,8)
scan_one(34,19)
scan_one(35,24)
scan_one(37,2)
scan_one(37,34)
scan_one(38,31)
scan_one(40,1)
scan_one(41,2)
scan_one(41,34)
scan_one(43,2)
scan_one(43,34)
scan_one(44,25)
scan_one(45,28)
scan_one(46,25)
scan_one(47,12)
scan_one(47,44)
scan_one(48,43)
scan_one(49,34)
scan_one(50,23)
scan_one(51,16)
scan_one(52,11)
scan_one(52,47)
scan_one(53,28)
scan_one(54,11)
scan_one(55,4)
scan_one(55,48)
scan_one(56,31)
scan_one(57,16)
scan_one(58,7)
scan_one(58,41)
scan_one(59,16)
scan_one(59,48)
scan_one(60,41)
scan_one(61,22)
scan_one(61,54)
scan_one(62,25)
scan_one(62,59)
scan_one(63,50)
scan_one(64,25)
scan_one(64,57)
scan_one(65,34)
scan_one(66,17)
scan_one(67,2)
scan_one(67,34)
scan_one(67,66)
scan_one(68,33)
scan_one(68,67)
scan_one(69,50)
scan_one(70,29)
scan_one(71,4)
scan_one(71,36)
scan_one(71,68)
scan_one(72,43)
scan_one(73,14)
scan_one(73,46)
scan_one(74,5)
scan_one(74,39)
scan_one(74,71)
scan_one(75,56)
scan_one(76,23)
scan_one(76,55)
scan_one(77,16)
scan_one(77,58)
scan_one(78,29)
scan_one(79,2)
scan_one(79,34)
scan_one(79,66)
scan_one(80,23)
scan_one(80,63)
scan_one(81,28)
scan_one(81,76)
scan_one(82,29)
scan_one(82,63)
scan_one(83,14)
scan_one(83,46)
scan_one(83,78)
scan_one(84,47)
scan_one(85,14)
scan_one(85,56)
scan_one(86,11)
scan_one(86,45)
scan_one(86,77)
scan_one(87,34)
scan_one(87,86)
scan_one(88,35)
scan_one(88,69)
scan_one(89,16)
scan_one(89,48)
scan_one(89,80)
scan_one(90,43)
scan_one(91,8)
scan_one(91,48)
scan_one(91,90)
scan_one(92,33)
scan_one(92,65)
scan_one(93,10)
scan_one(93,58)
scan_one(94,11)
scan_one(94,43)
scan_one(94,77)
scan_one(95,18)
scan_one(95,62)
scan_one(96,11)
scan_one(96,59)
scan_one(97,8)
scan_one(97,40)
scan_one(97,72)
scan_one(98,9)
scan_one(98,45)
scan_one(98,83)
scan_one(99,32)
scan_one(99,82)
scan_one(100,29)
scan_one(100,69)
quit
