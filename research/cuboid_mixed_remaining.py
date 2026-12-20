"""List unresolved labels and the low-conductor options requiring further proof."""
from cuboid_mixed_isogeny import saved
from cuboid_mixed_run import classify,run,Path
from collections import Counter


def remain():
    data,by,plans,pure,pari,dead=classify()
    rec=saved()
    def killed(k):
        return dead(k) or (pure[k][1] and any(rec.get((*k,j),(0,1))[1]==0 for j in (1,2,3)))
    ids=[i for i,ks in enumerate(plans) if not any(killed(k) for k in ks)]
    keys=sorted({k for i in ids for k in plans[i] if k in pari and pari[k][0]==0 and
                 all(not rec.get((*k,j),(0,1))[0] for j in (1,2,3))})
    script="""default(parisizemax,536870912);
default(parisize,33554432);
test(a,b)={
 my(E=ellinit([0,-a-b,0,a*b,0]),S=ellisomat(E,2,1),D=ellglobalred(E)[1],r);
 print("C ",a," ",b," ",D," ",ellrootno(E));
 for(i=1,#S[1],if(S[2][1,i]>2,
  setrand(1+(a+b+i)%2147483647);
  r=ellrank(ellminimalmodel(ellinit(S[1][i])));
  print("I ",a," ",b," ",i," ",S[2][1,i]," ",r[1]," ",r[2]," ",r[3])));
};
"""
    script+=''.join(f'test({r},{s});\n' for r,s in keys)
    p=run(['gp','-fq'],input=script,capture_output=True,text=True,check=True)
    assert all("Warning: new" in l for l in p.stderr.splitlines() if l.strip()),p.stderr[:1000]
    lines=p.stdout.splitlines()
    Path("cuboid_mixed_deeper.txt").write_text(p.stdout)
    cond={};zeros=set()
    for l in lines:
        kind,*z=l.split()
        a,b,*ds=map(int,z)
        if kind=='C':
            if ds[1]==1:cond[a,b]=ds[0]
        elif ds[3]==0:zeros.add((a,b))
    assert len([l for l in lines if l.startswith('C ')])==len(keys)
    print("keys",len(keys),"higher",len(lines)-len(keys),"closed",zeros)
    with Path("cuboid_mixed_pending.txt").open("w") as out:
        for a,b in sorted({data[i][:2] for i in ids},key=lambda k:k[::-1]):
            ids0=[i for i in ids if data[i][:2]==(a,b) and not any(k in zeros for k in plans[i])]
            if not ids0:continue
            allk=set.intersection(*(set(plans[i]) for i in ids0))
            options=sorted((cond[k],k) for k in allk if k in cond)
            print("open",a,b,"options",len(options),"smallest",options[:1],flush=True)
            for n,(r,s) in options:print(a,b,r,s,n,file=out)


if __name__=='__main__':remain()
