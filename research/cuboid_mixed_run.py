"""Evaluate the necessary quartic projections, using stable allocation ids."""
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
from pathlib import Path
from collections import defaultdict,Counter
from time import monotonic
from math import gcd
from subprocess import run,TimeoutExpired
import sys
from cuboid_mixed_curves import curves,rows
from cuboid_mixed_descent import targets,upper,torsion4,flat


def terrain():
    data=list(rows())
    assert len(data)==4986 and len(set(data))==len(data)
    status=Counter(flat(*r) for r in data)
    assert status=={3:2374,4:2374,None:238}
    by=defaultdict(list)
    for i,row in enumerate(data):by[row[:2]].append(i)
    plans=[targets(*r) for r in data]
    assert all(len(v)>=2 for v in by.values())
    for ids in by.values():
        f,g=[i for i in ids if flat(*data[i]) in (3,4)]
        assert set(plans[f])==set(plans[g])
    print("allocations",dict(status),"rows",len(by),"target curves",len(set(k for l in plans for k in l)),flush=True)
    return data,by,plans


def pure(t):
    r,s=t
    return r,s,upper(r,s),int(torsion4(r,s))


def compute(ps,workers):
    t=monotonic()
    with ProcessPoolExecutor(max_workers=workers) as pool,Path("cuboid_mixed_pure.txt").open('w') as f:
        for row in pool.map(pure,ps,chunksize=120):print(*row,file=f)
    print("descent seconds",round(monotonic()-t,3),flush=True)


def gp_call(keys):
    inp='default(parisizemax,536870912);\ndefault(parisize,33554432);\n'
    inp+='test(a,b)={my(E=ellminimalmodel(ellinit([0,-a-b,0,a*b,0])),R);setrand(1+(a+2*b)%2147483647);R=ellrank(E);print(a," ",b," ",R[1]," ",R[2]," ",R[3]," ",elltors(E)[1])};\n'
    inp+=''.join(f'test({r},{s});\n' for r,s in keys)
    try:
        p=run(['gp','-fq'],input=inp,capture_output=True,text=True,timeout=45 if len(keys)>1 else 30,check=True)
    except TimeoutExpired:
        if len(keys)>1:return [r for k in keys for r in gp_call([k])]
        print('timeout',keys,flush=True)
        return []
    if any('Warning: new' not in l for l in p.stderr.splitlines() if l.strip()):raise ValueError(p.stderr[:800])
    data=[tuple(map(int,l.split())) for l in p.stdout.splitlines()]
    assert [k[:2] for k in data]==keys
    return data


def load(path):
    return {r[:2]:r[2:] for l in Path(path).read_text().splitlines() if (r:=tuple(map(int,l.split())))}


def classify(path='cuboid_mixed_pari.txt'):
    data,by,plans=terrain()
    ps=sorted(set(k for sub in plans for k in sub))
    f=Path("cuboid_mixed_pure.txt")
    if '--pure' in sys.argv:compute(ps,24)
    puredata=load(f)
    assert sorted(puredata)==ps
    pari=load(path) if Path(path).exists() else {}
    print("pure histogram",dict(sorted(Counter(t for t,w in puredata.values()).items())),flush=True)
    def validate():
        for k,(lo,hi,pair,tors) in pari.items():
            t,w=puredata[k]
            assert 0<=lo<=hi and hi+pair<=t and (w==0 or tors==4),(k,pari[k],puredata[k])
    def dead(k):
        return puredata[k]==(0,1) or (k in pari and pari[k][1]==0 and pari[k][3]==4)
    def live():
        ids={i for i,p in enumerate(plans) if not any(dead(k) for k in p)}
        labels=[k for k,v in by.items() if any(i in ids for i in v)]
        return ids,labels
    validate()
    ids,labels=live()
    print("at start",len(pari),"allocations open",len(ids),"labels open",len(labels),flush=True)
    if '--pari' in sys.argv:
        limit=int(sys.argv[sys.argv.index('--pari')+1])
        t0=monotonic()
        tried=set(pari)
        with ThreadPoolExecutor(max_workers=28) as pool,Path(path).open("a") as fout:
            for stage in range(limit):
                need=set()
                for i in sorted(ids):
                    options=[k for k in plans[i] if k not in tried and puredata[k][0]%2==0 and puredata[k][1]==1]
                    if options:need.add(min(options,key=lambda k:(puredata[k][0],k[1],k[0])))
                if not need:break
                todo=sorted(need)
                tried.update(need)
                for sub in pool.map(gp_call,[todo[j:j+8] for j in range(0,len(todo),8)]):
                    for row in sub:
                        pari[row[:2]]=row[2:]
                        print(*row,file=fout)
                    fout.flush()
                validate()
                ids,labels=live()
                print("stage",stage+1,"tried",len(todo),"GP entries",len(pari),"allocations open",len(ids),"labels open",len(labels),"elapsed",round(monotonic()-t0,2),flush=True)
    return data,by,plans,puredata,pari,dead


if __name__=='__main__':classify()
