"""Generate or replay one vector on a varying two-variable graph.
The verified object is one vector. A reduced basis is never needed
for the implication in CuboidLengthLattice.lean.
"""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
from time import monotonic

import cuboid_length_lattice as ll
from sage.all import ZZ, vector


def exact(C,Q,A):
    n=C.nrows()
    assert len(A)==n
    b=max(map(abs,A))
    assert 0<b**4<=2**n*Q**(2*(n+1))
    assert all(c%(Q**(n-j))==0 for j,c in enumerate(A*C))
    print('exact vector, dimension',n,'active entries',sum(bool(z) for z in A),
          'bits',b.nbits(),'fourth-power margin bits',
          ((2**n*Q**(2*(n+1)))//b**4).nbits()-1,flush=True)


def generate(C,Q,binary):
    start=monotonic()
    B,idx,perm=ll.congruences(C,Q,triangular=True)
    n=B.nrows()
    T=B.matrix_from_columns(perm)
    for i in range(n):
        for j in range(i-1,-1,-1):
            w=(T[i,j]+T[j,j]//2)//T[j,j]
            if w:
                T.add_multiple_of_row(i,j,-w)
    raw='['+'\n'.join('['+' '.join(map(str,row))+']' for row in T)+']\n'
    print('index bits',idx.nbits(),'triangular basis seconds',
          round(monotonic()-start,3),'serialized bytes',len(raw),flush=True)
    start=monotonic()
    proc=subprocess.run([binary,'-v','-alpha','0.18'],input=raw,text=True,
                        stdout=subprocess.PIPE,check=True,timeout=300)
    print('reduction seconds',round(monotonic()-start,3),flush=True)
    nums=[ZZ(x) for x in re.findall(r'-?[0-9]+',proc.stdout)]
    assert len(nums)==n*n
    row=min([nums[i:i+n] for i in range(0,n*n,n) if any(nums[i:i+n])],
            key=lambda r:max(map(abs,r)))
    return vector(ZZ,[row[perm.index(i)] for i in range(n)])


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('h',type=int,choices=(3,5,6,7,8))
    ap.add_argument('--binary',help='Generate with a local flatter executable. Default is proof replay.')
    opt=ap.parse_args()
    dest=Path(__file__).with_name('cuboid_dense_h%d.txt'%opt.h)
    answer=[]
    def choose(C,Q,method):
        if opt.binary:
            A=generate(C,Q,opt.binary)
        else:
            A=vector(ZZ,[ZZ(s) for s in dest.read_text().split()])
        exact(C,Q,A)
        # Negative control. The first column of the basis of functions is 1.
        broken=A*C+C.row(0)
        assert broken[0]%Q**len(A)
        answer.append(A)
        return A
    ll.relation=choose
    sol,cols=ll.full(opt.h,23,2,tangent=False)
    assert sol==answer[0] and cols[0]==(0,0,0)
    if opt.binary:
        dest.write_bytes(('\n'.join(map(str,sol))+'\n').encode('ascii'))
    print(dest.name,'bytes',dest.stat().st_size,'SHA256',hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__=='__main__':
    main()
