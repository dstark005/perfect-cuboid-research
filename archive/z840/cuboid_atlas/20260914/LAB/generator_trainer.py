#!/usr/bin/env python3
"""PatternBoost-style generator: a small transformer over edge factorization patterns.

Sequence per edge = exponents of the 25 primes <= 97 (clipped to 15) followed by the count of larger
prime factors (0..4). Training set each cycle = seed patterns (real object edges from Rathbun) plus
patterns of edges where the hunt found NEW objects (up-weighted), so the generator drifts toward what
actually works in unexplored territory. Each cycle fine-tunes from the previous checkpoint, samples a
fresh batch of patterns and writes generator/patterns_vNNNN.json atomically for hunt_loop.py.
"""
import argparse,json,math,time
from pathlib import Path
import numpy as np,torch,torch.nn as nn

L=26;V=16

_RU={'t':0,'v':None}


def run_until(path,default):
    """Live end time: RUN_UNTIL.json {"until_utc": ISO-8601} next to the run directory overrides the start-up end time.
    Re-read every 30 s, and every 2 s within a minute of stopping, so a campaign can be extended or shortened
    without restarting anything."""
    import time as _t,json as _j
    from datetime import datetime as _dt
    now_=_t.time();eff=_RU['v'] if _RU['v'] is not None else default
    if now_-_RU['t']>30 or (now_>eff-60 and now_-_RU['t']>2):
        _RU['t']=now_
        try:_RU['v']=_dt.fromisoformat(_j.loads(open(path).read())['until_utc'].replace('Z','+00:00')).timestamp()
        except Exception:_RU['v']=None
    return _RU['v'] if _RU['v'] is not None else default


class GPT(nn.Module):
    def __init__(s,d=192,layers=4,heads=4):
        super().__init__()
        s.tok=nn.Embedding(V+1,d);s.pos=nn.Embedding(L+1,d)
        s.blocks=nn.ModuleList([nn.TransformerEncoderLayer(d,heads,4*d,0.1,batch_first=True,norm_first=True) for _ in range(layers)])
        s.norm=nn.LayerNorm(d);s.head=nn.Linear(d,V)
        s.register_buffer('mask',torch.triu(torch.full((L+1,L+1),float('-inf')),1))
    def forward(s,idx):
        T=idx.shape[1];h=s.tok(idx)+s.pos(torch.arange(T,device=idx.device))
        for b in s.blocks:h=b(h,src_mask=s.mask[:T,:T])
        return s.head(s.norm(h))


def encode(p):return [min(e,15) for e in p['pattern']]+[min(p['rough'],4)]


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--seeds',required=True);ap.add_argument('--hunt',required=True)
    ap.add_argument('--hours',type=float,default=12);ap.add_argument('--cycle-minutes',type=float,default=20)
    ap.add_argument('--steps',type=int,default=1500);ap.add_argument('--samples',type=int,default=20000);ap.add_argument('--device',default='cuda:0')
    ap.add_argument('--out',required=True)
    a=ap.parse_args();dev=torch.device(a.device);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    seeds=json.load(open(a.seeds));S=np.array([encode(p) for p in seeds],dtype=np.int64);Sw=np.array([p['weight'] for p in seeds])
    model=GPT().to(dev);opt=torch.optim.AdamW(model.parameters(),lr=3e-4,weight_decay=0.01)
    deadline0=time.time()+a.hours*3600;version=len(list(out.glob('patterns_v*.json')))
    DL=lambda:run_until(out.parent/'RUN_UNTIL.json',deadline0)
    ck=out/'model.pt'
    if ck.exists():model.load_state_dict(torch.load(ck,map_location=dev))
    log=open(out/'trainer_log.jsonl','a')
    while time.time()<DL():
        t0=time.time()
        new=[];newx=set()
        for obj in [Path(h)/'objects.jsonl' for h in a.hunt.split(',')]:
          if not obj.exists():continue
          for line in open(obj):
                o=json.loads(line)
                if o['status']!='NEW' or not o.get('factors') or o['x'] in newx:continue
                newx.add(o['x']);fac={int(p):e for p,e in o['factors']}
                SM=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97]
                new.append({'pattern':[fac.get(p,0) for p in SM],'rough':sum(e for p,e in fac.items() if p>97)})
        X=S;W=Sw
        if new:
            N=np.array([encode(p) for p in new],dtype=np.int64)
            share=min(0.5,0.03*len(N))   # new finds earn training mass: 3% per distinct edge, capped at 50%
            X=np.concatenate([S,N]);W=np.concatenate([Sw,np.full(len(N),Sw.sum()*share/(1-share)/len(N))])
        prob=torch.tensor(W/W.sum());Xt=torch.from_numpy(X)
        model.train();losses=[]
        for step in range(a.steps):
            idx=torch.multinomial(prob,512,replacement=True);seq=Xt[idx].to(dev)
            inp=torch.cat([torch.full((len(seq),1),V,device=dev),seq[:,:-1]],1)
            loss=nn.functional.cross_entropy(model(inp).reshape(-1,V),seq.reshape(-1))
            opt.zero_grad();loss.backward();opt.step();losses.append(float(loss.detach()))
        model.eval();pats=[]
        with torch.no_grad():
            seq=torch.full((a.samples,1),V,device=dev)
            for t in range(L):
                logits=model(seq)[:,-1,:]
                if t==L-1:logits[:,5:]=-1e9
                nxt=torch.multinomial(torch.softmax(logits,-1),1);seq=torch.cat([seq,nxt],1)
        for row in seq[:,1:].cpu().numpy():pats.append({'pattern':[int(v) for v in row[:25]],'rough':int(row[25])})
        version+=1;tmp=out/f'.patterns_v{version:04d}.tmp';tmp.write_text(json.dumps({'version':version,'trained_on_new_edges':len(new),'patterns':pats}))
        tmp.replace(out/f'patterns_v{version:04d}.json');torch.save(model.state_dict(),ck)
        rec={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'version':version,'loss_first':losses[0],'loss_last':float(np.mean(losses[-50:])),
             'seed_patterns':len(S),'new_edges':len(new),'seconds':time.time()-t0}
        log.write(json.dumps(rec)+'\n');log.flush();print(json.dumps(rec),flush=True)
        while time.time()<min(DL(),t0+a.cycle_minutes*60):time.sleep(10)


if __name__=='__main__':main()
