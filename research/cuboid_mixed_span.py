"""Projective summation and derivative checks.  No cuboid search."""
from itertools import combinations_with_replacement, product
from collections import Counter
from functools import lru_cache
from sympy import symbols, cancel, Matrix, sqrt, Rational as Q

def plus(P,Q,p):
    if P is None:return Q
    if Q is None:return P
    x,y=P
    u,v=Q
    if x==u and (y+v)%p==0:return None
    if x==u:
        k=(3*x*x-1)*pow(2*y,-1,p)%p
    else:
        k=(v-y)*pow(u-x,-1,p)%p
    a=(k*k-x-u)%p
    return a,(k*(x-a)-y)%p


def resultant(A,B,p):
    # Dense homogeneous Sylvester matrix in increasing degree order.
    m,n=len(A)-1,len(B)-1
    rows=[[0]*j+list(A)+[0]*(n-1-j) for j in range(n)]
    rows+=[[0]*j+list(B)+[0]*(m-1-j) for j in range(m)]
    val=1
    for j in range(m+n):
        u=next((i for i in range(j,m+n) if rows[i][j]%p),None)
        if u is None:return 0
        if u!=j:
            rows[j],rows[u]=rows[u],rows[j]
            val=-val
        val=val*rows[j][j]%p
        inv=pow(rows[j][j],-1,p)
        for i in range(j+1,m+n):
            q=inv*rows[i][j]%p
            for k in range(j,m+n):
                rows[i][k]=(rows[i][k]-q*rows[j][k])%p
    return val


def projective(p):
    pts={(0,0):[None]}
    for x,y in product(range(p),repeat=2):
        if (y*y-x*x*x+x)%p==0:pts.setdefault((x,1),[]).append((x,y))
    pts[(1,0)]=pts.pop((0,0))
    @lru_cache(maxsize=None)
    def chord(X,Y):
        a,b=X
        c,d=Y
        return ((a*c+b*d)**2%p,-2*(a*d+b*c)*(a*c-b*d)%p,(a*d-b*c)**2%p)
    def four(X,Y,U,V):
        return resultant(chord(X,Y),chord(U,V),p)
    inverse=Matrix([[x**j for j in range(5)] for x in range(5)]).inv_mod(p)
    @lru_cache(maxsize=None)
    def block(X,Y,U):
        return tuple(int(a)%p for a in inverse*Matrix([four(X,Y,U,(t,1)) for t in range(5)]))
    if 11<=p<=19:
        inverse8=Matrix([[x**j for j in range(9)] for x in range(9)]).inv_mod(p)
    @lru_cache(maxsize=None)
    def block5(X,Y,U,V):
        values=[resultant(block(X,Y,U),chord(V,(t,1)),p) for t in range(9)]
        return tuple(int(a)%p for a in inverse8*Matrix(values))
    def phi(t):
        if len(t)==2:return int(t[0]!=t[1])
        if len(t)==3:
            a,b,c=chord(t[0],t[1])
            x,y=t[2]
            return (a*y*y+b*x*y+c*x*x)%p
        if len(t)==4:return four(*t)
        if len(t)==5:return resultant(block(*t[:3]),chord(*t[3:]),p)
        return resultant(block5(*t[:4]),chord(*t[4:]),p)
    ret=Counter()
    for n in range(2,7 if 11<=p<=19 else 6):
        for t in combinations_with_replacement(pts.keys(),n):
            totals={None}
            for x in t:
                totals={plus(a,b,p) for a in totals for b in pts[x]}
            assert (None in totals)==(phi(t)==0),(p,n,t,totals)
            ret[n]+=1
            ret["zero"]+=int(None in totals)
            ret["infinity"]+=int((1,0) in t)
    return ret


def forms():
    t,u,a,b=symbols("t u a b")
    w=(1-t*u)/(t+u)
    s=lambda z:2*z/(1+z*z)
    A,B,C=map(s,(t,u,w))
    l,r=b+a*t,b-a*t
    # Coefficients after restriction to the tangent plane, with
    # independent scalars removed from each differential.
    row=(l,r)
    T=(C,B)
    U=(-C*B,A*A-C*C)
    W=(A*A-B*B,-B*C)
    def wedge(P,Q):return P[0]*Q[1]-P[1]*Q[0]
    assert cancel(wedge(row,T).subs(u,0)+r*A)==0
    assert cancel(wedge(row,U).subs(u,1/t)-l*A*A)==0
    assert cancel(wedge(row,W).subs(u,0)+r*A*A)==0
    for P,Q_ in ((U,W),(T,W),(T,U)):
        assert cancel(wedge(P,Q_))!=0
    # Independently compute the Jacobian from the equations of the
    # normalized surface at real algebraic points using exact radicals.
    count=0
    from sympy import diff
    x,y=symbols('x y',positive=True)
    z=sqrt(1-x*x-y*y)
    f,g,k=sqrt(1-x*x),sqrt(1-y*y),sqrt(1-z*z)
    # Check by differentiating the rational half angles after eliminating z.
    U0=y/(f*k+x*z)
    W0=z/(f*g+x*y)
    # dy/g wedge dz/k = x/(z*g*k) dx wedge dy
    jac=diff(U0,x)*diff(W0,y)-diff(U0,y)*diff(W0,x)
    for i,j in [(1,2),(1,3),(2,3),(2,5),(5,4),(6,1),(8,3),(3,5)]:
        sub={x:Q(i,11),y:Q(j,11)}
        from sympy import radsimp, simplify
        assert simplify(radsimp((jac-2*U0*W0*x/(z*g*k)).subs(sub)))==0
        count+=1
    print("mixed wedge specializations 3, exact independent real Jacobians",count)


def sizes():
    assert 2**4*65**2==67600
    assert 68+400*(32*65**2)**2 <10**6*65**4<10**14
    assert 24*16**4<2**21 and 720*(2**21)**2*16**4<2**68
    assert 3628800*(2**68)**2*16**8<2**192
    assert 640*1710*500**4<10**18 and 10**18*65**12<10**40
    print("mixed coefficient limit",32*65**2,"section parameter",10**6*65**4)


if __name__=='__main__':
    if not __debug__:raise ValueError("enable assertions")
    total=Counter()
    for p in (5,7,11,13,17,19,23,29):
        total.update(projective(p))
    print("projective tests over eight finite fields",dict(total))
    forms()
    sizes()
    print("all mixed-span checks passed")
