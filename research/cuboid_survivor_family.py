"""An explicit family passing the integer mismatch sieve, including the
moving-prime product characters. No claim of a rational box or of rank.
Run in research/ with SymPy, the archived cosine scripts and assertions.
"""
from math import prod,gcd,isqrt
from itertools import product
from sympy import primerange, isprime
from hashlib import sha256
from cuboid_cosine_exception import perms,codes
from cuboid_cutoff_pairs import local
from cuboid_cosine_sieve import chi

m=21
q=3001
pr=tuple(primerange(2,3001))
P=prod(pr)
N=632*q*64*(P//85)**4
K=85**4
L=3041*q*P
F=(1,1,2,42,-1,1,42,-2)


def label(i,j):
    n,k=N*(1+L*i),K*(1+L*j)
    assert gcd(n,k)==1 and n%q==0 and n%(q*q)!=0 and k%q
    u,v,t=84*n*k,21*n*n+85*k*k,2*(21*n*n-85*k*k)
    A,B=2*u*v,u*u+v*v
    assert gcd(u,v)==gcd(A,B)==1 and not u%2 and v%2
    assert 0<A<B and B*B-A*A==(u*u-v*v)**2
    assert 84*v*v-85*u*u==21*t*t
    assert 21*t*t+85*B==(13*v)**2
    assert 21*t*t+v*v==85*(v*v-u*u)
    # (17-5*(r^2+3)/2)^2 mod r^4+6r^2+1.
    assert (19*v*v-5*u*u)**2-4*21*t*t*v*v==25*(A*A+B*B)
    assert A%21==0 and A%q==0 and A%(q*q)!=0 and B%q
    assert (n-2066*k)%3041==0 and B%3041==0
    assert u%P**4==0 and gcd(B,P)==1 and A%P**4==0
    assert (F[:4],F[4:]) in set(perms(A,B,m))
    return A,B


def fixed(A,B):
    for p in pr:
        assert A%(p**4)==0 and B%p and local(B,p)
        # Actual p-adic nonzero representatives. This is stronger than
        # treating a zero residue as an arbitrary character.
        t=1
        s=1+42*(16 if p==2 else p*p)
        S,T=A*s-B*t,B*s+A*t
        w=(s,t,s+t,s-t,S,T,S+T,S-T)
        assert all(local(c*d,p) for c,d in zip(w,F))
        assert gcd(S,T)%p
        if p==2 or m%p==0:continue
        mask=sum((chi(x,p)==-1)<<j for j,x in enumerate(F))
        # A=0 mod p^2 and B square. Raw codes with B=1 agree.
        assert mask in codes(0,1,p)


def arithmetic():
    # Independent direct scan of the polynomial implications mod p.
    # A finite cross-check, not the universal proof.
    d={'B':0,'face':0,'M':0}
    for p in primerange(3,3001):
        if p in (3,7,13,239):continue
        for r in range(p):
            if not (r*r+1)%p:
                key='B'
            elif not (r*r-1)%p and p%4==1:
                key='face'
            elif not (r**4+6*r*r+1)%p:
                key='M'
            else:continue
            if chi(21*(84-85*r*r),p)>=0:
                assert chi(21,p)==1
                d[key]+=1
    print('moving-prime root checks through 3000',d)


if __name__=='__main__':
    assert __debug__ and isprime(q) and isprime(239) and isprime(3041)
    assert (N-2066*K)%3041==0 and ((84*2066)**2+(21*2066**2+85)**2)%3041==0
    assert gcd(N,K)==1 and 13 in pr and 239 in pr and K<N
    C=18292*(2*N*L)**4
    print('P, N, K, L bits',[x.bit_length() for x in (P,N,K,L)])
    print('C bit length',C.bit_length(),'C sha256 in big endian',sha256(C.to_bytes((C.bit_length()+7)//8,'big')).hexdigest())
    rows=set()
    for i,j in [(1,1),(1,2),(2,1),(10,12),(123,124)]:
        if gcd(1+L*i,1+L*j)>1:continue
        A,B=label(i,j)
        assert B<C*max(i,j)**4 and (A,B) not in rows
        rows.add((A,B))
        print('sample i,j',i,j,'bits A,B',A.bit_length(),B.bit_length())
        if len(rows)==1:fixed(A,B)
    print('distinct full-size samples',len(rows),'local places on first',len(pr))
    arithmetic()
    for X in (4,64,3000,10000):
        # Count bad pairs from the exact residue classes on the small index grid.
        bad={(i,i) for i in range(1,X+1)}
        for p in primerange(q+1,X+1):
            if L%p==0:continue
            offset=-pow(L,-1,p)%p
            bad.update(product(range(offset,X+1,p),repeat=2))
        print('X',X,'coprime pairs',X*X-len(bad),'safe floor',X*X//2)
        assert 2*len(bad)<=X*X
