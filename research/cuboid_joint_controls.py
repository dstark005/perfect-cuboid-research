"""Stress-test both rank implications on genuine two-face boxes.

The missing face is opposite x and never used in either rank argument.
Build controls by enumerating legs from two triples with the same hypotenuse.
"""
from collections import defaultdict,Counter
from math import gcd,isqrt
from itertools import combinations
from subprocess import run
from pathlib import Path
import sys

GP=r"""
default(parisizemax,536870912);
default(parisize,33554432);
check(x,y,z,g,h,D,which) = {
  my(C=g*h+y*z,u=gcd(x,D),A=x/u,B=D/u);
  my(E=ellinit([0,A^2+B^2,0,A^2*B^2,0]),P,Q,H,K,T,W,R,S,M);
  P=[C/u^2,C*(g+h)/u^3];Q=[-C/u^2,-C*(g-h)/u^3];
  H=elladd(E,P,Q);K=ellsub(E,P,Q);
  if(!ellisoncurve(E,P) || !ellisoncurve(E,Q),error("bad point"));
  if(H[1]!=-h^2/u^2 || K[1]!=-g^2/u^2,error("chord"));
  T=[-A^2,0];W=[-B^2,0];R=elladd(E,H,T);S=elladd(E,K,W);
  if(R[1]!=(x*z/(y*u))^2 || S[1]!=(D*z/(y*u))^2,error("shift"));
  if(which==1 && denominator(P[1])==1,error("kernel"));
  if(which==2 && (valuation(R[1],2)>=0 || valuation(S[1],2)>valuation(R[1],2)),error("depth"));
  M=ellheightmatrix(E,[P,Q]);
  if(matdet(M)<1/1000000,error("small regulator"));
  print(x," ",y," ",z," ",D," ",which," ",matdet(M))
};
"""


def cases(limit):
    # Opposite x may be irrational. The other two faces and body are integral.
    circles=defaultdict(list)
    for a in range(2,isqrt(limit)+1):
        for b in range(1,a):
            t=a*a+b*b
            if t>limit:
                break
            if t%2==0 or gcd(a,b)!=1:
                continue
            for k in range(1,limit//t+1,2):
                i,j=k*(a*a-b*b),2*a*b*k
                circles[t*k].extend([(i,j),(j,i)])
    for D,legs in sorted(circles.items()):
        for (y,g),(z,h) in combinations(legs,2):
            v=g*g-z*z
            if v<=0 or isqrt(v)**2!=v:
                continue
            x=isqrt(v)
            if gcd(x,y,z)!=1:
                continue
            if isqrt(y*y+z*z)**2==y*y+z*z:
                raise RuntimeError(f"check box {x} {y} {z} {D}")
            yy,gg,zz,hh=y,g,z,h
            if yy&-yy < zz&-zz:
                yy,gg,zz,hh=zz,hh,yy,gg
            u=gcd(x,D)
            if u>1:
                if (gg*hh+yy*zz)%(u*u)==0:
                    zz=-zz
                yield x,yy,zz,gg,hh,D,1
            # For this test take a row coprime to D and a prime of D unshared by any edge.
            r=D
            while (w:=gcd(r,x*yy*zz))>1:
                r//=w
            if u==1 and r>1 and (yy&-yy)>(x&-x)*(zz&-zz):
                yield x,yy,zz,gg,hh,D,2


def main(limit,outfile):
    L=list(cases(limit))
    assert {r[-1] for r in L}=={1,2}
    code=GP+"".join("check("+",".join(map(str,r))+");\n" for r in L)
    data=run(["gp","-fq"],input=code,text=True,capture_output=True,check=True)
    if any("Warning: new stack size" not in line and "Warning: new maximum stack size" not in line
           for line in data.stderr.splitlines() if line.strip()):
        raise ValueError(data.stderr[:1200])
    result=[line.split() for line in data.stdout.splitlines()]
    assert [tuple(map(int,v[:5])) for v in result]==[r[:3]+r[5:] for r in L]
    Path(outfile).write_text("x y signed_z D test regulator\n"+data.stdout)
    print("body limit",limit,"controls",len(L),"case counts",sorted(Counter(t[-1] for t in L).items()))
    for test in (1,2):
        subset=[r for r in result if int(r[4])==test]
        print("test",test,"first",subset[0],"min numerical determinant",min(float(r[-1]) for r in subset))


if __name__=="__main__":
    main(int(sys.argv[1]),sys.argv[2])
