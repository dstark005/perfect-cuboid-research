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
scan_u(46, 1);
scan_u(56, 43);
scan_u(67, 12);
scan_u(72, 59);
scan_u(80, 77);
scan_u(91, 20);
scan_u(98, 95);
scan_u(44, 39);
scan_u(57, 34);
scan_u(65, 48);
scan_u(73, 26);
scan_u(83, 26);
scan_u(89, 60);
scan_u(97, 20);
scan_u(20, 11);
scan_u(48, 17);
scan_u(64, 39);
scan_u(79, 16);
scan_u(87, 8);
scan_u(94, 25);
scan_u(10, 3);
scan_u(37, 18);
scan_u(54, 35);
scan_u(67, 50);
scan_u(77, 36);
scan_u(88, 17);
scan_u(92, 83);
scan_u(98, 65);
scan_u(30, 11);
scan_u(49, 18);
scan_u(63, 26);
scan_u(72, 71);
scan_u(81, 8);
scan_u(86, 29);
scan_u(92, 85);
scan_u(100, 11);
scan_u(42, 23);
scan_u(57, 50);
scan_u(69, 28);
scan_u(78, 59);
scan_u(85, 42);
scan_u(92, 19);
scan_u(98, 31);
scan_u(29, 6);
scan_u(43, 24);
scan_u(54, 43);
scan_u(72, 29);
scan_u(80, 11);
scan_u(86, 1);
scan_u(95, 6);
scan_u(100, 57);
scan_u(41, 26);
scan_u(53, 52);
scan_u(64, 17);
scan_u(77, 48);
scan_u(85, 4);
scan_u(92, 25);
scan_u(99, 16);
scan_u(37, 28);
scan_u(56, 25);
scan_u(66, 5);
scan_u(73, 72);
scan_u(80, 57);
scan_u(87, 76);
scan_u(94, 71);
scan_u(100, 21);
scan_u(30, 29);
scan_u(42, 37);
scan_u(58, 37);
scan_u(72, 37);
scan_u(84, 41);
scan_u(89, 12);
scan_u(94, 73);
scan_u(100, 63);
scan_u(34, 15);
scan_u(52, 9);
scan_u(61, 52);
scan_u(69, 44);
scan_u(77, 12);
scan_u(85, 54);
scan_u(94, 9);
scan_u(21, 20);
scan_u(40, 1);
scan_u(52, 11);
scan_u(62, 25);
scan_u(70, 29);
scan_u(81, 28);
scan_u(91, 90);
scan_u(96, 59);
scan_u(22, 1);
scan_u(45, 32);
scan_u(58, 43);
scan_u(64, 27);
scan_u(73, 48);
scan_u(83, 16);
scan_u(95, 64);
scan_u(17, 14);
scan_u(47, 16);
scan_u(58, 11);
scan_u(68, 3);
scan_u(76, 61);
scan_u(84, 55);
scan_u(89, 84);
scan_u(97, 44);
scan_u(25, 14);
scan_u(43, 8);
scan_u(56, 39);
scan_u(67, 40);
scan_u(75, 64);
scan_u(83, 52);
scan_u(93, 70);
scan_u(99, 94);
scan_u(38, 5);
scan_u(50, 33);
scan_u(59, 56);
scan_u(69, 10);
scan_u(75, 8);
scan_u(80, 73);
scan_u(86, 85);
scan_u(92, 41);
scan_u(99, 46);
quit();
