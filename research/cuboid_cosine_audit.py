"""Control the explicit rotation identities and close the two final residue tests."""
from collections import Counter
from math import prod,gcd,isqrt
from pathlib import Path
from sympy import isprime
from cuboid_cosine_sieve import sf,factors,chi


def forms(s,t):
    return s,t,s+t,s-t


def audit():
    cnt=Counter()
    for l in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        x,y,z,D=map(int,l.split()[:4])
        y,z=abs(y),abs(z)
        for y,z in ((y,z),(z,y)):
            g,k=isqrt(D*D-y*y),isqrt(D*D-z*z)
            w=gcd(x,D)
            A,B=x//w,D//w
            m=sf(g*k+y*z)
            d=gcd(D+k,x+g)
            s,t=(D+k)//d,(x+g)//d
            S,T=A*s-B*t,B*s+A*t
            e=gcd(S,T)
            n=s*s+t*t
            assert 0<t<s and -T<S<0 and (k-D)*T==(x+g)*S
            assert (A*A+B*B)%e==0
            assert sf(prod(forms(s,t)))==sf(prod(forms(S//e,T//e)))==m
            assert sf(m*(D+k)*(x+g))==sf((D+g)*(x+k))
            assert n*(x+g)==2*w*t*T and n*(D+k)==2*w*s*T
            assert n*(D-k)==-2*w*t*S and n*(g-x)==-2*w*s*S
            assert n*gcd(D+k,x+g,D-k,g-x)==2*w*e
            assert n in (w*e,2*w*e)
            cnt['norm factor '+str(n//(w*e))]+=1
            cnt['scale > 1']+=w>1
            cnt['total']+=1
    assert cnt['total']==196
    print("explicit rotated controls",dict(cnt))


def final():
    assert not Path('cuboid_cosine_direct_1000000.txt').read_text().strip()
    rows=[tuple(map(int,l.split())) for l in Path('cuboid_cosine_direct_10000000.txt').read_text().splitlines()]
    assert len(rows)==2 and len(set(rows))==2
    for A,B,m in sorted(rows):
        p={1018680:6337,6074068:5801}[A]
        assert isprime(p) and (A*A+B*B)%p==0 and p%4==1
        assert chi(m,p)==-1
        # Exhaust all unit c and v=-1/c, regardless of whether d is a square.
        squares={i*i%p for i in range(p)}
        assert m%p not in squares
        for c in range(1,p):
            if c in squares:continue
            v=-pow(c,-1,p)%p
            assert (1+c)*(1-v)%p not in squares
        print("excluded",A,B,m,"prime",p,"power residue",pow(m,(p-1)//2,p),"nonsquare units tested",len(squares)-1)


def compare():
    old={tuple(map(int,l.split()[:2])):tuple(map(int,l.split()[2:4]))
         for l in Path("cuboid_twin_ranks_100000.txt").read_text().splitlines()[1:]}
    rows=[l.split() for l in Path('cuboid_cosine_labels.txt').read_text().splitlines()[1:]]
    base=[l for l in rows if l[7]=='1']
    assert len(base)==3568
    for key,keepers in (("flat class only",base),("pure 2 bound",[l for l in base if int(l[5])>=2]),
                        ("PARI upper",[l for l in base if int(l[6])>=2])):
        assert all(int(l[2])==sf(int(l[0])*int(l[1])) for l in keepers)
        print(key,len(keepers),"of which first lower >=3",sum(old[int(l[0]),int(l[1])][0]>=3 for l in keepers),
              "first upper counts",sorted(Counter(old[int(l[0]),int(l[1])][1] for l in keepers).items()))
    assert len(keepers)==2374


if __name__=="__main__":
    audit()
    final()
    compare()
