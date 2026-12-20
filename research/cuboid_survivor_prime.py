"""A tangent test at the primes of B. Run on saved tuples, never scan B.
PARI only provides a small rational witness for a conic. Its equation is
checked before use. No result depends on a failed conic search.
"""
from collections import Counter
from math import gcd,isqrt
from pathlib import Path
from sympy import factorint, sqrt_mod, isprime
from cypari2 import Pari

gp=Pari()
def chi(x,p):
    a=pow(int(x),(p-1)//2,p)
    return -1 if a==p-1 else a

def solve(m,d):
    if d==1:return 1,1,0
    t=gp(f'qfsolve([{m},0,0;0,1,0;0,0,-{d}])')
    if t.type()!='t_COL':return None
    c,b,a=map(int,t)
    assert gcd(a,b,c)==1 and d*a*a==b*b+m*c*c and a
    return a,b,c

def screen(m,d,p):
    if p%8!=1 or m%p==0:return None
    qs=list(factorint(m))
    split=all(chi(q,p)==1 for q in qs)
    extra=d==1 and m%2 and all(chi(q,p)==(-1)**(q//2) for q in qs)
    if not (split or extra):return None
    assert chi(m,p)==chi(d,p)==1
    abc=solve(m,d)
    if abc is None:return None
    a,b,c=abc
    i=int(sqrt_mod(-1,p))
    t=int(sqrt_mod(m*pow(d,-1,p),p))
    assert (i*i+1)%p==0 and (d*t*t-m)%p==0
    signs={chi(m*(a+s*c*t)*(1+k*i),p) for s in (-1,1) for k in (-1,1)}
    signs.discard(0)
    assert len(signs)==1
    if signs=={-1}:return ('split' if split else 'odd',p,abc,i,t)
    return None

def test(A,B,m):
    d=(1+A%2)*gcd(m,B)
    return [z for p in factorint(B) if (z:=screen(m,d,p))]

def independent_controls():
    controls=0
    for line in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        x,y,z,D=map(abs,map(int,line.split()[:4]))
        g,k=isqrt(x*x+z*z),isqrt(x*x+y*y)
        assert g*g==D*D-y*y and k*k==D*D-z*z
        m=1
        for p,e in factorint(g*k+y*z).items():
            if e%2:m*=p
        w=gcd(x,D)
        assert not test(x//w,D//w,m)
        controls+=1
    assert controls==98
    print('two-face controls passed',controls)

if __name__=='__main__':
    assert __debug__ and isprime(3041)
    for m,d,p in [(21,1,3041),(21,1,3529)]:
        print('sample certificate',m,d,screen(m,d,p))
        assert screen(m,d,p)
    independent_controls()
    counts=Counter()
    replay=set(Path('cuboid_cutoff_replay_100m.txt').read_text().splitlines())
    lines=Path('cuboid_cutoff_linear_100m.txt').read_text().splitlines()
    assert len(lines)==len(set(lines))==16891 and len(replay)==8
    for line in lines:
        A,B,m=map(int,line.split())
        d=(1+A%2)*gcd(m,B)
        hits=test(A,B,m)
        if not hits:continue
        counts['union']+=1
        if line in replay:counts['in_replay']+=1
        if d==1:counts['d1']+=1
        else:counts['d_other']+=1
        for name in {h[0] for h in hits}:counts[name]+=1
        print('reject A B m d',A,B,m,d,'certificates',hits)
    print('archived linear tuples',len(lines),'common-content tuples',len(replay))
    print('rejections',dict(counts),'among last eight',counts['in_replay'])
