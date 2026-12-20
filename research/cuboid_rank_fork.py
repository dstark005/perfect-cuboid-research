"""Square denominator branch when the two lower first ranks are one.

The parameters r>s>0 of opposite parity, gcd 1, give a primitive
Pythagorean hypotenuse t=r^2+s^2. Square the parametrization once
more to obtain the row A/B with B=t^2. No body scale is scanned.
"""
from math import gcd,isqrt
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from subprocess import run
from time import monotonic
import sys


def spf_table(n):
    a=list(range(n+1))
    for p in range(2,isqrt(n)+1):
        if a[p]==p:
            for j in range(p*p,n+1,p):
                if a[j]==j:a[j]=p
    return a


def primes(n,spf):
    while n>1:
        p=spf[n]
        yield p
        while n%p==0:n//=p


def qr(a,p):
    return pow(a,(p-1)//2,p)==1


def possible(A,ps,tests):
    # An odd prime factor of A can occur with odd exponent in at most
    # one of the two coprime lower edges. Project to the tests over F_p.
    def image(a):
        return sum((not qr(a,p))<<k for k,p in enumerate(tests))
    target=image(2)
    basis=[image(p) for p in ps]
    n=len(ps)
    bits=[0]*(1<<n)
    part=[1]*(1<<n)
    for i in range(1,1<<n):
        j=i&-i
        bits[i]=bits[i-j]^basis[j.bit_length()-1]
        part[i]=part[i-j]*ps[j.bit_length()-1]
    # q|o or q|l with exponent exceeding v_q(A) exists on each edge.
    # In particular q must have the same parity of exponent as in A.
    odd=0
    for j,p in enumerate(ps):
        t=A
        while t%p==0:
            t//=p
            odd^=1<<j
    mask=(1<<n)-1
    v=(A&-A).bit_length()-1
    for j in range(2,v-1):
        a2=1<<(j%2)
        for m in range(mask+1):
            if bits[m]!=target:continue
            O=part[m]
            w=mask^m
            while True:
                if bits[w]==(target if j%2 else 0):
                    free=mask^m^w
                    u=(m&odd)|(free&(mask^odd))
                    t=(w&odd)|(free&(mask^odd))
                    if u and t and (u|t).bit_count()>=2:
                        L=a2*part[w]
                        # At q=1 mod 4, the signs of the two Pythagorean
                        # parameters disappear in the Legendre symbol.
                        if all(p%4!=1 or ((O%p or qr(2*L,p)) and (L%p or qr(O,p))) for p in ps):
                            return True
                if w==0:break
                w=(w-1)&(mask^m)
        if j==3:break  # only the parity of j enters these tests
    return False


def submasks(mask):
    w=mask
    while True:
        yield w
        if not w:return
        w=(w-1)&mask


def local(A,ps,tests):
    # M odd, N even, P=M+N, Q=M-N signed. Bits indicate odd valuations.
    n=len(ps)
    mask=(1<<n)-1
    part=[1]*(1<<n)
    for w in range(1,mask+1):
        bit=w&-w
        part[w]=part[w^bit]*ps[bit.bit_length()-1]
    odd=0
    for k,p in enumerate(ps):
        t=A
        while t%p==0:
            t//=p
            odd^=1<<k
    probes=list(ps)+list(tests)
    def image(a):
        return sum((not qr(a,p))<<k for k,p in enumerate(probes))
    sign=image(-1)
    two=image(2)
    basis=[image(p) for p in ps]
    chars=[0]*(1<<n)
    for w in range(1,mask+1):
        bit=w&-w
        chars[w]=chars[w^bit]^basis[bit.bit_length()-1]
    required=two>>n
    # At a split prime of F*B, r=N/M has square -1.
    pinned=target=0
    for k,p in enumerate(tests,n):
        if p%8==1:
            v=2
            while qr(v,p):v+=1
            i=pow(v,(p-1)//4,p)
            assert i*i%p==p-1
            pinned|=1<<k
            target|=int(not qr(1+i,p))<<k
    small=[]
    for p in (3,5,7,11,13,17,19,23,29,31,37,41):
        if A%p==0:continue
        allowed={(qr(t,p),qr(1+t,p),qr(1-t,p)) for t in range(2,p-1)}
        if len(allowed)<8:small.append((p,allowed))
    J=(A&-A).bit_length()-1
    for j in range(2,min(J-1,6)):
        b=1<<(j-1)
        for o in range(mask+1):
            if chars[o]>>n!=required:continue
            for l in submasks(mask^o):
                if chars[l]>>n!=(required if j%2 else 0):continue
                free=mask^o^l
                surplus=free&(mask^odd)
                if not ((o&odd)|surplus and (l&odd)|surplus):continue
                if (((o|l)&odd)|surplus).bit_count()<2:continue
                for m in submasks(l):
                    w=l^m
                    M,N=part[m],b*part[w]
                    cm,cn=chars[m],chars[w]^(two if (j-1)%2 else 0)
                    for p0 in submasks(o):
                        q=o^p0
                        P=part[p0]
                        if (M+N-P)%8:continue
                        cp=chars[p0]
                        if (cp^cm^target)&pinned:continue
                        if ((cp^cn)&m or (cp^cm)&w or (cm^cn^sign)&p0
                                or (cm^cn)&q or (cp^cm^two)&q):continue
                        for sg in (1,-1):
                            Q=sg*part[q]
                            if (M-N-Q)%8:continue
                            cq=chars[q]^(sign if sg<0 else 0)
                            if (cq^cn^sign)&m or (cq^cm)&w or (cq^cm^two)&p0:continue
                            if any((qr(M*N,p),qr(M*P,p),qr(M*Q,p)) not in allowed for p,allowed in small):continue
                            yield M,N,P,Q,j


def enumerate_rows(limit):
    spf=spf_table(2*limit+2)
    counts=Counter()
    for r in range(2,isqrt(limit)+1):
        for s in range(1+(r&1),r,2):
            t=r*r+s*s
            if t>limit:break
            if gcd(r,s)>1:continue
            counts["even square-denominator rows"]+=1
            m,n=r*r-s*s,2*r*s
            a,b=2*m*n,t*t
            if a%16:continue
            counts["A divisible by 16"]+=1
            # F=|m-n|(m+n). The factors are coprime and odd.
            fp=tuple(primes(abs(m-n),spf))+tuple(primes(m+n,spf))
            if any(p%4!=1 for p in fp):continue
            assert all(p%8==1 for p in fp)
            counts["F split"]+=1
            ps=sorted(set(p for v in (r,s,r-s,r+s) for p in primes(v,spf) if p!=2))
            if len(ps)<2:continue
            counts["two odd primes in A"]+=1
            if not possible(a,ps,fp+tuple(primes(t,spf))):continue
            counts["class test"]+=1
            if next(local(a,ps,fp+tuple(primes(t,spf))),None) is None:continue
            counts["four parameter classes"]+=1
            yield a,b
    print("structural counts",dict(counts),flush=True)


GP=r"""
default(parisizemax,536870912);
default(parisize,33554432);
test(A,B)={
  my(x=A^2,d=B^2,E=ellinit([0,d-x,0,-x*d,0]),r,s=[-1,-1],t=[-1,-1]);
  setrand(1000000*B+4*A+1);
  r=ellrank(E,0,[[A*B,A*B*sqrtint(d-x)]]);
  if(r[2]>=3,s=ellrank(ellminimalmodel(ellinit([0,d+x,0,x*d,0]))));
  if(s[2]>=2,t=ellrank(ellminimalmodel(ellinit([0,d^2+x^2,0,x^2*d^2,0]))));
  print(A," ",B," ",r[1]," ",r[2]," ",s[1]," ",s[2]," ",t[1]," ",t[2])
};
"""


def rank(rows):
    code=GP+"".join(f"test({a},{b});\n" for a,b in rows)
    res=run(["gp","-fq"],input=code,text=True,capture_output=True,check=True)
    if any("Warning: new stack size" not in s and "Warning: new maximum stack size" not in s
           for s in res.stderr.splitlines() if s.strip()):
        raise RuntimeError(res.stderr[:1200])
    out=[tuple(map(int,s.split())) for s in res.stdout.splitlines() if s.strip()]
    assert [v[:2] for v in out]==rows and all(len(v)==8 and 0<=v[2]<=v[3] and v[3]>=1 for v in out)
    return out


def main(limit,jobs):
    t=monotonic()
    rows=sorted(enumerate_rows(limit),key=lambda x:(x[1],x[0]))
    assert len(rows)==len(set(rows))
    print("B upper",limit**2,"structural seconds",round(monotonic()-t,3),flush=True)
    if jobs==0:return
    known={tuple(map(int,line.split()[:2])):tuple(map(int,line.split()[2:])) for line in
           Path("cuboid_twin_ranks_100000.txt").read_text().splitlines()[1:]}
    new=[r for r in rows if r[1]>100000]
    print("prior coverage",len(rows)-len(new),"new rows",len(new),flush=True)
    # Rows absent in the previous survivor table failed one of its E2,E3 bounds.
    assert all(r not in known or known[r][1]<3 for r in rows if r[1]<=100000)
    out=[]
    path=Path(f"cuboid_rank_fork_{limit}.txt")
    with path.open("w") as f, ThreadPoolExecutor(max_workers=jobs) as pool:
        print("A B E1low E1high E2low E2high E3low E3high",file=f)
        for batch in pool.map(rank,[new[i:i+8] for i in range(0,len(new),8)]):
            out.extend(batch)
            for v in batch:print(*v,file=f)
            f.flush()
    print("upper rank >=3",sum(r[3]>=3 for r in out),"then >=2",sum(r[5]>=2 for r in out))
    live=[r for r in out if r[7]>=1]
    print("unresolved",len(live),"first",live[:4],"total seconds",round(monotonic()-t,3))


if __name__=="__main__":
    main(int(sys.argv[1]),int(sys.argv[2]))
