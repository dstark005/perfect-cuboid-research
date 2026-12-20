from sage.all import *
import time, sys
def quartic_coeffs(m, n):
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    A1=V2*V2; B1=4*(U2*U2-V2*V2); A2=W2*W2; B2=-4*V2*V2
    return [B1*B2,0,A1*B2+A2*B1,0,A1*A2]
def do(m,n):
    c=quartic_coeffs(m,n)
    poly=f"({c[4]})*x^4 + ({c[3]})*x^3 + ({c[2]})*x^2 + ({c[1]})*x + ({c[0]})"
    coeffs=[ZZ(k) for k in pari(f"ellfromeqn(y^2 - ({poly}))")]
    E=EllipticCurve(coeffs)
    t0=time.time()
    try:
        lr=E.lseries().L_ratio()
        nz=0 if lr==0 else 1
    except Exception as e:
        return m,n,-1,0,time.time()-t0,f"{type(e).__name__}"
    dt=time.time()-t0
    cond=E.conductor(); sem=int(cond==cond.squarefree_part())
    return m,n,nz,sem,dt,f"cond={cond}"
for (m,n) in [(29,6),(31,10),(33,4),(66,13),(100,83),(100,91),(100,97)]:
    r=do(m,n)
    print(f"({m},{n}) nz={r[2]} sem={r[3]} t={r[4]:.1f}s {r[5]}", flush=True)
