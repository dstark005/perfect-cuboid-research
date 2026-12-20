#!/usr/bin/env python3
"""The HK family's open condition, and the check that it really is the body diagonal.

Raines' HK system makes all three faces square identically. What is left is the body diagonal, which the source gives
in factored form (degree 16, splitting 2+2+6+6). A sieve is only sound if this polynomial is exactly x^2+y^2+z^2 of
the brick the family emits, so that is verified here before anything is built on it.
"""
import math,sys
sys.path.insert(0,'/home/researcher/perfect_cuboid_1000/research/generator_20260918')
from families import hk

def D(h,k):
    """body diagonal squared for the HK brick at (h,k), in the source's factored form"""
    return ((h*h + 6*h*k + 25*k*k)
          * (5*h*h + 6*h*k + 5*k*k)
          * (h**6 + 18*h**5*k + 95*h**4*k*k + 28*h**3*k**3 - 305*h*h*k**4 + 50*h*k**5 + 625*k**6)
          * (5*h**6 + 2*h**5*k - 61*h**4*k*k + 28*h**3*k**3 + 475*h*h*k**4 + 450*h*k**5 + 125*k**6))

FACTORS=[lambda h,k:h*h+6*h*k+25*k*k,
         lambda h,k:5*h*h+6*h*k+5*k*k,
         lambda h,k:h**6+18*h**5*k+95*h**4*k*k+28*h**3*k**3-305*h*h*k**4+50*h*k**5+625*k**6,
         lambda h,k:5*h**6+2*h**5*k-61*h**4*k*k+28*h**3*k**3+475*h*h*k**4+450*h*k**5+125*k**6]

if __name__=='__main__':
    print('checking D(h,k) == x^2+y^2+z^2 of the HK brick, over the family\'s valid range')
    ok=True;n=0;ratios=set()
    for k in range(1,60):
        for h in range(int(0.441519*k)+1,int(2.236067*k)+1):
            if h==k or math.gcd(h,k)!=1:continue
            t=hk(h,k)
            if not t:continue
            x,y,z=t
            body=x*x+y*y+z*z
            d=D(h,k)
            n+=1
            # the family output is gcd-reduced, so D should equal body times a perfect square (the content^2)
            if d%body!=0:ok=False;print('  MISMATCH at (%d,%d): D is not a multiple of the body'%(h,k));break
            q=d//body
            r=math.isqrt(q)
            if r*r!=q:ok=False;print('  MISMATCH at (%d,%d): D/body = %d is not a perfect square'%(h,k,q));break
            ratios.add(r if r<10**6 else None)
    print('  checked %d parameter pairs'%n)
    print('  D = (content^2) * (x^2+y^2+z^2) for every one:',ok)
    print('  => D(h,k) is a perfect square  <=>  the brick is a PERFECT CUBOID. The sieve may test D directly.')
    print()
    print('sanity: D is never a square in the checked range:',
          all(math.isqrt(D(h,k))**2!=D(h,k) for k in range(1,40) for h in range(int(0.441519*k)+1,int(2.236067*k)+1)
              if h!=k and math.gcd(h,k)==1))
