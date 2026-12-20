"""Height-pairing controls, including shapes with a nonsquare missing edge.

For two legs x,y, body D and three integral faces f,g,h only the square
of the last leg is needed for the height estimates. Test this larger
class. This program is not a proof by a search to the body limit.
"""
from math import gcd,isqrt,log
from collections import defaultdict, Counter
from pathlib import Path
from subprocess import run
from itertools import combinations
from fractions import Fraction as Q
import sys


def cases(limit):
    circles=defaultdict(list)
    for u in range(2,isqrt(limit)+1):
        for v in range(1+(u&1),u,2):
            d=u*u+v*v
            if d>limit:break
            if gcd(u,v)!=1:continue
            for k in range(1,limit//d+1,2):
                circles[d*k].extend((k*(u*u-v*v),k*2*u*v))
    for D,legs in sorted(circles.items()):
        for a,b in combinations(legs,2):
            h=isqrt(a*a+b*b)
            if h*h!=a*a+b*b or h>=D:continue
            if isqrt(D*D-h*h)**2==D*D-h*h:
                raise ValueError(("check box",a,b,D))
            for x,y in ((a,b),(b,a)):
                if gcd(x,D)==1:yield x,y,D


def primes(n):
    p=2
    while p*p<=n:
        if n%p==0:
            yield p
            while n%p==0:n//=p
        p=3 if p==2 else p+2
    if n>1:yield n


def vp(n,p):
    a=0
    while n%p==0:
        n//=p
        a+=1
    return a


def loss(a,s,p):
    # a is the distance between the two colliding roots in valuation.
    # s is the valuation at one of them. The return value is the
    # coefficient of log(p) in the loss for the HALF-height convention.
    r=min(s,a)
    if p!=2:return Q(r,2)-Q(r*r,4*a)
    assert a>=4 and a%2==0
    total=Q(0)
    k=1
    seen={}
    while r and r not in seen:
        seen[r]=(total,k)
        if r==a:d,r=2*a,0
        else:
            d=2+2*r
            r=a if 2*r==a else min(2*r,2*a-2*r)-2
        total+=Q(d,2*4**k)
        k+=1
    if r:
        t,j=seen[r]
        total=t+(total-t)/(1-Q(1,4**(k-j)))
    assert total<=Q(min(s,a),2)
    return total


def real_part(x,D,s,t):
    # Iterated real homogeneous escape, with rescaling to avoid overflow.
    # A separate PARI computation below checks these numerical values.
    a=(x/D)**2
    s,t=s,t*D*D
    w=max(abs(s),abs(t))
    s,t=s/w,t/w
    eps=log(w)
    for j in range(1,41):
        s,t=(s*s+a*t*t)**2,4*s*t*(s-a*t)*(s+t)
        w=max(abs(s),abs(t))
        eps+=log(w)*4.0**(-j)
        s,t=s/w,t/w
    return eps/2


def predict(x,y,D):
    f,g,h=map(isqrt,(D*D-x*x,D*D-y*y,x*x+y*y))
    Z=f*f-y*y
    assert Z>0 and D*D-h*h==Z
    A=x*D
    M=x*x+D*D
    c=gcd(A,y)
    b=gcd(g,h)
    lx=sum(float(loss(2*vp(A,p),2*vp(y,p),p))*log(p) for p in primes(c))
    lg=sum(float(loss(vp(M,p),2*vp(h,p),p))*log(p) for p in primes(b))
    assert lx<=log(c)+1e-10 and lg<=log(b)-log(b)**2/log(M)+1e-10
    hf=real_part(x,D,-f*f,1)
    hy=real_part(x,D,-y*y,1)-lx-lg
    numer=[(f*g*h+sg*x*D*y)**2 for sg in (-1,1)]
    for sg,W in zip((-1,1),numer):
        assert W==y*y*Z*Z+(x*D*f+sg*y*g*h)**2
        assert W+D*D*Z*Z==(D*f*g+sg*x*y*h)**2<=D**6
    heights=[real_part(x,D,W,Z*Z)-log(gcd(W,Z*Z))/2 for W in numer]
    pair=(heights[0]-heights[1])/4
    L,T=log(D),log(D/x)
    assert hf>=L-.35 and abs(pair)<=.5*L+T/8+1e-10
    if L>=10:
        if T>=L/4:
            assert hf>=L-.005 and hy+log(c)>=41*L/128+.01
        else:
            assert hy+log(c)>=3*L/8-.18
        assert hf*(hy+log(c)-L/256)>pair**2
    return hf,hy,pair,c,b


GP=r"""
default(realprecision,55);
check(x,y,D)={
  my(f=sqrtint(D^2-x^2),g=sqrtint(D^2-y^2),h=sqrtint(x^2+y^2),Z=f^2-y^2);
  my(E=ellinit([0,D^2-x^2,0,-x^2*D^2,0]),P=[-f^2,f*x*D],Q=[-y^2,y*g*h],M);
  if(!ellisoncurve(E,P)||!ellisoncurve(E,Q),error("curve"));
  if(elladd(E,P,Q)[1]!=(f*g*h-x*D*y)^2/Z^2,error("sum"));
  if(ellsub(E,P,Q)[1]!=(f*g*h+x*D*y)^2/Z^2,error("difference"));
  M=ellheightmatrix(E,[P,Q])/2;
  print(x," ",y," ",D," ",M[1,1]," ",M[2,2]," ",M[1,2]," ",matdet(M))
};
"""


def main(limit):
    rows=list(cases(limit))
    values=[predict(*r) for r in rows]
    code=GP+"".join(f"check({x},{y},{d});\n" for x,y,d in rows)
    res=run(["gp","-fq"],input=code,text=True,capture_output=True,check=True)
    if res.stderr.strip():raise RuntimeError(res.stderr[:1200])
    gp=[line.split() for line in res.stdout.splitlines()]
    assert [tuple(map(int,r[:3])) for r in gp]==rows
    err=max(abs(float(w)-v) for l,k in zip(gp,values) for w,v in zip(l[3:6],k[:3]))
    assert err<1e-8
    print("missing-edge controls",len(rows),"max height-entry discrepancy",err)
    print("coprime y to xD",sum(v[3]==1 for v in values),"nontrivial face gcd",sum(v[4]>1 for v in values),
          "both edges even",sum(x%2==y%2==0 for x,y,D in rows))
    print("small/large t",Counter(log(D/x)>=log(D)/4 for x,y,D in rows if log(D)>=10))
    print("minimum numerical determinant for coprime y",min(float(l[6]) for l,k in zip(gp,values) if k[3]==1))
    print("conditional rank-one gcd inequality tested",sum(log(d)>=10 for x,y,d in rows))
    Path(f"cuboid_height_gap_{limit}.txt").write_text("x y D hP hQ pairing determinant\n"+res.stdout)


if __name__=="__main__":main(int(sys.argv[1]))
