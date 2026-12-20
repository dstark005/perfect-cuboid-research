from cuboid_dependence import *
from math import gcd,log2
for m,a,g,i,j in [(609,'[841,16820]','[-567,5292]',1,0),(145,'[841/4,17661/8]','[-144,204]',1,0),(210,'[490,9800]','[-150,1800]',2,0)]:
 E=curve(m);A,G=gp(a),gp(g)
 def den(P):
    return cosine(m,E.ellmul(P,2)).numerator
 def order(W,M):
    return next((i for i in range(1,101) if den(E.ellmul(W,i))%M==0),None)
 c=[20,21,29][[609,145,210].index(m)]
 M=21*5*29*c
 if c%2==0:M//=4
 print(m,'odd core divisor',M,'orders of A,G to O under double',order(A,M),order(G,M))
