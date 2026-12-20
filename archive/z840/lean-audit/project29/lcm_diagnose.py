from math import gcd,isqrt
from collections import Counter
cs=Counter()
for line in open("lcm10m.txt"):
 if not line.startswith("survivor"):continue
 l,x,C,K=map(int,line.split()[5:])
 a=gcd(l*l,C);b=gcd(C,x*x)
 G=C//(a*b)
 if G*a*b!=C:continue
 cs["integral"]+=1
 F=isqrt(l*l-x*x)
 if gcd(gcd(x,F),C)!=1:cs["redundant"]+=1;continue
 cs["primitive"]+=1
 if isqrt(G)**2==G:cs["square"]+=1; print(l,x,C,K,G)
 if all(isqrt(gcd(l*l,K+sign*x*F))**2==gcd(l*l,K+sign*x*F) for sign in [-1,1]):cs["rootpair"]+=1
print(cs)
