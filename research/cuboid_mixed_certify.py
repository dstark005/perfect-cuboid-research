"""Generate and replay algebraic certificates. No numerical L-value is used.
Verification mode needs only the two allocation tables, the two witness tables
and PARI/GP, not the intermediate discovery calculations or the old rank tables.
"""
from pathlib import Path
from math import prod,isqrt,gcd
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from subprocess import run,TimeoutExpired
from itertools import combinations
from time import monotonic
import sys
from cuboid_mixed_curves import forms,rows,curves,det,core
from cuboid_mixed_descent import flat,targets
from cuboid_mixed_alt import lift2,options
from cuboid_mixed_lift import curves as newcurves,test

def ints(name):
    for l in Path("cuboid_mixed_"+name+".txt").read_text().splitlines():
        yield tuple(map(int,l.split()))


def impossible5(a,b,c):
    # Only the first primitive block is used. Test all pairs, making
    # the square class test independent of the projective scaling.
    allowed=[{(k*i*i)%5 for i in range(5)} for k in c[:4]]
    return not any(all(v%5 in w for v,w in zip((s,t,s+t,s-t),allowed))
                   for s in range(5) for t in range(5) if s or t)


def original():
    pure={v[:2]:v[2:] for v in ints("pure")}
    d={v[:2] for v in ints("pari") if v[3]==0 and v[5]==4}
    nbr={v[:2]:v[2] for v in ints("neighbors") if v[4]==0 and pure[v[:2]][1]}
    for a,b,c in rows():
        ks=targets(a,b,c)
        result=None
        for rank,kset in enumerate((lambda k:pure[k]==(0,1),lambda k:k in d,lambda k:k in nbr)):
            k=next((k for k in ks if kset(k)),None)
            if k:
                result=(*k,0 if rank<2 else nbr[k],rank)
                break
        yield (a,b,c),result


def additional():
    data=list(rows("cuboid_mixed_complement.txt"))
    g={v[:3] for v in ints('more') if v[4]==0}
    ref={}
    answers={}
    for i,*v in ints('options'):
        row=data[i]
        result=None
        for j in range(4):
            for h,r,s in zip(v[::3],v[1::3],v[2::3]):
                if h==0 or (r,s,j) in g:
                    result=(r,s,j,0 if h==0 else (1 if j==0 else 2))
                    break
            if result:break
        answers[i]=result
        if flat(*row)==3:ref[row[:2]]=result
    for i,row in enumerate(data):
        if i in answers:yield row,answers[i]
        else:
            assert flat(*row)==4
            yield row,ref[row[:2]]


def make(include):
    pending=set()
    paths=['original']+(['additional'] if include else [])
    with open('cuboid_mixed_witnesses.txt','w') as f:
        for name in paths:
            counts=Counter()
            groups=[set() for _ in range(4)]
            high={tuple(map(int,t.split()[:2])) for t in Path("cuboid_twin_ranks_100000.txt").read_text().splitlines()[1:]
                  if int(t.split()[2])>=3}
            for (a,b,c),result in globals()[name]():
                h=flat(a,b,c)
                if result:
                    r,s,j,stage=result
                    idx=curves(a,b,c)[r,s][0]
                    print(a,b,*idx,r,s,j,file=f)
                else:
                    stage=3
                    if impossible5(a,b,c):
                        print(a,b,-5,-5,-5,-5,0,0,0,file=f)
                    else:
                        print(a,b,-1,-1,-1,-1,0,0,0,file=f)
                        pending.add((a,b,h))
                counts[stage]+=1
                for i in range(stage+1):groups[i].add((a,b))
            print(name,counts,"before each step",[(len(g),len(g&high)) for g in groups],flush=True)
    print("pending first projection",len(pending),Counter(k[2] for k in pending),flush=True)
    return pending


def second(pending):
    labels=sorted({(a,b) for a,b,h in pending if h in (3,4)})
    used=set()
    cache={}
    with ThreadPoolExecutor(max_workers=24) as pool,open('cuboid_mixed_second.txt','w') as out:
        for I,J,H in [(0,5,2),(1,4,2),(0,1,6),(5,4,6)]:
            todo={}
            done=defaultdict(list)
            for a,b in labels:
                if (a,b) in used:continue
                assert (I,J,H) in set(options(a,b))
                ls,qs,cs,n=lift2(a,b,I,J,H)
                assert cs
                for c in cs:
                    todo[a,b,*c]=list(newcurves(a,b,ls,qs,c))
            for step in range(24):
                if not todo:break
                ks={v[step][-2:] for v in todo.values()}-set(cache)
                for k,status in pool.map(test,sorted(ks)):cache[k]=status
                for key,v in list(todo.items()):
                    i,j,h,C,U,V=v[step]
                    status=cache[U,V].split()
                    if status[0]=='ok' and int(status[1])==2 and int(status[2]) in (1,2):
                        a,b,*c=key
                        done[a,b].append((a,b,I,J,H,*c,i,j,h,C,U,V,int(status[2])-1))
                        del todo[key]
            for k,certs in done.items():
                if not any(t[:2]==k for t in todo):
                    used.add(k)
                    for row in certs:print(*row,file=out,flush=True)
            print('second',I,J,H,len(labels)-len(used),'still open','queries',len(cache),flush=True)
    print('unresolved',[(a,b,h) for a,b,h in pending if h is None or (a,b) not in used],flush=True)


