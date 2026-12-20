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

scan_one(5,4)
scan_one(10,9)
scan_one(14,1)
scan_one(16,13)
scan_one(19,2)
scan_one(20,19)
scan_one(22,21)
scan_one(24,13)
scan_one(26,5)
scan_one(27,20)
scan_one(29,4)
scan_one(30,13)
scan_one(31,24)
scan_one(32,25)
scan_one(34,5)
scan_one(35,6)
scan_one(36,19)
scan_one(37,22)
scan_one(38,17)
scan_one(39,20)
scan_one(40,27)
scan_one(41,22)
scan_one(42,23)
scan_one(43,22)
scan_one(44,13)
scan_one(45,4)
scan_one(46,11)
scan_one(46,45)
scan_one(47,32)
scan_one(48,25)
scan_one(49,20)
scan_one(50,9)
scan_one(50,49)
scan_one(51,50)
scan_one(52,33)
scan_one(53,16)
scan_one(53,48)
scan_one(54,41)
scan_one(55,32)
scan_one(56,17)
scan_one(56,55)
scan_one(57,50)
scan_one(58,27)
scan_one(59,4)
scan_one(59,36)
scan_one(60,17)
scan_one(61,10)
scan_one(61,42)
scan_one(62,13)
scan_one(62,47)
scan_one(63,32)
scan_one(64,13)
scan_one(64,45)
scan_one(65,16)
scan_one(65,62)
scan_one(66,47)
scan_one(67,22)
scan_one(67,54)
scan_one(68,21)
scan_one(68,55)
scan_one(69,28)
scan_one(70,11)
scan_one(70,57)
scan_one(71,24)
scan_one(71,56)
scan_one(72,25)
scan_one(73,2)
scan_one(73,34)
scan_one(73,66)
scan_one(74,25)
scan_one(74,59)
scan_one(75,32)
scan_one(76,9)
scan_one(76,43)
scan_one(77,2)
scan_one(77,40)
scan_one(78,7)
scan_one(78,59)
scan_one(79,22)
scan_one(79,54)
scan_one(80,9)
scan_one(80,49)
scan_one(81,10)
scan_one(81,58)
scan_one(82,17)
scan_one(82,51)
scan_one(83,2)
scan_one(83,34)
scan_one(83,66)
scan_one(84,25)
scan_one(84,83)
scan_one(85,42)
scan_one(85,84)
scan_one(86,31)
scan_one(86,65)
scan_one(87,16)
scan_one(87,68)
scan_one(88,21)
scan_one(88,57)
scan_one(89,4)
scan_one(89,36)
scan_one(89,68)
scan_one(90,19)
scan_one(90,79)
scan_one(91,34)
scan_one(91,74)
scan_one(92,19)
scan_one(92,53)
scan_one(92,87)
scan_one(93,40)
scan_one(93,92)
scan_one(94,31)
scan_one(94,65)
scan_one(95,4)
scan_one(95,46)
scan_one(95,88)
scan_one(96,41)
scan_one(96,89)
scan_one(97,28)
scan_one(97,60)
scan_one(97,92)
scan_one(98,31)
scan_one(98,69)
scan_one(99,10)
scan_one(99,64)
scan_one(100,13)
scan_one(100,53)
scan_one(100,93)
quit
