"""Independent final check with projective pairs, for the sparse common-e output.
Use in research/ with Python and SymPy. Checks the two-bit coding by a truth
table, not by rerunning the linear solver. No rank or upper height inputs.
"""
from pathlib import Path
from itertools import product
from math import gcd,isqrt
from fractions import Fraction
from collections import Counter
from sympy import primerange
from cuboid_cosine_counts import labels
from cuboid_cosine_exception import perms,scales,codes
from cuboid_cosine_sieve import chi,sf,factors


def bit(x,p):
    v=chi(x,p)
    assert v in (-1,1)
    return int(v<0)


def project(x):
    return (x^(x>>1))%2+2*((x^(x>>2))%2)


def truth():
    # For each fixed product sign the two sign bits must be equivalent
    # to the three surviving entries on a given projective line.
    comparisons=0
    for p in (3,5,7,17):  # four possible pairs of signs of -1 and 2
        neg,two=bit(-1,p),bit(2,p)
        for parity in (0,1):
            columns=[]
            for j,(s,t) in enumerate(((0,1),(1,0),(-1,1),(1,1))):
                fields=(s,t,s+t,s-t)
                a=(8*neg,0,neg+8*(neg^two),4*two)[j]
                a^=(a.bit_count()%2^parity)<<j
                columns.append(project(a))
                for c in range(16):
                    if c.bit_count()%2!=parity:continue
                    ok=any(all(i==j or bit(r*x,p)==(c>>i)&1
                               for i,x in enumerate(fields)) for r in range(1,p))
                    assert ok==(project(c)==project(a))
                    comparisons+=1
            assert columns[0]^columns[1]^columns[2]^columns[3]==0
    print('local affine truth table',comparisons,'comparisons')


def edge(A,B,m):
    assert 0<A<B and gcd(A,B)==1 and m>2 and A*B%m==0 and sf(m)==m
    assert sf(A*B)!=m and isqrt(B*B-A*A)**2==B*B-A*A
    M=A*A+B*B
    for x,what in ((M,'sum'),(B*B-A*A,'difference')):
        for p,_ in factors(x):
            if p%4==1 and chi(m,p)<0:return what,p
    # First use the very same raw projective test at all small odd
    # primes not dividing mM. Then intersect at the actual factors of m.
    # At p|m it is enough to check just the first four entries: p divides
    # its labelled form, and the three others are nonzero of known sign.
    E=scales(M)
    live=[(v+w,E) for v,w in perms(A,B,m)]
    for p in primerange(3,3001):
        if m*M%p==0:continue
        allowed=codes(A,B,p)
        if len(allowed)==256:continue
        out=[]
        for v,es in live:
            mask=sum(bit(x,p)<<i for i,x in enumerate(v))
            keep=[e for e in es if (mask^(240*bit(e,p))) in allowed]
            if keep:out.append((v,keep))
        live=out
        if not live:return 'projective',p
    assert (A,B,m)==(55905520,88887569,763099779865)
    assert len(live)==2
    for v,es in live:
        print('before 5',v,'contents',es)
        p=5
        squares={i*i%p for i in range(p)}
        assert not any((s or t) and all(y%p in {d*r%p for r in squares}
            for y,d in zip((s,t,s+t,s-t),v[:4])) for s,t in product(range(p),repeat=2))
    return 'first block',5


def controls():
    # The designated edge has the two incident faces, not the opposite one.
    # This is enough for the pair of normalized face factors in this row.
    count=0
    for line in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        i,j,k,D=map(abs,map(int,line.split()[:4]))
        fj,fk=isqrt(i*i+k*k),isqrt(i*i+j*j)
        assert fj**2==D*D-j*j and fk**2==D*D-k*k
        M,L=Fraction(i*D,fj*fk+j*k).as_integer_ratio()
        eps=2 if i&-i>max(j&-j,k&-k) else 1
        Fj=Fraction(fj,gcd(i,k)*gcd(j,D))
        Fk=Fraction(fk,gcd(i,j)*gcd(k,D))
        assert Fj.denominator==Fk.denominator==1 and eps*(L*L+M*M)==2*Fj*Fk
        for p,_ in factors(int(Fj*Fk)):
            if p==2:continue
            assert p%4==1 and chi(M*L,p)==chi(2,p)
            count+=1
    print('normalized norm identities',98,'face prime characters',count)


def main():
    assert __debug__
    truth()
    controls()
    hs=[40000000,40500000,100000000]
    counts=[labels(h) for h in hs]
    print('independent cumulative reduced ratio counts',list(zip(hs,counts)))
    assert counts==[12732370,12891454,31830984]
    rows=lambda name:[tuple(map(int,x.split())) for x in Path(name).read_text().splitlines()]
    first=rows('cuboid_cutoff_linear_100m.txt')
    final=rows('cuboid_cutoff_replay_100m.txt')
    assert len(first)==len(set(first))==16891 and len(final)==len(set(final))==8
    assert set(final)<=set(first) and all(hs[1]<b<=hs[2] for _,b,_ in first)
    results=Counter()
    for row in final:
        what,p=edge(*row)
        results[what]+=1
        print(*row,what,p,flush=True)
    print('terminal exclusions',dict(results),'unresolved',len(final)-sum(results.values()))


if __name__=='__main__':main()
