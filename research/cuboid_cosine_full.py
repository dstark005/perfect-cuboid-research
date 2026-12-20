"""Exhaust all reduced Pythagorean labels without using the three old ranks."""
from collections import Counter
from math import gcd,isqrt
from time import monotonic
from pathlib import Path
from cuboid_cosine_sieve import candidates
from cuboid_cosine_halves import filter_pair
import sys


def labels(limit):
    for i in range(2,isqrt(limit)+1):
        for j in range(1+i%2,min(i-1,isqrt(limit-i*i))+1,2):
            if gcd(i,j)>1:continue
            yield i*i-j*j,i*i+j*j
            yield 2*i*j,i*i+j*j


def main(limit):
    start=monotonic()
    cnt=Counter()
    st=Counter()
    seen=set()
    with Path(f'cuboid_cosine_full_{limit}.txt').open('w') as out:
        print('A B m d roles pure2 halves',file=out)
        for A,B in labels(limit):
            if B<=100000:seen.add((A,B))
            cnt['labels']+=1
            for m,d,rs,s,flat in candidates(A,B,st):
                if flat:continue
                cnt['off flat']+=1
                status,ok=filter_pair(A,B,m,d)
                cnt[status]+=1
                if ok:print(A,B,m,d,rs,s,len(ok),file=out,flush=True)
            if cnt['labels']%50000==0:
                print(dict(cnt),round(monotonic()-start,1),flush=True)
    old={tuple(map(int,l.split()[:2])) for l in Path('cuboid_joint_ranks_100000.txt').read_text().splitlines()[1:]}
    assert seen=={k for k in old if k[1]<=limit}
    print("reconciled archived rows",len(seen),"through",limit)
    print(dict(cnt),sorted(st.items()),"seconds",round(monotonic()-start,2))


if __name__=='__main__':main(int(sys.argv[1]))
