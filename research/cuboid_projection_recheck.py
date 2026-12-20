"""Second arithmetic check for the 70-projection argument. Sage 10.6.
Uses Hilbert characters and linear algebra instead of comparison of individual
local square classes. Does not read the earlier programs or their outputs.
"""
from sage.all import (QQ, ZZ, AA, GF, QuadraticField, NumberField, EllipticCurve,
                      PolynomialRing, HyperellipticCurve, matrix, vector,
                      hilbert_symbol, set_random_seed)
from math import prod

set_random_seed(840)
R=PolynomialRing(QQ,'x')
x=R.gen()
B=GF(2)

def field_rank():
    K=QuadraticField(3,'w')
    w=K.gen()
    for a in (1,-3):
        c=a*(a*a-3-2*w)
        E=EllipticCurve(K,[-(3+2*w)*c*c,0])
        # Integral isomorphic models avoid a point-conversion error in the
        # installed GP interface on the starting models.
        F=EllipticCurve(K,[-2*w*(2-w)**4 if a==1 else -42*w-72,0])
        assert E.is_isomorphic(F)
        limits={'lim1':8,'lim3':8,'limtriv':6} if a==1 else {}
        bounds=F.rank_bounds(limbigprime=0,**limits)
        assert tuple(bounds)==(1,1)
        print('Simon descent base',a,'alternative coefficient',F.a4(),'rank',bounds)

def places(K,p):
    return [p] if K==QQ else K.primes_above(p)

def characters(K,u,P):
    if P==0:
        if K==QQ:return [int(u<0)]
        return [int(e(u)<0) for e in K.embeddings(AA)]
    if K==QQ:
        return [int(hilbert_symbol(u,QQ(v),P)==-1) for v in [-1,2,3,5,7,11,13]]
    # Enough independent local characters are certified by the actual ranks.
    z=K.gen()
    test=[K(v) for v in [-1,2,3,5,7,11,13]]+[z+i for i in range(-8,9)]
    test+=[z*z+z+i for i in [-3,-2,-1,1,2,3] if z*z+z+i]
    return [int(K.hilbert_symbol(u,t,P)==-1) for t in test]

def upper(f):
    d=ZZ(f.discriminant())
    bad=sorted(set([2]+d.prime_divisors()))
    poly=[g for g,e in f.factor()]
    fields=[NumberField(g,'b') if g.degree()>1 else QQ for g in poly]
    root=[K.gen() if K!=QQ else -g[0] for g,K in zip(poly,fields)]
    gens=[]
    for j,K in enumerate(fields):
        S=[P for p in bad for P in places(K,p)]
        for u in K.selmer_generators(S,2,proof=True):
            gens.append([A(u if i==j else 1) for i,A in enumerate(fields)])
    def normrow(g):
        n=prod(t.norm() for t in g)
        return [int(n<0)]+[int(n.valuation(p)%2) for p in bad]
    constraints=matrix(B,[normrow(g) for g in gens])
    print('disc',d,'norm kernel dim',constraints.left_kernel().dimension())
    for p in [0]+bad:
        if constraints.left_kernel().dimension()==len(fields):break
        def loc(a):
            return vector(B,[v for K,t in zip(fields,a) for P in ([0] if not p else places(K,p))
                             for v in characters(K,t,P)])
        L=[]
        def put(a,label):
            v=loc(a)
            if matrix(B,L+[v]).rank()>len(L):
                L.append(v)
                labels.append(label)
        labels=[]
        size=1 if not p else sum(len(places(K,p)) for K in fields)-1+2*(p==2)
        if not p:assert len(f.roots(AA))==3
        # Use affine divisors first, preferring small positive x, and avoid
        # every abscissa used as a nonbranch local generator in the GP check.
        for r in range(1,80):
            if len(L)==size:break
            v=f(r)
            if v and (v>0 if not p else v.is_padic_square(p)):
                put([r-t for t in root],r)
        for g in poly:
            if len(L)==size:break
            divis=[]
            for i,t in enumerate(root):
                e=g if g!=poly[i] else f//g
                divis.append((-1)**e.degree()*e(t))
            put(divis,str(g))
        for r in range(-1,-39,-1):
            if len(L)==size:break
            if r in (-9,):continue
            v=f(r)
            if v and (v>0 if not p else v.is_padic_square(p)):
                put([r-t for t in root],r)
        assert len(L)==size,(p,labels,size)
        G=matrix(B,[loc(g) for g in gens])
        C=matrix(B,L).right_kernel_matrix()
        constraints=constraints.augment(G*C.transpose())
        print('place',p,'image basis',labels,'remaining dimension',constraints.left_kernel().dimension())
    assert constraints.left_kernel().dimension()==len(fields)
    print('Jacobian rank at most one')

def tangent(f,point,p,wanted):
    # Different multiples, with the differential direction recovered as the
    # ratio of traces by reducing the linear polynomial in the two roots.
    C=HyperellipticCurve(f)
    P=C.jacobian()(QQ)(C(*point))
    k=GF(p)
    V=HyperellipticCurve(f.change_ring(k))
    J=V.jacobian()(k)
    A=J(V(*point))
    m=1
    while m*A!=J(0):
        m+=1
        assert m<=200
    done=[]
    for i in range(2,m):
        if i in [10,14,15,18]:continue
        U=i*A
        if not U:continue
        u,v=U[0],U[1]
        if u.degree()!=2 or u.discriminant()==0 or u.gcd(v).degree()!=0:continue
        D=(i+m)*P
        H=i*P
        assert D[0].change_ring(k)==u and H[0].change_ring(k)==u
        assert D[1].change_ring(k)==v and H[1].change_ring(k)==v
        dx=((D[0]-H[0])/p).change_ring(k)
        K=GF(p*p,'a')
        z=u.change_ring(K).roots(multiplicities=False)
        w=[dx(t)/(v(t)*u.derivative()(t)) for t in z]
        pair=(sum(w),sum(t*y for t,y in zip(z,w)))
        assert any(pair) and pair[0]*wanted[1]==pair[1]*wanted[0]
        done.append(i)
        if len(done)>=3:break
    assert len(done)>=2
    print('tangent p',p,'order',m,'additional multiples',done,'direction',wanted)

if __name__=='__main__':
    field_rank()
    f=(x+2)*(x**4+8*x**3-64*x-128)
    g=x*(x*x+10*x+1)*(x*x+2*x+9)
    h=(x*x-24*x+72)*(x**3-24*x*x+288*x-864)
    for q in [f,g,h]:upper(q)
    tangent(f,(-4,16),7,(0,3))
    tangent(f,(-4,16),11,(5,6))
    tangent(g,(-1,8),7,(5,1))
    tangent(h,(4,16),5,(2,4))
