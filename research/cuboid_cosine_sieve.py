"""Necessary tests on the two complementary cosines of each reduced row.
Use the archived tables. Run in their directory with Python 3 and SymPy.
The optional --pari flag computes rank bounds ONLY on new auxiliary curves.
"""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from itertools import combinations, product
from math import gcd, isqrt, prod
from pathlib import Path
from subprocess import run
import sys
from time import monotonic
from sympy import factorint, primerange
from cuboid_twin_join import check, divisors, square
from cuboid_rank_fork_join import project


@cache
def factors(n):
    assert n > 0
    return tuple(sorted((int(p),int(e)) for p,e in factorint(n).items()))


def sf(n):
    return prod(p for p,e in factors(n) if e%2)


def chi(x,p):
    t=pow(x,(p-1)//2,p)
    return -1 if t==p-1 else t


def val2(x):
    return (x & -x).bit_length()-1


@cache
def monsky(m):
    """Pure 2-Selmer dimension, the nullity of (2.3) in Kyushu J Math 78:119."""
    assert m==sf(m)
    primes=[p for p,e in factors(m) if p!=2]
    k=len(primes)
    A=[]
    for i,p in enumerate(primes):
        a=sum(1<<j for j,q in enumerate(primes) if q!=p and chi(q,p)<0)
        A.append(a|((a.bit_count()%2)<<i))
    basis={}
    for i,p in enumerate(primes):
        d2=(chi(2,p)<0)<<i
        dm=(chi(-1,p)<0)<<i
        top=d2|((A[i]^d2)<<k)
        if m%2:
            bot=(A[i]^dm^d2)|(d2<<k)
        else:
            at=sum(((a>>i)&1)<<j for j,a in enumerate(A))
            bot=(at^d2)|(dm<<k)
        for row in (top,bot):
            while row:
                j=row.bit_length()-1
                if j not in basis:
                    basis[j]=row
                    break
                row^=basis[j]
    return 2*k-len(basis)


@cache
def residues(p):
    """Allowed (m|p),(d|p) for each nonzero product c*v mod p.
    Include poles and allow zeros at both signs of 1.
    """
    groups=defaultdict(list)
    allowed=defaultdict(set)
    for c in range(1,p):
        for t in (-1,1):
            if chi(1+c,p) in (0,t) and chi(1-c,p) in (0,t):
                groups[chi(c,p),t].append(c)
    for key,values in groups.items():
        for c in values:
            for v in values:
                allowed[c*v%p].add(key)
    if p%4==1:
        for i in range(1,p):
            allowed[i].add((1,1))
    return allowed


small=tuple(int(p) for p in primerange(3,241))


def roles(A,m,d):
    j=val2(A)
    if not j:
        return 'o' if m%8 in (1,7) else ''
    res=''
    if j>=2 and val2(m)==j%2 and d%8==(5 if j==2 else 1):
        res+='l'
    if d%8==1 and any(e%2==val2(m) for e in range(3,j)):
        res+='h'
    return res


def local(A,B,m,d):
    if any(p>2 and chi(d,p)!=1 for p,e in factors(A)):
        return 1
    if any(chi(gcd(m,A)*(2 if A%2 else 1),p)!=1 for p,e in factors(B)):
        return 2
    for n in (B*B-A*A,B*B+A*A):
        for p,e in factors(n):
            if p==2:continue
            if p%4==1:
                if chi(m,p)!=1:return 3
            elif chi(2*d,p)!=1:return 3
    for p in small:
        if A*B%p and (chi(m,p),chi(d,p)) not in residues(p)[pow(A*pow(B,-1,p),2,p)]:
            return 4
    return 5


def candidates(A,B,cnt):
    assert B%2 and gcd(A,B)==1 and square(B*B-A*A)
    flat=sf(A*B)
    found=False
    opts=[1]
    for p,e in factors(A*B):
        opts+=[p*m for m in opts]
    for m in sorted(opts):
        if m<=2:continue
        d=gcd(m,B)*(1+A%2)
        rs=roles(A,m,d)
        stage=local(A,B,m,d) if rs else 0
        cnt[stage]+=1
        if m==flat:
            # The diagonal coincidence c=v=A/B passes independently of a box.
            assert stage==5 and ('o' in rs or 'l' in rs) and monsky(m)>=1,(A,B,m,d,rs,stage)
            found=True
        if stage==5:
            yield (m,d,rs,monsky(m),m==flat)
    assert found


def controls():
    cnt=Counter()
    data=set()
    for l in Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]:
        x,y,z,D=map(int,l.split()[:4])
        z=abs(z)
        g,k=isqrt(D**2-y**2),isqrt(D**2-z**2)
        assert g*g+y*y==k*k+z*z==x*x+y*y+z*z==D*D
        C,V=g*k+y*z,g*k-y*z
        assert C*V==x*x*D*D and C<D*D
        u=gcd(x,D)
        A,B=x//u,D//u
        m,d=sf(C),sf(D*D+C)
        assert m>2 and m==sf(V) and A*B%m==0 and d==(1+A%2)*gcd(m,B)
        assert all(sf(D*D+t)==d for t in (C,-C,V,-V))
        assert local(A,B,m,d)==5,(x,y,z,D,m,d)
        cnt["tested"]+=1
        if x%2==0 or min(val2(y),val2(z))>=2:
            assert roles(A,m,d),(A,B,m,d)
            cnt["dyadic"]+=1
        req=1+int(u>1 and (d!=1 or val2(C)==val2(V)>0))
        assert monsky(m)>=req
        if req==2:cnt["rank two required"]+=1
        data.add((m,req))
    print("nonflat controls missing opposite face",dict(cnt))
    return data


