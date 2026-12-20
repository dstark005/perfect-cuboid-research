#!/usr/bin/env python3
"""Judge v6 yield model: expected rule-compatible new objects per pair test at hunt scale, as a function of edge structure.

Fitted to the hunts' own per-edge records (build_yield_dataset.py). Poisson regression with the number of pair tests as
exposure (IRLS, numpy only), L2-regularised, on a handful of structural features that a proposer controls:
  log2 partner count, rough-prime count, omega (distinct primes), smooth-part bits, exponent of 2, exponent of 3,
  whether 7, 11, 19 divide x, log10 x.
Also fits the pair policy (fraction of all pairs examined vs partner count) and the per-pair cost, so a program can be
scored WITHOUT searching: realize its proposals at hunt scale, predict pairs and seconds per edge, and sum
expected compatible objects per core-hour. The exact search stays the final arbiter: the hunts keep measuring every
deployed program, and their new records refit this model.

usage: yield_model.py fit --data edges.csv --out model.json
       yield_model.py predict-features ...   (library use: load(), edge_features(), predict())
"""
import argparse,json,math
from math import log2,log10

SMALLP=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97]
SMALLSET=set(SMALLP)
FEATURES=['log2np','rough','omega','smooth_bits','e2','e3','has7','has11','has19','log10x','log2np_sq']


def partner_count(factors,x):
    """Exact number of partners: (d(N) - 1) / 2 with N = x^2 (odd) or x^2/4 (even), as hunt256 computes it."""
    odd=x&1;nd=1
    for p,e in factors:
        ex=2*e-(2 if (not odd and p==2) else 0);nd*=ex+1
    return (nd-1)//2


def edge_features(factors,x):
    np_=max(1,partner_count(factors,x));l=log2(np_)
    sm=sum(e*log2(p) for p,e in factors if p in SMALLSET);rough=sum(1 for p,e in factors if p not in SMALLSET)
    e2=next((e for p,e in factors if p==2),0);e3=next((e for p,e in factors if p==3),0);ps={p for p,e in factors}
    return [l,rough,len(factors),sm,e2,e3,1.0 if 7 in ps else 0.0,1.0 if 11 in ps else 0.0,1.0 if 19 in ps else 0.0,log10(max(x,10)),l*l/40.0]


def fit_poisson(X,y,exposure,l2=1.0,iters=60):
    import numpy as np
    X=np.asarray(X,float);y=np.asarray(y,float);off=np.log(np.maximum(np.asarray(exposure,float),1.0))
    mu_f=X.mean(0);sd_f=X.std(0)+1e-9;Xs=(X-mu_f)/sd_f;Xs=np.hstack([np.ones((len(X),1)),Xs])
    beta=np.zeros(Xs.shape[1]);beta[0]=math.log(max(y.sum(),1)/max(np.exp(off).sum(),1))
    R=np.eye(Xs.shape[1])*l2;R[0,0]=0
    for _ in range(iters):
        eta=Xs@beta+off;mu=np.exp(np.clip(eta,-40,10));W=mu
        z=eta-off+(y-mu)/np.maximum(mu,1e-12)
        A=Xs.T@(Xs*W[:,None])+R;b=Xs.T@(W*z)
        new=np.linalg.solve(A,b)
        if np.max(np.abs(new-beta))<1e-8:beta=new;break
        beta=new
    return {'beta':beta.tolist(),'mu':mu_f.tolist(),'sd':sd_f.tolist()}


def _glm_density(model,feats):
    m=model['glm'];z=m['beta'][0]
    for b,f,mu,sd in zip(m['beta'][1:],feats,m['mu'],m['sd']):z+=b*(f-mu)/sd
    return math.exp(min(z,0.0))


