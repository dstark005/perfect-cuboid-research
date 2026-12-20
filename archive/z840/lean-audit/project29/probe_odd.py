from cuboid_dependence import *
def odd(n):
 return n//(n&-n)
def delta(u):
 a,b=u.numerator,u.denominator
 return odd(a*b*(b*b-a*a))
def data(R):
 x,y,z,D=R
 return odd(gcd(x,y)*gcd(x,z)*gcd(D,y)*gcd(D,z)*(gcd(x,D)*gcd(y,z))**2)
for row in Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]:
 R=tuple(map(abs,map(int,row.split()[:4])))
 c,v=recover(R)
 if gcd(delta(c),delta(v))!=data(R):print(R,gcd(delta(c),delta(v)),data(R))
