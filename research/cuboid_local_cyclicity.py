"""Direct finite field group checks for one simultaneous local cuboid.
No claim of a rational lift. Python standard library only."""
from itertools import combinations
from math import gcd, isqrt
from fractions import Fraction as Q


def group(p, N):
    N %= p
    assert N
    rt = {i*i % p:i for i in range(p)}
    pts = [(x,rt[(x**3-N*N*x)%p]) for x in range(p) if (x**3-N*N*x)%p in rt]
    def add(P,Q):
        if P is None: return Q
        if Q is None: return P
        x,y=P
        z,w=Q
        if x==z:
            if (y+w)%p==0: return None
            r=(3*x*x-N*N)*pow(2*y,-1,p) % p
        else:
            r=(w-y)*pow(z-x,-1,p) % p
        X=(r*r-x-z)%p
        Y=(r*(x-X)-y)%p
        assert (Y*Y-X**3+N*N*X)%p==0
        return X,Y
    def dbl(P):
        return add(P,P)
    def mul(k,P):
        R=None
        while k:
            if k&1: R=add(R,P)
            k//=2
            P=dbl(P)
        return R
    fourths = {dbl(dbl(P)) for P in pts}
    fourthx = {P[0] for P in fourths if P is not None}
    size = 2*len(pts)-3+1
    def order(P):
        n=size
        assert mul(n,P) is None
        for i in range(2,size+1):
            while n%i==0 and mul(n//i,P) is None: n//=i
        return n
    def test(c,v,odd=False):
        def point(t):
            x=N*pow(t,-1,p)%p
            return x,rt[(x**3-N*N*x)%p]
        P,Q = point(c),point(v)
        A,B = order(P),order(Q)
        for k in range(2,gcd(A,B)+1):
            if odd and k==2: continue
            if gcd(A,B)%k or any(k%i==0 for i in range(2,isqrt(k)+1)): continue
            L,R = mul(A//k,P),mul(B//k,Q)
            if R not in {mul(i,L) for i in range(k)}:
                return P,Q,A,B,k,L,R
        return None
    return test,fourthx


def find(bound):
    first = None
    for p in range(5,bound+1,2):
        if any(p%i==0 for i in range(2,isqrt(p)+1)): continue
        rt={i*i%p:i for i in range(p)}
        good=sorted(i for i in rt if i and i!=1 and (1-i)%p in rt)
        nonsq=next(i for i in range(2,p) if i not in rt)
        tests = {t:group(p,t)[0] for t in (1,nonsq)}
        for a,b in combinations(good,2):
            c=(1-a-b)%p
            if c<=b or c not in good: continue
            x,y,z=[rt[t] for t in (a,b,c)]
            f,g,h=[rt[(1-t)%p] for t in (a,b,c)]
            W=(1+f)*(1+g)*(1+h)%p
            proof=[]
            for v,w,G,H in ((y,z,g,h),(z,x,h,f),(x,y,f,g)):
                C,V=(G*H+v*w)%p,(G*H-v*w)%p
                if 0 in (C,V) or C*C%p==1 or V*V%p==1: break
                m=1 if C in rt else nonsq
                item=tests[m](C,V)
                if item is None: break
                proof.append((m,C,V,item))
            if len(proof)<3: continue
            info=p,(x,y,z),(f,g,h),W,proof
            if first is None:
                print("first simultaneous noncyclic reduction",info)
                first=info
            if W not in rt: continue
            N=2*x*y*z%p
            vals=[s*s%p for s in (f+g+h,f-g-h,-f+g-h,-f-g+h)]
            if len(set(vals))<4 or any(v*(v*v-N*N)%p==0 for v in vals): continue
            fourth=group(p,N)[1]
            if not set(vals).intersection(fourth):
                print("joint control",info,"N",N,"signed X",vals,"fourth X",sorted(fourth))
                return info
    print("joint control not found through",bound)


def qs(a):
    return a>=0 and isqrt(a.numerator)**2==a.numerator and isqrt(a.denominator)**2==a.denominator


def ks(r,s,F):
    # Is r+s*sqrt(F) a square in Q(sqrt(F))?
    u=r*r-F*s*s
    if not qs(u): return False
    v=Q(isqrt(u.numerator),isqrt(u.denominator))
    return any(qs((r+w)/2) and qs((r-w)/(2*F)) for w in (v,-v))


def quadratic(box,limit):
    x,y,z,D=box
    F=y*y+z*z
    g,h=isqrt(x*x+z*z),isqrt(x*x+y*y)
    assert x*x+y*y+z*z==D*D and g*g==x*x+z*z and h*h==x*x+y*y and not qs(F)
    mx=Q(g*h+y*z,D*D)
    N=Q(x*y*z,2*D**3)
    # The two irrational twists have negative norm.
    assert (z*x)**2-h*h*F==-(D*y)**2 and (x*y)**2-g*g*F==-(D*z)**2
    if ks(mx*N,Q(0),F): return False
    if ks(Q(x*x*y*z+g*h*F),Q(h*x*y+g*z*x),F): return False
    chars=[(1+mx)*(1+sgn*Q(x,D)) for sgn in (1,-1)]
    assert not any(qs(v) for v in chars)
    assert not ks(chars[0],Q(0),F)
    print("signed double classes",chars,"mod 43",[v.numerator*pow(v.denominator,-1,43)%43 for v in chars])
    row=anti=fourth=None
    for p in range(5,limit+1,2):
        if any(p%i==0 for i in range(2,isqrt(p)+1)) or not (x*y*z*D*F*g*h)%p: continue
        rt={i*i%p:i for i in range(p)}
        if F%p not in rt: continue
        f=rt[F%p]
        X,Y,Z,L,G,H=[i*pow(D,-1,p)%p for i in (x,y,z,f,g,h)]
        C,V=(G*H+Y*Z)%p,(G*H-Y*Z)%p
        if row is None:
            v=group(p,C)[0](C,V,True)
            if v: row=p,f,C,V,v
        if anti is None or fourth is None:
            M=X*Y*Z*pow(2,-1,p)%p
            test,vals=group(p,M)
            a,b=-(L*H+X*Z)*pow(Y,-1,p)%p,-(L*G+X*Y)*pow(Z,-1,p)%p
            if anti is None:
                r=test(a,b,True)
                if r: anti=p,f,M,a,b,r
            signed=[s*s*pow(4,-1,p)%p for s in (L+G+H,L-G-H,-L+G-H,-L-G+H)]
            if fourth is None and len(set(signed))==4 and not set(signed).intersection(vals):
                fourth=p,f,M,signed,sorted(vals)
        if row and anti and fourth:
            print("quadratic control",box,"face squared",F)
            print("rational row",row,"anti-invariant points",anti,"no fourth",fourth)
            return True
    print("incomplete",box,row,anti,fourth)
    return False


def torsion_check():
    for p,expect in [(3,[4,16,64]),(5,[8,32,640])]:
        total=1+sum(1 for i in range(p) for j in range(p) if (j*j-i**3+i)%p==0)
        ans=[]
        a=p+1-total
        q=p
        for _ in range(3):
            ans.append(q+1-a)
            a,q=a*a-2*q,q*q
        assert ans==expect
        print("E1 cardinalities",p,ans)
    assert 42*pow(29,-1,11)%11==6 and 6 not in {a*a%11 for a in range(11)}


if __name__=="__main__":
    torsion_check()
    assert find(600)
    for box in [(104,672,153,697),(117,520,756,925),(840,448,495,1073),(495,952,264,1105)]:
        if quadratic(box,1100):
            assert box==(104,672,153,697)
            break
    else: raise RuntimeError("no control")

