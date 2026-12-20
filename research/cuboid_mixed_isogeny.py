"""Try the three rational degree-two quotients separately on unresolved curves."""
from cuboid_mixed_run import classify,load,run,TimeoutExpired,ThreadPoolExecutor,Path,monotonic
from collections import Counter


def batch(keys):
    code="""default(parisizemax,536870912);
default(parisize,33554432);
test(a,b,i)={
  my(D=[0,a,b][i],u=3*D-a-b,v=3*D^2-2*D*(a+b)+a*b);
  my(F=ellminimalmodel(ellinit([0,-2*u,0,u^2-4*v,0])),R);
  setrand(1+(a+2*b+i)%2147483647);R=ellrank(F);
  print(a," ",b," ",i," ",R[1]," ",R[2]," ",R[3]);
};
"""
    code+=''.join(f'test({a},{b},{i});\n' for a,b,i in keys)
    try:
        p=run(['gp','-fq'],input=code,capture_output=True,text=True,timeout=45,check=True)
    except TimeoutExpired:
        if len(keys)>1:return [r for k in keys for r in batch([k])]
        print("timeout",keys,flush=True)
        return []
    if any("Warning: new" not in s and "Warning: increasing stack size" not in s for s in p.stderr.splitlines() if s.strip()):raise ValueError(p.stderr[:1000])
    rows=[tuple(map(int,l.split())) for l in p.stdout.splitlines()]
    assert [r[:3] for r in rows]==keys
    return rows


def saved():
    path=Path("cuboid_mixed_neighbors.txt")
    if not path.exists():return {}
    return {r[:3]:r[3:] for line in path.read_text().splitlines() if (r:=tuple(map(int,line.split())))}


def main():
    data,by,plans,pure,pari,dead=classify()
    records=saved()
    t0=monotonic()
    tried=set(records)
    def killed(k):
        return dead(k) or (pure[k][1]==1 and any(records.get((*k,j),(0,1))[1]==0 for j in (1,2,3)))
    with ThreadPoolExecutor(max_workers=28) as pool,Path('cuboid_mixed_neighbors.txt').open('a') as out:
        for stage in range(50):
            ids=[i for i,ks in enumerate(plans) if not any(killed(k) for k in ks)]
            todo=set()
            for i in ids:
                ks=[k for k in plans[i] if k in pari and pari[k][0]==0 and pure[k][1] and
                    all(records.get((*k,j),(0,1))[0]==0 for j in (1,2,3))]
                opt=[(*k,j) for k in ks for j in (1,2,3) if (*k,j) not in tried]
                if opt:todo.add(min(opt,key=lambda t:(pari[t[:2]][1],t[1],t[2])))
            print("stage",stage,"known",len(records),"labels",len({data[i][:2] for i in ids}),
                  "allocations",len(ids),"tests",len(todo),"elapsed",round(monotonic()-t0,2),flush=True)
            if not todo:break
            todo=sorted(todo)
            tried.update(todo)
            for block in pool.map(batch,[todo[j:j+3] for j in range(0,len(todo),3)]):
                for row in block:
                    assert 0<=row[3]<=row[4] and row[3]<=pari[row[:2]][1]
                    records[row[:3]]=row[3:]
                    print(*row,file=out)
                out.flush()
    print(sorted(Counter(t[1] for t in records.values()).items()))


if __name__=='__main__':main()
