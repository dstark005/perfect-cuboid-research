/* tord_probe.gp — per-fiber torsion + rank probe (no R, no generator). Fast. */
m = __M__; n = __N__;
U2 = m*m - n*n; V2 = 2*m*n; W2 = m*m + n*n;
c4 = V2^2*W2^2;
c2 = 4*(U2^2-V2^2)*W2^2 - 4*V2^4;
c0 = 16*(U2^2-V2^2)*(-V2^2);
poly = c4*x^4 + c2*x^2 + c0;
E = ellinit(ellfromeqn(y^2 - poly));
tt = elltors(E);
tord = tt[1];
print("TORD " tord);
