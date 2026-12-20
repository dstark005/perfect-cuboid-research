import sys
X0,X1=int(sys.argv[1]),int(sys.argv[2])
def fac(x):
    fs={};d=3
    while d*d<=x:
        while x%d==0: fs[d]=fs.get(d,0)+1;x//=d
        d+=2
    if x>1: fs[x]=fs.get(x,0)+1
    return fs
L=0;P=0;n3=0
for x in range(X0|1,X1,2):
    t=1
    for e in fac(x).values(): t*=2*e+1
    n=(t-1)//2
    if n<3: n3+=1; continue
    L+=n; P+=n*(n-1)//2
print("EXACT legs=%d pairs=%d  (x skipped n<3: %d)"%(L,P,n3))
