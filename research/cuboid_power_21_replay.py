"""Independent PARI + GMP check, using a disjoint set of primes.
Bit j-1 represents the smaller index j. This verifier makes no C++ calls.
"""
from cypari2 import Pari
from gmpy2 import mpz,bit_scan1
from sympy import primerange
from sys import argv

def main(N):
    assert __debug__
    gp=Pari()
    tables=[]
    for p in primerange(1301,5000):
        F=gp.ellinit([0,0,0,-441,0],p)
        G=[-3,36]
        T=F.ellmul(G,2)
        q=int(F.ellorder(T))
        if q<41 or q>260:continue
        # Every multiple computed independently by PARI. At infinity
        # c=0. A pole of c is retained, never used to reject.
        val=[]
        for j in range(q):
            pt=F.ellmul(T,j)
            if j==0:
                assert len(pt)==1
                val.append(0)
            else:
                x=int(pt[0])
                val.append(21*pow(x,-1,p)%p if x else None)
        assert val[1:]==val[:0:-1]
        squares={i*i%p for i in range(p)}
        def allowed(x,y):
            return x is None or y is None or (1-x*y)%p in squares
        copies=(N+q-1)//q
        repeats=((mpz(1)<<(q*copies))-1)//((mpz(1)<<q)-1)
        masks={}
        for x in set(val):
            bits=sum(1<<j for j in range(q) if allowed(x,val[(j+1)%q]))
            masks[x]=repeats*bits
        tables.append(tuple(masks[x] for x in val))
        print('p period',p,q)
        if len(tables)==36:break
    assert len(tables)==36
    survivors=0
    rejected=0
    for n in range(2,N+1):
        bits=(mpz(1)<<(n-1))-1
        for mask in tables:
            bits&=mask[n%len(mask)]
            if not bits:break
        while bits:
            i=bit_scan1(bits)
            j=int(i)+1
            assert 1<=j<n
            # Recompute the few outstanding pairs directly at further
            # disjoint primes. No masks or order periodicity in this step.
            for p in primerange(5003,6000):
                F=gp.ellinit([0,0,0,-441,0],p)
                U=F.ellmul([-3,36],2*j)
                V=F.ellmul([-3,36],2*n)
                if len(U)!=2 or len(V)!=2:continue
                a,b=int(U[0]),int(V[0])
                if not a*b:continue
                t=(1-441*pow(a*b,-1,p))%p
                if pow(t,(p-1)//2,p)==p-1:
                    rejected+=1
                    print('post-table rejection, j n p x1 x2 residue',j,n,p,a,b,t)
                    break
            else:survivors+=1
            bits&=bits-1
    print('independent N',N,'pairs',N*(N-1)//2,'post-table rejections',rejected,'survivors',survivors)
    assert survivors==0

if __name__=='__main__':main(int(argv[1]))
