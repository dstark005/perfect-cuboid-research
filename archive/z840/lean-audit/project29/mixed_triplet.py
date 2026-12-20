from sage.all import *
from math import gcd,lcm
for m,u,v in [(609,QQ(410881)/400,-QQ(19263321)/113569),(145,QQ(21025)/144,-QQ(3364)/169),(210,QQ(63525)/289,QQ(-84))]:
 u=u/m;v=v/m
 x=(u*v+1)/(u-v);k=(u+v)/(u-v);g=(1-u*v)/(u-v)
 y=(1-g*g).sqrt();z=(1-k*k).sqrt()
 D=lcm(*[i.denominator() for i in [x,y,z,g,k]])
 x,y,z,g,k=[int(i*D) for i in [x,y,z,g,k]]
 print(m,'row',x,y,z,D,g,k,'val', [ZZ(i).valuation(2) for i in [x,y,z]])
 print('pairwise gcds',[(t,ZZ(t).squarefree_part()) for t in [gcd(x,D),gcd(y,D),gcd(z,D),gcd(x,y),gcd(x,z),gcd(y,z)]])
 print('opp',ZZ(y*y+z*z).is_square(),'sf',ZZ(y*y+z*z).squarefree_part())
