"""Toy Hasse derivative and simultaneous modular rank controls."""
from sage.all import PolynomialRing, ZZ, GF, matrix, vector, binomial


def derivatives(T,order):
    for i in range(order+1):
        for j in range(order+1-i):
            yield T.parent()(sum(c*binomial(a,i)*binomial(b,j)*X**(a-i)*Y**(b-j)
                for (a,b),c in T.dict().items() if a>=i and b>=j))


def evaluation(u,v,i,j,mons):
    return [binomial(a,i)*binomial(b,j)*u**(a-i)*v**(b-j)
            if a>=i and b>=j else 0 for a,b in mons]


def main():
    global X,Y
    R=PolynomialRing(ZZ,names=('X','Y'))
    X,Y=R.gens()
    F=Y-X**2
    G=Y-X-3
    e=9
    mons=[(a,n-a) for n in range(e+1) for a in range(n+1)]
    for r in (2,3):
        L=[evaluation(u,v,i,j,mons) for u in range(2*e+1) for v in [u*u,u+3]
            for i in range(r) for j in range(r-i)]
        M=matrix(ZZ,L)
        dim=(e-3*r+1)*(e-3*r+2)//2
        assert M.ncols()-M.rank()==dim
        for v in M.right_kernel().basis():
            poly=sum(c*X**a*Y**b for (a,b),c in zip(mons,v))
            assert poly%((F*G)**r)==0
        for p in (101,109,137,149):
            A=M.change_ring(GF(p))
            assert A.ncols()-A.rank()==dim
            if r==3:
                assert A.stack(matrix(GF(p),[evaluation(0,1,0,0,mons)])).rank()==len(mons)
        print('vanishing order',r,'columns',len(mons),'rank',M.rank(),'nullity',dim)
    B=F**37*(X+Y)
    checks=0
    for d,H in enumerate(derivatives(B,36)):
        assert H%F==0
        checks+=1
    assert checks==703
    wrong=F**36*(X+Y)
    assert next(H for H in derivatives(wrong,36) if H%F!=0)
    print('order-37 control',checks,'two-variable Hasse derivatives and a failing order-36 control')
    # For intermediate rank use an explicit congruence lattice with
    # a one-dimensional span of short rows and two short dual normals.
    for t in [1009,10007,65537]:
        v=vector(ZZ,[1,3,10])
        # A model input with entries in Z m + t Z^3. Take m=(1,3,10).
        # The very shortest rows are collinear. The annihilator rank is two.
        normals=matrix(ZZ,[[-3,1,0],[-10,0,1]])
        assert normals.rank()==2 and normals*v==0
        for u in range(-4,5):
            w=u*v
            assert max(abs(a) for a in w)<t//2
            assert all(sum(a*b for a,b in zip(w,q))==0 for q in normals)
    print('dual congruence checks passed')


if __name__=='__main__':
    if not __debug__: raise RuntimeError('enable assertions')
    main()
    print('all common form checks passed')
