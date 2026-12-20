"""Exact controls for the proposed length-eleven cuboid section.
Uses Python 3 and gmpy2. No trials at large heights.
"""
from fractions import Fraction as Q
from math import comb, factorial
from itertools import product, combinations
from gmpy2 import mpz, version

s, m, d = 11, 10, 21
A, t = 500000000, 50000
la, mu, delta, eps = Q(3,20), Q(19,200), Q(t,A), Q(1,5000)
h = sum(Q(1,i) for i in range(1,m+1))
h2 = sum(Q(1,i*i) for i in range(1,m+1))
n = h/d
n2 = (h*h+h2)/(d*(d+1))
nv = h*h/(d*(d+1))
v = [Q(1,i) for i in range(1,m+1)]
pos = lambda x:max(Q(0),x)


def simplex(nodes,k):
    """Dirichlet mean of the kth power of the positive part, knots may repeat."""
    z = sorted(nodes)
    b = len(z)
    power = b+k-1
    row = [pos(x)**power for x in z]
    for j in range(1,b):
        row = [(row[i+1]-row[i])/(z[i+j]-z[i]) if z[i+j]!=z[i]
               else comb(power,j)*pos(z[i])**(power-j) for i in range(b-j)]
    return row[0]/comb(power,k)


def U(a,b,k):
    val = sum((-1)**(i-1)*comb(m,i)*pos(1-i*a)**(b+k-1)/i**k
              for i in range(1,m+1))/comb(b+k-1,k)
    assert val==simplex([x-a for x in v]+[-a]*(b-m),k)
    return val


def lower(a):
    first = a-n+U(a,d,1)
    second = a*a-2*a*n+n2-U(a,d,2)
    mixed = a*n-nv+n*U(a,d+1,1)
    return first,second,mixed


def overlap(a,b):
    # Integrate the two upper excesses by a Laplace transform in total mass.
    both = sum((-1)**(i+j)*comb(m,i)*comb(m,j)*pos(1-i*a-j*b)**(d+1)/(i*j)
               for i in range(1,m+1) for j in range(1,m+1))/(d*(d+1))
    # Second calculation by integrating a slice at fixed total mass of group 1.
    # On each group's probability simplex, u uses knots 1/i, no zero knots.
    # The product of slice densities removes the denominators. Integrate the
    # resulting positive-part powers by two beta integrals.
    def cf(i):
        z = Q(1,i)
        r = z**m
        for j in range(1,m+1):
            if j!=i: r /= (z-Q(1,j))
        return r
    alt = sum(cf(i)*cf(j)*pos(1-i*a-j*b)**(2*m+2)
              for i in range(1,m+1) for j in range(1,m+1))/(d*(d+1))
    assert alt==both
    return (a*b-(a+b)*n+nv+b*U(a,d,1)+a*U(b,d,1)
            -n*(U(a,d+1,1)+U(b,d+1,1))+both)


