from sage.all import *
import time, sys, traceback
def quartic_coeffs(m, n):
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    A1=V2*V2; B1=4*(U2*U2-V2*V2); A2=W2*W2; B2=-4*V2*V2
    return [B1*B2,0,A1*B2+A2*B1,0,A1*A2]
GB=int(sys.argv[3]) if len(sys.argv)>3 else 8
pari.allocatemem(GB*2**30)
m,n=int(sys.argv[1]),int(sys.argv[2])
c=quartic_coeffs(m,n)
poly=f"({c[4]})*x^4 + ({c[3]})*x^3 + ({c[2]})*x^2 + ({c[1]})*x + ({c[0]})"
coeffs=[ZZ(k) for k in pari(f"ellfromeqn(y^2 - ({poly}))")]
E=EllipticCurve(coeffs)
print(f"({m},{n}) cond={E.conductor()} ({E.conductor().ndigits()} digits), stack={GB}GB", flush=True)
t0=time.time()
try:
    lr=E.lseries().L_ratio()
    nz=0 if lr==0 else 1
    dt=time.time()-t0
    cond=E.conductor(); sem=int(cond==cond.squarefree_part())
    print(f"   L_ratio OK t={dt:.1f}s nz={nz} semistab={sem} Lratio={lr}", flush=True)
except Exception:
    print(f"   ERROR t={time.time()-t0:.1f}s", flush=True)
    traceback.print_exc()
