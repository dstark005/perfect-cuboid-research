import time, random
from math import isqrt
random.seed(1)
def int_roots(al,be,ga):
    D=be*be-4*al*ga
    if D<0: return []
    r=isqrt(D)
    if r*r!=D: return []
    out=[]
    for s in (r,-r):
        num=-be+s
        if num%(2*al)==0:
            Z=num//(2*al)
            if Z>0: out.append(Z)
    return out
m=999999; m2=m*m; N=300000
tr=[(random.randrange(1,m2)|1, random.randrange(1,m2)|1, random.randrange(1,m2)|1) for _ in range(N)]
t=time.perf_counter()
for a,b,c in tr:
    int_roots(a*a+b*b-c*c, -2*m2, (m2//a)**2+(m2//b)**2-(m2//c)**2)
dt=time.perf_counter()-t; print(f"python int_roots: {N/dt:.3e}/s per core")
