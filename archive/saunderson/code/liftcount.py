from sage.all import *
import sys, json
def count_H_preimages_via_E_uV(m, n):
    """Reference algorithm: count H(Q) preimages via the E_uV quartic."""
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    Ru=PolynomialRing(QQ,'U'); U=Ru.gen()
    quartic=(V2**2*U**2 + 4*(U2**2-V2**2))*(W2**2*U**2 - 4*V2**2)
    raw=pari.hyperellratpoints(pari(quartic), 100000)
    affine=set()
    for p in raw:
        affine.add((QQ(p[0]), QQ(p[1])))
    h=0
    for (u0,V0) in affine:
        if u0==2 or u0==-2:
            h+=1
        else:
            d=u0**2-4
            if d>=0 and d.is_square():
                h+=2
    leading=quartic.list()[-1]
    lead_sq = leading>0 and leading.is_square()
    if lead_sq: h+=4
    return int(h), int(len(affine)), bool(lead_sq)
if __name__=="__main__":
    m,n=int(sys.argv[1]),int(sys.argv[2])
    h,na,lsq=count_H_preimages_via_E_uV(m,n)
    # completeness: n_affine + (2 if lead_sq else 0) must == |E_uV(Q)| = tors (8 for rank 0)
    complete = (na + (2 if lsq else 0)) == 8
    print(json.dumps({'m':m,'n':n,'h_count':h,'n_affine':na,'lead_sq':lsq,
                      'complete_enum':complete,'ELIMINATED':(h==8 and complete)}))
