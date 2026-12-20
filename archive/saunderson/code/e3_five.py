from sage.all import *
import time
pari.allocatemem(4*2**30)
def qc3(m,n):
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    C1=V2*V2; D1=4*U2*U2; C2=W2*W2; D2=4*U2*U2
    return [D1*D2,0,C1*D2+C2*D1,0,C1*C2]
five=[(64,45),(67,20),(71,44),(85,38),(88,83)]
for (m,n) in five:
    c=qc3(m,n)
    poly=f"({c[4]})*x^4 + ({c[3]})*x^3 + ({c[2]})*x^2 + ({c[1]})*x + ({c[0]})"
    E=EllipticCurve([ZZ(k) for k in pari(f'ellfromeqn(y^2 - ({poly}))')])
    cond=E.conductor()
    t0=time.time()
    try:
        lr=E.lseries().L_ratio()
        nz=0 if lr==0 else 1
        sem=int(cond==cond.squarefree_part())
        # torsion
        tor=E.torsion_subgroup().order()
        print(f"({m},{n}) E_3 cond={cond} nz={nz} semistab={sem} tors={tor} t={time.time()-t0:.0f}s "
              f"=> {'ELIMINATED' if (nz==1 and tor==4) else ('rank0-but-tors!=4' if nz==1 else 'L=0 dead')}")
    except Exception as e:
        print(f"({m},{n}) E_3 cond={cond} ERROR {type(e).__name__}: {str(e)[:60]} t={time.time()-t0:.0f}s")
