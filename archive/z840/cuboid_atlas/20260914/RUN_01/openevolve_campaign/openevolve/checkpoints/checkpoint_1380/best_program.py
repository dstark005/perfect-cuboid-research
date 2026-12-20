# 6-attempt greedy: T=690*4^r, cap 27.4, strong 7/11/19 bonuses, live-territory tilt, gentle damping
def propose(rng):
    lg=[1.0,1.585,2.322,2.807,3.459,3.700,4.087,4.248,4.524,4.858,4.954,5.209,5.358,5.426,5.555,5.728,5.882,5.930,6.066,6.150,6.189,6.299,6.383,6.476,6.599]
    lf=[0.0,1.585,0.737,0.485,0.363,0.290,0.241,0.206,0.180,0.160,0.144,0.131,0.120,0.112,0.104,0.098,0.092,0.087,0.083,0.079,0.075,0.072,0.069,0.066,0.064]
    rough=3 if rng.random()<0.96 else 2
    cap=(27.4 if rough==3 else 31.0)-1.6*rng.random()**1.5
    T=690.0*(4.0**rng.random())
    sq=2 if rng.random()<0.55 else 1
    mx=[12,5,4,4,4,3,3,3]+[sq]*17
    bon=[0.0,1.40,1.05,2.25,2.25,0.55,0.0,2.35,0.0,0.35,0.0,0.0,0.50,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0]
    best_pat=None; best_tot=-1.0
    for attempt in range(6):
        jit=[0.80+0.30*rng.random() for _ in range(25)]
        pat=[0]*25
        pat[0]=4 if attempt%2==0 else 3
        pat[3]=1; pat[4]=1; pat[7]=1
        bits=pat[0]*1.0+lg[3]+lg[4]+lg[7]
        w=(7.0 if pat[0]==4 else 5.0)*3.0*3.0*3.0
        omega=4; tot=0.0
        while True:
            best=-1; bs=0.0; bf=1.0
            damp=1.0-0.010*max(0.0,bits-23.0)
            live=0.008*max(0.0,bits-24.0)
            for i in range(25):
                a=pat[i]
                if a>=mx[i]: continue
                k=a if i==0 else a+1
                if k>=25: continue
                f=(2.0*k+1.0)/(2.0*k-1.0)
                if w*f>T or bits+lg[i]>cap: continue
                omf=(omega+1)**(-0.13) if (a==0 and i>0) else 1.0
                v=(lg[i]+bon[i]+live-(0.80 if a==0 and i>0 else 0.0))*damp
                s=jit[i]*v*omf/lf[k] if lf[k]>0 else 0.0
                if s>bs: bs=s; best=i; bf=f
            if best<0: break
            if pat[best]==0 and best>0: omega+=1
            pat[best]+=1; w*=bf; bits+=lg[best]; tot+=bs
        if tot>best_tot: best_tot=tot; best_pat=pat[:]
    return best_pat, rough