def bucket_key(feats):
    """(log2 partners band, rough count) - the cell the GLM's residual misfit lives in."""
    l2np=feats[0];rough=int(min(feats[1],3))
    return '%d:%d'%(int(min(max(l2np,0.0),24.0))//2*2,rough)


def bucket_factor(model,feats):
    cal=model.get('bucket_correction')
    return cal.get(bucket_key(feats),cal.get('default',1.0)) if cal else 1.0


def predict_density(model,feats):
    """Expected compatible objects per pair test for one edge, GLM times the fitted bucket correction.

    The GLM is globally unbiased (predicted objects == found objects over the whole hunt band) but has structure it
    cannot express: rough=3 edges with few partners were over-predicted 2.2-2.6x and rough=2 ones under-predicted 0.67x,
    a 3.8x relative distortion between two pockets a proposer chooses between. Ranking programs on that is how the
    previous judge went wrong. The correction is empirical (objects found / objects predicted per cell) and shrunk
    toward 1 by the object count, so thin cells cannot swing a score."""
    m=model['glm'];z=m['beta'][0]
    for b,f,mu,sd in zip(m['beta'][1:],feats,m['mu'],m['sd']):z+=b*(f-mu)/sd
    d=math.exp(min(z,0.0))
    d*=bucket_factor(model,feats)
    cap=model.get('density_cap_per_1e9')
    if cap:d=min(d,cap/1e9)   # above this the fit has no objects to stand on; a program may not score on extrapolation
    return d


def policy_fraction(model,np_):
    """Share of all pairs the primitive + window policy examines, by sqrt(partners) bucket (fitted table)."""
    k=min(int(math.sqrt(max(np_,1)))//8*8,200);tab=model['policy']
    return tab.get(str(k),tab['default'])


def predict_edge(model,factors,x,budget=300_000_000):
    """(expected compatible objects, expected pair tests, expected seconds) for an edge, no search."""
    np_=partner_count(factors,x)
    if np_>4_000_000:return 0.0,0.0,0.002       # hunt256 skips these ('too_many_partners'): a wasted proposal
    pairs=min(budget,np_*(np_-1)/2*policy_fraction(model,np_))
    feats=edge_features(factors,x);dens=predict_density(model,feats)
    secs=model['cost']['overhead']+pairs/model['cost']['pairs_per_second']+np_*model['cost']['per_partner']
    return pairs*dens*live_share(x),pairs,secs


def live_share(x):
    """Estimated share of an edge's pair tests in live territory (a perfect cuboid there would be beyond every published
    bound). Zero below Matson's smallest-edge bound; rises with edge size (the odd-edge and body bounds need large
    partners). Screening estimate only: the exact stage uses the kernel's per-pair count. Refit from records over time."""
    if x<500_000_000_000:return 0.0
    return min(1.0,max(0.0,(math.log10(x)-11.7)/1.8))


def load(path):return json.load(open(path))


def fit(data_csv,out,l2=1.0,every=8,holdout=0.0):
    import csv,numpy as np
    from collections import defaultdict
    X=[];y=[];expo=[];pol=defaultdict(list);cost=[];n=0;skipped=0
    with open(data_csv) as fh:
        for r in csv.DictReader(fh):
            n+=1;np_=int(r['np']);ex=int(r['examined']);x=int(r['x']);fac=[(int(p),int(e)) for p,e in json.loads(r['factors'])]
            if not fac or np_<2:skipped+=1;continue
            new=int(r['new'])
            X.append(edge_features(fac,x));y.append(int(r['compatible']));expo.append(ex*(every if new==0 else 1))   # sampled finds-free rows stand for `every` rows
            k=min(int(math.sqrt(np_))//8*8,200);pol[k].append(ex/(np_*(np_-1)/2))
            if float(r['seconds'])>0 and ex>0:cost.append((ex,np_,float(r['seconds'])))
    n_train=int(len(y)*(1-holdout)) if holdout else len(y)
    glm=fit_poisson(X[:n_train],y[:n_train],expo[:n_train],l2=l2)
    policy={str(k):float(np.median(v)) for k,v in pol.items() if len(v)>=30};policy['default']=float(np.median([v for vs in pol.values() for v in vs]))
    ex_=np.array([c[0] for c in cost]);npv=np.array([c[1] for c in cost]);sec=np.array([c[2] for c in cost])
    # seconds = overhead + pairs/rate + partners*per_partner  (least squares)
    A=np.vstack([np.ones_like(ex_),ex_,npv]).T;coef,*_=np.linalg.lstsq(A,sec,rcond=None)
    rate=1.0/max(coef[1],1e-9)
    model={'judge_version':6,'features':FEATURES,'glm':glm,'policy':policy,
           'cost':{'overhead':max(float(coef[0]),0.0),'pairs_per_second':float(rate),'per_partner':max(float(coef[2]),0.0)},
           'train':{'edges':len(y),'compatible_objects':int(sum(y)),'pair_tests':float(sum(expo)),'skipped_rows':skipped,'l2':l2,'every':every},
           'baseline_density_per_1e9':1e9*sum(y)/max(1.0,sum(expo))}
    # bucket correction: the GLM's residual misfit by (log2 partners, rough), shrunk toward 1 by object count
    raw=np.array([_glm_density(model,f) for f in X]);ex_=np.array(expo,float);act0=np.array(y,float)
    cells={}
    for i in range(n_train):
        k=bucket_key(X[i]);c=cells.setdefault(k,[0.0,0.0])
        c[0]+=raw[i]*ex_[i];c[1]+=act0[i]
    K=20.0   # a cell moves the score only once it holds objects of its own
    model['bucket_correction']={k:float((a_+K)/(p_+K)) for k,(p_,a_) in cells.items() if p_>0}
    model['bucket_correction']['default']=1.0
    model['bucket_cells']={k:{'predicted':round(p_,1),'actual':int(a_),'factor':round((a_+K)/(p_+K),3)} for k,(p_,a_) in sorted(cells.items())}
    # density cap: the top of the highest predicted-density band that actually produced objects in the data. Programs
    # are selected on predicted yield, so any band without objects behind it is an invitation to climb the model's
    # extrapolation instead of the mathematics.
    raw9=1e9*raw;bands=[(0.05,0.1),(0.1,0.2),(0.2,0.5),(0.5,1.0),(1.0,2.0),(2.0,5.0),(5.0,10.0),(10.0,25.0),(25.0,1e12)]
    cap=None;tail=[]
    for lo,hi in bands:
        sel=(raw9>=lo)&(raw9<hi)
        got=float(act0[sel].sum());tail.append({'lo':lo,'hi':hi,'actual':got,'pred':float((raw[sel]*ex_[sel]).sum()),'rows':int(sel.sum())})
        if got>=10:cap=hi
    model['density_cap_per_1e9']=cap;model['density_tail']=tail
    # calibration by predicted-density decile: in-sample, and on the time-ordered holdout (rows after the training cut)
    dens=np.array([predict_density(model,f) for f in X]);pred=dens*np.array(expo,float);act=np.array(y,float)
    def calib(sl):
        order=np.argsort(dens[sl]);dec=np.array_split(order,10);P=pred[sl];A=act[sl];D=dens[sl]
        return [{'decile':i,'pred':float(P[idx].sum()),'actual':float(A[idx].sum()),'edges':int(len(idx)),'mean_density_1e9':float(1e9*D[idx].mean())} for i,idx in enumerate(dec)]
    model['calibration']=calib(slice(0,n_train))
    if holdout:model['holdout']={'rows':len(y)-n_train,'pred':float(pred[n_train:].sum()),'actual':float(act[n_train:].sum()),'by_decile':calib(slice(n_train,len(y)))}
    json.dump(model,open(out,'w'),indent=1)
    return model


def main():
    ap=argparse.ArgumentParser();ap.add_argument('cmd',choices=['fit']);ap.add_argument('--data',required=True);ap.add_argument('--out',required=True);ap.add_argument('--l2',type=float,default=1.0);ap.add_argument('--every',type=int,default=8);ap.add_argument('--holdout',type=float,default=0.0,help='fraction of the LAST rows (later in time) held out for validation')
    a=ap.parse_args();m=fit(a.data,a.out,a.l2,a.every,a.holdout)
    print(json.dumps({k:m[k] for k in ('train','cost','baseline_density_per_1e9')},indent=1))
    print('coefficients (standardised):',dict(zip(['intercept']+FEATURES,[round(b,3) for b in m['glm']['beta']])))
    print('density cap: %s per 1e9 (highest band with >= 10 objects behind it)'%m.get('density_cap_per_1e9'))
    print('bucket correction (log2np:rough -> factor, GLM predicted vs actual):')
    for k,v in sorted(m.get('bucket_cells',{}).items(),key=lambda t:-t[1]['predicted'])[:14]:
        print('  %-8s predicted %8.1f  actual %6d  factor %.3f'%(k,v['predicted'],v['actual'],v['factor']))
    print('calibration by predicted-density decile (pred vs actual compatible objects):')
    for c in m['calibration']:print('  decile %d  density %.3f/1e9  pred %.1f  actual %.0f  edges %d'%(c['decile'],c['mean_density_1e9'],c['pred'],c['actual'],c['edges']))
    if m.get('holdout'):
        h=m['holdout'];print('HOLDOUT (later rows, never seen by the fit): %d rows, predicted %.1f vs actual %.0f compatible objects'%(h['rows'],h['pred'],h['actual']))
        for c in h['by_decile']:print('  decile %d  density %.3f/1e9  pred %.1f  actual %.0f'%(c['decile'],c['mean_density_1e9'],c['pred'],c['actual']))


if __name__=='__main__':main()
