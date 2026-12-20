# C55 option (c): even-degree genus-3 Coleman work using the two rational points
# at infinity (they exist since lead(f) = (VW)^2 is a square).
# Test what Sage CAN do on the even model without needing monic.
m,n = 32,7
U=m*m-n*n; V=2*m*n; W=m*m+n*n; D=U*U-V*V
R.<x> = PolynomialRing(QQ)
f = (V^2*x^4 + (4*U^2-2*V^2)*x^2 + V^2)*(W^2*x^4 + 2*D*x^2 + W^2)
H = HyperellipticCurve(f)
print("genus", H.genus(), "deg", f.degree(), "lead", f.leading_coefficient(), "= (VW)^2?", f.leading_coefficient()==(V*W)^2)
# rational points at infinity
print("points at infinity:", H.points_at_infinity())
# rational points at small height (the known degenerate ones)
try:
    pts = H.rational_points(bound=5)
    print("rational points bound 5:", pts)
except Exception as e:
    print("rational_points failed:", type(e).__name__, str(e)[:100])
# What about the Jacobian and its Kummer surface?
try:
    J = H.jacobian()
    print("jacobian:", J)
except Exception as e:
    print("jacobian failed:", type(e).__name__, str(e)[:100])
# p-adic: does coleman_integrals_on_basis work despite non-monic?
p=11
K=Qp(p,8); HK=H.change_ring(K)
try:
    P1 = HK.lift_x(K(1))
    print("lift_x(1) ok:", P1)
except Exception as e:
    print("lift_x failed:", type(e).__name__, str(e)[:150])
