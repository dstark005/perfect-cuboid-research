# Top-1 core + live-territory tilt: 5-attempt greedy, T=700*4^r, cap 27.5, mild damp, omega pen, live bonus
def propose(rng):
    lg=[1.0,1.585,2.322,2.807,3.459,3.700,4.087,4.248,4.524,4.858,4.954,5.209,5.358,5.426,5.555,5.728,5.882,5.930,6.066,6.150,6.189,6.299,6.383,6.476,6.599]
    lf=[0.0,1.585,0.737,0.485,0.363,0.290,0.241,0.206,0.180,0.160,0.144,0.131,0.120,0.112,0.104,0.098,0.092,0.087,0.083,0.079,0.075,0.072,0.069,0.066,0.064]
    rough=3 if rng.random()<0.96 else 2
    cap=27.5-1.5*rng.random()**1.5
    T=700.0*(4.0**rng.random())
    sq=2 if rng.random()<0.60 else 1
    mx=[12,5,4,4,4,3,3,3]+[sq]*17
    bon=[0.0,1.35,1.0,2.2,2.2,0.5,0.0,2.3,0.0,0.35,0.0,0.0,0.50,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0]
    best_pat=None; best_total=-1.0
    for _ in range(5):
        jit=[0.85+0.25*rng.random() for _ in range(25)]
        pat=[0]*25
        pat[0]=4; pat[3]=1; pat[4]=1; pat[7]=1
        bits=4.0+lg[3]+lg[4]+lg[7]
        w=7.0*3.0*3.0*3.0
        omega=4
        total=0.0
        while True:
            best=-1; bs=0.0; bf=1.0
            # mild linear damping + live-territory bonus: live share grows ~0.024 per bit above 24
            over=max(0.0, bits-24.0)
            damp=max(0.55, 1.0-0.010*over)
            live=0.005*over
            for i in range(25):
                a=pat[i]
                if a>=mx[i]: continue
                k=a if i==0 else a+1
                if k>=25: continue
                f=(2.0*k+1.0)/(2.0*k-1.0)
                if w*f>T or bits+lg[i]>cap: continue
                omf=(omega+1)**(-0.14) if (a==0 and i>0) else 1.0
                v=(lg[i]+bon[i]+live-(0.85 if a==0 and i>0 else 0.0))*damp
                s=jit[i]*v*omf/lf[k] if lf[k]>0 else 0.0
                if s>bs: bs=s; best=i; bf=f
            if best<0: break
            if pat[best]==0 and best>0: omega+=1
            pat[best]+=1; w*=bf; bits+=lg[best]
            total+=bs
        if total>best_total:
            best_total=total; best_pat=pat[:]
    return best_pat, rough