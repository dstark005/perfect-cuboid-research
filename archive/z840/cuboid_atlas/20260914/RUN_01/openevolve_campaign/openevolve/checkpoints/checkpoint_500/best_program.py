# Even x, 16|x, seed 7/11/19, rough=3 at 90%, smooth bits ~25-27, partner 500-3000, value-per-partner-cost with omega penalty
def propose(rng):
    lg=[1.0,1.585,2.322,2.807,3.459,3.700,4.087,4.248,4.524,4.858,4.954,5.209,5.358,5.426,5.555,5.728,5.882,5.930,6.066,6.150,6.189,6.299,6.383,6.476,6.599]
    lf=[0.0,1.585,0.737,0.485,0.363,0.290,0.241,0.206,0.180,0.160,0.144,0.131,0.120,0.112,0.104,0.098,0.092,0.087,0.083,0.079,0.075,0.072,0.069,0.066,0.064]
    rough=3 if rng.random()<0.90 else 2
    cap=(26.5 if rough==3 else 31.5)-3.5*rng.random()**1.5
    T=500.0*(6.0**rng.random())
    sq=2 if rng.random()<0.60 else 1
    mx=[11,5,4,4,4,3,3,3]+[sq]*17
    bon=[0.0,1.0,0.6,1.5,1.4,0.2,0.0,1.5]+[0.0]*17
    jit=[0.55+0.90*rng.random() for i in range(25)]
    pat=[0]*25
    pat[0]=4; pat[3]=1; pat[4]=1; pat[7]=1
    bits=4.0+lg[3]+lg[4]+lg[7]
    w=7.0*3.0*3.0*3.0
    omega=4
    while True:
        best=-1; bs=0.0; bf=1.0
        for i in range(25):
            a=pat[i]
            if a>=mx[i]: continue
            k=a if i==0 else a+1
            f=(2.0*k+1.0)/(2.0*k-1.0)
            if w*f>T or bits+lg[i]>cap: continue
            om_pen=0.32*(0.5 if a>0 else 1.0)
            v=lg[i]+bon[i]-(0.8 if a==0 and i>0 else 0.0)-om_pen
            s=jit[i]*v/lf[min(k,24)]
            if s>bs: bs=s; best=i; bf=f
        if best<0: break
        if pat[best]==0 and best>0: omega+=1
        pat[best]+=1; w*=bf; bits+=lg[best]
    return pat, rough