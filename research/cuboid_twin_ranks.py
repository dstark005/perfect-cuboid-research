"""Apply the other rank-two condition only to existing survivors.

Reuse every first-curve result from the original table. Existing E2 and E3
rank bounds are read from the joint scan and never recomputed.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run
from time import monotonic
from math import comb
import sys
from cuboid_joint_join import compatible

GP=r"""
default(parisizemax,536870912);
default(parisize,33554432);
test(A,B)={
  my(x=A^2,d=B^2,E=ellinit([0,d-x,0,-x*d,0]),r);
  setrand(1000000*B+4*A+1);
  r=ellrank(ellminimalmodel(E));
  print(A," ",B," ",r[1]," ",r[2])
};
"""


def batch(rows):
    code=GP+"".join(f"test({a},{b});\n" for a,b in rows)
    result=run(["gp","-fq"],input=code,capture_output=True,text=True,check=True)
    if any("Warning: new stack size" not in s and "Warning: new maximum stack size" not in s
           for s in result.stderr.splitlines() if s.strip()):
        raise ValueError(result.stderr[:1000])
    data=[tuple(map(int,l.split())) for l in result.stdout.splitlines()]
    assert [r[:2] for r in data]==rows and all(len(r)==4 and 0<=r[2]<=r[3] and r[3]>0 for r in data)
    return data


def table(name):
    return [tuple(map(int,l.split())) for l in Path(name).read_text().splitlines()[1:]]


def main(jobs):
    t0=monotonic()
    old={r[:2]:r[2:4] for r in table("cuboid_row_ranks_10000.txt")}
    joint=table("cuboid_joint_ranks_100000.txt")
    surv=[r for r in joint if r[3]>=2 and r[5]>=1]
    new=[r[:2] for r in surv if r[:2] not in old]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for rows in pool.map(batch,[new[j:j+32] for j in range(0,len(new),32)]):
            for r in rows:
                old[r[:2]]=r[2:]
    print("new curves",len(new),"workers",jobs,"rank seconds",round(monotonic()-t0,4))
    data=[r[:2]+old[r[:2]]+r[2:] for r in surv]
    with Path("cuboid_twin_ranks_100000.txt").open("w") as out:
        print("A B E1low E1high E2low E2high E3low E3high",file=out)
        for r in data:
            print(*r,file=out)
    for limit in (10000,100000):
        sub=[r for r in data if r[1]<=limit]
        keep=[r for r in sub if r[3]>=2]
        print("B <=",limit,"previously remaining",len(sub),"E1 upper",sorted(Counter(r[3] for r in sub).items()))
        print("excluded extra",len(sub)-len(keep),"remaining",len(keep),"proven lower ranks >=2,2,1",
              sum(r[2]>=2 and r[4]>=2 and r[6]>=1 for r in keep),"first",keep[:5])
        print("raw",comb(len(keep),3),"patterns / compatible / first face / hits",
              compatible([r[:2] for r in keep],limit))
    print("total seconds",round(monotonic()-t0,4))


if __name__=="__main__":
    main(int(sys.argv[1]))
