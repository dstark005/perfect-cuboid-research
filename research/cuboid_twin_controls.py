"""Independent checks on prior two-face controls, without repeating their search."""
from math import gcd,isqrt
from pathlib import Path
from subprocess import run

GP=r"""
default(parisizemax,536870912);
default(parisize,33554432);
check(x,y,z,g,h,D) = {
  my(C=g*h+y*z,u=gcd(x,D),A=x/u,B=D/u);
  my(E=ellinit([0,B^2-A^2,0,-A^2*B^2,0]),P,Q,M,xx,yy,zz,p,W,r);
  P=[C/u^2,C*(y+z)/u^3];Q=[-C/u^2,-C*(y-z)/u^3];
  if(!ellisoncurve(E,P) || !ellisoncurve(E,Q),error("point"));
  if(elladd(E,P,Q)[1]!=-z^2/u^2 || ellsub(E,P,Q)[1]!=-y^2/u^2,error("chord"));
  if(u>1 && denominator(P[1])==1,error("nonintegral"));
  if(issquare(A^2+B^2),error("extra torsion"));
  for(i=1,2,
    p=if(i==1,y,z);
    xx=x*D/p;yy=x*if(i==1,g,h)/p;zz=D*if(i==1,h,g)/p;
    W=[(xx+yy)*(xx+zz)/u^2,(xx+yy)*(xx+zz)*(yy+zz)/u^3];
    if(!ellisoncurve(E,W),error("half"));
    if(ellmul(E,W,2)[1]!=xx^2/u^2,error("double")));
  M=ellheightmatrix(E,[P,Q]);
  if(matdet(M)<1/1000000,error("small regulator"));
  setrand(D*1000000+x);
  r=ellrank(E,0,[P,Q]);
  if(r[2]<2,error("rank upper"));
  print(x," ",D," ",r[1]," ",r[2]," ",matdet(M))
};
"""


def square(n):
    return isqrt(n)**2==n


def factor(x,y,D):
    return gcd(x*D,y)*(2 if x%2==0 and y%2==0 and (x&-x)>(y&-y) else 1)


def main():
    src=Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]
    code=GP
    for r in src:
        x,y,z,D,test=map(int,r.split()[:5])
        z=abs(z)
        g,h=isqrt(x*x+z*z),isqrt(x*x+y*y)
        assert g*g+y*y==D*D==h*h+z*z
        u=gcd(x,D)
        if test==1:
            if (g*h+y*z)%(u*u)==0:
                z=-z
        else:
            d=D
            while (w:=gcd(d,x*y*z))>1:
                d//=w
            assert d>1
            # A prime of d divides none of the edges. Orient C to be a unit there.
            if gcd(d,g*h+y*z)>1:
                z=-z
            while (w:=gcd(d,g*h+y*z))>1:
                d//=w
            assert d>1
        dy,dz=factor(x,y,D),factor(x,abs(z),D)
        assert square((D+g)*(x+h)*dy)
        assert square((D+h)*(x+g)*dz)
        assert square((g*h+y*z)*dy*dz)
        wx=x//(gcd(x,D)*gcd(x,y)*gcd(x,z))
        wd=D//(gcd(D,x)*gcd(D,y)*gcd(D,z))
        assert gcd(wx,wd)==1
        eps=2 if (x&-x)>max(y&-y,z&-z) else 1
        assert square(x*D*(g*h+y*z)*eps*wx*wd)
        code+=f"check({x},{y},{z},{g},{h},{D});\n"
    data=run(["gp","-fq"],input=code,text=True,capture_output=True,check=True)
    if any("Warning: new stack size" not in line and "Warning: new maximum stack size" not in line
           for line in data.stderr.splitlines() if line.strip()):
        raise ValueError(data.stderr[:1500])
    out=[t.split() for t in data.stdout.splitlines()]
    assert len(out)==len(src)
    print("first-curve opposite pairs",len(out),"half points",2*len(out),
          "minimum numerical determinant",min(float(t[4]) for t in out))
    print("upper rank >= 2",sum(int(t[3])>=2 for t in out),
          "lower rank >= 2",sum(int(t[2])>=2 for t in out))
    Path("cuboid_twin_controls_500000.txt").write_text("x D low high regulator\n"+data.stdout)


if __name__=="__main__":
    main()
