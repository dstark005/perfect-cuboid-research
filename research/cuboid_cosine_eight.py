"""Link the two halves by one common integral projective scale.
No curve ranks or conditional inputs are used in this test.
"""
from collections import Counter
from math import gcd,isqrt,prod
from pathlib import Path
from sys import argv
from cuboid_cosine_halves import filter_pair,small,points,divisors_sf
from cuboid_cosine_sieve import chi,factors,sf


def den(m,a,b):
    return prod(p for p,_ in factors(m) if a%p and b%p)


def vector(m,a,b):
    t=den(m,a,b)
    return (t*a*m,t,t*b*m,t*a*b*m)


def forms(s,t):
    return s,t,s+t,s-t


def allowed_signs(A,B,m,d,a,b,p):
    """All possible Legendre symbols of gcd(As-Bt,Bs+At).
    Use an arbitrary projective representative and normalize both blocks
    together. At good primes it is sufficient to compare the nonzero forms.
    """
    t=chi(m,p)
    uclass=(chi(a,p),chi(b,p))
    vclass=(chi(-a,p),chi(m*d*b,p))
    lhs=vector(m,a,b)
    rhs=vector(m,-a,sf(m*d*b))
    pts=points(p,t)
    ok=set()
    for u,km in pts.items():
        if km!=uclass:continue
        s,w=(1,0) if u==p else (u,1)
        S,T=A*s-B*w,B*s+A*w
        v=(S*pow(T,-1,p))%p if T%p else p
        if pts.get(v)!=vclass:continue
        ll={chi(z*c,p) for z,c in zip(forms(s,w),lhs) if z%p}
        rr={chi(z*c,p) for z,c in zip(forms(S,T),rhs) if z%p}
        assert ll and rr and 0 not in ll|rr
        if len(ll)==len(rr)==1:ok.add(ll.pop()*rr.pop())
        if len(ok)==2:break
    return ok


def eight(A,B,m,d,pairs):
    M=A*A+B*B
    allowed=set(divisors_sf(M))
    pos=[(a,b) for a,b,s in pairs if s==1]
    assert pos
    live={(a,b):allowed for a,b in pos}
    for p in small:
        if m*B*M%p==0:continue
        new={}
        for (a,b),opts in live.items():
            signs=allowed_signs(A,B,m,d,a,b,p)
            remain={e for e in opts if chi(e,p) in signs}
            if remain:new[a,b]=remain
        live=new
        if not live:return p,{}
    return 0,live


def controls():
    n=0
    for l in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        x,y,z,D=map(int,l.split()[:4])
        C=isqrt(D*D-y*y)*isqrt(D*D-z*z)+y*z
        u=gcd(x,D)
        key=(x//u,D//u,sf(C),sf(D*D+C))
        stage,ok=filter_pair(*key)
        p,live=eight(*key,ok)
        assert live,(key,p)
        n+=1
    print("eight-form controls",n)


def main(limit):
    controls()
    count=Counter()
    with Path(f'cuboid_cosine_eight_{limit}.txt').open('w') as out:
        print('A B m d last_prime survivors',file=out)
        for line in Path(f'cuboid_cosine_full_{limit}.txt').read_text().splitlines()[1:]:
            key=tuple(map(int,line.split()[:4]))
            stage,ok=filter_pair(*key)
            assert ok
            p,live=eight(*key,ok)
            count['checked']+=1
            count['passed']+=bool(live)
            print(*key,p,sum(len(x) for x in live.values()),file=out)
            if live:print("survivor",key,live)
    print(dict(count))


if __name__=='__main__':main(int(argv[1]))
