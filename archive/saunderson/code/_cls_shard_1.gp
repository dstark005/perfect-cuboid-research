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
scan_u(25, 18);
scan_u(48, 11);
scan_u(58, 17);
scan_u(68, 9);
scan_u(73, 56);
scan_u(84, 65);
scan_u(92, 77);
scan_u(13, 6);
scan_u(48, 13);
scan_u(59, 28);
scan_u(67, 46);
scan_u(76, 69);
scan_u(85, 28);
scan_u(91, 22);
scan_u(97, 84);
scan_u(33, 32);
scan_u(51, 40);
scan_u(67, 48);
scan_u(81, 2);
scan_u(88, 85);
scan_u(94, 91);
scan_u(20, 13);
scan_u(44, 43);
scan_u(58, 57);
scan_u(71, 20);
scan_u(80, 3);
scan_u(89, 32);
scan_u(94, 27);
scan_u(100, 89);
scan_u(35, 4);
scan_u(55, 28);
scan_u(67, 52);
scan_u(73, 64);
scan_u(82, 81);
scan_u(88, 53);
scan_u(94, 29);
scan_u(14, 1);
scan_u(46, 11);
scan_u(60, 17);
scan_u(72, 25);
scan_u(80, 9);
scan_u(86, 65);
scan_u(93, 92);
scan_u(99, 64);
scan_u(31, 26);
scan_u(45, 8);
scan_u(61, 44);
scan_u(73, 36);
scan_u(82, 19);
scan_u(88, 59);
scan_u(95, 92);
scan_u(11, 4);
scan_u(44, 17);
scan_u(59, 40);
scan_u(67, 58);
scan_u(79, 58);
scan_u(86, 69);
scan_u(92, 91);
scan_u(100, 59);
scan_u(40, 33);
scan_u(59, 42);
scan_u(67, 60);
scan_u(76, 15);
scan_u(82, 23);
scan_u(89, 10);
scan_u(96, 49);
scan_u(17, 6);
scan_u(35, 18);
scan_u(49, 30);
scan_u(61, 50);
scan_u(74, 33);
scan_u(85, 52);
scan_u(90, 37);
scan_u(96, 5);
scan_u(14, 13);
scan_u(37, 32);
scan_u(57, 14);
scan_u(64, 23);
scan_u(71, 2);
scan_u(80, 21);
scan_u(87, 82);
scan_u(96, 55);
scan_u(31, 4);
scan_u(43, 34);
scan_u(57, 16);
scan_u(64, 57);
scan_u(73, 14);
scan_u(83, 14);
scan_u(93, 58);
scan_u(97, 72);
scan_u(32, 7);
scan_u(47, 46);
scan_u(59, 50);
scan_u(68, 1);
scan_u(76, 59);
scan_u(83, 80);
scan_u(98, 11);
scan_u(34, 23);
scan_u(50, 29);
scan_u(61, 58);
scan_u(69, 4);
scan_u(77, 62);
scan_u(85, 62);
scan_u(94, 49);
scan_u(98, 13);
scan_u(28, 15);
scan_u(44, 31);
scan_u(59, 22);
scan_u(70, 37);
scan_u(77, 24);
scan_u(84, 59);
scan_u(95, 26);
scan_u(16, 1);
scan_u(40, 11);
scan_u(52, 21);
scan_u(62, 1);
scan_u(70, 39);
scan_u(76, 31);
scan_u(83, 54);
scan_u(89, 24);
scan_u(94, 85);
quit();
