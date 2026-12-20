"""Independent audits for the companion sieve and square-product join.
Run in a folder containing companions and djoin. Python integers throughout.
"""
from fractions import Fraction
from itertools import combinations, product
from math import prod, gcd, isqrt
from subprocess import check_output


def isprime(p):
    return p>1 and all(p%i for i in range(2,isqrt(p)+1))


def square(n):
    return n>=0 and isqrt(n)**2==n


def match(cmd, counts):
    out=check_output(cmd, text=True).splitlines()
    for name,value in counts.items():
        assert f"{name} {value}" in out, (cmd,name,value,out)
    print(cmd,counts,flush=True)


def local(p):
    # Enumerate actual signed unit rows instead of picking one root per square.
    rows={(x*x%p,x*f%p) for x in range(p) for f in range(p) if (x*x+f*f)%p==1}
    yvals={}
    for x,t in rows:
        yvals.setdefault(x,[]).append(t)
    qr={w*w%p for w in range(p)}
    one=set()
    both=set()
    for (x,a),(y,b) in product(rows,repeat=2):
        for c in yvals.get((1-x-y)%p,()):
            u,v=(a+b+c)%p,(-a+b+c)%p
            if (1+4*u*u)%p in qr:
                one.add(u)
                if (1+4*v*v)%p in qr:
                    both.add((u,v))
                    both.add((u,(-v)%p))
    return one,{x for x,y in both},both


def ratio_audit(N):
    P=[7,19,11,31,23]+[p for p in range(43,420,4) if isprime(p)]
    assert len(P)==40
    tables=[local(p) for p in P]
    allowed=[True]*(N+1)
    for p in range(2,N+1):
        if p%4!=1 and isprime(p):
            for i in range(p,N+1,p):
                allowed[i]=False
    rows=[n for n in range(1,N+1) if allowed[n]]
    n=crt=single=0
    two=[]
    for a,b in combinations(rows,2):
        if (b-a)**2>=2*a*a or gcd(a,b)!=1:
            continue
        n+=1
        num,den=b**4-a**4,4*a*a*b*b
        if num%(7*19):
            continue
        crt+=1
        rr=[num*pow(den,-1,p)%p for p in P]
        if all(t in T[0] for t,T in zip(rr,tables)):
            single+=1
            if all(t in T[1] for t,T in zip(rr,tables)):
                two.append(rr)
    pairs=list(combinations(two,2))
    counts={"input ratios":n,"input pairs":n*(n-1)//2,"after 7 and 19":crt,
            "single projection":single,"pair projection":len(two),"projected pairs":len(pairs)}
    order=[23,15,13,18,17,12,20,14]+list(range(39,-1,-1))
    for j,k in enumerate(order,1):
        pairs=[(x,y) for x,y in pairs if (x[k],y[k]) in tables[k][2]]
        if j in (4,8,12):
            counts[f"after {j} joins"]=len(pairs)
    counts["after all 40 primes"]=len(pairs)
    match(["./companions",str(N)],counts)


def join_audit(ps):
    # No Gaussian integers, parity buckets or signature. Generate Euclidean
    # parameters by directly listing representations of each divisor of M^2.
    M=prod(ps)
    qs={1}
    for p in ps:
        qs|={q*p**k for q in qs for k in (1,2)}
    rows=[]
    for q in qs:
        for n in range(1,isqrt(q//2)+1):
            m=isqrt(q-n*n)
            if m*m+n*n==q and gcd(m,n)==1:
                rows.append((q,2*m*n))
    inside=passes=perfect=0
    for (q,p),(s,r) in combinations(rows,2):
        if square(q*s):
            inside+=1
            if M%isqrt(q*s)==0 and square(p*r):
                passes+=1
                if square(q*s-p*r):
                    perfect+=1
    match(["./djoin",*map(str,ps)],{"M":M,"labels":len(rows),"within buckets":inside,
          "square products":passes,"perfect witnesses":perfect})


def local_obstructions():
    columns=[]
    for p,E,F,D,expected in [
        (53,[48,41,-37],[616,2699,2001],1273,[515,477,1097,631]),
        (89,[72,55,46],[588,3802,6820],5163,[2538,7867,3668,4717]),
        (109,[103,79,68],[3557,382,428],4797,[5707,1235,109,1588]),
        (181,[137,119,111],[4313,20599,32748],22626,[23168,4889,32224,31363])]:
        mod=p*p
        assert isprime(p) and D%p and all(x%p for x in E+F)
        assert (sum(x*x for x in E)-D*D)%mod==0
        assert all((x*x+f*f-D*D)%mod==0 for x,f in zip(E,F))
        a,b,c=(x*f for x,f in zip(E,F))
        R=[(D**4+4*t*t)%mod for t in (a+b+c,a+b-c,a-b+c,-a+b+c)]
        assert R==expected
        bad=[i for i,r in enumerate(R) if r%p==0]
        assert len(bad)==1 and all(R)
        if p in (89,181):
            assert all(pow(r,(p-1)//2,p)==p-1 for r in R if r%p)
        columns.append(bad[0])
        print("p",p,"radicands mod p^2",R,"odd valuation at index",bad[0])
    assert sorted(columns)==list(range(4))
    K=prod(p for p in range(2,420) if isprime(p))**3
    ratios=[]
    for j in (5,7):
        a,b=1+(j*K)**2,1+((j-1)*K)**2
        assert (a-b)**2<2*b*b and gcd(a,b)==1
        t=Fraction(a**4-b**4,4*a*a*b*b)
        assert 1+4*t*t==Fraction(a**4+b**4,2*a*a*b*b)**2
        ratios.append(t)
    A,B=ratios[0]-ratios[1],sum(ratios)
    assert 0<A<Fraction(1,4) and 0<B<1
    for p in range(2,420):
        if not isprime(p):
            continue
        def val(n):
            assert n
            v=0
            while n%p==0:
                n//=p
                v+=1
            return v
        assert val(A.numerator)-val(A.denominator)==6+val(4)
        assert val(B.numerator)-val(B.denominator)==6+val(22)
    t,u=(r.numerator*pow(r.denominator,-1,487)%487 for r in ratios)
    L=[(1+i*t+j*u)%487 for i,j in product((1,-1),repeat=2)]
    assert isprime(487) and all(pow(x,243,487)==486 for x in L)
    print("Lift test through 419, numerator digits",len(str(a)),"mod 487",t,u,L)


if __name__=="__main__":
    local_obstructions()
    join_audit([5,13,17,29])
    join_audit([5,5,13,17])
    join_audit([5,13,17,29,37])
    ratio_audit(10000)
    ratio_audit(35000)
