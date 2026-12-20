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
scan_u(23, 22);
scan_u(47, 22);
scan_u(57, 32);
scan_u(67, 44);
scan_u(73, 24);
scan_u(82, 7);
scan_u(92, 9);
scan_u(100, 41);
scan_u(46, 37);
scan_u(58, 19);
scan_u(66, 35);
scan_u(74, 51);
scan_u(83, 58);
scan_u(90, 7);
scan_u(97, 52);
scan_u(25, 24);
scan_u(50, 1);
scan_u(65, 54);
scan_u(80, 1);
scan_u(88, 49);
scan_u(94, 59);
scan_u(16, 9);
scan_u(41, 18);
scan_u(56, 51);
scan_u(69, 22);
scan_u(78, 1);
scan_u(88, 87);
scan_u(93, 34);
scan_u(100, 49);
scan_u(32, 23);
scan_u(53, 46);
scan_u(67, 20);
scan_u(73, 32);
scan_u(81, 56);
scan_u(86, 63);
scan_u(93, 88);
scan_u(100, 91);
scan_u(45, 4);
scan_u(59, 36);
scan_u(71, 24);
scan_u(79, 54);
scan_u(86, 31);
scan_u(92, 87);
scan_u(99, 10);
scan_u(30, 17);
scan_u(44, 15);
scan_u(61, 12);
scan_u(73, 4);
scan_u(80, 51);
scan_u(87, 20);
scan_u(95, 48);
scan_u(100, 97);
scan_u(42, 29);
scan_u(57, 56);
scan_u(64, 49);
scan_u(78, 17);
scan_u(86, 35);
scan_u(92, 57);
scan_u(99, 70);
scan_u(38, 25);
scan_u(57, 8);
scan_u(66, 59);
scan_u(75, 44);
scan_u(81, 20);
scan_u(88, 63);
scan_u(95, 12);
scan_u(11, 8);
scan_u(34, 13);
scan_u(48, 37);
scan_u(61, 18);
scan_u(73, 10);
scan_u(85, 8);
scan_u(89, 76);
scan_u(95, 56);
scan_u(11, 10);
scan_u(35, 22);
scan_u(52, 45);
scan_u(63, 46);
scan_u(70, 27);
scan_u(77, 54);
scan_u(86, 9);
scan_u(96, 7);
scan_u(28, 9);
scan_u(41, 2);
scan_u(56, 31);
scan_u(62, 59);
scan_u(72, 43);
scan_u(82, 29);
scan_u(92, 65);
scan_u(97, 40);
scan_u(29, 18);
scan_u(47, 14);
scan_u(59, 18);
scan_u(67, 36);
scan_u(75, 58);
scan_u(83, 48);
scan_u(96, 61);
scan_u(33, 14);
scan_u(48, 1);
scan_u(58, 45);
scan_u(68, 37);
scan_u(77, 20);
scan_u(85, 18);
scan_u(91, 12);
scan_u(97, 76);
scan_u(26, 25);
scan_u(43, 40);
scan_u(58, 13);
scan_u(69, 8);
scan_u(76, 29);
scan_u(84, 1);
scan_u(94, 51);
scan_u(100, 77);
scan_u(39, 2);
scan_u(51, 28);
scan_u(60, 53);
scan_u(69, 62);
scan_u(75, 68);
scan_u(83, 22);
scan_u(88, 43);
scan_u(94, 53);
quit();