def pari_batch(batch):
    code='default(parisizemax,536870912);\ndefault(parisize,33554432);\n'
    code+='test(m)={my(r);setrand(m);r=ellrank(ellinit([-m^2,0]));print(m," ",r[1]," ",r[2]," ",r[3])};\n'
    code+=''.join(f'test({m});\n' for m in batch)
    res=run(["gp","-fq"],input=code,capture_output=True,text=True,check=True)
    assert all("Warning: new" in l for l in res.stderr.splitlines() if l.strip()),res.stderr[:800]
    out=[tuple(map(int,l.split())) for l in res.stdout.splitlines()]
    assert [r[0] for r in out]==batch
    for m,low,high,sha in out:
        assert 0<=low<=high and high+sha==monsky(m),(m,low,high,sha,monsky(m))
    return out


def pari(ms,calc):
    path=Path("cuboid_cosine_ranks.txt")
    if calc:
        with ThreadPoolExecutor(max_workers=24) as pool:
            out=[r for batch in pool.map(pari_batch,[ms[i:i+20] for i in range(0,len(ms),20)]) for r in batch]
        with path.open('w') as f:
            print("m lower upper cassels",file=f)
            for r in out:print(*r,file=f)
    if not path.exists():return {}
    rows=[tuple(map(int,l.split())) for l in path.read_text().splitlines()[1:]]
    assert [r[0] for r in rows]==ms and all(0<=l<=h and h+s==monsky(m) for m,l,h,s in rows)
    return {m:h for m,l,h,s in rows}


def admissible(row,cap):
    m,d,roles,s,flat=row
    if cap>=2:return roles
    if cap==1 and not flat and d==1 and 'h' in roles:return 'h'
    return ''


