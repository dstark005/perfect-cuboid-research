# Top-performer core: even x, rough=3 (85%), smooth bits ~19-22, seed 7/11/19, fill by value-per-partner-cost with jitter
def propose(rng):
    lg=[1.0,1.585,2.322,2.807,3.459,3.700,4.087,4.248,4.524,4.858,4.954,5.209,5.358,5.426,5.555,5.728,5.882,5.930,6.066,6.150,6.189,6.299,6.383,6.476,6.599]
    lf=[0.0,1.585,0.737,0.485,0.363,0.290,0.241,0.206,0.180,0.160,0.144,0.131,0.120]
    rough=3 if rng.random()<0.85 else 2
    # Dynamic cap: lower average smooth bits to keep edges cheaper
    cap=(22.5 if rough==3 else 28.5)-3.0*rng.random()**1.5
    # Partner window: target 400-2500 partners (density optimum)
    T=400.0*6.0**rng.random()
    sq=2 if rng.random()<0.5 else 1
    mx=[11,4,3,3,3,2,2,2]+[sq]*17
    bon=[0.0,0.5,0.3]+[0.0]*22  # Mild bonus for 3,5
    jit=[0.6+0.8*rng.random() for i in range(25)]
    pat=[0]*25
    pat[0]=4  # Always 16|x
    pat[3]=1; pat[4]=1; pat[7]=1  # Seed 7, 11, 19
    bits=4.0+lg[3]+lg[4]+lg[7]  # 14.514
    w=7.0*3.0*3.0*3.0  # 189
    while True:
        best=-1; bs=0.0; bf=1.0
        for i in range(25):
            a=pat[i]
            if a>=mx[i]: continue
            k=a if i==0 else a+1
            f=(2.0*k+1.0)/(2.0*k-1.0)
            if w*f>T or bits+lg[i]>cap: continue
            v=lg[i]+bon[i]-(0.7 if a==0 and i>0 else 0.0)
            s=jit[i]*v/lf[k] if lf[k]>0 else 0.0
            if s>bs: bs=s; best=i; bf=f
        if best<0: break
        pat[best]+=1; w*=bf; bits+=lg[best]
    return pat, rough