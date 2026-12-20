import cuboid_length_lattice as c
from sage.all import pari,matrix,ZZ
def run(B,perm,Q):
    print('PARI reduction',flush=True)
    U=matrix(ZZ,pari(B.transpose()).qflll(1)).transpose()
    return U*B
c.balanced=run
c.full(5,23,2)
