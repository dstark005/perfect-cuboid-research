#!/usr/bin/env python3
"""V100 neural pair-priority model with the same exact scoreboard as every other method.

Train rows: pair universe with x < 2^31 (new-at-scale labels). Early stopping: validation band
[2^31, 2^32) (fitness = mean recall at budgets 1e-4..1e-2 for Euler bricks and face cuboids).
Report: untouched test band [1e11, 2e11], never used for any choice.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
import torch,torch.nn as nn

from pair_scoreboard import load,new_only,score

CAT_FEATURES=['y_mod8','z_mod8','x_mod8','y_mod3','z_mod3','y_mod5','z_mod5','v2y','v2z']


def prep(U,names,stats=None):
    X=U['X'].astype(np.float32).copy()
    ci=[names.index(n) for n in CAT_FEATURES]
    cats=np.clip(X[:,ci],0,15).astype(np.int64)
    num=np.delete(X,ci,axis=1)
    if stats is None:stats=(num.mean(0),num.std(0)+1e-6)
    num=(num-stats[0])/stats[1]
    return torch.from_numpy(num),torch.from_numpy(cats),stats


class Net(nn.Module):
    def __init__(self,nnum,ncat,width=512,depth=4):
        super().__init__()
        self.emb=nn.ModuleList([nn.Embedding(16,8) for _ in range(ncat)])
        self.inp=nn.Linear(nnum+8*ncat,width)
        self.blocks=nn.ModuleList([nn.Sequential(nn.LayerNorm(width),nn.Linear(width,width*2),nn.GELU(),nn.Linear(width*2,width)) for _ in range(depth)])
        self.out=nn.Sequential(nn.LayerNorm(width),nn.Linear(width,5))   # any-object + 4 type heads
    def forward(self,num,cat):
        h=self.inp(torch.cat([num]+[e(cat[:,i]) for i,e in enumerate(self.emb)],1))
        for b in self.blocks:h=h+b(h)
        return self.out(h)


def fitness(U,p):
    r=[score(U,p,[t])[0] for t in (1,2)]
    return float(np.mean([np.sqrt(r[0][b]['recall']*r[1][b]['recall']) for b in ('0.0001','0.001','0.01')]))


def predict(model,num,cat,dev,bs=65536):
    out=[]
    with torch.no_grad():
        for i in range(0,len(num),bs):
            z=model(num[i:i+bs].to(dev),cat[i:i+bs].to(dev));out.append(torch.sigmoid(z).cpu())
    z=torch.cat(out).numpy()
    return z[:,0],z


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--train');ap.add_argument('--val');ap.add_argument('--test')
    ap.add_argument('--out',required=True);ap.add_argument('--epochs',type=int,default=30);ap.add_argument('--device',default='cuda:0')
    ap.add_argument('--status');a=ap.parse_args()
    torch.manual_seed(0);np.random.seed(0);dev=torch.device(a.device)
    tr=new_only(load(a.train));keep=tr['x']<(1<<31);tr={k:(v[keep] if isinstance(v,np.ndarray) and v.shape[:1]==keep.shape else v) for k,v in tr.items()}
    va=new_only(load(a.val),1<<31);te=new_only(load(a.test),100000000000)
    names=list(tr['feature_names'])
    ntr,ctr,stats=prep(tr,names);nva,cva,_=prep(va,names,stats);nte,cte,_=prep(te,names,stats)
    lab=tr['label'];y=np.zeros((len(lab),5),dtype=np.float32);y[:,0]=lab>0
    for t in range(1,5):y[:,t]=lab==t
    w=tr['weight'].astype(np.float64);pos=lab>0
    w[pos]*=w[~pos].sum()/pos.sum()/w[pos].mean();w=(w/w.mean()).astype(np.float32)
    # sample rows in proportion to weight (the weights span ~10 orders of magnitude)
    probs=torch.from_numpy(w/w.sum())
    yt=torch.from_numpy(y)
    model=Net(ntr.shape[1],ctr.shape[1]).to(dev)
    opt=torch.optim.AdamW(model.parameters(),lr=1e-3,weight_decay=1e-4)
    steps=400;bs=8192;best=(-1,None,None);hist=[]
    for ep in range(a.epochs):
        model.train();t0=time.time();tot=0
        for s in range(steps):
            idx=torch.multinomial(probs,bs,replacement=True)
            z=model(ntr[idx].to(dev),ctr[idx].to(dev))
            loss=nn.functional.binary_cross_entropy_with_logits(z,yt[idx].to(dev))
            opt.zero_grad();loss.backward();opt.step();tot+=float(loss)
        model.eval();pv,_=predict(model,nva,cva,dev);fv=fitness(va,pv)
        hist.append({'epoch':ep,'loss':tot/steps,'val_fitness':fv,'seconds':time.time()-t0})
        if fv>best[0]:best=(fv,ep,{k:v.detach().cpu().clone() for k,v in model.state_dict().items()})
        if a.status:Path(a.status).write_text(json.dumps({'state':'TRAINING','history':hist,'best_val_fitness':best[0],'best_epoch':best[1]},indent=1))
        print(json.dumps(hist[-1]),flush=True)
    model.load_state_dict(best[2]);model.eval()
    pt,_=predict(model,nte,cte,dev)
    res={}
    res['all types'],n=score(te,pt)
    for t,name in zip((1,2,3,4),('Euler brick','face cuboid','edge cuboid','imaginary edge')):res[name],_=score(te,pt,[t])
    report={'state':'DONE','model':'residual MLP 4x512, 5 heads, weighted sampling','best_epoch':best[1],'best_val_fitness':best[0],
            'history':hist,'test_band':'[1e11,2e11] new-at-scale objects','distinct_test_objects':n,'test_results':res}
    Path(a.out).write_text(json.dumps(report,indent=1))
    if a.status:Path(a.status).write_text(json.dumps(report,indent=1))
    torch.save(best[2],str(Path(a.out).with_suffix('.pt')))
    print(json.dumps({'best_epoch':best[1],'val':best[0],'test_all':res['all types']}))


if __name__=='__main__':main()
