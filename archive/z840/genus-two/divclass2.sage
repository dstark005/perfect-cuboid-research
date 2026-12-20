# Verify order 8 across many fibers -- is it universal?
R.<X> = PolynomialRing(QQ)
import json
res=[]
for (m,n) in [(32,7),(8,7),(44,17),(35,22),(22,1),(43,10),(59,22),(61,14),(5,2),(15,8),(76,65),(91,80)]:
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    f = X*(V^2*X^2 + (4*U^2-2*V^2)*X + V^2)*(W^2*X^2 + 2*(U^2-V^2)*X + W^2)
    H = HyperellipticCurve(f); J = H.jacobian()
    try:
        D = J(H(1, 4*U^2)) - J(H(0,0))
        o=None; Q=D
        for k in range(1,33):
            if Q == J(0): o=k; break
            Q = Q + D
        print("(%d,%d): order(D) = %s" % (m,n,o))
        res.append(o)
    except Exception as e:
        print("(%d,%d): FAIL %s" % (m,n,type(e).__name__))
print("orders:", res)
