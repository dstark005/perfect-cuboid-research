"""Sage replay of the local rank certificate without nfislocalpower.
Enumerates the dyadic unit residues and evaluates points by chord addition.
"""
from sage.all import QQ, NumberField, PolynomialRing, Tuples, prod
from itertools import product

Z=PolynomialRing(QQ,'z')
z=Z.gen()
L=NumberField(z**4-2*z**2+17,'t')
t=L.gen()
i=(1-t*t)/4
u=(1-t)*i/2
pi=1+i
A=6*i*t+10*i+6
C=(2*i+4)*t-2*i+9
P=L.primes_above(2)[0]
S=next(p for p in L.primes_above(17) if p.ramification_index()==2)
I=P**5
assert u*u==i*(u+1)
units=[sum(d*pi**j for j,d in enumerate(v)) for v in Tuples([L(0),L(1),u,u+1],5) if v[0]!=0]
sq={I.reduce(x*x) for x in units}
assert len({I.reduce(x) for x in units})==768 and len(sq)==24
print('dyadic units modulo pi^5',len(units),'squares',len(sq))

def test2(x):
    v=x.valuation(P)
    return v%2==0 and I.reduce(x/pi**v) in sq
def test17(x):
    v=x.valuation(S)
    return v%2==0 and S.residue_field()(x/t**v).is_square()
def span(w):
    return [prod((x for j,x in enumerate(w) if k>>j&1),L(1)) for k in range(2**len(w))]
masks=span([i,u,pi,t])
assert [j for j,v in enumerate(masks[:4]) if test2(v)]==[0]
assert not any(test2(C*v) for v in masks[:4])
for row,(a,b) in enumerate([(A,C),(-2*A,A*A-4*C)]):
    assert not test17(b) and not test2(b)
    gens=[b]
    # Choose anew by searching units in increasing pi-adic digit order.
    for e,v in product([0,1,2,3,4],units):
        x=pi**e*v
        if test2(x*(x*x+a*x+b)) and not any(test2(x*y) for y in span(gens)):
            gens.append(x)
        if len(gens)==2+2*row:break
    assert len(gens)==2+2*row
    local=span(gens)
    valid=[j for j,k in enumerate(masks) if (test17(k) or test17(k*b)) and any(test2(k*v) for v in local)]
    print('side',row,'dyadic classes',len(local),'global masks',valid)
    assert valid==([0,8] if row==0 else [0,1,8,9])

def add(p,q):
    x,y=p
    u,v=q
    m=(v-y)/(u-x) if u!=x else (3*x*x+2*A*x+C)/(2*y)
    X=m*m-A-x-u
    Y=m*(x-X)-y
    assert Y**2==X*(X**2+A*X+C)
    return X,Y
Y=(t**3+t**2-5*t-13)/4
assert Y**2==1+A+C
V=L(1),Y
a=V
for j in range(2,46):a=add(a,V)
R=L.primes_above(3)[0]
k=R.residue_field()
r=k(-a[0]/(3*a[1]))
assert k.cardinality()==81 and a[0].valuation(R)==-2
assert not k(C).is_square()
assert all(x**3!=x for x in [r**2,2*k(Y)*r])
print('at 3, nonrational pole and tangent contributions verified by repeated addition')
print('independent local replay passed')
