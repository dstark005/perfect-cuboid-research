from cuboid_dependence import *
def odd(n):
 return n//(n&-n)
def delta(u):
 a,b=u.numerator,u.denominator
 return odd(a*b*(b*b-a*a))
def data(R):
 x,y,z,D=R
 return odd(gcd(x,y)*gcd(x,z)*gcd(D,y)*gcd(D,z)*(gcd(x,D)*gcd(y,z))**2)
def extras(R):
 x,y,z,D=R
 g,k=isqrt(x*x+z*z),isqrt(x*x+y*y)
 return tuple(map(odd,(gcd(g,k),gcd(x,y*y-z*z),gcd(D,y*y-z*z))))
def check(R):
 c,v=recover(R)
 e=extras(R)
 assert gcd(delta(c),delta(v))==data(R)*prod(e)**2,(R,e)
 return e
if __name__=="__main__":
 ct=Counter()
 for row in Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]:
  R=tuple(map(abs,map(int,row.split()[:4])))
  ct[tuple(i>1 for i in check(R))]+=1
 print(ct)
