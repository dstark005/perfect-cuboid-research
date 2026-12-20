# EVOLVE-BLOCK-START
# Empirical 2/3/5 bases, rough skewed to 1, greedy gain-per-bit fill with weight & bits caps.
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
    rough=0 if r<0.03 else (1 if r<0.55 else (2 if r<0.90 else 3))
    W=350.0*(10.0**rng.random())
    if rough==0: W*=2.5
    mb=25.0+12.0*rng.random()-1.0*rough
    pat=[0]*25
    pat[0]=pick([.28,0.0,.29,.13,.15,.10,.05,.015,.005])
    pat[1]=pick([.27,.31,.25,.12,.04,.01])
    pat[2]=pick([.46,.35,.15,.03,.01])
    w=(2*pat[0]+1.0 if pat[0] else 1.0)*(2*pat[1]+1)*(2*pat[2]+1)
    bits=pat[0]+1.585*pat[1]+2.322*pat[2]
    while w<W and bits<mb:
        best=-1; bs=0.0
        for i in range(3,25):
            if bits+lg[i]>mb: continue
            s=pr[i]*rng.random()*(2.0/(2*pat[i]+1.0))/lg[i]
            if s>bs: bs=s; best=i
        if best<0: break
        pat[best]+=1
        w*=(2*pat[best]+1.0)/(2*pat[best]-1.0)
        bits+=lg[best]
    if rough==0 and bits<23.0: rough=1
    return pat, min(rough,3)
# EVOLVE-BLOCK-END
