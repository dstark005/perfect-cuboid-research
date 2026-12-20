"""PARI rank bounds for fixed edge/body ratios. Counts only certified upper-zero results."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from math import gcd, isqrt
from pathlib import Path
from subprocess import run
import sys

GP = r"""
default(parisizemax, 536870912);
default(parisize, 33554432);
test(A,B) = {
  my(x=A^2,d=B^2,f=d-x);
  my(curves=[[0,d-x,0,-x*d,0],[0,f-x,0,-x*f,0],[0,x^2+d^2,0,x^2*d^2,0]]);
  my(bounds=vector(3));
  for(index=1,3,
    my(E=ellinit(curves[index]),b);
    if(index==3 && elltors(E)[1]!=8,error("unexpected torsion"));
    setrand(1000000*B+4*A+index);
    b=ellrank(ellminimalmodel(E));
    bounds[index]=b[1..2]
  );
  print(A," ",B," ",bounds[1][1]," ",bounds[1][2]," ",bounds[2][1]," ",bounds[2][2]," ",bounds[3][1]," ",bounds[3][2])
};
"""


def check(rows):
    code = GP + "".join(f"test({a},{b});\n" for a,b in rows)
    result = run(["gp","-fq"], input=code, capture_output=True, text=True, check=True)
    if any("Warning: new stack size" not in t and "Warning: new maximum stack size" not in t
           for t in result.stderr.splitlines() if t.strip()):
        raise ValueError(result.stderr[:2000])
    out = [tuple(map(int,line.split())) for line in result.stdout.splitlines()]
    assert [row[:2] for row in out] == rows
    assert all(len(r)==8 and all(0<=r[j]<=r[j+1] for j in (2,4,6)) for r in out)
    return out


def main(limit, jobs, target):
    rows = set()
    for m in range(2, isqrt(limit)+1):
        for n in range(1, m):
            b = m*m+n*n
            if b>limit:
                break
            if (m-n)%2 and gcd(m,n)==1:
                rows.update([(m*m-n*n, b), (2*m*n, b)])
    rows = sorted(rows, key=lambda t:(t[1],t[0]))
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        parts = pool.map(check, [rows[j::jobs] for j in range(jobs)])
        results = sorted((r for part in parts for r in part), key=lambda t:(t[1],t[0]))
    assert [r[:2] for r in results] == rows
    assert len(rows) > 0
    counts = Counter(sum((1<<i) for i in range(3) if r[3+2*i]==0) for r in results)
    with Path(target).open("w") as handle:
        handle.write("A B E1low E1high E2low E2high E3low E3high\n")
        for row in results:
            print(*row,file=handle)
    print("primitive row hypotenuse bound",limit,"count",len(rows),"rank-zero masks",sorted(counts.items()))
    print("excluded",len(rows)-counts[0],"survived",counts[0],"three proved positive",
          sum(min(r[2],r[4],r[6])>0 for r in results))
    print("first simultaneous positives", [r for r in results if min(r[2],r[4],r[6])>0][:3])
    print("controls",check([(3,5),(4,5),(360,481),(336,3145),(73920,157441)]))


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
