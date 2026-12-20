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
scan_u(34, 29);
scan_u(51, 32);
scan_u(63, 10);
scan_u(70, 41);
scan_u(79, 12);
scan_u(88, 45);
scan_u(96, 73);
scan_u(36, 7);
scan_u(53, 8);
scan_u(62, 5);
scan_u(69, 16);
scan_u(80, 39);
scan_u(88, 13);
scan_u(94, 57);
scan_u(100, 43);
scan_u(42, 13);
scan_u(57, 40);
scan_u(73, 28);
scan_u(84, 17);
scan_u(92, 47);
scan_u(97, 54);
scan_u(32, 21);
scan_u(51, 44);
scan_u(63, 22);
scan_u(73, 62);
scan_u(82, 79);
scan_u(90, 73);
scan_u(97, 24);
scan_u(20, 17);
scan_u(39, 16);
scan_u(60, 13);
scan_u(70, 53);
scan_u(76, 75);
scan_u(84, 79);
scan_u(91, 72);
scan_u(96, 85);
scan_u(39, 20);
scan_u(50, 49);
scan_u(64, 45);
scan_u(76, 43);
scan_u(83, 66);
scan_u(89, 4);
scan_u(96, 89);
scan_u(24, 17);
scan_u(38, 21);
scan_u(49, 22);
scan_u(67, 56);
scan_u(74, 61);
scan_u(84, 29);
scan_u(92, 21);
scan_u(97, 62);
scan_u(36, 25);
scan_u(47, 4);
scan_u(62, 17);
scan_u(73, 38);
scan_u(81, 64);
scan_u(89, 72);
scan_u(95, 8);
scan_u(34, 11);
scan_u(48, 35);
scan_u(63, 40);
scan_u(71, 62);
scan_u(79, 28);
scan_u(85, 6);
scan_u(92, 27);
scan_u(98, 39);
scan_u(23, 8);
scan_u(38, 27);
scan_u(54, 5);
scan_u(65, 28);
scan_u(77, 52);
scan_u(87, 28);
scan_u(92, 61);
scan_u(97, 68);
scan_u(26, 17);
scan_u(44, 23);
scan_u(59, 46);
scan_u(66, 13);
scan_u(73, 12);
scan_u(83, 12);
scan_u(90, 41);
scan_u(99, 28);
scan_u(35, 24);
scan_u(48, 43);
scan_u(59, 48);
scan_u(68, 33);
scan_u(77, 16);
scan_u(88, 35);
scan_u(95, 18);
scan_u(15, 4);
scan_u(40, 3);
scan_u(53, 30);
scan_u(62, 27);
scan_u(70, 31);
scan_u(79, 4);
scan_u(92, 67);
scan_u(100, 71);
scan_u(40, 7);
scan_u(55, 8);
scan_u(65, 38);
scan_u(72, 1);
scan_u(82, 33);
scan_u(88, 73);
scan_u(96, 17);
scan_u(100, 33);
scan_u(33, 16);
scan_u(51, 26);
scan_u(62, 33);
scan_u(73, 52);
scan_u(80, 31);
scan_u(88, 41);
scan_u(98, 53);
scan_u(29, 24);
scan_u(44, 35);
scan_u(56, 41);
scan_u(66, 29);
scan_u(72, 7);
scan_u(77, 68);
scan_u(85, 66);
scan_u(90, 59);
scan_u(96, 71);
quit();
