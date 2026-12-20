# With rank J(H)=2=genus, classical Chabauty fails, but we can still ENUMERATE
# H(Q) below a height bound and see what is there. If the only rational points
# are the ones forced by t in {0,+-1,inf}, that is the expected picture and the
# two-cover method would have to certify it.
R.<X> = PolynomialRing(QQ)
for (m,n) in [(32,7),(8,7),(44,17)]:
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    p = V^2*X^2 + (4*U^2-2*V^2)*X + V^2
    q = W^2*X^2 + 2*(U^2-V^2)*X + W^2
    f = X*p*q
    H = HyperellipticCurve(f)
    print("=== (%d,%d) H: Y^2 = %s" % (m,n,f))
    for B in [200, 2000]:
        try:
            pts = H.rational_points(bound=B)
            xs = sorted(set(P[0]/P[2] for P in pts if P[2]!=0))
            print("   bound %5d: %d points, X-values %s" % (B,len(pts),xs[:8]))
        except Exception as e:
            print("   bound %5d FAILED %s" % (B,type(e).__name__))
