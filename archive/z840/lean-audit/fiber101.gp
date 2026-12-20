/* Audit all admissible (101,n) master-tuple fibers using PARI/GP.
   Peschmann, arXiv:2604.28072, Theorem 4.5(a,c):
   rank(E_3) = 0 with torsion order 4, or rank(E_uV) = 0 with
   torsion order 8 and eight rational lifts, exclude the fiber. */

audit_quotient(m, n, quotient, F) = {
  my(E = ellminimalmodel(ellinit(ellfromeqn(y^2 - F), 1)));
  my(R = ellrank(E), T = elltors(E)[1]);
  printf("%d,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d\n",
         m, n, quotient, R[1], R[2], T, E[1], E[2], E[3], E[4], E[5]);
}

audit_fiber(m, n) = {
  my(U = m^2 - n^2, V = 2*m*n, W = m^2 + n^2);
  my(F3 = (V^2*x^2 + 4*U^2) * (W^2*x^2 + 4*U^2));
  my(Fuv = (V^2*x^2 + 4*(U^2 - V^2)) * (W^2*x^2 - 4*V^2));
  audit_quotient(m, n, "E3", F3);
  audit_quotient(m, n, "Euv", Fuv);
}

print("m,n,quotient,rank_lower,rank_upper,torsion_order,a1,a2,a3,a4,a6");
forstep(n = 2, 100, 2, audit_fiber(101, n));
quit;
