from sage.all import *
import json
def qc(m,n,q):
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    if q=="E_uV":
        A1=V2*V2; B1=4*(U2*U2-V2*V2); A2=W2*W2; B2=-4*V2*V2
        return [B1*B2,0,A1*B2+A2*B1,0,A1*A2]
    else:
        C1=V2*V2; D1=4*U2*U2; C2=W2*W2; D2=4*U2*U2
        return [D1*D2,0,C1*D2+C2*D1,0,C1*C2]
concs=[]
for line in open('data/scan_independent/lratio_all.tsv'):
    p=line.split()
    if len(p)>=4 and p[3] in ('0','1'):
        m,n,q=int(p[0]),int(p[1]),p[2]
        c=qc(m,n,q)
        poly=f"({c[4]})*x^4+({c[3]})*x^3+({c[2]})*x^2+({c[1]})*x+({c[0]})"
        E=EllipticCurve([ZZ(k) for k in pari(f'ellfromeqn(y^2 - ({poly}))')])
        concs.append((E.conductor(),m,n,q))
concs.sort(reverse=True)
print(f"my 443 successful L-ratio: max conductor = {concs[0][0]} ({concs[0][0].ndigits()} digits) at {concs[0][1:]}" )
print("top 10 conductors among successful:")
for c,m,n,q in concs[:10]:
    print(f"  ({m},{n},{q}) {c} ({c.ndigits()} digits)")
