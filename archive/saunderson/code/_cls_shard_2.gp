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
scan_u(31, 14);
scan_u(49, 8);
scan_u(58, 51);
scan_u(68, 43);
scan_u(75, 14);
scan_u(87, 50);
scan_u(93, 26);
scan_u(22, 13);
scan_u(49, 48);
scan_u(60, 1);
scan_u(68, 11);
scan_u(77, 32);
scan_u(85, 74);
scan_u(92, 11);
scan_u(98, 23);
scan_u(36, 11);
scan_u(55, 24);
scan_u(70, 1);
scan_u(82, 77);
scan_u(91, 24);
scan_u(96, 31);
scan_u(27, 14);
scan_u(46, 7);
scan_u(59, 32);
scan_u(72, 67);
scan_u(80, 43);
scan_u(89, 64);
scan_u(94, 93);
scan_u(5, 2);
scan_u(36, 17);
scan_u(56, 15);
scan_u(68, 19);
scan_u(74, 57);
scan_u(83, 32);
scan_u(89, 34);
scan_u(95, 2);
scan_u(32, 25);
scan_u(46, 45);
scan_u(61, 10);
scan_u(73, 66);
scan_u(81, 10);
scan_u(88, 21);
scan_u(95, 46);
scan_u(100, 13);
scan_u(35, 8);
scan_u(46, 13);
scan_u(62, 15);
scan_u(73, 68);
scan_u(83, 36);
scan_u(90, 83);
scan_u(96, 43);
scan_u(21, 4);
scan_u(45, 14);
scan_u(60, 23);
scan_u(69, 34);
scan_u(80, 13);
scan_u(88, 61);
scan_u(94, 3);
scan_u(23, 6);
scan_u(45, 16);
scan_u(60, 29);
scan_u(69, 38);
scan_u(78, 19);
scan_u(83, 8);
scan_u(89, 42);
scan_u(97, 34);
scan_u(19, 10);
scan_u(36, 31);
scan_u(52, 43);
scan_u(62, 21);
scan_u(74, 67);
scan_u(86, 7);
scan_u(91, 4);
scan_u(97, 4);
scan_u(21, 16);
scan_u(38, 29);
scan_u(58, 5);
scan_u(64, 55);
scan_u(71, 34);
scan_u(81, 74);
scan_u(89, 14);
scan_u(97, 38);
scan_u(32, 5);
scan_u(47, 12);
scan_u(58, 7);
scan_u(65, 34);
scan_u(75, 56);
scan_u(84, 47);
scan_u(94, 43);
scan_u(98, 9);
scan_u(34, 21);
scan_u(52, 15);
scan_u(60, 43);
scan_u(68, 35);
scan_u(77, 18);
scan_u(85, 16);
scan_u(98, 47);
scan_u(37, 6);
scan_u(52, 17);
scan_u(64, 29);
scan_u(71, 8);
scan_u(78, 35);
scan_u(86, 49);
scan_u(94, 81);
scan_u(98, 51);
scan_u(29, 22);
scan_u(47, 18);
scan_u(60, 49);
scan_u(72, 5);
scan_u(77, 64);
scan_u(86, 17);
scan_u(96, 19);
scan_u(22, 7);
scan_u(43, 10);
scan_u(53, 4);
scan_u(63, 8);
scan_u(71, 12);
scan_u(76, 65);
scan_u(84, 61);
scan_u(89, 56);
scan_u(95, 72);
quit();
