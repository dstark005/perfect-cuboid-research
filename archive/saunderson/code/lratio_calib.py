"""lratio_calib.py <m> <n> <stack_GB> [timeout_s]
Compute the exact L-ratio of E_uV(m,n) at a given PARI stack size; report nz,
time, and peak RSS. Used to find the stack ceiling before a bulk run.
Exit codes: 0 = got a result, 3 = timeout, 4 = PARI/other error, 5 = OOM (no result)."""
from sage.all import *
import sys, time, resource, signal
m, n = int(sys.argv[1]), int(sys.argv[2])
stack_gb = float(sys.argv[3])
timeout_s = int(sys.argv[4]) if len(sys.argv) > 4 else 2400
pari.allocatemem(int(stack_gb * 2**30))
def qc(m,n):
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    A1=V2*V2; B1=4*(U2*U2-V2*V2); A2=W2*W2; B2=-4*V2*V2
    return [B1*B2,0,A1*B2+A2*B1,0,A1*A2]
def TO(): raise SystemExit(3)
signal.signal(signal.SIGALRM, TO); signal.alarm(timeout_s)
t0=time.time()
c=qc(m,n); poly=f"({c[4]})*x^4+({c[3]})*x^3+({c[2]})*x^2+({c[1]})*x+({c[0]})"
E=EllipticCurve([ZZ(k) for k in pari(f'ellfromeqn(y^2 - ({poly}))')])
cond=E.conductor(); sem=int(cond==cond.squarefree_part())
lr=E.lseries().L_ratio()
nz = 0 if lr==0 else 1
signal.alarm(0)
pk=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(f"RESULT {m} {n} nz={nz} sem={sem} cond={cond} digits={len(str(cond))} time={time.time()-t0:.0f} peakRSS_GB={pk/1024/1024:.2f}", flush=True)
