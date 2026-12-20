"""Vary the two square roots used as coordinates in the flat allocation."""
from fractions import Fraction
from cuboid_mixed_curves import forms,core
from cuboid_mixed_lift import isqrt,divs,filt,curves,test,ThreadPoolExecutor,Path,combinations


def params(A,B):
    return {i:Fraction(a,a+b) for i,(a,b) in enumerate(forms(A,B)) if i!=3}


def lift2(A,B,I,J,H):
    r=params(A,B)
    diff=r[I]-r[J]
    assert diff>0
    C=core(2*A*B*diff.numerator*diff.denominator)
    qs=[]
    for h in r:
        if h==I or h==J:continue
        w=(r[h]-r[J])/diff
        a,b=w.numerator,w.denominator-w.numerator
        if h==H:
            p,q=isqrt(abs(a)),isqrt(abs(b))
            assert a*b<0 and p*p==abs(a) and q*q==abs(b)
            x,y=(p,-q) if a>0 else (-p,q)
            ls=[(1,-1),(1,1),(x,y),(p,q)]
            D=core(a+b)
        else:qs.append((a,b,core(a+b)))
    classes=[(i,core(i*C),j,core(j*D)) for i in divs(2*C) for j in divs(2*p*q*D)]
    size=len(classes)
    for l in (3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109,113):
        classes=filt(ls,qs,classes,l)
    return ls,qs,classes,size


def options(A,B):
    r=params(A,B)
    for i,j in combinations(sorted(r,key=r.get,reverse=True),2):
        for h in r:
            if h in (i,j):continue
            w=(r[h]-r[j])/(r[i]-r[j])
            a,b=w.numerator,w.denominator-w.numerator
            if a*b<0 and isqrt(-a*b)**2==-a*b:yield i,j,h


def main():
    jobs={}
    for a,b in [(17249,68449),(18600,21001)]:
        for i,j,h in options(a,b):
            if (i,j)==(0,1):continue
            ls,qs,classes,size=lift2(a,b,i,j,h)
            print(a,b,i,j,h,ls,qs,size,'->',len(classes),flush=True)
            for cs in classes:
                jobs[a,b,i,j,h,*cs]=list(curves(a,b,ls,qs,cs))
    cache={}
    with ThreadPoolExecutor(max_workers=24) as pool,open("cuboid_mixed_alt.txt","w") as out:
        for step in range(24):
            if not jobs:break
            todo={q[step][-2:] for q in jobs.values()}-set(cache)
            for k,res in pool.map(test,sorted(todo)):cache[k]=res
            for key,q in list(jobs.items()):
                status=cache[q[step][-2:]]
                print(*key,*q[step],status,file=out,flush=True)
                if status.startswith("ok"):del jobs[key]
            print('step',step,'open',len(jobs),'groups',len({k[:5] for k in jobs}),flush=True)
    print("remaining",sorted({k[:5] for k in jobs}))


if __name__=='__main__':main()
