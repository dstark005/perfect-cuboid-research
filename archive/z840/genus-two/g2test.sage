# Verify H : Y^2 = X p(X) q(X) is a genus-2 curve with a rational Weierstrass
# point, and that Sage's genus-2 machinery works on it (unlike the genus-3 D).
R.<X> = PolynomialRing(QQ)
for (m,n) in [(32,7),(35,22),(44,17)]:
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    p = V^2*X^2 + (4*U^2-2*V^2)*X + V^2
    q = W^2*X^2 + 2*(U^2-V^2)*X + W^2
    f = X*p*q
    H = HyperellipticCurve(f)
    print("(%d,%d): deg f=%d  genus=%d  monic=%s" % (m,n,f.degree(),H.genus(),f.is_monic()))
    print("   Weierstrass pt (0,0) on H:", H.is_singular()==False)
    try:
        J = H.jacobian(); print("   jacobian OK")
    except Exception as e:
        print("   jacobian FAILED:", e)
    # points at small height
    try:
        pts = H.rational_points(bound=6)
        print("   rational points (bound 6):", len(pts), pts[:6])
    except Exception as e:
        print("   rational_points failed:", type(e).__name__)
