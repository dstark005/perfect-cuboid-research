from sage.all import *
import json
def quartic_coeffs(m, n):
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    A1=V2*V2; B1=4*(U2*U2-V2*V2); A2=W2*W2; B2=-4*V2*V2
    return [B1*B2,0,A1*B2+A2*B1,0,A1*A2]
fibers=json.load(open('data/trackB_uv330.json'))
out=[]
for x in fibers:
    m,n=x['m'],x['n']
    c=quartic_coeffs(m,n)
    poly=f"({c[4]})*x^4 + ({c[3]})*x^3 + ({c[2]})*x^2 + ({c[1]})*x + ({c[0]})"
    coeffs=[ZZ(k) for k in pari(f"ellfromeqn(y^2 - ({poly}))")]
    E=EllipticCurve(coeffs)
    cond=E.conductor()
    out.append((m,n,cond,cond.ndigits()))
out.sort(key=lambda r:-r[3])
for m,n,cond,d in out:
    print(f"{m}\t{n}\t{cond}\t{d}")
print("TOTAL",len(out), file=sys.stderr)
