"""Exact descent and residue checks for 8*x*v^4 = -x^4+6*x^2+3.
Run with Sage's Python, with assertions enabled. Mathematical deductions,
including the argument in the formal group, are in cuboid_projection_ranks.md.
"""
from itertools import product
from sage.all import AA, QuadraticField, EllipticCurve, pari, inverse_mod

K=QuadraticField(3,'w')
w=K.gen()
pi=1+w
I=K.ideal(pi)
J=K.ideal(w)
L=K.ideal(5)
a=3+2*w
unit=2+w

def two_rational():
    for d in [3,-1]:
        E=pari.ellinit([0,6*d,0,-3*d*d,0])
        rank=E.ellrank()
        tors=E.elltors()
        assert rank[1]==0 and tors[0]==2
        print("rational d",d,"rank",rank,"torsion",tors)

def descent(B,dual):
    # Outside 2,3 the valuation of every image is even. At w above 3,
    # v(B) is odd, so cancellation of the two terms is impossible.
    assert abs(B.norm().numerator()).prime_divisors()==[2,3]
    assert B.valuation(J)%2==1
    def square3(t):
        e=t.valuation(J)
        return e%2==0 and (t/w**e-1).valuation(J)>0
    lim=[]
    for e,f,g,h in product(range(2),repeat=4):
        d=(-1)**e*unit**f*pi**g*w**h
        if any(s(B)>0 and s(d)<0 for s in K.embeddings(AA)):continue
        if not (square3(d) or square3(B/d)):continue
        lim.append(d)
    assert len(lim)==4
    if not dual:
        print("first isogeny image contained in",lim)
        return
    kept=[]
    for d in lim:
        if d.valuation(I)==0:
            kept.append(d)
            continue
        assert d.valuation(I)==1 and B.valuation(I)==10
        # d*t^4 + B/d. Only v(t)=2 permits cancellation. Then divide
        # by pi^9 and test every unit modulo pi^3, proving valuation 11.
        vals=set()
        for i,j in product(range(2),repeat=2):
            t=pi**2*(1+i*pi+j*pi**2)
            vals.add((d*t**4+B/d).valuation(I))
        assert vals=={11}
        print("dual excluded",d,"valuation at tie",vals)
    assert len(kept)==2
    print("dual isogeny image contained in",kept,"rank upper 1")

def coeff(z,mod):
    return tuple(int(t.numerator()*inverse_mod(t.denominator(),mod)%mod) for t in [z[0],z[1]])

def residues(x,p):
    fourth={i**4%p for i in range(1,p)}
    zero=3*pow(8*x,-1,p)%p in fourth
    pole=-x**3*pow(8,-1,p)%p in fourth
    finite={j for i in fourth if (j:=x*i%p) and
            ((-j**4+6*j*j+3)*pow(8*j,-1,p)%p in fourth|{0})}
    print('base',x,'p',p,'unit residues',finite,'zero possible',zero,'pole possible',pole)
    assert finite=={x%p} and not pole and zero==(x==1 and p==5)

def chabauty(x):
    c=x*(x*x-a)
    B=-a*c*c
    print("base",x,"c",c,"B",B)
    descent(B,False)
    descent(-4*B,True)
    E=EllipticCurve(K,[B,0])
    P=E([c*x,c*c])
    n=34 if x==1 else 3
    H=n*P
    assert H and E.discriminant().valuation(L)==0
    z=-H[0]/H[1]
    assert H[0].valuation(L)==-2 and z.valuation(L)==1
    print("H =",n,"P; z(H)/5 mod 25",coeff(z/5,25))
    residues(x,5)
    linear=coeff(2*c*z/5,25)
    second=coeff((3*(c*x)**2+B)/c*(z/5)**2,5)
    atT=coeff(-a*c*(z/5)**2,5)
    print("linear mod 25",linear,"quadratic mod 5",second,"T leading mod 5",atT)
    if x==1:
        assert linear[1]%5 and atT[1]
        return
    assert linear[1]==5 and second[1]==3
    assert [j for j in range(1,5) if (j+3*j*j)%5==0]==[3]
    assert (1+3*n)%5==0
    residues(x,13)
    M=K.ideal(13,w-9)
    assert M.norm()==13 and E.discriminant().valuation(M)==0
    red=M.residue_field().reduction_map()
    G=EllipticCurve(M.residue_field(),[red(B),0])
    R=G(red(P[0]),red(P[1]))
    print('w = 9 mod 13, reduced P',R,'order',R.order())
    assert R.order()==5

if __name__=='__main__':
    assert I.norm()==2 and J.norm()==3 and L.is_prime() and L.norm()==25
    two_rational()
    for x in [1,-3]:chabauty(x)
