"""Test the new method separately on rows previously discarded by other work.
The previous 2374 and this disjoint complement cover all 31838 labels.
"""
from cuboid_mixed_run import *
from cuboid_mixed_isogeny import batch


def one(row):
    ks=targets(*row)
    opt=[]
    for r,s in ks:
        h=upper(r,s)
        if h%2==0 and torsion4(r,s):
            if h==0:return [(h,r,s)]
            opt.append((h,r,s))
    return sorted(opt,key=lambda v:(v[0],v[2],v[1]))


def main():
    data=list(rows("cuboid_mixed_complement.txt"))
    plans=defaultdict(list)
    for i,row in enumerate(data):
        a,b,c=row
        k=flat(a,b,c)
        if k==4:continue
        plans[i]=row
    t=monotonic()
    path=Path("cuboid_mixed_options.txt")
    if not path.exists():
        with ProcessPoolExecutor(max_workers=26) as pool,path.open("w") as f:
            for i,opt in zip(plans,pool.map(one,plans.values(),chunksize=20)):
                print(i,*(n for v in opt for n in v),file=f)
    for l in path.read_text().splitlines():
        i,*v=map(int,l.split())
        plans[i]=[tuple(v[j:j+3]) for j in range(0,len(v),3)]
    print('options',len(plans),'elapsed',monotonic()-t,flush=True)
    pk=Path('cuboid_mixed_more.txt')
    rec={r[:3]:r[3:] for l in pk.read_text().splitlines() if (r:=tuple(map(int,l.split())))} if pk.exists() else {}
    tried=set(rec)
    def clear(i):
        return any(h==0 or any(rec.get((r,s,j),(0,1))[1]==0 for j in range(4)) for h,r,s in plans[i])
    ids=list(plans)
    with ThreadPoolExecutor(max_workers=26) as pool,pk.open('a') as out:
        for direct in (True,False):
            for step in range(80):
                ids=[i for i in ids if not clear(i)]
                todo=set()
                for i in ids:
                    q=next(((r,s,j) for h,r,s in plans[i] for j in ([0] if direct else [1,2,3])
                            if (r,s,j) not in tried and all(rec.get((r,s,k),(0,1))[0]==0 for k in range(4))),None)
                    if q:todo.add(q)
                print(direct,step,'open',len(ids),'queries',len(todo),'elapsed',round(monotonic()-t,2),flush=True)
                if not todo:break
                tried.update(todo)
                ks=sorted(todo)
                def task(sub):
                    if not direct:return batch(sub)
                    return [(r,s,0,l,h,c) for r,s,l,h,c,w in gp_call([k[:2] for k in sub]) if w==4]
                for sub in pool.map(task,[ks[j:j+5] for j in range(0,len(ks),5)]):
                    for row in sub:
                        rec[row[:3]]=row[3:]
                        print(*row,file=out)
                    out.flush()
    print('remaining',Counter(flat(*data[i]) for i in ids),[data[i][:2] for i in ids][:50])


if __name__=='__main__':main()
