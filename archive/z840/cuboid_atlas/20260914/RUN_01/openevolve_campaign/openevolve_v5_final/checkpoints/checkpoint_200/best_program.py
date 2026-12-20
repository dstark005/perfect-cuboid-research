# Target proven-rule primes (7,11,19,9,16) explicitly, tighter smooth budget, higher rough
def propose(rng):
    lg=[1.0,1.585,2.322,2.807,3.459,3.700,4.087,4.248,4.524,4.858,4.954,5.209,5.358,5.426,5.555,5.728,5.882,5.930,6.066,6.150,6.189,6.299,6.383,6.476,6.599]
    pr=[0,0,0,.66,.66,.59,.50,.51,.44,.42,.38,.37,.34,.33,.31,.30,.27,.28,.25,.24,.25,.23,.22,.22,.21]
    def pick(d):
        u=rng.random(); s=0.0
        for i,v in enumerate(d):
            s+=v
            if u<=s: return i
        return len(d)-1
    r=rng.random()
    rough=0 if r<0.03 else (1 if r<0.48 else (2 if r<0.90 else 3))
    W=350.0*(9.0**rng.random())
    if rough==0: W*=3.5
    mb=21.0+8.0*rng.random()-1.8*rough
    pat=[0]*25
    # Even edges: ensure 16 divides (E8 rule)
    pat[0]=pick([.15,0.0,.15,.10,.30,.20,.06,.03,.01])
    if pat[0]==1: pat[0]=4
    if pat[0]>0 and pat[0]<4: pat[0]=4
    # 3: bias to exponent 2 (9 divides) to pass nine_divides rule
    pat[1]=pick([.20,.28,.34,.12,.05,.01])
    pat[2]=pick([.44,.36,.15,.03,.02])
    w=(2.0*pat[0]+1.0 if pat[0] else 1.0)*(2.0*pat[1]+1.0)*(2.0*pat[2]+1.0)
    bits=pat[0]+1.585*pat[1]+2.322*pat[2]
    # Boost primes that pass necessary conditions: 7(idx4),11(idx7),19(idx16)
    pr2=list(pr)
    pr2[4]=0.85; pr2[7]=0.75; pr2[16]=0.60; pr2[5]=0.70; pr2[8]=0.55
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
    # Ensure 7, 11, 19 appear (proven rules)
    for target in [4, 7, 16]:
        if pat[target]==0 and bits+lg[target]<=mb+1:
            pat[target]+=1; bits+=lg[target]
    # Odd edges: ensure >=3 distinct small primes
    if pat[0]==0:
        cnt=sum(1 for i in range(3,12) if pat[i]>0)
        if cnt<3 and bits<mb:
            for i in [4,7,5,6,8,16]:
                if bits+lg[i]<=mb:
                    pat[i]+=1; bits+=lg[i]
                    if sum(1 for j in range(3,12) if pat[j]>0)>=3: break
    if rough==0 and bits<18.0: rough=1
    return pat, min(rough,3)