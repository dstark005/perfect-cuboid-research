"""Sequential central-value certificates on pending projected curves.
Only use nonvanishing. An interval containing zero proves nothing.
"""
from pathlib import Path
from math import isqrt
from subprocess import run
import sys


def main(max_terms,workers):
    path=Path('cuboid_mixed_central.txt')
    records=[l.split() for l in path.read_text().splitlines()] if path.exists() else []
    done={(int(l[0]),int(l[1])):int(l[10]) for l in records}
    data=[tuple(map(int,l.split())) for l in Path('cuboid_mixed_pending.txt').read_text().splitlines()]
    for A,B,r,s,N in sorted(data,key=lambda t:t[4]):
        if (r,s) in done or any(done.get((p,q),0) for a,b,p,q,n in data if (a,b)==(A,B)):continue
        K=(isqrt(N)+1)*21//10
        if K>max_terms:continue
        print('testing',A,B,'roots',r,s,'conductor',N,'terms',K,flush=True)
        proc=run(['./mixed_lvalue',str(r),str(s),str(K),str(workers)],capture_output=True,text=True,check=True)
        l=proc.stdout.strip().split()
        assert len(l)==12 and list(map(int,l[:4]))==[r,s,N,K] and not proc.stderr,proc.stderr
        done[r,s]=int(l[10])
        with path.open('a') as f:f.write(proc.stdout)
        print("finite sum",int(l[7])/2**52,"error <=",int(l[8])/2**52+int(l[9])/2**36,
              "nonzero",l[10],"wall",l[11],flush=True)


if __name__=='__main__':main(int(sys.argv[1]),int(sys.argv[2]))
