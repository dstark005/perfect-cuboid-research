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
scan_u(44, 37);
scan_u(55, 16);
scan_u(65, 46);
scan_u(72, 11);
scan_u(80, 37);
scan_u(89, 58);
scan_u(98, 57);
scan_u(44, 3);
scan_u(56, 9);
scan_u(65, 6);
scan_u(72, 61);
scan_u(82, 75);
scan_u(89, 28);
scan_u(96, 29);
scan_u(10, 1);
scan_u(47, 26);
scan_u(64, 7);
scan_u(76, 71);
scan_u(86, 59);
scan_u(93, 32);
scan_u(99, 56);
scan_u(35, 2);
scan_u(53, 44);
scan_u(65, 56);
scan_u(76, 5);
scan_u(86, 61);
scan_u(92, 49);
scan_u(98, 27);
scan_u(24, 11);
scan_u(46, 43);
scan_u(62, 11);
scan_u(72, 23);
scan_u(80, 47);
scan_u(85, 82);
scan_u(92, 51);
scan_u(98, 29);
scan_u(41, 22);
scan_u(55, 32);
scan_u(65, 62);
scan_u(78, 7);
scan_u(84, 83);
scan_u(91, 74);
scan_u(97, 92);
scan_u(27, 22);
scan_u(41, 24);
scan_u(53, 18);
scan_u(68, 57);
scan_u(79, 24);
scan_u(85, 44);
scan_u(93, 44);
scan_u(99, 68);
scan_u(39, 28);
scan_u(52, 37);
scan_u(63, 38);
scan_u(76, 13);
scan_u(83, 70);
scan_u(91, 80);
scan_u(97, 96);
scan_u(36, 29);
scan_u(55, 38);
scan_u(65, 24);
scan_u(73, 40);
scan_u(80, 17);
scan_u(87, 26);
scan_u(94, 5);
scan_u(99, 74);
scan_u(28, 3);
scan_u(40, 37);
scan_u(57, 10);
scan_u(71, 64);
scan_u(80, 19);
scan_u(88, 65);
scan_u(94, 7);
scan_u(98, 79);
scan_u(33, 4);
scan_u(48, 41);
scan_u(61, 20);
scan_u(68, 31);
scan_u(76, 53);
scan_u(85, 12);
scan_u(93, 56);
scan_u(100, 67);
scan_u(37, 34);
scan_u(50, 23);
scan_u(61, 54);
scan_u(69, 50);
scan_u(80, 63);
scan_u(90, 43);
scan_u(96, 11);
scan_u(19, 16);
scan_u(44, 27);
scan_u(58, 9);
scan_u(63, 52);
scan_u(72, 47);
scan_u(81, 32);
scan_u(94, 13);
scan_u(15, 8);
scan_u(44, 29);
scan_u(56, 37);
scan_u(67, 38);
scan_u(75, 62);
scan_u(83, 50);
scan_u(89, 52);
scan_u(97, 12);
scan_u(17, 16);
scan_u(41, 8);
scan_u(56, 1);
scan_u(65, 42);
scan_u(75, 4);
scan_u(82, 69);
scan_u(92, 73);
scan_u(99, 40);
scan_u(37, 10);
scan_u(47, 20);
scan_u(59, 24);
scan_u(68, 7);
scan_u(74, 13);
scan_u(80, 33);
scan_u(86, 53);
scan_u(92, 7);
scan_u(98, 55);
quit();
