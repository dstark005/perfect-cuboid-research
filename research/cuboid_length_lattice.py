"""Seven-length LLL controls, run with Sage Python on the Z840."""
from itertools import product
from math import comb, gcd, isqrt
from pathlib import Path
from time import monotonic
from sage.all import ZZ, QQ, Zmod, PolynomialRing, matrix, identity_matrix, GF, vector

def columns(h):
    for mask in range(64):
        for i in range((h-mask.bit_count())//2+1):
            for j in range((h-mask.bit_count())//2-i+1):
                yield mask,i,j

def forms(x,y):
    return [x,y,x+y,x+1,y+1,x+y+1]

def sqrt_series(f,p,m,bits,root):
    # Unique unit root with prescribed residue. Newton followed by triangular
    # extraction avoids division by factorials in small characteristics.
    M=ZZ(p)**bits
    a=ZZ(root)
    assert a%p and (a*a-ZZ(f[0]))%p==0
    for _ in range(bits.bit_length()):
        a=(a+(ZZ(f[0])*a.inverse_mod(M)))*ZZ(2).inverse_mod(M)%M
    R=f.parent()
    assert (a*a-ZZ(f[0]))%M==0
    inv=(2*a).inverse_mod(M)
    c=[a]
    for n in range(1,m):
        c.append(((ZZ(f[n])-sum(c[i]*c[n-i] for i in range(1,n)))*inv)%M)
    u=R(c)
    assert (u*u-f).truncate(m)==0
    return u

def jets(X,Y,roots,cols):
    n=len(cols)
    R=X.parent()
    pieces={0:R(1)}
    for c,u in enumerate(roots):
        pieces.update({k+(1<<c):(v*u).truncate(n) for k,v in pieces.items()})
    row=lambda a,i,j: (pieces[a]*X**i*Y**j).truncate(n)
    return matrix(ZZ,[[ZZ(v[l]) for l in range(n)]
                      for v in (row(*col) for col in cols)])

def congruences(C,Q,triangular=False):
    # Diagonalize the system modulo Q^M. The least valuation at each step
    # kills the pivot row in all remaining constraints after scaling.
    n=C.nrows()
    modulus=Q**n
    perm=list(range(n))
    ring=Zmod(modulus)
    B=identity_matrix(ring,n)
    A=C.change_ring(ring)
    for j in range(n):
        A.rescale_col(j,Q**j)
    idx=ZZ(1)
    factors=[]
    left=list(range(n))
    for l in range(n):
        # Every column j is still divisible by Q^j.
        best=modulus
        for j in left:
            if Q**j>=best: break
            for i in range(l,n):
                g=ZZ(A[i,j]).gcd(modulus)
                if g<best:
                    best,r,k=g,i,j
                    if best==Q**j: break
        if best==modulus: break
        left.remove(k)
        A.swap_rows(l,r)
        B.swap_rows(l,r)
        B.swap_columns(l,r)
        perm[l],perm[r]=perm[r],perm[l]
        f=modulus//best
        inv=(ZZ(A[l,k])//best).inverse_mod(f)
        for i in range(l+1,n):
            v=ZZ(A[i,k])
            if not v: continue
            c=ring(-((v//best*inv)%f))
            A.add_multiple_of_row(i,l,c)
            B.add_multiple_of_row(i,l,c)
        factors.append(f)
        idx*=f
    # Recover the initial order of variables by retaining the pivot permutation.
    for i,f in enumerate(factors):
        B.rescale_row(i,f)
    T=B.change_ring(ZZ)
    for i,f in enumerate(factors):
        T[i,i]=f
    assert all(not T[i,j] for i in range(n) for j in range(i+1,n))
    T=T.matrix_from_columns([perm.index(i) for i in range(n)])
    assert idx<=Q**(n*(n+1)//2)
    V=T*C
    assert all(all(v%Q**(n-j)==0 for v in V.column(j)) for j in range(n))
    if triangular: return T,idx,perm
    return T,idx

def balanced(B,perm,Q):
    # Optional speedup. Size-reduce a triangular presentation. Relax
    # the column weights in stages. Rounded bases guide integer row
    # operations only. No approximate vector is accepted as a result.
    n=B.nrows()
    T=B.matrix_from_columns(perm)
    diag=[ZZ(T[j,j]).nbits() for j in range(n)]
    for i in range(n):
        for j in range(i-1,-1,-1):
            w=(T[i,j]+T[j,j]//2)//T[j,j]
            if w: T.add_multiple_of_row(i,j,-w)
    steps=(max(diag)-min(diag)+31)//32
    for k in range(steps-1,-1,-1):
        weights=[((max(diag)-c)*k)//steps for c in diag]
        rows=T.rows()
        cut=max(ZZ(a).nbits()+w for row in rows for a,w in zip(row,weights))-96
        window=matrix(ZZ,[[v << (w-cut) for v,w in zip(row,weights)] for row in rows])
        unused,U=window.LLL(delta=0.78,eta=0.501,algorithm='fpLLL:wrapper',
                            transformation=True)
        T=U*T
        if k%10==0: print('remaining rescalings',k,flush=True)
    R=T.matrix_from_columns([perm.index(i) for i in range(n)])
    if not (0<max(map(abs,R[0]))**4<=2**n*Q**(2*(n+1))):
        R=R.LLL(delta=0.78,eta=0.501,algorithm='fpLLL:wrapper')
    return R

def relation(C,Q,method='direct'):
    t=monotonic()
    M=C.nrows()
    B,index,perm=congruences(C,Q,triangular=True)
    print('index bits',index.nbits(),'construction seconds',round(monotonic()-t,3),
          'basis max bits',max(ZZ(z).nbits() for z in B.list()),flush=True)
    t=monotonic()
    if method=='balanced':
        R=balanced(B,perm,Q)
    elif method=='pari':
        from sage.all import pari
        U=matrix(ZZ,pari(B.transpose()).qflll(1)).transpose()
        R=U*B
    else:
        R=B.LLL(delta=0.78,eta=0.501,algorithm='fpLLL:wrapper')
    A=R[0]
    b=max(map(abs,A))
    assert b and b**4<=2**M*Q**(2*(M+1))
    assert all(c%(Q**(M-j))==0 for j,c in enumerate(A*C))
    assert abs(R.det())==index
    print('LLL plus verification seconds',round(monotonic()-t,3),
          'coefficient bits',b.nbits(),'active entries',sum(bool(a) for a in A),flush=True)
    return A

def full(h,p,power,tangent=False,method='direct'):
    # A smooth high-degree graph through a local residue only.
    # No rational cuboid or globally consistent face choices are presumed.
    t=monotonic()
    cols=list(columns(h))
    n=len(cols)
    Q=ZZ(p)**power
    mod=Q**n
    S=PolynomialRing(Zmod(mod),'T')
    T=S.gen()
    X=1+T
    Y=(1+T**257 if tangent else X**257+3*T).truncate(n)
    res=[min(i for i in range(1,p) if (i*i-ZZ(f[0]))%p==0) for f in forms(X,Y)]
    roots=[sqrt_series(f,p,n,power*n,r) for f,r in zip(forms(X,Y),res)]
    C=jets(X,Y,roots,cols)
    print('h,p,power,dimension',h,p,power,n,'jets seconds',round(monotonic()-t,3),flush=True)
    A=relation(C,Q,method)
    for step in (0,1,2,-1,5,67):
        x=S.base_ring()(1+step*Q)
        y=1+(x-1)**257 if tangent else x**257+3*x-3
        assert X(step*Q)==x and Y(step*Q)==y
        vals=[r(step*Q) for r in roots]
        assert all(z*z==w for z,w in zip(vals,forms(x,y)))
        assert sum(a*x**i*y**j*prod_mask(vals,mask) for a,(mask,i,j) in zip(A,cols))==0
    print('six evaluations modulo Q^m passed',flush=True)
    return A,cols

def prod_mask(v,k):
    t=1
    for j,z in enumerate(v):
        if k & (1<<j): t*=z
    return t

if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        # Optional expensive dense example. There is no timing guarantee.
        assert sys.argv[1] in ('direct','balanced','pari')
        full(5,23,2,method=sys.argv[1])
    else:
        print('degree-257 varying graph')
        full(3,23,2)
        print('degree-257 graph tangent to the line V=1 through the jet order')
        A,cols=full(5,23,2,tangent=True)
        # A smooth local test at (1,1) with no rational seventh length.
        # The high curve is V=1+(U-1)^257 and the disk uses U=1 mod 529.
        from cuboid_length_controls import sign_product,u,v
        F=sign_product(A,cols,list(range(6)))
        assert F(1,1)==0 and 0<F.total_degree()<=160
        # The graph has higher degree than the norm. The affine pair (1,1)
        # does not lift to rational lengths since sqrt(2) is irrational.
        assert not QQ(2).is_square()
        print('tangent sign product degree',F.total_degree(),'rational lift rejected')
