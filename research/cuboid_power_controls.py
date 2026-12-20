"""Check the two covering cubics, rational reconstruction and the 21-index height loss.
Reads previously saved two-face controls. Does not repeat a cuboid search.
"""
from fractions import Fraction as Q
from math import gcd,isqrt,prod
from pathlib import Path
from sympy import factorint,integer_nthroot
from cypari2 import Pari
from cuboid_cosine_counts import labels
from cuboid_cosine_sieve import monsky

def sq(a):
    q=Q(a)
    assert q>=0
    x,y=isqrt(q.numerator),isqrt(q.denominator)
    assert Q(x*x,y*y)==q
    return Q(x,y)

def controls():
    odd=fcase=bcase=count=0
    for line in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        x,y,z,D=map(abs,map(int,line.split()[:4]))
        g,k=isqrt(D*D-y*y),isqrt(D*D-z*z)
        assert g*g==x*x+z*z and k*k==x*x+y*y
        C,V=g*k+y*z,g*k-y*z
        assert C*V==(x*D)**2
        m=prod(p for p,e in factorint(C).items() if e%2)
        assert C==m*isqrt(C//m)**2 and V==m*isqrt(V//m)**2
        if x%2:
            odd+=1
            assert m%2 and gcd(x,y)*gcd(x,z)*gcd(D,y)*gcd(D,z)%m==0
            T=int(integer_nthroot(D,5)[0])
            if m>T**4:
                assert max(gcd(x,y),gcd(x,z),gcd(D,y),gcd(D,z))>T
                bcase+=1
            else:fcase+=1
        c,v=Q(C,D*D),Q(V,D*D)
        for i in (c,v):
            X=-m*i
            Y=m*sq(m*i)*sq(1-i*i)
            assert Y**2==X**3-m*m*X
        assert sq(c*v)==Q(x,D)
        assert sq((1+c)*(1-v))==Q(y+z,D)
        assert sq((1-c)*(1+v))==Q(abs(y-z),D)
        # Verify both cubic identities where the two required faces exist.
        # The base Pythagorean triangle may be missing in these controls.
        w=gcd(y,z)
        a,b=y//w,z//w
        t=Q(D,w)**2
        assert t*(t-a*a)*(t-b*b)==Q(D*g*k,w**3)**2
        assert t-a*a-b*b==Q(x,w)**2
        w=gcd(x,D)
        a,b=x//w,D//w
        t=-Q(z,w)**2
        assert t*(t-a*a)*(t+b*b)==Q(z*g*k,w**3)**2
        assert b*b-a*a+t==Q(y,w)**2
        count+=1
    assert count==98
    print('two-face controls',count,'cubic identities',2*count,'cosine points',2*count)
    print('designated odd rows',odd,'small twist',fcase,'large cross gcd',bcase)
    # A specific odd row need not give examples in both subcases.
    for H in (1000,100003,100000001,10**12):
        T=int(integer_nthroot(H,5)[0])
        R=H//(T+1)
        assert (T**4)**5<=H**4 and R**5<=H**4
        # Count just Pythagorean labels by Mobius inversion.
        print('H',H,'T',T,'odd labels incl 1 before squarefree test',(T**4+1)//2,
              'triangle roles',labels(R),'cap',T**4+R)

def cancellation():
    gp=Pari()
    E=gp.ellinit([0,0,0,-441,0])
    G=[-3,36]
    assert int(E.ellisoncurve(G))
    for p in [5,11]:
        F=gp.ellinit([0,0,0,-441,0],p)
        print('p order(E) order(G)',p,int(F.ellcard()),int(F.ellorder(G)))
    print('pure 2-Selmer dimension',monsky(21))
    assert monsky(21)==1
    def x(n):
        a=E.ellmul(G,n)[0]
        return Q(int(a.numerator()),int(a.denominator()))
    cc={n:21/x(2*n) for n in range(1,81)}
    pairs=partial=0
    maxloss=0
    for n in range(2,81):
        for j in range(1,n):
            u,v=cc[n],cc[j]
            assert 0<u<1 and 0<v<1 and u!=v
            a,b=u.numerator,u.denominator
            c,d=v.numerator,v.denominator
            loss=gcd(a,d)*gcd(b,c)
            assert loss==(b*d)//(u*v).denominator
            g=gcd(j,n)
            assert (1/cc[2*g]).denominator%loss==0
            B=sq(u*v).denominator
            assert 2**(n*n-1)<=B
            if loss>1:partial+=1
            maxloss=max(maxloss,loss.bit_length())
            pairs+=1
    print('exact index pairs',pairs,'nontrivial cancellation',partial,'max cancellation bits',maxloss)

if __name__=='__main__':
    assert __debug__
    controls()
    cancellation()
