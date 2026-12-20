"""Exact checks of the combined cuboid determinant. No float tests."""
from fractions import Fraction as Q
from math import gcd, prod, factorial
from random import Random
from cypari2 import Pari

gp = Pari()
rng = Random(113200)


def bounds():
    beta, theta, rho = Q(113,200), Q(13,100), Q(3,200)
    assert theta == 2*beta-1 and 3*rho == 4-7*beta
    assert Q(3,2)-Q(5,3)*beta <= beta
    assert Q(3189,5627)-beta == Q(1949,1125400)
    print('exact leading saving',Q(3189,5627)-beta)
    for L,W in [(30,61),(1,6)]:
        cols=[(j,i) for j in range(L+1) for i in range(W+2*j+1)]
        x=sum(j for j,i in cols)
        y=sum(L-j for j,i in cols)
        t=sum(i for j,i in cols)
        f=sum(min(j,i//2) for j,i in cols)
        a=120 if L==1 else 0
        assert (len(cols),x,y,t,f) in [(2852,47740,37820,134726,37820),(16,9,7,57,7)]
        # Homogeneous log coefficients, including overhead and floor losses.
        # Endpoints suffice after replacing the total excess by its lower bound.
        margins=[]
        for w in (Q(0),Q(1,10**6)):
            for one in (Q(0),w/2):
                for v in (Q(0),rho):
                    excess=max(0,beta-4*theta-3*v-2*one)
                    for i in range(4):
                        E=[excess*int(j==i) for j in range(4)]
                        X=one+Q(1,2)-2*theta-2*v+128*w
                        P=Q(59,10000)
                        size=factorial(len(cols)).bit_length()*one+(X-2*E[0])*x+(X-2*E[1]+2*v)*y+(v+P+one)*t
                        divisor=f*(4*(theta+v)+2*(E[2]+E[3]))+P*a
                        margins.append(divisor-size)
        assert min(margins)>0
        print('columns',len(cols),'weights',x,y,t,'signed power',f,'local power',a,'min endpoint margin',min(margins))
    assert 2*sum(range(122))==14762
    assert Q(113,200)+Q(172000,10**10)==Q(1412543,2500000)
    print('conditional exponent at loglog=10^10',Q(113,200)+Q(172000,10**10))


def det(rows):
    n=len(rows)
    return int(gp.matrix(n,n,sum(rows,[])).matdet())


def crt(a,b,d,e):
    return (a+d*((b-a)*pow(d,-1,e)%e))%(d*e)


def mixed():
    # On F(t,z)=z^b-t(1-z)^b, choose raw input rows with
    # t=r^b, x/y=r/(1+r). Force both congruences and one local branch.
    checks=0
    exact=0
    for d,e in [(9,49),(25,121),(81,169)]:
        for p in [17,19,23]:
            for depth in [1,2,3]:
                for b in [2,3,5]:
                    m=p**depth
                    c=rng.choice([1,4,16])
                    rs=[]
                    for mod,sgn in [(d,1),(e,-1)]:
                        r,w=next((r,w) for r in range(1,mod) for w in range(1,mod)
                            if gcd(r*(r+1),mod)==1 and (r*w*w+sgn*c*(1+r))%mod==0)
                        rs.append((r,(r**b+w)%mod))
                    r0=crt(rs[0][0],rs[1][0],d,e)
                    P=crt(rs[0][1],rs[1][1],d,e)
                    r0=crt(r0,1,d*e,m)
                    P+=(r0+16*m*d*e)**b*d*e
                    rows=[]
                    mod=m**120
                    z0=pow(2,-1,p)
                    inverse=pow(b*(z0**(b-1)+(1-z0)**(b-1)),-1,p)
                    for k in range(16):
                        r=r0+k*m*d*e
                        scale=rng.choice([1,2,-1,-5])
                        t,x,y=r**b,scale*r,scale*(r+1)
                        assert gcd(y,p)==1 and (t-1)%m==0 and (x*pow(y,-1,p)-z0)%p==0
                        assert (x*(P-t)**2+c*y)%d==0 and (x*(P-t)**2-c*y)%e==0
                        z=z0
                        for _ in range(120*depth):
                            z=(z-inverse*(pow(z,b,mod)-t*pow(1-z,b,mod)))%mod
                        assert (z*y-x)%mod==0
                        rows.append([x*t**i for i in range(9)]+[y*t**i for i in range(7)])
                    v=det(rows)
                    assert v and v%((d*e)**7*mod)==0
                    exact+=int(v%(mod*p)!=0)
                    checks+=1
    assert exact>0
    print('nonzero joint determinants',checks,'with exact local valuation',exact)


def coprimality_control():
    # Dropping coprimality would allow counting the same divisor twice.
    # Use local rows alone with both signed congruences true at the local prime.
    p=19
    rows=[]
    for i in range(16):
        r=1+p*i
        t,x,y=r*r,r,1+r
        assert (x*(1-t)**2+p*p*y)%(p*p)==0
        rows.append([x*t**j for j in range(9)]+[y*t**j for j in range(7)])
    v=det(rows)
    assert v%p**120==0 and v%p**121!=0
    print('overlapping prime control rejects multiplying the two divisors')


def cells():
    n=0
    for R in [4,8,16,32,64]:
        for V in [1,2,3,7,11]:
            for _ in range(12):
                T=R*V
                dense=set(rng.sample(range(T),V))
                total=sum(T if i in dense else rng.randrange(V+1) for i in range(T))
                assert total*R<=2*T*T
                roots=[rng.randrange(T+10,8*T) for _ in range(4)]
                low=[(x-1)//T*T+1 for x in roots[:2]]+roots[2:]
                assert prod(roots)<=4*prod(low)
                n+=1
    print('unequal-scale cells',n)


if __name__=='__main__':
    if not __debug__: raise RuntimeError("enable assertions")
    bounds()
    mixed()
    coprimality_control()
    cells()
    print('all joint determinant checks passed')
