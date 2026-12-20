"""Check the unreduced binary ladder, squarefree parts and the fixed-cosine sextic."""
from math import gcd
from sage.all import ZZ, QQ, PolynomialRing

R = PolynomialRing(ZZ, "t")
t = R.gen()
base = (2*t,1+t*t)

def twice(P):
    u,v = P
    return 4*u*v*(v*v-u*u),(v*v+u*u)**2

def odd(P,Q):
    u,v = P
    z,w = Q
    return base[1]*(u*w-z*v)**2,base[0]*(v*w+u*z)**2

def ladder(n):
    a,b=base,twice(base)
    for bit in bin(n)[3:]:
        if bit=="0":
            a,b=twice(a),odd(a,b)
        else:
            a,b=odd(a,b),twice(b)
    return a

def norm(p):
    return sum(abs(c) for c in p)

def odd_degree(p):
    p=p.change_ring(QQ)
    return sum(f.degree() for f,e in p.squarefree_decomposition() if e%2)

def main(limit=16):
    table=[None]+[ladder(i) for i in range(1,limit+1)]
    for n,(a,b) in enumerate(table[1:],1):
        assert max(a.degree(),b.degree())<=9*n*n
        assert max(norm(a),norm(b))<=2**(9*n*n)
        # Test multiplication separately by the chord recurrence.
        if n>=3:
            u,v=table[n-1]
            z,w=table[n-2]
            assert a*z*(v*base[1]+u*base[0])**2==b*w*(u*base[1]-v*base[0])**2
    print("binary multipliers checked through",limit)
    cases=minimum=0
    for a,(u,v) in enumerate(table[1:],1):
        for b,(z,w) in enumerate(table[1:a],1):
            if gcd(a,b)!=1:
                continue
            num,den=v*w-u*z,v*w
            g=num.gcd(den)
            num,den=num//g,den//g
            k=(a*a+b*b)//(2 if a*b%2 else 1)
            assert max(num.degree(),den.degree()+2)<=20*k
            assert max(norm(num),norm(den))<=2**(37*k)
            branches=odd_degree(num)+odd_degree(den)+(num.degree()-den.degree())%2
            predicted=2*(a*a+b*b-(2 if a*b%2 else 1))
            assert branches>=predicted>=8,(a,b,branches,predicted)
            cases+=1
            minimum+=int(branches==predicted)
            if (a,b) in [(2,1),(3,1),(3,2),(5,2),(7,3),(16,15)]:
                print("indices",a,b,"branches",branches,"genus",branches//2-1)
    print("coprime pairs",cases,"meeting lower bound exactly",minimum)
    sextics=0
    for b in range(2,32):
        for a in range(1,b):
            if gcd(a,b)!=1:
                continue
            g=(b*b-a*a*t**4)*(b*b-a*a*t**2)
            assert g.degree()==6 and odd_degree(g)==6
            assert max(abs(c) for c in g)<=b**4
            sextics+=1
    print("fixed cosine sextics",sextics)
    print("all face genus checks passed")

if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
