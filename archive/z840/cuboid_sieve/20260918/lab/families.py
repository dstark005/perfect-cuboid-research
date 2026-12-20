#!/usr/bin/env python3
"""Open parametric families that generate Euler bricks (body cuboids) with NOTHING tested.

Every family here makes all three faces perfect squares identically in the parameters, so each parameter choice hands
back a brick for the cost of evaluating a polynomial. What is left open is the body diagonal - a degree-16 polynomial
that must be a perfect square for the brick to be a perfect cuboid, and for which no proof of impossibility is known.

Included (all OPEN):
  hk        Raines' HK system (2004), degree 8. NOTE the published integer form in unsolvedproblems.org/S59.pdf has
            two typos: x is missing a factor 8, and "(3k+5k)" in y should read "(3h+5k)". Corrected here.
  b1..b5    Bremner's five degree-8 systems, Rocky Mountain J. Math. 18 (1988) 119-120.
Excluded on purpose (PROVED never perfect, kept only as controls):
  saunderson        Saunderson/Euler 1740; Pocklington 1914, Spohn 1972.
  saunderson_dual   its derived cuboid; Chein 1977.
"""
import math

def _norm(x,y,z):
    x,y,z=abs(x),abs(y),abs(z)
    if 0 in (x,y,z):return None
    g=math.gcd(math.gcd(x,y),z)
    return tuple(sorted((x//g,y//g,z//g)))

# ---------------------------------------------------------------- open families
def hk(h,k):
    """Raines HK. Valid range: gcd(h,k)=1, 0.441518*k < h < 2.236068*k, h != k."""
    x=8*h*k*(h-k)*(h+k)*(h-5*k)*(h+5*k)*(h+3*k)*(3*h+5*k)
    y=(h-k)*(h+3*k)*(h-5*k)*(3*h+5*k)*(h*h+2*h*k+5*k*k)*(h*h+10*h*k+5*k*k)
    z=4*(5*k*k-h*h)*(h*h+2*h*k+5*k*k)**2*(h*h+10*h*k+5*k*k)
    return _norm(x,y,z)

def b1(A):
    return _norm(4*(2*A-1)*(A*A-2*A-1)*(A**3+A*A-A+1),
                 (A-1)**2*(A+3)*(A*A-2*A-1)*(A**3+A*A+3*A-1),
                 2*A*(A-1)*(A+1)*(A+3)*(2*A-1)*(A*A-A+2))
def b2(A):
    return _norm(4*(2*A*A+2*A-1)*(3*A*A-2*A+1)*(A**3+3*A*A-A-1),
                 (A+1)*(A*A+6*A-3)*(3*A*A-2*A+1)*(A**3-A*A-5*A+1),
                 2*A*(A-1)*(A*A+A+2)*(A*A+6*A-3)*(2*A*A+2*A-1))
def b3(A):
    return _norm(A*(A*A-4*A-8)*(3*A*A+8*A+6)*(A**3+4*A*A-4),
                 -2*(A+1)*(A+2)*(A*A+A+2)*(A*A-4*A-8)*(2*A*A+2*A-1),
                 -4*(2*A*A+2*A-1)*(3*A*A+8*A+6)*(A**3-4*A-2))
def b4(A):
    return _norm(A*A*(A-4)*(A*A-2)*(A**3-4*A*A+8*A-4),
                 -2*A*(A-1)*(A-2)*(A-4)*(2*A-1)*(A*A-A+2),
                 -4*(2*A-1)*(A*A-2)*(A**3-4*A*A+4*A-2))
def b5(A):
    return _norm(8*A*(A-2)*(A+2)*(A-4)*(3*A+2)*(A*A-A+2),
                 (A-2)**2*(3*A+2)*(A*A+4*A-4)*(A**3-6*A*A-4*A-8),
                 4*A*A*(A-4)*(A*A+4*A-4)*(A**3-2*A*A+4*A+8))

# ---------------------------------------------------------------- proved dead (controls only)
def saunderson(u,v,w):
    return _norm(u*abs(4*v*v-w*w),v*abs(4*u*u-w*w),4*u*v*w)

OPEN={'hk':hk,'b1':b1,'b2':b2,'b3':b3,'b4':b4,'b5':b5}
DEAD={'saunderson':saunderson}

def is_square(n):
    if n<0:return False
    r=math.isqrt(n);return r*r==n

def check(t):
    """exact verification that a triple really is an Euler brick, and whether it is perfect"""
    x,y,z=t
    faces=(is_square(x*x+y*y),is_square(x*x+z*z),is_square(y*y+z*z))
    return all(faces),faces,is_square(x*x+y*y+z*z)

if __name__=='__main__':
    print('validating every family against the worked examples in the sources')
    KNOWN=[('hk',(5,3),(1008,1100,1155)),('hk',(2,1),(19604,55440,62205)),('hk',(9,5),(617419,835380,946608)),
           ('b1',(2,),(85,132,720)),('b2',(2,),(1755,4576,6732)),('b3',(2,),(187,1020,1584)),
           ('b4',(3,),(140,480,693)),('b5',(3,),(8789,10560,17748)),
           ('saunderson',(3,4,5),(44,117,240)),('saunderson',(5,12,13),(828,2035,3120))]
    ok=True
    for name,args,expect in KNOWN:
        f=OPEN.get(name) or DEAD[name]
        got=f(*args)
        brick,faces,perfect=check(got) if got else (False,None,False)
        match=got==tuple(sorted(expect))
        ok&=brick and match
        print('  %-11s%-12s -> %-34s brick=%s matches source=%s'%(name,args,got,brick,match))
    print('VALIDATION','PASS' if ok else 'FAIL')
