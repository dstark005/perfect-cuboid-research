"""uv328_overflow_retry.py -- single worker, 8GB stack, retries ONLY the fibers
whose L-ratio failed (nz=-1) in the 4GB run (data/uv328_failed.json).
Writes data/scan_independent/uv328_retry.tsv with the same columns."""
from sage.all import *
import sys, json, os, time, signal
HERE=os.path.dirname(os.path.abspath(__file__))
OUTD=os.path.join(HERE,"..","data","scan_independent")
pari.allocatemem(8*2**30)
def qc(m,n):
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    A1=V2*V2; B1=4*(U2*U2-V2*V2); A2=W2*W2; B2=-4*V2*V2
    return [B1*B2,0,A1*B2+A2*B1,0,A1*A2]
def lift(m,n):
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    Ru=PolynomialRing(QQ,'U'); U=Ru.gen()
    q=(V2**2*U**2+4*(U2**2-V2**2))*(W2**2*U**2-4*V2**2)
    raw=pari.hyperellratpoints(pari(q),100000)
    aff=set((QQ(p[0]),QQ(p[1])) for p in raw); h=0
    for (u,V) in aff:
        if u==2 or u==-2: h+=1
        else:
            d=u**2-4
            if d>=0 and d.is_square(): h+=2
    lead=q.list()[-1]; lsq=bool(lead>0 and lead.is_square())
    if lsq: h+=4
    return h,len(aff),lsq
class TO(Exception): pass
def al(s,f): raise TO()
failed=json.load(open(os.path.join(HERE,"..","data","uv328_failed.json")))
outp=os.path.join(OUTD,"uv328_retry.tsv")
out=open(outp,"a")
log=open(os.path.join(OUTD,"uv328_retry.log"),"a")
done=set()
if os.path.exists(outp):
    for line in open(outp):
        p=line.rstrip("\n").split("\t")
        if len(p)>=4 and p[2]!="-1":
            done.add((p[0],p[1]))
todo=[x for x in failed if (str(x['m']),str(x['n'])) not in done]
log.write(f"=== retry start, {len(todo)}/{len(failed)} todo ===\n"); log.flush()
for x in todo:
    m,n=x['m'],x['n']; t0=time.time()
    try:
        signal.signal(signal.SIGALRM,al); signal.alarm(3600)
        c=qc(m,n); poly=f"({c[4]})*x^4+({c[3]})*x^3+({c[2]})*x^2+({c[1]})*x+({c[0]})"
        E=EllipticCurve([ZZ(k) for k in pari(f'ellfromeqn(y^2 - ({poly}))')])
        lr=E.lseries().L_ratio(); nz=0 if lr==0 else 1
        sem=int(E.conductor()==E.conductor().squarefree_part())
        if nz==1:
            h,na,lsq=lift(m,n); comp=int(na+(2 if lsq else 0)==8); elim=int(h==8 and comp)
        else: h=na=comp=elim=-1
    except Exception as e:
        nz=sem=h=na=comp=elim=-1
        log.write(f"  ({m},{n}) STILL FAILS 8GB {type(e).__name__}: {str(e)[:60]}\n"); log.flush()
    finally:
        signal.alarm(0)
    out.write(f"{m}\t{n}\t{nz}\t{sem}\t{h}\t{na}\t{comp}\t{elim}\t{int(time.time()-t0)}\n"); out.flush()
    log.write(f"  ({m},{n}) nz={nz} elim={elim} t={time.time()-t0:.0f}s\n"); log.flush()
out.close(); log.close()
print("retry done")
