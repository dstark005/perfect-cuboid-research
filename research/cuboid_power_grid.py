"""Exact tests for the higher powers and the separate nonlinear branch.
The determinant theorem is uniform. No cuboid search or throughput extrapolation.
"""
from fractions import Fraction as Q
from random import Random
from math import gcd, prod
from cypari2 import Pari

gp=Pari()
rng=Random(31895627)


def cols(l,k):
    return [(j,i) for j in range(l+1) for i in range(k+2*j+1)]


def arithmetic():
    beta=Q(3189,5627)
    rho=4*(1-beta)/3-beta
    t=2*beta-1
    assert rho==Q(185,16881) and t==Q(751,5627)
    assert Q(9,16)<beta<Q(248,437)
    a=cols(30,61)
    X,Y,W=[sum(fn(j,i) for j,i in a) for fn in
           (lambda j,i:j,lambda j,i:30-j,lambda j,i:i)]
    assert (len(a),X,Y,W)==(2852,47740,37820,134726)
    assert sum(min(j,i//2) for j,i in a)==Y
    assert (X+Y)*(Q(1,2)-2*t-2*rho)+2*rho*(W+Y)==4*(t+rho)*Y
    assert 2*W+2*Y-2*(X+Y)-4*Y>0
    assert 512*W>128*(X+Y)+34224+X+Y
    assert Q(1,2)-2*t+Q(260,10**6)<2*t
    assert 243*(Q(1,4)+121*rho+Q(8,10**6))<400
    assert 242*(400+Q(8,10**6))<97000
    for k in range(2,124):
        n=16000*k*10**6
        assert Q(k*(n-1),n-k)<k+Q(1,10**6)
    assert beta+Q(172000,10**10)<Q(56675,10**5)
    print("profile",len(a),X,Y,W,"slope",beta,"old minus new",Q(248,437)-beta)
    print("full exponent at ell=10^10",float(beta+Q(172000,10**10)))


def det(rows):
    n=len(rows)
    return int(gp.matrix(n,n,sum(rows,[])).matdet())


def transformed(l,k,P,C,m,x,y,t):
    js=cols(l,k)
    a={(j,i):x**j*y**(l-j)*t**i for j,i in js}
    raw=list(a.values())
    U=x*(P-t)**2+C*y
    assert U%m==0
    for v in range(l):
        for j,i in reversed(js):
            if j<=v or i<2*v+2: continue
            a[j,i]+=P**2*a[j,i-2]-2*P*a[j,i-1]+C*a[j-1,i-2]
    out=[]
    for j,i in js:
        w=min(j,i//2)
        assert a[j,i]==x**(j-w)*y**(l-j)*t**(i-2*w)*U**w
        assert a[j,i]%m**w==0
        out.append(a[j,i]//m**w)
    return raw,out


def signed():
    trials=checked=0
    for l,k in [(1,6),(2,3),(3,5),(4,2),(5,3),(30,61)]:
        n=len(cols(l,k))
        for d,e in [(4,9),(25,49),(64,81),(121,400)]:
            P=1003
            c=(1+d+e)**2
            while gcd(c,d*e)!=1: c+=1
            power=sum(min(j,i//2) for j,i in cols(l,k))
            inputs=[]
            for t in rng.sample(range(1,2000),n if l<30 else 4):
                x=rng.choice([-1,1])*rng.randint(1,300)
                z=x*(P-t)**2
                a,b=-z*pow(c,-1,d)%d,z*pow(c,-1,e)%e
                y=a+d*((b-a)*pow(d,-1,e)%e)+rng.randint(1,3)*d*e
                inputs.append((x,y,t))
            for C,m in [(c,d),(-c,e)]:
                raw,reduced=zip(*(transformed(l,k,P,C,m,*arg) for arg in inputs))
                checked+=len(inputs)*n
                if l<30:
                    A,B=det(raw),det(reduced)
                    assert A and A==B*m**power
                    assert A%(d*e)**power==0
                    trials+=1
    print("signed transformed determinants",trials,"entries",checked,
          "including 32 rows of the full 2852-column profile")


def implicit():
    # t=r^e, z=r/(1+r) satisfies z^e - t(1-z)^e=0.
    # Integer polynomials are obtained by repeated fixed-slope correction.
    count=0
    for p in [5,7,11,13]:
        for e in [2,3,4]:
            for depth in [1,2,3]:
                m=p**depth
                n=3*e
                power=n*(n-1)//2
                mod=m**power
                r0=1
                z0=pow(2,-1,p)
                deriv=e*(pow(z0,e-1,p)+pow(1-z0,e-1,p))%p
                inv=pow(deriv,-1,p)
                rows=[]
                for k in range(n):
                    r=r0+k*m
                    t=r**e
                    x,y=r,1+r
                    assert (t-1)%m==0 and (x*pow(y,-1,p)-z0)%p==0
                    z=z0
                    for _ in range(depth*power):
                        z=(z-inv*(pow(z,e,mod)-t*pow(1-z,e,mod)))%mod
                    assert (z*y-x)%mod==0
                    rows.append([t**i*x**j*y**(e-1-j) for i in range(3) for j in range(e)])
                v=det(rows)
                assert v and v%mod==0
                count+=1
    print("nonzero implicit-branch determinants",count)


def two_scales():
    count=0
    for s in (2,3,7,16,37):
        for _ in range(24):
            # Up to s local exceptions per column plus up to s subintervals.
            # Some columns are heavy and carry no individual sparsity bound.
            dense=set(rng.sample(range(s*s),s))
            C=0
            for q in range(s*s):
                chosen=set(rng.sample(range(s*s),s))
                if q in dense:
                    chosen.update(range(s*s))
                else:
                    chosen.update(j*s+rng.randrange(s) for j in range(s))
                C+=len(chosen)
            assert C<=3*s**3
            count+=1
    print("two-scale cell counts",count)


if __name__=="__main__":
    if not __debug__: raise RuntimeError("enable assertions")
    arithmetic()
    signed()
    implicit()
    two_scales()
    print("all higher-power checks passed")
