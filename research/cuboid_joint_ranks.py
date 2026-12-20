"""Scan possible minimum-denominator rows, reusing earlier rank bounds.

python cuboid_joint_ranks.py 100000 32 joint100000.txt
Columns E3low=E3high=-1 mean skipped because E2's upper bound is below two.
"""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from math import gcd, isqrt
from pathlib import Path
from subprocess import run
import sys
import time

GP = r"""
default(parisizemax,536870912);
default(parisize,33554432);
test(A,B) = {
  my(x=A^2,d=B^2,f=d-x, rank2,rank3=[-1,-1]);
  setrand(1000000*B+4*A+2);
  rank2=ellrank(ellminimalmodel(ellinit([0,f-x,0,-x*f,0])))[1..2];
  if(rank2[2]>=2,
    setrand(1000000*B+4*A+3);
    rank3=ellrank(ellminimalmodel(ellinit([0,x^2+d^2,0,x^2*d^2,0])))[1..2]);
  print(A," ",B," ",rank2[1]," ",rank2[2]," ",rank3[1]," ",rank3[2])
};
"""


def work(rows):
    code = GP + "".join(f"test({a},{b});\n" for a,b in rows)
    result = run(["gp","-fq"],input=code,capture_output=True,text=True,check=True)
    if any("Warning: new stack size" not in s and "Warning: new maximum stack size" not in s
           for s in result.stderr.splitlines() if s.strip()):
        raise ValueError(result.stderr[:1000])
    result = [tuple(map(int, line.split())) for line in result.stdout.splitlines()]
    assert [r[:2] for r in result] == rows
    assert all(len(r)==6 and 0<=r[2]<=r[3] and
               ((r[3]<2 and r[4:]==(-1,-1)) or (r[3]>=2 and 0<=r[4]<=r[5])) for r in result)
    return result


def triangles(limit):
    # Hypotenuse-indexed primitive triples in both leg orders.
    for m in range(2, isqrt(limit)+1):
        for n in range(1, m):
            b = m*m+n*n
            if b>limit:
                break
            if (m-n)%2 and gcd(m,n)==1:
                yield m*m-n*n,2*m*n,b


def check_full_denominator(rows,limit):
    # At D=B, x=A is fixed and y,z must be legs of integer radius F.
    # Include all multiples of all primitive triples, without a parity filter.
    by_face = defaultdict(list)
    for y,z,b in triangles(limit):
        for k in range(1,limit//b+1):
            by_face[k*b].append((y*k,z*k))
    tested = 0
    for a,b,*_ in rows:
        f=isqrt(b*b-a*a)
        assert f*f+a*a==b*b
        for y,z in by_face[f]:
            tested += 1
            if isqrt(y*y+a*a)**2==y*y+a*a and isqrt(z*z+a*a)**2==z*z+a*a:
                raise RuntimeError(f"witness {a} {y} {z} {b}")
    print("full-denominator cases",len(rows),"candidate other leg pairs",tested,"witnesses 0",flush=True)


def summary(rows):
    print("rows",len(rows),"Bmax",max(r[1] for r in rows),
          "E2 upper bound counts",sorted(Counter(r[3] for r in rows).items()))
    print("E2 upper below 2",sum(r[3]<2 for r in rows),"E3 extra zeros",sum(r[3]>=2 and r[5]==0 for r in rows))
    rem = [r for r in rows if r[3]>=2 and r[5]>0]
    print("remaining",len(rem),"positive lower bounds at required ranks",sum(r[2]>=2 and r[4]>=1 for r in rem),
          "unique denominators",len({r[1] for r in rem}))
    print("first remaining",rem[:5],flush=True)


def main(limit,jobs,target):
    t=time.monotonic()
    old=[tuple(map(int,line.split())) for line in
         Path("cuboid_row_ranks_10000.txt").read_text().splitlines()[1:]]
    old=[r[:2]+r[4:] for r in old]
    rows=sorted([(x,b) for u,v,b in triangles(limit) for x in (u,v)],key=lambda t:(t[1],t[0]))
    assert limit>=10000 and [r[:2] for r in old]==[r for r in rows if r[1]<=10000]
    print("reuse previous ranks")
    summary(old)
    print("additional exclusions over rank zero tests",sum(r[3]==1 and r[5]>0 for r in old))
    check_full_denominator(rows,limit)
    new=rows[len(old):]
    t0=time.monotonic()
    print("new rows",len(new),"workers",jobs,flush=True)
    parts=[]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for index,batch in enumerate(pool.map(work,[new[i:i+48] for i in range(0,len(new),48)])):
            parts.extend(batch)
            if index%100==99:
                print("new processed",len(parts),"seconds",round(time.monotonic()-t0,3),flush=True)
    results=old+parts
    assert [r[:2] for r in results]==rows
    print("new rank seconds",round(time.monotonic()-t0,4),"total seconds",round(time.monotonic()-t,4))
    summary(results)
    with Path(target).open("w") as out:
        print("A B E2low E2high E3low E3high",file=out)
        for row in results:
            print(*row,file=out)


if __name__=="__main__":
    main(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
