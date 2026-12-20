#!/usr/bin/env python3
"""Pair-level scoreboard: recall of distinct 6-of-7 objects vs fraction of all pair tests spent.

Rows are examined in descending priority; a negative row stands for `weight` untested pairs with
the same features. Models are fit on the train pair universe only and scored on the test band.
"""
import json,sys
import numpy as np

BUDGETS=[1e-5,1e-4,1e-3,1e-2,1e-1]


def load(p):
    z=np.load(p);return {k:z[k] for k in z.files}


def score(U,priority,types=None):
    pos=U['label']>0;cost=np.where(pos,1.0,U['weight'])
    if types is not None:
        keep=np.isin(U['label'],types)|~pos;cost=np.where(pos&~keep,1.0,cost);pos=pos&keep
    # pessimistic ties: within equal priority every negative row is examined before any positive
    order=np.lexsort((pos.astype(np.int8),-priority))
    cum=np.cumsum(cost[order]);total=cost[~pos].sum()+pos.sum()
    objs=U['obj'][order];isp=pos[order]
    ordpos=np.nonzero(isp)[0]                       # ranks of positive rows, ascending
    _,first_idx=np.unique(objs[ordpos],return_index=True)   # earliest rank of each distinct object
    ranks=np.sort(ordpos[first_idx]);n=len(first_idx)
    out={}
    for b in BUDGETS:
        idx=np.searchsorted(cum,b*total,side='right');rec=np.searchsorted(ranks,idx)/n
        out[f'{b:g}']={'recall':round(float(rec),5),'lift':round(float(rec/b),1)}
    return out,n


def new_only(U,fixed_lo=None):
    """Keep a positive only if its object is entirely new at the scale of the scan: smallest side >= band
    start (fixed band start for the test; dyadic band of x for training). Others become cost-1 negatives."""
    import json as _j
    from pathlib import Path as _P
    cache=_P(__file__).resolve().parent/'data'/'rathbun_ss.npy'
    if cache.exists():ss=np.load(cache)
    else:
        ss=np.array([int(_j.loads(l)['source_ss']) for l in open('/home/researcher/perfect_cuboid_1000/research/nearmiss_catalogue_20260908/external/rathbun_2020.jsonl')],dtype=np.int64)
        np.save(cache,ss)
    U=dict(U);lab=U['label'].copy();w=U['weight'].copy()
    for r in np.nonzero(lab>0)[0]:
        lo=fixed_lo if fixed_lo is not None else 1<<(int(U['x'][r]).bit_length()-1)
        if ss[int(U['obj'][r])]<lo:lab[r]=0;w[r]=1.0
    U['label']=lab;U['weight']=w;return U


def main():
    tr=load(sys.argv[1]);te=load(sys.argv[2]);names=list(te['feature_names'])
    if len(sys.argv)>3 and sys.argv[3]=='--new-only':
        tr=new_only(tr);te=new_only(te,json.loads(str(te['meta']))['lo'])
    f=lambda U,n:U['X'][:,names.index(n)]
    rows={'random (expected)':{f'{b:g}':{'recall':b,'lift':1.0} for b in BUDGETS}}
    heur={'largest gcd(y,z) first':f(te,'log2gcd_yz'),'closest partner sizes first':-np.abs(f(te,'log2ratio')),
          'mirror allocations first':f(te,'frac_mirror_alloc'),
          'exact primitive filter, then random':f(te,'primitive')+1e-3*np.random.default_rng(0).random(len(te['label'])),
          'exact primitive filter, then closest sizes':f(te,'primitive')*1e3-np.abs(f(te,'log2ratio'))}
    for k,v in heur.items():rows[k],n=score(te,v)
    from sklearn.ensemble import HistGradientBoostingClassifier
    ytr=(tr['label']>0).astype(int)
    # balance classes inside the weights so the rare positives are learnable; ranking is what is scored
    w=tr['weight'].copy();w[ytr==1]*=w[ytr==0].sum()/max(1,ytr.sum())/w[ytr==1].mean()
    m=HistGradientBoostingClassifier(max_iter=400,learning_rate=0.05,max_leaf_nodes=63,l2_regularization=1.0,random_state=0)
    m.fit(tr['X'],ytr,sample_weight=w/w.mean())
    pg=m.predict_proba(te['X'])[:,1]
    rows['gradient boosting on pair allocation features (trained x<2^32)'],n=score(te,pg)
    heur_best=f(te,'primitive')*1e3-np.abs(f(te,'log2ratio'))
    for t,name in zip((1,2,3,4),('Euler brick','face cuboid','edge cuboid','imaginary edge')):
        rows[f'[{name} only] gradient boosting'],_=score(te,pg,[t])
        rows[f'[{name} only] exact primitive filter, then closest sizes'],_=score(te,heur_best,[t])
    pos=te['label']>0
    rows['oracle (positives first)'],n=score(te,pos.astype(float))
    meta={'train':json.loads(str(tr['meta'])),'test':json.loads(str(te['meta']))}
    print(json.dumps({'meta':meta,'distinct_test_objects':n,'results':rows},indent=1))


if __name__=='__main__':main()
