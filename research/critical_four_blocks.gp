/* Exact curve calculations for the critical four-block profile.
   Run with gp -q research/critical_four_blocks.gp </dev/null. */

E = ellinit([0,5,0,8,0]);
print("Opposite-sign curve: ", ellidentify(E));
print("Rank bounds and torsion: ", ellrank(E), "  ", elltors(E));

P = (1+4*x)^2-4*(1+x^2)^2;
J = ellinit(ellfromeqn(y^2-P));
print("Same-sign quotient Jacobian: ", ellidentify(J));
print("Rank bounds and torsion: ", ellrank(J), "  ", elltors(J));

/* The sign of y records the root of the quadratic defining r^2.
   For positive r=N/M, lift only if r^2 and (u/M)^2 are squares. */
lift_ratpoint(point) = {
  my(t = point[1], d = point[2], r, u, r2, u2);
  r2 = 2*(1+4*t+d)/(1+t^2)^2;
  if(r2 <= 0 || !issquare(r2, &r), return([]));
  u2 = 1-t*r2;
  if(u2 < 0 || !issquare(u2, &u), return([]));
  [abs(r), abs(u)];
}

B = 10000000;
points = hyperellratpoints(P, B);
print("Quotient point search parameter: ", B);
print("Quotient points: ", points);
print("Exact lifts [N/M, |u|/M]: ", Set(select(v -> #v > 0, apply(lift_ratpoint, points))));
