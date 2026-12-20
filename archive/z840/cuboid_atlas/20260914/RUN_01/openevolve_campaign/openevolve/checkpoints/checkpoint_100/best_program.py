# Rough 3 nearly always (model +2.08), even x only (odd x <= 1e13 is never live), smooth bits pinned 19-23 under the rough-3 realizability cap, and those bits bought at the lowest partner price: 97^2 / 89^2 squares and a tall 2-power (lean mode, ~1000-1500 partners) or 7/11/19 seeded at a bonus price (rule mode, ~3000-8000 partners)
def propose(rng):
    lg=[1.0,1.585,2.322,2.807,3.459,3.700,4.087,4.248,4.524,4.858,4.954,5.209,5.358,5.426,5.555,5.728,5.882,5.930,6.066,6.150,6.189,6.299,6.383,6.476,6.599]
    lf=[0.0,1.585,0.737,0.485,0.363,0.290,0.241,0.206,0.180,0.160,0.144,0.131,0.120]  # log2((2k+1)/(2k-1))
    rough=3 if rng.random()<0.88 else 2
    cap=(23.05 if rough==3 else 29.7)-4.0*rng.random()**1.5   # smooth bits so 3 (or 2) primes >97 still fit under 1e13
    lean=rng.random()<0.65
    if lean:
        N=900.0*(4.5**rng.random())          # target total partners incl. rough primes: 900..4000
    else:
        N=4000.0*(3.0**rng.random())         # 4000..12000, room for 7/11/19 plus one big prime
    T=2.0*N/3**rough                         # smooth multiplier budget (2a-1)*prod(2b+1)
    mx=[11,4,3,3,3,2,2,2]+[2]*17             # exponent caps (object-table tails)
    bon=[0.0]*25
    pat=[0]*25; pat[0]=4; w=7.0; bits=4.0    # 2^4 base so 16 | x; multiplier (2a-1)=7
    if not lean:
        for t in (3,4,7):                    # 7, 11, 19: seed at 70% each, bonus for the rest of the fill
            bon[t]=1.5+2.0*rng.random()
            if rng.random()<0.7 and bits+lg[t]<=cap:
                pat[t]=1; w*=3.0; bits+=lg[t]
    jit=[0.7+0.6*rng.random() for i in range(25)]
    while True:
        best=-1; bs=0.0
        for i in range(25):
            a=pat[i]
            if a>=mx[i]: continue
            k=a if i==0 else a+1             # multiplier step (2k+1)/(2k-1)
            if w*(2*k+1.0)/(2*k-1.0)>T or bits+lg[i]>cap: continue
            v=lg[i]+bon[i]-(0.6 if (i>0 and a==0) else 0.0)   # bits, rule bonus, omega penalty on a new prime
            s=jit[i]*v/lf[k]                 # value per log2(partners)
            if s>bs: bs=s; best=i
        if best<0: break
        k=pat[best] if best==0 else pat[best]+1
        pat[best]+=1; w*=(2*k+1.0)/(2*k-1.0); bits+=lg[best]
    return pat, rough