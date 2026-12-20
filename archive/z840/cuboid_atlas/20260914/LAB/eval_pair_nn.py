#!/usr/bin/env python3
"""Re-score a saved pair NN by float64 logits (avoids sigmoid saturation ties) on a test pair universe."""
import argparse,json
import numpy as np,torch
from pair_scoreboard import load,new_only,score
from train_pair_nn import Net,prep

ap=argparse.ArgumentParser();ap.add_argument('--train');ap.add_argument('--model');ap.add_argument('--test');ap.add_argument('--out');ap.add_argument('--device',default='cuda:0')
a=ap.parse_args();dev=torch.device(a.device)
tr=new_only(load(a.train));keep=tr['x']<(1<<31);tr={k:(v[keep] if isinstance(v,np.ndarray) and v.shape[:1]==keep.shape else v) for k,v in tr.items()}
te=new_only(load(a.test),100000000000);names=list(tr['feature_names'])
ntr,ctr,stats=prep(tr,names);nte,cte,_=prep(te,names,stats)
model=Net(ntr.shape[1],ctr.shape[1]).to(dev);model.load_state_dict(torch.load(a.model,map_location=dev));model.eval()
out=[]
with torch.no_grad():
    for i in range(0,len(nte),65536):out.append(model(nte[i:i+65536].to(dev),cte[i:i+65536].to(dev)).double().cpu())
z=torch.cat(out).numpy()[:,0]
res={}
res['all types'],n=score(te,z)
for t,name in zip((1,2,3,4),('Euler brick','face cuboid','edge cuboid','imaginary edge')):res[name],_=score(te,z,[t])
r=[res['Euler brick'],res['face cuboid']]
fit=float(np.mean([np.sqrt(r[0][b]['recall']*r[1][b]['recall']) for b in ('0.0001','0.001','0.01')]))
json.dump({'test':a.test,'ranking':'float64 logits of any-object head','distinct_test_objects':n,'fitness':fit,'results':res},open(a.out,'w'),indent=1)
print(json.dumps({'fitness':fit,**{k:{b:round(v[b]['recall'],4) for b in v} for k,v in res.items()}}))
