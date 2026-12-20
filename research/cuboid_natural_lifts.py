"""Run in the project directory with Sage's Python. No search intervals."""
from itertools import combinations
from math import comb, gcd, log2
from pathlib import Path
from sage.all import ZZ, Zmod, PolynomialRing, matrix

def schedules():
    plans = [
        (11,6999950000,16,928,271,543,544,[1,1,1,1,1,1,1,1,9,60,284,1,1,1,1,1,4,12,31,71,148,280]),
        (12,447968000000000000,2**34,2**39,259,519,521,
         [1,1,1,4,3454,368014,12159220,184241395,1618409593,9565709217,42012389517,146855274791,
          3153696,17277395,75719164,276046240,862858031,2367871461,5812279680,12951034226,26497951061,50203185946,88500299066,144759713530])]
    for s,u,a,R,l,v,w,g in plans:
        assert len(g)==2*s and a+sum(g)==R and min(g)>0
        M=[((u+t-1)//t)**k for k,t in enumerate(g,1)]
        A=sum(M[:s])
        B=sum(comb(2*s,k)*m for k,m in enumerate(M,1))
        E=2*B+2*A*A
        assert A<2**l and B<2**v and E<2**w
        assert B<comb(2**(l+1)+2,2) and A+2**(l+1)<2**(l+2)
        print('length',s,'reserve',a,'log2(A,B,exceptions)',*(log2(t) for t in (A,B,E)))

def first_slot():
    # On x=z^2 take y=x^2 + p^i (z^3-1)/(z-1) + p^(i+1) z.
    # Use a nonconstant residue field Frobenius, with distinct z and -z.
    count=zero=canonical=0
    for p in (3,7,11):
        k=5
        R=PolynomialRing(Zmod(p**k),'u')
        W=R.quotient(R.gen()**2+1,'w')
        v=W.gen()
        def pair(w):
            f=w.lift()
            return [int(f[j]) for j in range(2)]
        def digits(w):
            # First expand in Teichmuller powers of p, then apply Frobenius
            # to recover Witt slots (not ordinary base-p digits).
            ans=[]
            for j in range(k):
                a,b=pair(w)
                t=(a%p)+(b%p)*v
                lift=t**(p**(2*k))
                assert lift**(p*p)==lift
                ans.append((a%p,(-1)**j*b%p))
                a,b=pair(w-lift)
                assert a%p==b%p==0
                w=W(a//p)+(b//p)*v
            return ans
        for a,b in [(0,1),(1,1),(2,0),(-1,0),(1,0),(2,1)]:
            for j in (0,1,2):
                z=a+b*v+p*j*(2+v)
                x=z*z
                f=z*z+z+1
                for i in range(k+1):
                    y=x*x+(p**i)*f+(p**(i+1))*z
                    e=digits(y-x*x)
                    assert e[:i]==[(0,0)]*min(k,i)
                    if i==k:
                        canonical+=1
                        continue
                    A,B=pair(f**(p**i))
                    assert e[i]==(A%p,B%p)
                    zero+=e[i]==(0,0)
                    count+=1
    assert zero>0
    print('first residuals',count,'including cancellations',zero,'all slots zero controls',canonical)

def determinant():
    # affine parabola Y=X^2, chosen additional root sqrt(X)=t
    # degree k times 1,t, with the monomials X^a Y^b, 0<=a<=1
    tested=0
    for k in range(1,7):
        m=4*k+2
        powers=sorted(2*a+4*b+r for b in range(k+1) for a in (0,1)
                      for r in (0,1) if a+b<=k)
        assert powers==list(range(m))
        for q in (7,13,31):
            for s in (1,2):
                ts=[s+j*q for j in range(m)]
                val=matrix(ZZ,[[t**a for a in powers] for t in ts]).det().valuation(q)
                assert val==comb(m,2)+sum((ZZ(j-i)).valuation(q)
                                          for i,j in combinations(range(m),2))
                tested+=1
    k=2**280
    for r in range(7):
        for e in list(range(1,66))+[2**259-1,2**259]:
            m=2**r*(comb(k+2,2)-comb(k-e+2,2))
            assert (31*(m-1)>1000*(2*k+r+1))==(e*2**r>=65)
    print('Vandermonde checks',tested,'determinant cut tested on both sides')

def vertices():
    # Each record has only the two designated face conditions.
    n=proper=0
    lines=Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]
    for line in lines:
        x,y,z,D=map(abs,map(int,line.split()[:4]))
        assert x*x+y*y+z*z==D*D and gcd(x,y,z)==1
        lengths=(x,y,z,D)
        for i,j in combinations(range(4),2):
            v=[0]*3
            others=sorted({0,1,2}-{i,j})
            v[others[0]]=1
            if j==3:
                v[others[1]]=-1
            g=gcd(lengths[i],lengths[j])
            u=lengths[others[0]]**2
            assert gcd(u,g)==1 and all((t*t-u*b)%(g*g)==0 for t,b in zip(lengths,v))
            for h in (1,2,5):
                def F(a,b,c):
                    return ((x**(2*h)*b**h-y**(2*h)*a**h)
                         +3*(y**(2*h)*c**h-z**(2*h)*b**h)
                         +5*(z**(2*h)*a**h-x**(2*h)*c**h))
                assert F(x*x,y*y,z*z)==0 and F(*v)%(g*g)==0
                n+=1
                proper+=g>1 and F(*v)!=0
    assert len(lines)==98 and proper
    print('two-face records',len(lines),'vertex divisibilities',n,'nontrivial',proper)

if __name__=='__main__':
    schedules()
    first_slot()
    determinant()
    vertices()
    print('all natural lift controls passed')
