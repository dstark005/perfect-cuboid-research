"""Second descent for the two flat allocations. Every run starts from the
unresolved rows in cuboid_mixed_pending.txt. Residue sieve includes infinity.
"""
from math import isqrt,prod,gcd
from itertools import product,combinations
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run,TimeoutExpired
from sympy import factorint,primerange
from cuboid_mixed_curves import core,det,rows
from cuboid_mixed_descent import flat


def divs(n):
    z=[1]
    for p in factorint(n):z+=[int(p)*x for x in z]
    return z


def filt(ls,qs,classes,l):
    squares={t*t%l for t in range(1,l)}
    def sym(a):return 0 if a%l==0 else 1 if a%l in squares else -1
    good=set()
    def compatible(a,b):
        return a==0 or a==b
    for t in range(l+1):
        u,v=(t,1) if t<l else (1,0)
        if any(not compatible(sym(a*u*u+b*v*v),sym(c)) for a,b,c in qs):continue
        chars=[sym(a*u+b*v) for a,b in ls]
        for mask in product(*([(c,) if c else (-1,0,1) for c in chars])):
            good.add(mask)
            good.add(tuple(-x for x in mask))
    return [cs for cs in classes if tuple(sym(c) for c in cs) in good]


def lift(a,b):
    k=1+a%2
    p,q=isqrt((b+a)//k),isqrt((b-a)//k)
    assert k*p*p==b+a and k*q*q==b-a and gcd(p,q)==1
    ls=[(1,-1),(1,1),(p,-q),(p,q)]
    qs=[(1,1,2),(-a,b,core(b-a)),(b,a,core(b+a)),(q*q,p*p,core(2*b*k))]
    classes=[(i,core(i*2*a*b),j,core(j*2*a*k)) for i,j in product(divs(2*core(a*b)),divs(2*p*q*a))]
    pt=(core(a*b),2,core(p-q),core(p+q))
    assert pt in classes
    size=len(classes)
    for l in primerange(3,1000):
        if len(classes)==1:break
        classes=filt(ls,qs,classes,l)
        assert pt in classes
    return ls,qs,classes,size,l


def curves(a,b,ls,qs,cs):
    for i,j in combinations(range(4),2):
        for h,(x,y,c) in enumerate(qs):
            ai,bi=ls[i];aj,bj=ls[j]
            C=core(cs[i]*cs[j]*c)
            c0=x*bj**2+y*aj**2
            c1=-2*(x*bi*bj+y*ai*aj)
            c2=x*bi**2+y*ai**2
            U,V=C*c1,C*C*c0*c2
            assert det(ls[i],ls[j]) and V and U*U!=4*V
            yield (i,j,h,C,U,V)


def test(key):
    *_,U,V=key
    code="""default(parisizemax,536870912);
default(parisize,33554432);
test(u,v)={
  my(E=ellminimalmodel(ellinit([0,u,0,v,0])),G=elltors(E),L,R);
  if(G[1]!=2 && !(G[1]==4 && #G[2]==2),print("tors ",G[1]);return());
  setrand(1+(abs(u)+2*abs(v))%2147483647);
  L=ellisomat(E,2,1)[1];
  for(j=1,#L,R=ellrank(ellminimalmodel(ellinit(L[j])));if(R[2]==0,print("ok ",G[1]," ",j," ",L[j][1]," ",L[j][2]);return());if(R[1]>0,break));
  print("open ",ellglobalred(E)[1]," ",R[1]," ",R[2]);
};
"""+f"test({U},{V});\n"
    try:p=run(['gp','-fq'],input=code,capture_output=True,text=True,timeout=60,check=True)
    except TimeoutExpired:return key,'timeout'
    assert not any('Warning: new' not in l and 'Warning: increasing stack size' not in l for l in p.stderr.splitlines() if l.strip()),p.stderr[:1000]
    return key,p.stdout.strip()


def main():
    labels=sorted(set(tuple(map(int,l.split()[:2])) for l in Path("cuboid_mixed_pending.txt").read_text().splitlines()))
    data=list(rows())
    todo={}
    for a,b in labels:
        assert sorted(flat(*r) for r in data if r[:2]==(a,b))==[3,4] and core(a*b)>2
        ls,qs,classes,size,l=lift(a,b)
        print(a,b,size,'->',len(classes),'by',l,classes[:2],flush=True)
        for cs in classes:
            todo[(a,b,*cs)]=list(curves(a,b,ls,qs,cs))
    with ThreadPoolExecutor(max_workers=28) as pool,open("cuboid_mixed_lift.txt","w") as out:
        for step in range(24):
            if not todo:break
            keys=[(*k,*q[step]) for k,q in todo.items()]
            for key,status in pool.map(test,keys):
                print(*key,status,file=out,flush=True)
                if status.startswith("ok"):
                    print('excluded',*key,status,flush=True)
                    del todo[key[:6]]
            print('step',step,'open',len(todo),flush=True)
    print("remaining",list(todo))


if __name__=='__main__':main()
