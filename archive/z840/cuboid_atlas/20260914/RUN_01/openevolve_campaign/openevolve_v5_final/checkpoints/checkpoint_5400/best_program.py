# Cap smooth part by size ceiling, equalize partner count, and boost rough=2/3 diversity with stricter valid caps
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
    # slightly favor rough=2 to improve diversity and validity
    rough=1 if r<0.52 else (2 if r<0.90 else 3)
    mb=22.0+8.5*rng.random()-1.8*rough
    if mb>cap[rough]: mb=cap[rough]
    W=360.0*(9.5**rng.random())/(2.7**(rough-1))
    pat=[0]*25
    # odd x makes both partners even, so the parity rule is free; otherwise pay for 16|x (E8)
    if rng.random()<0.25:
        pat[0]=0
    else:
        pat[0]=4+pick([.50,.25,.13,.07,.03,.015,.005])
    # 3|leg is automatic in every triple, so only 9|x is worth buying
    pat[1]=pick([.16,.22,.38,.15,.06,.03])
    pat[2]=pick([.46,.35,.14,.03,.02])
    bits=pat[0]+1.585*pat[1]+2.322*pat[2]
    while bits>cap[1] and pat[2]>0:
        pat[2]-=1; bits-=2.322
    w=(2.0*pat[0]+1.0 if pat[0] else 1.0)*(2.0*pat[1]+1.0)*(2.0*pat[2]+1.0)
    pr2=list(pr)
    # Boost necessary primes more aggressively, especially 7, 11, 19
    pr2[4]=0.95; pr2[5]=0.78; pr2[6]=0.70; pr2[7]=0.85; pr2[8]=0.60; pr2[16]=0.68
    while w<W and bits<mb:
        best=-1; bs=0.0
        for i in range(3,25):
            if bits+lg[i]>mb: continue
            s=pr2[i]*rng.random()*(2.0/(2.0*pat[i]+1.0))/lg[i]
            if s>bs: bs=s; best=i
        if best<0: break
        pat[best]+=1
        w*=(2.0*pat[best]+1.0)/(2.0*pat[best]-1.0)
        bits+=lg[best]
    lim=mb+1.8
    if lim>cap[1]: lim=cap[1]
    for t in [4,7,16]:
        if pat[t]==0 and bits+lg[t]<=lim:
            pat[t]+=1; bits+=lg[t]
    if pat[0]==0:
        cnt=sum(1 for i in range(3,12) if pat[i]>0)
        if cnt<3:
            for i in [4,7,5,6,8,16]:
                if bits+lg[i]<=lim:
                    pat[i]+=1; bits+=lg[i]
                    if sum(1 for j in range(3,12) if pat[j]>0)>=3: break
    # more aggressive rough bump when smooth bits low
    if rough==1 and bits<=16.0 and rng.random()<0.35: rough=2
    if rough==2 and bits<=10.0 and rng.random()<0.25: rough=3
    while rough>1 and bits>cap[rough]: rough-=1
    return pat, rough