"""A modular sieve on the intersection with the computed section.
All affine signs, branch points and the point at infinity are included.
Run with Sage Python, passing the degrees for the saved vectors.
"""
import sys
from itertools import product
from pathlib import Path
from sage.all import ZZ, prime_range
from cuboid_dense_check import positions, rad


def graph(q):
    roots={i:[] for i in range(q)}
    for t in range(q):
        roots[t*t%q].append(t)
    for u in range(q):
        v=(pow(u,257,q)+3*(u-1))%q
        for r in product(*(roots[a%q] for a in rad(u,v))):
            yield r+(1,)
    # At z=0 the homogeneous equation forces x=0, so normalize y=1.
    for a,b,c in product((1,q-1),repeat=3):
        yield (0,1,a,0,b,c,0)


def check(h):
    A=list(map(ZZ,Path(__file__).with_name('cuboid_dense_h%d.txt'%h).read_text().split()))
    m=len(A)
    cols=positions(h)
    assert m==len(cols)
    B=max(map(abs,A))
    H=((ZZ(529)**m-1)//(m*B)).nth_root(h,truncate_mode=True)[0]
    assert m*B*H**h < ZZ(529)**m <= m*B*(H+1)**h
    print('h',h,'m',m,'max height by mB inequality',H)
    for q0 in prime_range(5,401):
        q=int(q0)
        if q==23:
            continue
        n=full=inf=0
        for row in graph(q):
            x,y,a,b,c,d,z=row
            assert all((u-v)%q==0 for u,v in
                       ((a*a,x*x+y*y),(b*b,x*x+z*z),(c*c,y*y+z*z),(d*d,a*a+z*z)))
            X=x*x%q
            Y=y*y%q
            Z=z*z%q
            assert ((Y-3*(X-Z))*pow(Z,256,q)-pow(X,257,q))%q==0
            mf=[1]
            for v in row[:6]:
                mf.extend([v*r%q for r in mf])
            value=sum(int(v%q)*mf[mask]*X**i*Y**j*z**(h-2*i-2*j-mask.bit_count())
                      for v,(mask,i,j) in zip(A,cols))
            if value%q==0:
                break
            n+=1
            full+=int(all(row))
            inf+=int(z==0)
        else:
            if full and inf==8:
                print('exclusion prime',q,'total normalized rows',n,'all nonzero',full,
                      'at infinity',inf,'zero section values 0')
                return
    raise AssertionError('no modular obstruction with nondegenerate controls found')


for arg in sys.argv[1:]:
    check(int(arg))
