"""Independent verifier for the two-low-rank square-denominator sieve.
Use signs of N/M, (M+N)/M, (M-N)/M modulo small primes before
enumerating any square-class partitions. All bounds are inclusive.
"""
from functools import lru_cache
from collections import Counter
from math import gcd,isqrt
from pathlib import Path
from time import monotonic
import sys


@lru_cache(None)
def factors(v):
    p=2
    ans=[]
    while p*p<=v:
        if v%p==0:
            ans.append(p)
            while v%p==0:v//=p
        p+=1 if p==2 else 2
    if v>1:ans.append(v)
    return tuple(ans)


primes=[q for q in range(3,251,2) if factors(q)==(q,)]


@lru_cache(None)
def table(q):
    sq=set(i*i%q for i in range(q))
    options={}
    for w in sq:  # w = (F/A)^2, A a unit
        signs=set()
        for v in range(2,q-1):
            if w==0 and (1+v*v)%q:continue
            a=(1+v*v)**2
            if (a+w*(1-v*v)**2)%q not in sq or (a+4*w*v*v)%q not in sq:continue
            # chi(t), chi((1+t)(1-t)), chi(1+t)
            signs.add((int(v not in sq),int((1-v*v)%q not in sq),int((1+v)%q not in sq)))
        options[w]=signs
    return options


def symbol(x,q):
    return int(pow(x,(q-1)//2,q)!=1)


def split_signs(q):
    # t^2 = -1.  If q=5 mod 8 the signs of 1+t and 1-t differ.
    if q%8==5:return {(1,1,0),(1,1,1)}
    a=2
    while not symbol(a,q):a+=1
    t=pow(a,(q-1)//4,q)
    assert (t*t+1)%q==0
    return {(0,0,symbol(1+t,q))}


def assign(A,ps,checks):
    n=len(ps)
    L=1<<n
    def row(v):
        return sum(symbol(v,q)<<k for k,q in enumerate(checks))
    chars=[0]*L
    vals=[1]*L
    odd=0
    for j,p in enumerate(ps):
        k=1<<j
        c=row(p)
        for w in range(k):
            chars[k+w]=chars[w]^c
            vals[k+w]=vals[w]*p
        t=A
        while t%p==0:
            t//=p
            odd^=k
    two=row(2)
    neg=row(-1)
    pinned=[0,0]
    target=[0,0]
    bad=[[0,0] for _ in range(4)]
    for k,sigs in enumerate(checks.values()):
        for j in (0,1):
            opts={s[j] for s in sigs}
            if len(opts)==1:
                pinned[j]|=1<<k
                target[j]|=opts.pop()<<k
        for r in range(4):
            for t in (0,1):
                if (r&1,r>>1,t) not in sigs:bad[r][t]|=1<<k
    js=range(2,min(6,(A&-A).bit_length()-2))
    for j in js:
        f=two if j%2==0 else 0
        low=[w for w in range(L) if not (chars[w]^f^target[0])&pinned[0]]
        for sign in (1,-1):
            g=neg if sign<0 else 0
            high=[w for w in range(L) if not (chars[w]^g^target[1])&pinned[1]]
            for a in low:
                for b in high:
                    if a&b:continue
                    c=a|b
                    free=(L-1)^(c|odd)
                    if not ((a&odd)|free and (b&odd)|free and ((c&odd)|free).bit_count()>=2):continue
                    ca,cb=chars[a]^f,chars[b]^g
                    groups=(~ca&~cb,ca&~cb,~ca&cb,ca&cb)
                    no0=no1=0
                    for r,u in enumerate(groups):
                        no0|=u&bad[r][0]
                        no1|=u&bad[r][1]
                    if no0&no1:continue
                    # The remaining bit mask corresponds to M*P.
                    z=c
                    while True:
                        if not (no0&~chars[z] or no1&chars[z]):
                            m=a&z
                            n0=a^m
                            p0=b&z
                            q0=b^p0
                            M,N,P,Q=vals[m],vals[n0]<<(j-1),vals[p0],sign*vals[q0]
                            if (M+N-P)%8==0 and (M-N-Q)%8==0:
                                if check_assigned(M,N,P,Q,ps):
                                    yield M,N,P,Q,j
                        if z==0:break
                        z=(z-1)&c


def check_assigned(M,N,P,Q,ps):
    for p in ps:
        if M%p==0 and (symbol(N*P,p) or symbol(-N*Q,p)):return False
        if N%p==0 and (symbol(M*P,p) or symbol(M*Q,p)):return False
        if P%p==0 and (symbol(-M*N,p) or symbol(2*M*Q,p)):return False
        if Q%p==0 and (symbol(M*N,p) or symbol(2*M*P,p)):return False
    return True


def main(limit):
    start=monotonic()
    stats=Counter()
    live=[]
    # Both factors of F have all primes 1 mod 8. The odd parameter
    # m=r^2-s^2 exceeds n=2rs, since otherwise F=7 mod 8.
    # n is divisible by 8, m=1 mod 8. Hence r is odd and 4 divides s.
    for s in range(4,isqrt(limit//2)+1,4):
        for r in range((s+isqrt(2*s*s)+1)|1,isqrt(limit-s*s)+1,2):
            if r*r-s*s<=2*r*s or gcd(r,s)>1:continue
            A=4*r*s*(r-s)*(r+s)
            if any(A%q for q in [3,7,11,19]):continue
            t=r*r+s*s
            m=r*r-s*s
            n=2*r*s
            F=(m-n)*(m+n)
            if F%8!=1:continue
            checks={}
            for p in primes:
                if not A%p:continue
                opts=table(p)[pow(F*pow(A,-1,p),2,p)]
                if not opts:break
                if len(opts)<8:checks[p]=opts
            else:
                fs=factors(m-n)+factors(m+n)
                if any(p%8!=1 for p in fs):continue
                stats["split and faces"]+=1
                for p in fs+factors(t):
                    sigs=split_signs(p)
                    checks[p]=sigs & checks.get(p,sigs)
                if not all(checks.values()):continue
                ps=sorted((set(factors(r)+factors(s)+factors(r-s)+factors(r+s)))-{2})
                for v in assign(A,ps,checks):
                    live.append((A,t*t,F,*v))
    live.sort(key=lambda x:x[1])
    with Path(f"cuboid_rank_fork_verify_{limit}.txt").open("w") as f:
        print("A B F M N P Q j",file=f)
        for v in live:print(*v,file=f)
    print("independent sign check",limit,dict(stats),"assignments",len(live),"labels",len({v[:2] for v in live}),
          "seconds",round(monotonic()-start,3),flush=True)
    print("first",live[:3])


if __name__=="__main__":main(int(sys.argv[1]))