def join(by,live):
    cnt=Counter()
    for i,j in combinations(sorted(by),2):
        r=gcd(i,j)
        a,b=j//r,i//r
        if b==1 or r==1:continue
        D=i*a
        for c in divisors(r):
            if c<=1 or c>=b or gcd(c,a*b)!=1 or D//c not in by:continue
            for (X,U),(Y,V),(Z,W) in product(by[i],by[j],by[D//c]):
                legs,caps=(a*X,b*Y,c*Z),(U,V,W)
                if check(legs,D,(a,b,c),caps)!=7:continue
                if any(caps[q]<3 and project((*legs,D),q,3) for q in range(3)):continue
                cnt['prior']+=1
                labels=((X,i),(Y,j),(Z,D//c))
                if any(cap<3 and gcd(u,num*den)>1 for u,(num,den),cap in zip((a,b,c),labels,caps)):continue
                cnt['after linked']+=1
                if not all(live[label] for label in labels):continue
                cnt["labels"]+=1
                if not all(sf(gcd(x*D,y)*gcd(x*D,z)*(2 if role=='h' else 1)) in live[label]
                           and role in live[label][sf(gcd(x*D,y)*gcd(x*D,z)*(2 if role=='h' else 1))]
                           for idx,label in enumerate(labels)
                           for x,y,z in [legs[idx:]+legs[:idx]]
                           for role in ['o' if x%2 else 'h' if val2(x)>max(val2(y),val2(z)) else 'l']):continue
                cnt["exact classes"]+=1
    assert cnt['prior']==38
    print("prior three-nonunit join",[(k,cnt[k]) for k in ('prior','after linked','labels','exact classes')])


def main():
    start=monotonic()
    ctrl=controls()
    by=defaultdict(list)
    orig={}
    cnt=Counter()
    for line in Path('cuboid_twin_ranks_100000.txt').read_text().splitlines()[1:]:
        A,B,lo,hi,_,v,_,w=map(int,line.split())
        if min(hi,v)>=2 and w>=1:
            by[B].append((A,hi))
            orig[A,B]=(lo,hi)
    assert len(orig)==3568
    table={key:list(candidates(*key,cnt)) for key in orig}
    print("rejected by dyadic / A / B / special / small / kept", sorted(cnt.items()))
    ms=sorted({r[0] for rows in table.values() for r in rows}|{m for m,req in ctrl})
    print("classes",sum(map(len,table.values())),"distinct m including controls",len(ms),
          "local seconds",round(monotonic()-start,3),flush=True)
    caps=pari(ms,'--pari' in sys.argv)
    if caps:assert all(caps[m]>=req for m,req in ctrl)
    for test in ('local','monsky','pari'):
        if test=='pari' and not caps:continue
        live={}
        for key,rows in table.items():
            live[key]={}
            for row in rows:
                m,d,rs,s,flat=row
                cap={'local':9,'monsky':s,'pari':caps.get(m,s)}[test]
                if rs2:=admissible(row,cap):live[key][m]=rs2
        for limit in (10000,100000):
            keys=[k for k in orig if k[1]<=limit]
            kept=[k for k in keys if live[k]]
            off=[k for k in keys if any(m!=sf(prod(k)) for m in live[k])]
            odd=[k for k in off if any(sf(m*sf(prod(k)))>2 for m in live[k])]
            print(test,limit,"prior",len(keys),"survive",len(kept),"off-flat",len(off),"odd difference",len(odd),
                  "classes",sum(len(live[k]) for k in keys),"by role",[(r,sum(any(r in rs for rs in live[k].values()) for k in keys)) for r in "olh"])
        print("by old E1 upper",sorted(Counter(hi for lo,hi in orig.values()).items()),
              "kept",sorted(Counter(orig[k][1] for k in kept).items()))
        print("old E1 lower >=3 prior",sum(lo>=3 for lo,hi in orig.values()),"kept",sum(orig[k][0]>=3 for k in kept))
        join(by,live)
    if caps:
        with Path('cuboid_cosine_labels.txt').open('w') as f:
            print('A B m d roles pure2 upper flat surviving_roles',file=f)
            for (A,B),rows in table.items():
                for m,d,rs,s,flat in rows:print(A,B,m,d,rs,s,caps[m],int(flat),live[A,B].get(m,'-'),file=f)
    print("total seconds",round(monotonic()-start,3))


if __name__=="__main__":main()
