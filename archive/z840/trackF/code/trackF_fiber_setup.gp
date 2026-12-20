/* trackF_fiber_setup.gp  —  TEMPLATE per-fiber PARI constants for the Track-F sieve.
 * The Python driver substitutes __M__ and __N__ with integers, then pipes to
 *   gp -q  (one fiber per invocation; parallelizes across cores).
 * stdout (between SETUP/END): exact PARI values, one key per line:
 *   A2 A4 A6   Weierstrass a-coeffs of E_uV (y^2=X^3+A2 X^2+A4 X+A6)
 *   d          Weierstrass rational 2-torsion x (= -A2)
 *   R1 R2 R3   R(X)=X^3+R1 X^2+R2 X+R3 = (X-d)(X-e)(X-ep)  (lift polynomial)
 *   Gx Gy      rank-1 generator G (exact rationals; INF if rank 0)
 *   T8x T8y    order-8 torsion generator
 *   rlb rub    E_uV rank bounds (ellrank); tord torsion order
 * Exact arithmetic only; no floats.
 */
m = __M__; n = __N__;
U2 = m*m - n*n; V2 = 2*m*n; W2 = m*m + n*n;
c4 = V2^2*W2^2;
c2 = 4*(U2^2-V2^2)*W2^2 - 4*V2^4;
c0 = 16*(U2^2-V2^2)*(-V2^2);
poly = c4*x^4 + c2*x^2 + c0;
E = ellinit(ellfromeqn(y^2 - poly));   /* ellfromeqn returns a raw t_VEC; ellinit required */
A2c = E[2]; A4c = E[4]; A6c = E[5];
d = -A2c;
tt = elltors(E);
tord = tt[1];
T8 = tt[3][1];
T4 = ellmul(E, T8, 2);
u4 = -2*V2/W2;
B = u4/(T4[2]/(T4[1]-d));
Rpoly = (x-d)*(x^2 + A4c) - 4*(x-d)^2/B^2;   /* PARI auto-expands under arithmetic */
/* GP is line-oriented: keep every if a single statement (flat, no multi-line bodies). */
rlb = 0; rub = 2; Gx = "INF"; Gy = "INF";
if (tord == 8, rr = ellrank(E), rr = NULL);
if (rr != NULL, rlb = rr[1], rlb = 0);
if (rr != NULL, rub = rr[2], rub = 2);
if (rr != NULL && rlb >= 1, G = rr[4][1], G = NULL);
if (G != NULL, Gx = G[1], Gx = "INF");
if (G != NULL, Gy = G[2], Gy = "INF");
print("SETUP");
print("A2 " A2c); print("A4 " A4c); print("A6 " A6c);
print("d " d);
print("R1 " polcoeff(Rpoly,2)); print("R2 " polcoeff(Rpoly,1)); print("R3 " polcoeff(Rpoly,0));
print("Gx " Gx); print("Gy " Gy);
print("T8x " T8[1]); print("T8y " T8[2]);
print("rlb " rlb); print("rub " rub); print("tord " tord);
print("END");
