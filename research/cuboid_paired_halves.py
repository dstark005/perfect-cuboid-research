"""Test both halves in exact rational arithmetic using old two-face controls.

Reorient the missing face so that each tested half is defined. There is
no perfect box in the controls and no rank hypothesis is imposed here.
"""
from collections import Counter
from fractions import Fraction as Q
from math import gcd, isqrt
from pathlib import Path
from subprocess import run


def odd_square(q):
    v = q.numerator*q.denominator
    assert v>0
    v //= v & -v
    return isqrt(v)**2 == v


GP = r"""
check(x,D,u,v,a)={
  my(E=ellinit([0,x^2+D^2,0,x^2*D^2,0]));
  if(!ellisoncurve(E,[u,v]),error("curve"));
  if(ellmul(E,[u,v],2)[1]!=a^2,error("doubling"));
  foreach([[0,0],[-x^2,0],[-D^2,0]],T,
    my(w=elladd(E,[u,v],T)[1]);
    if(!issquare(abs(w/u))||!issquare((w+D^2)/(u+D^2)),error("2-torsion descent"))
  );
  print(1)
};
"""


def main():
    src = Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]
    gp = [GP]
    counts=Counter()
    for line in src:
        i,j,k,D = map(int,line.split()[:4])
        k=abs(k)
        for row,other in [(j,k),(k,j)]:
            for which in ("R","S"):
                x,y,z=(row,i,other) if which=="R" else (row,other,i)
                f=isqrt(y*y+z*z)
                assert f*f==y*y+z*z and x*x+f*f==D*D
                ux,uy,uz=gcd(D,x),gcd(D,y),gcd(D,z)
                r,s,t=gcd(x,y),gcd(x,z),gcd(y,z)
                assert gcd(x,y,z)==1
                if which=="R":
                    h=isqrt(x*x+y*y)
                    assert h*h==x*x+y*y
                    a,b,c=Q(x*z,y),Q(x*f,y),Q(h*f,y)
                    labels=x*ux*uz*r, f*ux*uz*t
                    cross=h*f+x*z
                    assert odd_square(cross*ux*uz*r*t)
                else:
                    g=isqrt(x*x+z*z)
                    assert g*g==x*x+z*z
                    a,b,c=Q(D*z,y),Q(g*f,y),Q(D*f,y)
                    labels=D*ux*uy*s, D*f*t*uy
                    cross=g*f+D*z
                    assert odd_square(cross*ux*uy*s*t)
                assert b*b==a*a+x*x and c*c==a*a+D*D
                u=(a+b)*(a+c)
                v=u*(b+c)
                assert odd_square(u*labels[0])
                assert odd_square((u+D*D)*labels[1])
                assert v*v==u*(u+x*x)*(u+D*D)
                assert (u*u-x*x*D*D)**2 == 4*v*v*a*a
                gp.append(f"check({x},{D},{u},{v},{a});")
                counts[which]+=1
                counts["scale greater than one"]+=ux>1
                counts["both bits nontrivial"]+=not odd_square(u) and not odd_square(u+D*D)
                counts["first trivial"]+=odd_square(u)
                counts["second trivial"]+=odd_square(u+D*D)
    result=run(["gp","-fq"],input="\n".join(gp)+"\n",text=True,capture_output=True,check=True)
    assert not result.stderr.strip(),result.stderr[:900]
    assert result.stdout.split()==["1"]*(len(gp)-1)
    print("two-face controls",len(src),"halves",len(gp)-1,dict(counts))
    print("exact PARI doubles",len(gp)-1,"torsion translations",3*(len(gp)-1))


if __name__=="__main__":
    main()
