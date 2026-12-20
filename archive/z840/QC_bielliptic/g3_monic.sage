# Build an ODD-degree (hence monic-izable) model of H : y^2 = P(t)Q(t).
# deg 8 with SQUARE leading coeff => two rational points at infinity.
# Standard move: pick a rational ROOT-FREE point and send it to infinity via a
# Mobius substitution. Cleanest here: use a rational root of f if one exists,
# else use the point at infinity itself.
# f has rational roots iff P or Q does; P(t)=0 => t^2 = ... generally irrational.
# Instead use: for deg-8 f with square leading coeff a^2, the substitution
#   x = (a*z + b)/(z)   ... simpler: Sage's odd_degree_model() does exactly this.
m,n = 32,7
U=m*m-n*n; V=2*m*n; W=m*m+n*n; D=U*U-V*V
R.<x> = PolynomialRing(QQ)
f = (V^2*x^4 + (4*U^2-2*V^2)*x^2 + V^2)*(W^2*x^4 + 2*D*x^2 + W^2)
H = HyperellipticCurve(f)
print("H genus", H.genus(), " deg", f.degree())
try:
    Ho, phi = H.odd_degree_model(), None
    print("odd_degree_model OK:", Ho)
    print("  new f:", Ho.hyperelliptic_polynomials()[0])
    print("  degree:", Ho.hyperelliptic_polynomials()[0].degree())
    print("  monic?", Ho.hyperelliptic_polynomials()[0].is_monic())
except Exception as e:
    print("odd_degree_model FAILED:", type(e).__name__, str(e)[:200])
    print("=> f has no rational Weierstrass point (no rational root); an odd-degree")
    print("   model over Q does not exist. Would need a quadratic extension.")
    print("  rational roots of f:", f.roots(QQ))
