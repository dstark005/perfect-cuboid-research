# Is the divisor class D = (1, 4U^2) - (0,0) on H torsion or of infinite order?
# This is decisive for Chabauty: if the KNOWN points generate only torsion, the
# rational points are "unexplained" by the MW group and Chabauty has full power;
# if D is non-torsion it generates a rank-1 subgroup we must account for.
R.<X> = PolynomialRing(QQ)
for (m,n) in [(32,7),(8,7),(44,17)]:
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    p = V^2*X^2 + (4*U^2-2*V^2)*X + V^2
    q = W^2*X^2 + 2*(U^2-V^2)*X + W^2
    f = X*p*q
    H = HyperellipticCurve(f)
    J = H.jacobian()
    try:
        P1 = H(1, 4*U^2)
        P0 = H(0, 0)
        D = J(P1) - J(P0)
        print("(%d,%d): D = (1,4U^2)-(0,0)" % (m,n))
        # order: try small multiples
        ord_found = None
        Q = D
        for k in range(1, 25):
            if Q == J(0):
                ord_found = k; break
            Q = Q + D
        print("    order:", ord_found if ord_found else ">24 (likely infinite)")
    except Exception as e:
        print("(%d,%d) FAILED: %s: %s" % (m,n,type(e).__name__,str(e)[:120]))
