"""Independent numerical checks of the second-curve pairing inequality.
Use the previous two-face controls. None is asserted to be a perfect cuboid.
"""
from cuboid_height_gap import primes,vp,loss
from math import gcd,isqrt,log
from subprocess import run
from pathlib import Path


def height(x,D,s):
    F2=D*D-x*x
    assert s and s+x*x and s+D*D
    at0=gcd(x*D,s)
    at1=gcd(F2,s+x*x)
    corr=sum(float(loss(2*vp(x*D,p),vp(s,p),p))*log(p) for p in primes(at0))
    corr+=sum(float(loss(vp(F2,p),vp(s+x*x,p),p))*log(p) for p in primes(at1))
    t=D*D
    w=max(abs(s),t)
    s,t=s/w,t/w
    arch=log(w)
    a=(x/D)**2
    for j in range(1,41):
        s,t=(s*s-a*t*t)**2,4*s*t*(s+a*t)*(s+t)
        w=max(abs(s),abs(t))
        s,t=s/w,t/w
        arch+=log(w)*4.0**(-j)
    return arch/2-corr


GP=r"""
default(realprecision,55);
check(x,y,z,D)={
  my(g=sqrtint(x^2+z^2),k=sqrtint(x^2+y^2),C=g*k+y*z);
  my(E=ellinit([0,D^2+x^2,0,x^2*D^2,0]));
  my(P=[C,C*(g+k)],Q=[-C,-C*(g-k)]);
  my(H=elladd(E,P,Q),K=ellsub(E,P,Q),M=ellheightmatrix(E,[H,K])/2);
  if(H[1]!=-k^2||K[1]!=-g^2,error("chords"));
  print(x," ",y," ",z," ",D," ",M[1,1]," ",M[2,2]," ",M[1,2])
};
"""


def main():
    rows=[]
    vals=[]
    for line in Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]:
        x,y,z,D=map(int,line.split()[:4])
        z=abs(z)
        if x%2==0 or gcd(x,D)!=1:continue
        for y,z in [(y,z),(z,y)]:
            g,k=isqrt(x*x+z*z),isqrt(x*x+y*y)
            C=g*k+y*z
            H,K=height(x,D,-k*k),height(x,D,-g*g)
            T=height(x,D,C)-height(x,D,-C)
            a,b,L,d=log(x),log(D*D-x*x)/2,log(D),log(gcd(y,z))
            # Full-support versions do not assume a particular gcd assignment.
            def part(w,v):
                m=1
                while (p:=gcd(w,v))>1:
                    w//=p
                    m*=p
                return m
            assert H+1e-10>=(a+b-log(part(x,y)*part(D,z)))/2-d
            assert K+1e-10>=(a+b-log(part(x,z)*part(D,y)))/2-d
            assert abs(T)<=L+.35-(a+b)/2+d+1e-10
            rows.append((x,y,z,D))
            vals.append((H,K,T))
    code=GP+"".join(f"check({x},{y},{z},{D});\n" for x,y,z,D in rows)
    res=run(["gp","-fq"],input=code,text=True,capture_output=True,check=True)
    if res.stderr.strip():raise RuntimeError(res.stderr[:1200])
    data=[s.split() for s in res.stdout.splitlines()]
    assert [tuple(map(int,r[:4])) for r in data]==rows
    err=max(abs(float(a)-b) for r,v in zip(data,vals) for a,b in zip(r[4:],v))
    assert err<1e-8
    print("second-curve oriented tests",len(rows),"distinct odd rows",len(rows)//2,
          "max height-entry discrepancy",err)


if __name__=="__main__":main()
