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
scan_u(38, 7);
scan_u(53, 6);
scan_u(64, 35);
scan_u(71, 46);
scan_u(79, 76);
scan_u(89, 26);
scan_u(97, 82);
scan_u(41, 14);
scan_u(53, 40);
scan_u(64, 5);
scan_u(70, 43);
scan_u(81, 46);
scan_u(88, 83);
scan_u(94, 89);
scan_u(100, 83);
scan_u(44, 5);
scan_u(63, 20);
scan_u(73, 60);
scan_u(86, 25);
scan_u(92, 81);
scan_u(98, 25);
scan_u(34, 1);
scan_u(53, 12);
scan_u(65, 12);
scan_u(74, 55);
scan_u(83, 30);
scan_u(91, 30);
scan_u(97, 56);
scan_u(22, 19);
scan_u(44, 9);
scan_u(61, 40);
scan_u(71, 54);
scan_u(80, 7);
scan_u(85, 38);
scan_u(92, 17);
scan_u(97, 58);
scan_u(40, 27);
scan_u(53, 48);
scan_u(65, 16);
scan_u(77, 40);
scan_u(84, 25);
scan_u(91, 34);
scan_u(97, 60);
scan_u(26, 7);
scan_u(40, 29);
scan_u(52, 35);
scan_u(68, 23);
scan_u(77, 46);
scan_u(85, 2);
scan_u(92, 55);
scan_u(99, 14);
scan_u(38, 23);
scan_u(48, 31);
scan_u(62, 51);
scan_u(74, 29);
scan_u(82, 21);
scan_u(90, 29);
scan_u(96, 47);
scan_u(35, 16);
scan_u(52, 5);
scan_u(64, 19);
scan_u(73, 8);
scan_u(79, 60);
scan_u(86, 5);
scan_u(93, 2);
scan_u(98, 75);
scan_u(26, 15);
scan_u(39, 34);
scan_u(56, 27);
scan_u(69, 40);
scan_u(78, 73);
scan_u(87, 80);
scan_u(93, 52);
scan_u(98, 41);
scan_u(31, 2);
scan_u(47, 10);
scan_u(60, 37);
scan_u(67, 64);
scan_u(74, 3);
scan_u(84, 43);
scan_u(91, 88);
scan_u(99, 80);
scan_u(37, 2);
scan_u(49, 34);
scan_u(60, 41);
scan_u(68, 67);
scan_u(79, 34);
scan_u(89, 48);
scan_u(95, 62);
scan_u(17, 12);
scan_u(43, 36);
scan_u(55, 52);
scan_u(62, 61);
scan_u(71, 70);
scan_u(79, 68);
scan_u(93, 14);
scan_u(8, 5);
scan_u(43, 6);
scan_u(55, 54);
scan_u(66, 23);
scan_u(73, 50);
scan_u(83, 18);
scan_u(89, 20);
scan_u(96, 65);
scan_u(8, 7);
scan_u(34, 25);
scan_u(53, 34);
scan_u(63, 62);
scan_u(74, 11);
scan_u(80, 71);
scan_u(90, 53);
scan_u(98, 89);
scan_u(34, 27);
scan_u(46, 33);
scan_u(58, 15);
scan_u(67, 10);
scan_u(72, 55);
scan_u(79, 42);
scan_u(86, 19);
scan_u(91, 60);
scan_u(97, 48);
quit();
