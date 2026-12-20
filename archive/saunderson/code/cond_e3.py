from sage.all import *
import json
def qc3(m,n):
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    C1=V2*V2; D1=4*U2*U2; C2=W2*W2; D2=4*U2*U2
    return [D1*D2,0,C1*D2+C2*D1,0,C1*C2]
for line in open('data/trackB_e3.json'):
    pass
import json as J
fib=J.load(open('data/trackB_e3.json'))
# only the 5 conservative ones
five=[(64,45),(67,20),(71,44),(85,38),(88,83)]
for (m,n) in five:
    c=qc3(m,n)
    poly=f"({c[4]})*x^4 + ({c[3]})*x^3 + ({c[2]})*x^2 + ({c[1]})*x + ({c[0]})"
    E=EllipticCurve([ZZ(k) for k in pari(f'ellfromeqn(y^2 - ({poly}))')])
    print(f"({m},{n}) E_3 cond={E.conductor()} ({E.conductor().ndigits()} digits)")