def moments():
    f,g,w = lower(la)
    l,j,k = lower(mu)
    rr = 8*(-9*n2+10*nv-2*delta*n+delta**2)
    exc = 48*(g+2*w-2*la*f)
    con = 32*(2*k+2*j+(2*delta-4*mu)*l)
    cross = 192*overlap(la,mu)
    a = [eps+2*mu-x*Q(5,2) for x in v]+[eps+2*mu-x/2 for x in v]+[eps+2*mu]
    b = [eps+4*mu-x*Q(5,2) for x in v]*2+[eps+4*mu]
    pole1, pole2 = 32*simplex(a,1), 8*simplex(b,2)
    assert pole1>0 and pole2>0
    rrnet = rr+exc+con+cross
    eta = Q(21,A)
    err = 2000*eta+800*((1+eta)**20-1)+Q(8,A)
    net = rrnet-pole1-pole2-err
    for name,val in zip(('RR','nodes','conics','overlap','Euler','dual1','dual2','error','gap'),
                        (rr,exc,con,cross,rrnet,pole1,pole2,err,net)):
        print(name,'floor(1e12*x)',val*10**12//1)
    assert delta+Q(9,4*A)+Q(1,A)+Q(2,A)<eps
    assert rrnet > Q(238,100000) and pole1+pole2<Q(47,100000)
    assert err<Q(8,10000) and net>Q(1,1000)


def incidence():
    # a_0,a_1,a_2, i*c are the four coordinates on sum y_j^2=0.
    # For j<3 the final three coordinates b_j satisfy b_j^2=-y_3^2-y_j^2.
    for p in (13,17,29,41,73):
        ii = next(a for a in range(p) if a*a%p==p-1)
        def norm(v):
            mult = pow(next(a for a in v if a%p),-1,p)
            return tuple(a*mult%p for a in v)
        lines = {}
        for j in range(4):
            for signs in product([1,-1],repeat=3):
                pts = set()
                for k in range(4):
                    if j==k: continue
                    a,b = [q for q in range(4) if q not in (j,k)]
                    for sign in [1,-1]:
                        y=[0]*4
                        y[a],y[b]=1,sign*ii
                        z=[signs[q]*(ii*y[q] if j==3 else
                            ii*y[3] if q==j else y[3-j-q]) for q in range(3)]
                        assert all((z[q]**2+y[q]**2+y[3]**2)%p==0 for q in range(3))
                        pts.add(norm(y+z))
                assert len(pts)==6
                lines[j,signs]=pts
        nodes = set().union(*lines.values())
        assert len(nodes)==48
        assert all(sum(n in a for a in lines.values())==4 for n in nodes)
        # Four distinct tangent directions at each ordinary double point.
        for n0 in nodes:
            i,j=[i for i in range(4) if not n0[i]]
            q=next(i for i in range(3) if not n0[4+i])
            tangents=set()
            for (k,signs),pts in lines.items():
                if n0 not in pts:continue
                r=[int(i!=k),int(j!=k)]
                r.append(signs[q]*(ii if j==3 else 1))
                tangents.add(norm(r))
            assert len(tangents)==4
        print('p',p,'conics',len(lines),'nodes',len(nodes),'incidences',sum(map(len,lines.values())))


def strings():
    # Exponents along any string with step P have uniformly spaced positions
    # carrying the full top base-p digit. Test the first-moment inequality.
    cases = 0
    for P in (1,5,13):
        for r in range(0,11*P+1):
            for h0 in range(min(r+1,P)):
                z = range(h0,r+1,P)
                for a in range(0,14*P,3):
                    assert a*a*len(z)<=4*(14*P)*sum(max(0,a+2*P-2*i) for i in z)
                    cases+=1
    print('weight strings',cases)


def params():
    assert (s+2)*(6*s+1)<t and t%2==0 and (la*A).denominator==(mu*A).denominator==1
    r=2*A
    a=7*r-t
    assert 4<=a<2**33 and 7*r<2*t*10**12
    # Slack cost t/32 per group entry and the gain 2t.
    assert t//32 >= 1000
    slack=t//32
    assert slack>(s+2)*(6*s+1)
    assert 2*t*Q(99,100)-7*slack-Q(7*r,10**12)>40*slack
    d0=mpz(a)
    for _ in range(m):d0*=((d0+1)*(d0+2))//2
    b0 = 1950000
    assert 33*3**10+10<=b0 and (s*s*(d0+2)+a).bit_length()<=b0
    print('leading degree',a,'contact loss',slack,'restored bits',(s*s*(d0+2)+a).bit_length())
    # Calculation with absolute constants, no construction of towers.
    n0=2000020000
    assert 10*2000000000<=(n0-20-2000000000)*b0
    rbits=(n0+300)*b0
    print('R log2',rbits,'standard log2log2 K',rbits*286*1001*4+1,'alternate',rbits*18)
    assert rbits*18+9<71000000000000000 <2**56
    assert rbits*286*1001*4+10<4500000000000000000000
    assert 286==comb(s+2,3)
    # Relative equation choices for the interval covers.
    assert 48*4000000000+4 < b0*100000
    assert b0*100300*18+56 < 4000000000000
    print('relative onset index with modified obstruction',b0*100300*18+9)
    rr=b0*(1900000000+300)
    assert 900000*4000000000+4<=b0*1900000000
    assert rr*286*1001*4+10+900000<4500000000000000000000
    assert rr*18+9+900000<71000000000000000
    assert b0*31300*286*1001*4+10+48 < 70000000000000000
    assert 30*2000000000+20*16+10 < b0*31000
    print('large degree cover onset indices',rr*286*1001*4+10,rr*18+9)
    print('degree 2^20 count without modifying obstruction',b0*31300*286*1001*4+10)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    print('gmpy2',version())
    moments()
    incidence()
    strings()
    params()
    print('all length-eleven controls passed')
