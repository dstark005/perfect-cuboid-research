"""Exact controls for CuboidTail.lean. All cases have small parameters."""
from math import comb
from sage.all import GF, PolynomialRing, matrix, ZZ, vector


def apply_n(op, f, n):
    for _ in range(n):
        f = op(f)
    return f


def restart(p):
    # Prefix y0=x0+1. The value vanishes, the first invariant y derivative
    # restricts to H. No derivative of the choice of the prefix is taken.
    K = GF(p)
    A = PolynomialRing(K, names=('t', 'a', 'b'))
    t, a, b = A.gens()
    S = PolynomialRing(A, names=('X', 'Y'))
    X, Y = S.gens()
    H = (a+t)*X*Y + (t*b+1)*X + (a*b+t)*Y + a**2 + b**2 + t
    # Verify the restriction using the actual 3-slot first derivative.
    R = PolynomialRing(K, names=('x0','y0','x1','y1','x2','y2'))
    x0,y0,x1,y1,x2,y2 = R.gens()
    h = (x1+x0)*x2*y2 + (x0*y1+1)*x2 + (x1*y1+x0)*y2 + x1**2 + y1**2 + x0
    F = (y0-x0-1)*h
    Fy = (F.derivative(y0) - y0**(p-1)*F.derivative(y1)
          + (y0**(p-1)*y1**(p-1)-y0**(p*p-1))*F.derivative(y2))
    restrict = R.hom([S(t),S(t+1),S(a),S(b),X,Y], S)
    assert not restrict(F) and restrict(Fy)==H

    def tail(g,j):
        u,v = [(a,X),(b,Y)][j]
        return S({i:c.derivative(u) for i,c in g.dict().items()})-u**(p-1)*g.derivative(v)
    assert tail(tail(H,0),1)==tail(tail(H,1),0)
    for j in range(2):
        assert apply_n(lambda f:tail(f,j),H,p)==H.derivative((X,Y)[j])
    rows=[H,tail(H,0),tail(H,1),tail(tail(H,0),1)]
    A0 = matrix(A, [[v.monomial_coefficient(mon) for mon in (S.one(),X,Y,X*Y)]
                    for v in rows])
    det=A0.det()
    assert det!=0
    assert sum(c*v for c,v in zip(A0.adjugate().row(0),rows))==S(det)
    # Evaluate the inverse truncated Taylor change of basis at all residues.
    # The prefix t stays fixed, including its coefficients outside K[t^p].
    groups={}
    for (i,j,k),v in det.dict().items():
        key=(j%p,k%p)
        groups[key]=groups.get(key,A.zero())+v*t**i*a**(j-j%p)*b**(k-k%p)
    assert sum(a**l*b**m*q for (l,m),q in groups.items())==det
    for (l,m),q in groups.items():
        recovered=A.zero()
        for (i,j,k),v in det.dict().items():
            c=sum((-1)**(z-l)*comb(j,z)*comb(z,l) for z in range(l,min(j+1,p)))
            d=sum((-1)**(z-m)*comb(k,z)*comb(z,m) for z in range(m,min(k+1,p)))
            if c*d%p:
                recovered+=K(c*d)*v*t**i*a**(j-l)*b**(k-m)
        assert recovered==q
    assert any(q.derivative(t) for q in groups.values())
    print('p',p,'restricted restart, minor size 4, determinant terms',len(det.dict()),
          'tail residue classes',len(groups))


