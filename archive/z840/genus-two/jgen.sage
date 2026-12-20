# C87 shows the KNOWN points give only torsion. What generates the rank-2 part
# of J(H)(Q)? Since Jac(H) ~ E_+ x E_-, the generators come from the two
# elliptic factors. Find them and see whether they pull back to H-points.
R.<u> = PolynomialRing(QQ)
for (m,n) in [(32,7),(8,7)]:
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    A = (V^2*u + 4*U^2-2*V^2)*(W^2*u + 2*(U^2-V^2))
    for sgn,lab in [(1,"E+"),(-1,"E-")]:
        f = (u + 2*sgn)*A
        E = EllipticCurve(f.parent()(f).monic().list()[::-1][:0] or [0,0,0,0,0]) if False else None
        try:
            Ec = HyperellipticCurve(f)  # genus 1 as a cubic
            print("(%d,%d) %s cubic: %s" % (m,n,lab,f))
        except Exception as e:
            print("(%d,%d) %s: %s" % (m,n,lab,type(e).__name__))
    print()
