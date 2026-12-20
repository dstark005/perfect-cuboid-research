from cuboid_dependence import *
import math
for ix,(m,ac,gc) in enumerate([(609,'[841,16820]','[-567,5292]'),(145,'[841/4,17661/8]','[-144,204]'),(210,'[490,9800]','[-150,1800]')]):
    if ix<2:continue
    E=curve(m)
    A,G=gp(ac),gp(gc)
    print('m',m,'natural pairings',E.ellheightmatrix([A,G]),flush=True)
    lst=[]
    for i in range(7):
        for j in range(-24,25):
            if (i==0 and j<=0) or j%2:continue
            R=E.elladd(E.ellmul(A,i),E.ellmul(G,j))
            h=cosine(m,R)
            if h<=0 or not sq(m*h) or h.denominator.bit_length()>2500:continue
            for a,b,v in lst:
                det=i*b-j*a
                if not det or not sq((1+h)*(1-v)):continue
                box=decode(h,v)
                role,k=profile(box)
                if (role,k[0],k[2:])!=(ix,2,(1,21,20,1,1,29)):continue
                W=2 if ix==2 else 1
                print(ix,k[1],(i,j,a,b),det,'Wabsent',not (W*j%det==0 and W*b%det==0),'bits',box[3].bit_length(), flush=True)
            lst.append((i,j,h))