def rectangle(p,d,m):
    # t denotes the Qth power of the preceding parameter. This toy
    # connection comes from y=t+1. Z-A is stationary, Z-A-t moves.
    K=GF(p)
    L=PolynomialRing(K,'t').fraction_field()
    t=L.gen()
    S=PolynomialRing(L,names=('U','Z','W'))
    U,Z,W=S.gens()
    A=-sum((comb(p,j)//p)*t**(p-j) for j in range(1,p))
    du=-t**(p-1)
    dz=t**(p-1)-(t+1)**(p-1)
    def conn(g):
        return (S({i:c.derivative() for i,c in g.dict().items()})
                +du*g.derivative(U)+dz*g.derivative(Z)+U*g.derivative(W))
    assert conn(Z-A)==0 and conn(Z-A-t)==-1
    # Top coefficient vanishes on the target branch. Taking only the
    # leading U coefficient would miss the required local inverse.
    q=Z-A
    C=q**m*U**d + (q**m+1)*U**(d-1) + (t+q)*U + t**2
    E=q*(W+U+t*W**2)
    bad=(Z-A-t)*(W+U+t*W**2)
    assert conn(bad)(Z=A+t)!=0
    assert apply_n(conn,C,p)==C.derivative(U)
    def flat(g):
        v=vector(L,[g.monomial_coefficient(U**i*Z**j)
                    for i in range(d+1) for j in range(m+1)])
        assert sum(v[i*(m+1)+j]*U**i*Z**j for i in range(d+1)
                   for j in range(m+1))==g
        return v
    rows=[C]
    errs=[E]
    while True:
        M=matrix(L,list(map(flat,rows)))
        nxt=conn(rows[-1])
        if flat(nxt) in M.row_space():
            break
        rows.append(nxt)
        errs.append(conn(errs[-1]))
    assert M.rank()==len(rows)<=(d+1)*(m+1)<p
    # Combine two high derivatives, cancelling the leading term.
    fac=ZZ(d-1).factorial()
    high=apply_n(lambda g:g.derivative(U),C,d-1)*L(1/fac)
    top=high.derivative(U)/K(d)
    assert top(Z=A)==0 and high-d*U*top==q**m+1
    def represent(H):
        sol=M.solve_left(flat(H))
        assert sum(v*h for v,h in zip(sol,rows))==H
        return sum(v*(h+w) for v,h,w in zip(sol,rows,errs))
    out=represent(high)-d*U*represent(top)
    assert out!=q**m+1 and out(Z=A)==1
    print('p',p,'rectangle',d+1,m+1,'rank',M.rank(),'shifted scalar recovered, moving error rejected')


def schedule():
    for s,d,b,k,n,u,R,G,w,ans in [
        (11,33,108000000,256,4926,6999950000,928,
         [1,1,1,1,1,1,1,3,28,164,715],286,
         (646328434752000010,10159344000009,3328128001545)),
        (12,59,575000000,243,881,447968000000000000,2**39,
         [1,1,1,85,28933,2270955,59764056,758723657,5785157779,
          30454438744,121450607261,391244822403],364,
         (989721933200000010,12223350000009,3763950001545))]:
        assert len(G)==s and sum(G)+s<=R
        est=sum(((u+g-1)//g)**i for i,g in enumerate(G,1))
        assert est<2**k
        v=ZZ(u)
        e=d*3**(s-1)
        bill=3*d+40
        bits=[bill]
        for a in range(2,s):
            v=v*((v+1)*(v+2)//2)
            m=10+d*3**(a-1)
            assert v.nbits()<=m-10 and m<=bill
            h=16+6*e*(a==s-1)
            bill=180+6*h+2*bill+3*m
            bits.append(bill)
        v=v*((v+1)*(v+2)//2)
        assert v.nbits()<=e
        need=bill+16*e+30
        assert need<=b and (k+10)*2*10**9+16*k+10<b*n
        assert (k+10)*4*10**16+10<b*10**17
        rb=b*(n+300)
        assert (4004*w*rb+10,18*rb+9,6*(b*(n+210)+256)+9)==ans
        print('s',s,'gap sum',sum(G),'degree bits',est.bit_length(),
              'ordinary elimination bits',v.nbits(),'log recurrence',bits,'need',need)
        print('indices',*ans)
    # Only logarithms of bounds are represented.
    for s,b,n in [(11,108000000,4926),(12,575000000,881),
                  (11,1950000,12308),(12,10500000,2286),
                  (12,10500000,2000003000),(12,1024,10)]:
        w=comb(s+2,3)
        assert 364*b*(n+222)<2**64 and b*(n+210)<=2**55
        assert 2**100>128*s*w*10**4*4*s*s*4*40000*8
        assert 2**90>3*s**3*2**s*90*4*s*s*24*s
        floor=6*b*(n+210)-20
        idx=6*(b*(n+210)+256)+9
        assert idx-floor==1565 and 2720*w<2**20
        print('modified transfer',s,b,n,'sufficient-test floor',floor,'index',idx)


if __name__=='__main__':
    schedule()
    for p in (7,11,13,17):
        restart(p)
    for p,d,m in ((29,5,2),(37,7,3),(47,9,2)):
        rectangle(p,d,m)
    print('all tail controls passed')
