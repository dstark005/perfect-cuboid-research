# Stabilize high-yield regions: refined rough mix, adaptive weight scaling, and stronger necessary-prime enforcement
def propose(rng):
    lg=[1.0,1.585,2.322,2.807,3.459,3.700,4.087,4.248,4.524,4.858,4.954,5.209,5.358,5.426,5.555,5.728,5.882,5.930,6.066,6.150,6.189,6.299,6.383,6.476,6.599]
    pr=[0,0,0,.66,.66,.59,.50,.51,.44,.42,.38,.37,.34,.33,.31,.30,.27,.28,.25,.24,.25,.23,.22,.22,.21]
    cap=[0.0,26.0,19.3,12.6]
    def pick(d):
        u=rng.random(); s=0.0
        for i,v in enumerate(d):
            s+=v
            if u<=s: return i
        return len(d)-1
    r=rng.random()
    # Rough distribution tuned to object-edge stats: 52% r1, 36% r2, 12% r3
    rough=1 if r<0.52 else (2 if r<0.88 else 3)
    # Smooth bits budget: slightly lower for r2/r3 to avoid oversized partner lists
    mb=22.5+8.0*rng.random()-1.9*rough
    if mb>cap[rough]: mb=cap[rough]
    # Weight target: scale down for higher rough to keep smooth part manageable
    W=370.0*(9.2**rng.random())/(2.5**(rough-1) if rough>0 else 1.0)
    pat=[0]*25
    # Even edges: 28% odd, 72% even (divisible by 16)
    if rng.random()<0.28:
        pat[0]=0
    else:
        pat[0]=4+pick([.48,.26,.14,.07,.03,.015,.005])
    # 3 exponent: bias toward 2 (9 divides)
    pat[1]=pick([.17,.23,.38,.14,.05,.03])
    # 5 exponent: moderate
    pat[2]=pick([.45,.36,.14,.03,.02])
    bits=pat[0]+1.585*pat[1]+2.322*pat[2]
    # Cap bits to rough level
    while bits>cap[rough] and pat[2]>0:
        pat[2]-=1; bits-=2.322
    w=(2.0*pat[0]+1.0 if pat[0] else 1.0)*(2.0*pat[1]+1.0)*(2.0*pat[2]+1.0)
    # Boost necessary-condition primes: 7, 11, 19, 13, 17
    pr2=list(pr)
    pr2[4]=0.92   # 7
    pr2[5]=0.76   # 13
    pr2[7]=0.82   # 11
    pr2[8]=0.64   # 17
    pr2[16]=0.70  # 19
    # Greedy prime addition with diversity
    while w<W and bits<mb:
        best=-1; bs=0.0
        for i in range(3,25):
            if bits+lg[i]>mb: continue
            # Encourage adding primes with low current exponent
            s=pr2[i]*rng.random()*(2.0/(2.0*pat[i]+1.0))/lg[i]
            if s>bs: bs=s; best=i
        if best<0: break
        pat[best]+=1
        w*=(2.0*pat[best]+1.0)/(2.0*pat[best]-1.0)
        bits+=lg[best]
    # Enforce necessary primes if missing and within limit
    lim=min(mb+1.5, cap[rough])
    for t in (4,7,16):
        if pat[t]==0 and bits+lg[t]<=lim:
            pat[t]+=1; bits+=lg[t]
    # Odd edges: ensure at least 3 distinct small odd primes
    if pat[0]==0:
        cnt=sum(1 for i in range(3,12) if pat[i]>0)
        if cnt<3:
            for i in (4,7,5,6,8,16):
                if bits+lg[i]<=lim:
                    pat[i]+=1; bits+=lg[i]
                    if sum(1 for j in range(3,12) if pat[j]>0)>=3: break
    # Adjust rough level if smooth bits are too high for that rough level
    while rough>1 and bits>cap[rough]:
        rough-=1
    if rough==0 and bits<18.0:
        rough=1
    return pat, min(rough,3)