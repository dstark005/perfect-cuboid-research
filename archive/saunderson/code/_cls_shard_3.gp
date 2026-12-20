/* classify_unresolved.gp -- per-quotient root number, 2-descent rank bounds,
   torsion for E_uV and E_3 (the two quotients that can eliminate a fiber).
   TSV output columns:
   m n  uv_root uv_lb uv_ub uv_tors  e3_root e3_lb e3_ub e3_tors
   (conductor is NOT in PARI/GP; compute in Sage only for the attack subset)
   NOTE: PARI cannot `return [ ... ]`; use my(V=[...]); return(V).
*/
ell_from_quartic(Rc) = {
  my(P = 0, W, i, V);
  for(i=1, #Rc, P += Rc[i]*x^(i-1));
  W = ellfromeqn(y^2 - P);
  V = [W[1], W[2], W[3], W[4], W[5]];
  return(V);
}
quart_uv(m, n) = {
  my(U2, V2, W2, A1, B1, A2, B2, V);
  U2 = m^2-n^2; V2 = 2*m*n; W2 = m^2+n^2;
  A1 = V2^2; B1 = 4*(U2^2-V2^2); A2 = W2^2; B2 = -4*V2^2;
  V = [B1*B2, 0, A1*B2+A2*B1, 0, A1*A2];
  return(V);
}
quart_3(m, n) = {
  my(U2, V2, W2, C1, D1, C2, D2, V);
  U2 = m^2-n^2; V2 = 2*m*n; W2 = m^2+n^2;
  C1 = V2^2; D1 = 4*U2^2; C2 = W2^2; D2 = 4*U2^2;
  V = [D1*D2, 0, C1*D2+C2*D1, 0, C1*C2];
  return(V);
}
inv1(Rc) = {
  my(W, E, rk, t, root, V);
  W = ell_from_quartic(Rc);
  E = ellinit(W, 1);
  rk = ellrank(E, 2);     /* full 2-descent + point search, as in fiber_scan.gp */
  t = elltors(E);
  root = ellrootno(E);
  V = [root, rk[1], rk[2], t[1]];
  return(V);
}
scan_u(m, n) = {
  my(uv, e3);
  uv = inv1(quart_uv(m, n));
  e3 = inv1(quart_3(m, n));
  printf("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n", \
    m, n, uv[1], uv[2], uv[3], uv[4], \
    e3[1], e3[2], e3[3], e3[4]);
}
default(parisize, "200M");
scan_u(32, 15);
scan_u(50, 37);
scan_u(61, 32);
scan_u(69, 64);
scan_u(75, 74);
scan_u(88, 9);
scan_u(94, 21);
scan_u(31, 16);
scan_u(52, 25);
scan_u(61, 34);
scan_u(68, 45);
scan_u(79, 14);
scan_u(87, 52);
scan_u(93, 80);
scan_u(98, 59);
scan_u(38, 11);
scan_u(56, 11);
scan_u(72, 65);
scan_u(83, 28);
scan_u(92, 13);
scan_u(97, 22);
scan_u(28, 27);
scan_u(47, 28);
scan_u(61, 38);
scan_u(73, 30);
scan_u(82, 47);
scan_u(90, 13);
scan_u(96, 83);
scan_u(18, 17);
scan_u(38, 15);
scan_u(59, 2);
scan_u(70, 9);
scan_u(76, 41);
scan_u(84, 23);
scan_u(90, 77);
scan_u(96, 37);
scan_u(36, 19);
scan_u(48, 25);
scan_u(62, 13);
scan_u(76, 9);
scan_u(81, 58);
scan_u(88, 57);
scan_u(95, 88);
scan_u(14, 3);
scan_u(37, 24);
scan_u(48, 29);
scan_u(65, 18);
scan_u(74, 27);
scan_u(83, 68);
scan_u(91, 76);
scan_u(97, 30);
scan_u(23, 4);
scan_u(46, 15);
scan_u(61, 14);
scan_u(72, 31);
scan_u(80, 53);
scan_u(89, 40);
scan_u(94, 35);
scan_u(29, 10);
scan_u(47, 38);
scan_u(62, 53);
scan_u(70, 19);
scan_u(78, 71);
scan_u(84, 37);
scan_u(91, 40);
scan_u(97, 66);
scan_u(21, 10);
scan_u(37, 30);
scan_u(53, 24);
scan_u(63, 44);
scan_u(76, 51);
scan_u(86, 39);
scan_u(91, 86);
scan_u(97, 36);
scan_u(25, 4);
scan_u(42, 41);
scan_u(58, 39);
scan_u(65, 32);
scan_u(72, 41);
scan_u(82, 27);
scan_u(89, 46);
scan_u(98, 81);
scan_u(34, 19);
scan_u(47, 44);
scan_u(58, 41);
scan_u(67, 66);
scan_u(76, 55);
scan_u(86, 77);
scan_u(94, 77);
scan_u(99, 32);
scan_u(38, 33);
scan_u(52, 49);
scan_u(61, 56);
scan_u(69, 2);
scan_u(78, 31);
scan_u(86, 47);
scan_u(98, 85);
scan_u(38, 35);
scan_u(52, 51);
scan_u(64, 61);
scan_u(71, 40);
scan_u(80, 69);
scan_u(87, 40);
scan_u(95, 24);
scan_u(99, 38);
scan_u(31, 10);
scan_u(48, 5);
scan_u(61, 28);
scan_u(73, 20);
scan_u(79, 40);
scan_u(88, 5);
scan_u(97, 14);
scan_u(23, 20);
scan_u(43, 42);
scan_u(54, 23);
scan_u(64, 33);
scan_u(71, 44);
scan_u(77, 26);
scan_u(85, 24);
scan_u(89, 88);
scan_u(96, 23);
quit();