def check4(a,b,c,w):
    i,j,k,l,r,s,neighbor=w
    assert 0<=i<j<k<l<8 and 0<r<s and 0<=neighbor<=3
    f=forms(a,b)
    t=c[i]*c[j]*c[k]*c[l]
    roots=sorted((0,-t*det(f[k],f[j])*det(f[i],f[l]),-t*det(f[l],f[j])*det(f[i],f[k])))
    v,m=divmod(roots[1]-roots[0],r)
    assert m==0 and v>0 and isqrt(v)**2==v and roots[2]-roots[0]==v*s
    return (-r-s,r*s,(0,0,r,s)[neighbor],int(neighbor!=0),4)


def check2(a,b,certs):
    I,J,H=certs[0][:3]
    ls,qs,cs,n=lift2(a,b,I,J,H)
    assert cs and sorted(cs)==sorted(q[3:7] for q in certs)
    for ii,jj,hh,l0,l1,l2,l3,i,j,h,C,U,V,neighbor in certs:
        assert (ii,jj,hh)==(I,J,H) and 0<=i<j<4 and 0<=h<4 and neighbor in (0,1)
        lab=[l0,l1,l2,l3]
        e,f,w=qs[h]
        assert w*lab[i]*lab[j]*C>0 and isqrt(w*lab[i]*lab[j]*C)**2==w*lab[i]*lab[j]*C
        (x,y),(z,t)=ls[i],ls[j]
        assert x*t!=y*z and U==-2*C*(e*y*t+f*x*z)
        assert V==C**2*(e*t*t+f*z*z)*(e*y*y+f*x*x) and V and U*U!=4*V
        yield U,V,0,neighbor,2


def replay(keys):
    code="""default(parisizemax,536870912);
default(parisize,33554432);
ck(u,v,d,j,n)={
 my(E=ellinit([0,u,0,v,0]),F=E,G=elltors(E),a=u+3*d,b=v+2*u*d+3*d^2,R);
 if(d*(d^2+u*d+v)!=0,error("translation"));
 if(j,F=ellinit([0,-2*a,0,a^2-4*b,0]));
 if(G[1]!=n || G[2][1]!=2,error("torsion"));
 setrand(131+(abs(u)+abs(v)+abs(d))%2147483000);
 R=ellrank(ellminimalmodel(F));
 print(R[1]," ",R[2]," ",R[3]," ",G[1]);
};
"""
    code+=''.join("ck("+','.join(map(str,k))+");\n" for k in keys)
    try:
        p=run(['gp','-fq'],input=code,capture_output=True,text=True,timeout=100,check=True)
    except TimeoutExpired:
        if len(keys)>1:return [r for k in keys for r in replay([k])]
        raise
    assert all('Warning: new' in l or 'Warning: increasing stack size' in l for l in p.stderr.splitlines() if l.strip()),p.stderr[:2000]
    ans=[tuple(map(int,t.split())) for t in p.stdout.splitlines()]
    assert len(keys)==len(ans)
    for k,r in zip(keys,ans):assert r[0]==r[1]==0 and r[3]==k[-1],(k,r)
    return ans


def verify(include):
    start=monotonic()
    data=list(rows())+(list(rows('cuboid_mixed_complement.txt')) if include else [])
    expected=set()
    for p in range(2,317):
        for q in range(1,p):
            b=p*p+q*q
            if b<=100000 and gcd(p,q)==1 and (p-q)%2:
                expected.update(((p*p-q*q,b),(2*p*q,b)))
    assert len(expected)==31838
    if include:assert expected=={(a,b) for a,b,c in data}
    assert len(data)==len(set(data))
    second=defaultdict(list)
    for a,b,*w in ints('second'):second[a,b].append(tuple(w))
    keys=set()
    certs=list(ints('witnesses'))
    assert len(certs)==len(data)
    unresolved=set()
    unassigned=0
    mod5=0
    for (a,b,c),(A,B,*w) in zip(data,certs):
        assert (a,b)==(A,B)
        if w[0]==-5:
            assert impossible5(a,b,c)
            mod5+=1
        elif w[0]<0:
            unassigned+=1
            if flat(a,b,c) not in (3,4) or (a,b) not in second:unresolved.add((a,b,c))
        else:keys.add(check4(a,b,c,w))
    print('raw determinant checks',len(data)-unassigned-mod5,'mod 5',mod5,'distinct split queries',len(keys),flush=True)
    print('second projection',len(second),'ratios',sum(map(len,second.values())),'cases',flush=True)
    for k,v in second.items():keys.update(check2(*k,v))
    assert not unresolved,(len(unresolved),list(unresolved)[:4])
    print('distinct GP rechecks',len(keys),'original torsion and rank on selected model',Counter((k[3],k[4]) for k in keys),flush=True)
    ks=sorted(keys)
    counts=Counter()
    with ThreadPoolExecutor(max_workers=24) as pool:
        for sub in pool.map(replay,[ks[i:i+12] for i in range(0,len(ks),12)]):counts.update(sub)
    print('all verified',sum(counts.values()),'histogram (lower upper pairing torsion)',counts,'seconds',round(monotonic()-start,3))


if __name__=='__main__':
    inc='--all' in sys.argv
    if '--make' in sys.argv:second(make(inc))
    if '--verify' in sys.argv:verify(inc)
