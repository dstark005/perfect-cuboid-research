#!/usr/bin/env python3
"""loop_reform_verify.py -- independent verification of the research loop's two-integer-condition
reformulation of the perfect cuboid (loop_control/GLOBAL_FRONTIER.md, "THE PROBLEM IN TWO INTEGER
CONDITIONS" + "SHARPENING").

CLAIM. A perfect cuboid exists iff there are POSITIVE integers m,n,c,r,s,M,N with
    m^2+n^2 = c^2, gcd(m,n)=1, gcd(r,s)=1, r>s>0,
    (1) rs(mr+ns)(nr+ms) = M^2
    (2) c^2(r^2-s^2)^2 + 4M^2 = N^2
with the cuboid  X = 2M, Y = m*Delta, Z = n*Delta  (Delta = r^2-s^2), face diagonals
mR+2nrs, nR+2mrs, c*Delta  (R = r^2+s^2), space diagonal N.

CONSEQUENCE claimed: with A=mr+ns, B=nr+ms, Q=A^2+B^2 = c^2 R + 4mnrs, one has
    c^2(r^2-s^2)^2 + 4rsAB = R*Q,     so (2) <=> R*Q = N^2 <=> sf(R) = sf(Q),
and then d = sf(R) divides gcd(R,4mn).  ==> NECESSARY FILTER:  sf(r^2+s^2) | 4mn.
"""
import math, sys, random
from sympy import factorint
def issq(v):
    if v < 0: return False
    r = math.isqrt(v); return r*r == v
def sf(v):
    out = 1
    for p,e in factorint(v).items():
        if e % 2: out *= p
    return out

print("== 1. the identity  c^2(r^2-s^2)^2 + 4 r s A B = R*Q  (symbolic) ==")
import sympy as sp
m_,n_,c_,r_,s_ = sp.symbols('m n c r s')
A_ = m_*r_+n_*s_; B_ = n_*r_+m_*s_; R_ = r_**2+s_**2; Q_ = A_**2+B_**2
lhs = c_**2*(r_**2-s_**2)**2 + 4*r_*s_*A_*B_
diff = sp.expand(lhs - R_*Q_)
diff_mod = sp.simplify(diff.subs(c_**2, m_**2+n_**2))
print("   lhs - R*Q  after substituting c^2 = m^2+n^2 :", sp.expand(diff_mod))
print("   Q == c^2*R + 4*m*n*r*s ?", sp.expand(Q_ - ((m_**2+n_**2)*R_ + 4*m_*n_*r_*s_)) == 0)

print("\n== 2. the cuboid reconstruction: do all four square conditions hold given (1),(2)? ==")
mr_,nr_,cr_,rr_,sr_,MM,NN = sp.symbols('m n c r s M N')
D_ = rr_**2-sr_**2; RR_ = rr_**2+sr_**2
X_ = 2*MM; Y_ = mr_*D_; Z_ = nr_*D_
tests = {
 "X^2+Y^2 = (m R + 2 n r s)^2": X_**2+Y_**2-(mr_*RR_+2*nr_*rr_*sr_)**2,
 "X^2+Z^2 = (n R + 2 m r s)^2": X_**2+Z_**2-(nr_*RR_+2*mr_*rr_*sr_)**2,
 "Y^2+Z^2 = (c D)^2":            Y_**2+Z_**2-(cr_*D_)**2,
 "X^2+Y^2+Z^2 = N^2":            X_**2+Y_**2+Z_**2-NN**2,
}
sub1 = {MM**2: rr_*sr_*(mr_*rr_+nr_*sr_)*(nr_*rr_+mr_*sr_)}          # condition (1)
for name,expr in tests.items():
    e = sp.expand(expr)
    e = e.subs(MM**2, sub1[MM**2])
    e = sp.expand(e.subs(NN**2, cr_**2*(rr_**2-sr_**2)**2 + 4*sub1[MM**2]))   # condition (2)
    e = sp.expand(e.subs(cr_**2, mr_**2+nr_**2))
    print(f"   {name:32s} -> residual {sp.simplify(e)}")
