#!/usr/bin/env python3
"""Frozen all-case fleet model comparison using numeric memmaps and bounded GPU batches."""
import argparse
from collections import defaultdict
from datetime import datetime,timezone
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import tempfile
import time

BASE=Path(__file__).resolve().parents[1]
ORIGINAL_ROOT=Path('/home/researcher/perfect_cuboid_1000')
PROTOCOL_SHA='0afe34c881732a35885a23af91ad675d4be5ad509df553525b33b12e271c8994'
ADDENDUM_SHA='a535019ebed90edcef4055dd40c9445dc6d45a5afc87fe63fbf373b0d97dd8ec'
PLAN_SHA='d3ddc284a28bb525434021d228fe9dc33df54a22d240ee204d5d5f7163756cf4'
ACQUISITION_SHA='1b31c3fff530ff91ff4809e596f745ddc07dad0f5b089df9fe00b196dc3b712e'
COMPLEXITY={'log2_x','distinct_primes','exponent_sum','max_exponent','log2_tau_x_squared','log2_partners_plus1','log2_pairs_plus1'}


def now():return datetime.now(timezone.utc).isoformat()
def read(path):return json.loads(Path(path).read_text())
def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(4<<20),b''):h.update(b)
    return h.hexdigest()


def atomic(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.'+path.name,dir=path.parent)
    try:
        with os.fdopen(fd,'w') as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
        fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)


def asset_path(path,asset_root):
    path=Path(path)
    if asset_root is not None:
        try:return Path(asset_root)/path.relative_to(ORIGINAL_ROOT)
        except ValueError:pass
    return path


def protocol(asset_root):
    pp=BASE/'audit/training_protocol.json';ap=BASE/'audit/training_protocol_shard_addendum.json'
    if digest(pp)!=PROTOCOL_SHA or digest(ap)!=ADDENDUM_SHA:raise ValueError('Frozen protocol/addendum changed')
    p=read(pp)
    if digest(BASE/'code/features47.py')!=p['features']['module_sha256']:raise ValueError('Feature schema changed')
    if digest(asset_path(p['historical']['combined_manifest_path'],asset_root))!=p['historical']['combined_manifest_sha256']:
        raise ValueError('Historical manifest changed')
    for ref in p['previous_models'].values():
        path=asset_path(ref['model_path'],asset_root)
        if digest(path)!=ref['model_sha256']:raise ValueError('Frozen previous model changed')
        for file,sha in ref['weights'].items():
            if digest(path.parent/file)!=sha:raise ValueError('Frozen previous weights changed')
    if digest(asset_path(p['matson']['path'],asset_root))!=p['matson']['sha256']:raise ValueError('Matson controls changed')
    return p


def batches(indices,size=8192):
    for start in range(0,len(indices),size):yield indices[start:start+size]


def load_arrays(path,np):
    path=Path(path);m=read(path)
    if m.get('status')!='COMPLETE' or m.get('feature_names') is None or len(m['feature_names'])!=47:
        raise ValueError('Incomplete numeric dataset')
    a={}
    for name in ('features','target','x','id','family','cohort','stratum','fold','source'):
        ref=m['arrays'][name];file=Path(ref['path']);file=file if file.is_absolute() else path.parent/file
        if digest(file)!=ref['sha256']:raise ValueError('Numeric array changed: '+name)
        array=np.load(file,mmap_mode='r',allow_pickle=False)
        if list(array.shape)!=ref['shape'] or array.dtype!=np.dtype(ref['dtype']):raise ValueError('Array schema mismatch: '+name)
        a[name]=array
    n=m['rows']
    if a['features'].shape!=(n,47) or any(a[k].shape!=(n,) for k in a if k!='features'):
        raise ValueError('Numeric row count mismatch')
    for start in range(0,n,65536):
        idx=np.arange(start,min(start+65536,n))
        if (not np.isfinite(a['features'][idx]).all() or np.isinf(a['target'][idx]).any()
            or not np.isin(a['fold'][idx],[0,1,2]).all() or not np.isin(a['source'][idx],[0,1,2]).all()):
            raise ValueError('Invalid numeric feature/label/source')
        finite=np.isfinite(a['target'][idx])
        if (a['family'][idx][finite]==b'').any() or (a['family'][idx][~finite]!=b'').any():raise ValueError('Null/family identity mismatch')
    return a,m


def split_indices(a,cohorts,np):
    finite=np.isfinite(a['target']);test=np.flatnonzero(finite&(a['fold']==2))
    test_families=np.unique(a['family'][test])
    val0=np.flatnonzero(finite&(a['fold']==1));val=val0[~np.isin(a['family'][val0],test_families)]
    forbidden=np.union1d(test_families,np.unique(a['family'][val]))
    train0=np.flatnonzero(finite&(a['fold']==0));train=train0[~np.isin(a['family'][train0],forbidden)]
    parts=dict(train=train,validation=val,test=test,fleet_validation=val[a['source'][val]==2],fleet_test=test[a['source'][test]==2])
    # Source grouping is metadata only; enforce no entire cohort crossing folds.
    for left,right in [('train','validation'),('train','test'),('validation','test')]:
        if np.intersect1d(a['cohort'][parts[left]],a['cohort'][parts[right]]).size:raise ValueError('Cohort crosses folds')
    lookup={int(c['code']):c for c in cohorts}
    if len(lookup)!=len(cohorts) or not lookup:raise ValueError('Missing/duplicate cohort metadata')
    expected=np.full(max(lookup)+1,-1,dtype=np.int8)
    for code,c in lookup.items():
        idx=int(c.get('index',c.get('cohort_index')))
        expected[code]=2 if idx%5==4 else (1 if idx%5==3 else 0)
    for start in range(0,len(a['cohort']),65536):
        codes=a['cohort'][start:start+65536]
        if (codes<0).any() or (codes>=len(expected)).any() or not (a['fold'][start:start+65536]==expected[codes]).all():
            raise ValueError('Missing cohort identity or changed historical/fleet fold')
    return parts


def cohort_subset(indices,fraction,a,lookup,protocol_id,np):
    groups=defaultdict(list)
    for code in np.unique(a['cohort'][indices]):
        c=lookup[int(code)];key=c['plan_sha256']
        order=hashlib.sha256((protocol_id+'|'+key+'|'+c['cohort_id']).encode()).hexdigest()
        groups[key].append((order,int(code)))
    selected=[]
    for values in groups.values():
        values.sort();take=len(values) if fraction==1 else max(1,math.floor(fraction*len(values)))
        selected.extend(code for _,code in values[:take])
    return indices[np.isin(a['cohort'][indices],selected)]


def normalizer(a,indices,np):
    count=0;mean=np.zeros(47);m2=np.zeros(47);ym=0.;ym2=0.
    for ix in batches(indices,65536):
        x=np.asarray(a['features'][ix],dtype=np.float64);y=np.asarray(a['target'][ix],dtype=np.float64);n=len(ix)
        bm=x.mean(0);delta=bm-mean;by=float(y.mean());dy=by-ym;total=count+n
        m2+=((x-bm)**2).sum(0)+delta*delta*count*n/total;mean+=delta*n/total
        ym2+=float(((y-by)**2).sum())+dy*dy*count*n/total;ym+=dy*n/total;count=total
    if not count:raise ValueError('Empty training set')
    scale=np.sqrt(m2/count);active=scale>1e-12
    return dict(mean=mean.tolist(),scale=np.where(active,scale,1.).tolist(),active=active.tolist(),
                target_mean=ym,target_scale=max(math.sqrt(max(0.,ym2/count)),1e-9))


def transform(x,norm,np):
    z=(np.asarray(x,dtype=np.float64)-np.asarray(norm['mean']))/np.asarray(norm['scale'])
    z[:,~np.asarray(norm['active'],dtype=bool)]=0
    return z


def top_indices(scores,fraction,np):
    n=len(scores)
    if not n:return np.empty(0,dtype=np.int64)
    k=max(1,math.ceil(fraction*n));cut=float(np.partition(scores,n-k)[n-k])
    greater=np.flatnonzero(scores>cut);equal=np.flatnonzero(scores==cut)
    return np.concatenate((greater,equal[:k-len(greater)]))


def macro_top_mean(y,pred,strata,np):
    means=[]
    for code in np.unique(strata):
        ix=np.flatnonzero(strata==code);take=top_indices(pred[ix],.05,np);means.append(float(y[ix][take].mean()))
    return float(np.mean(means))


def ridge_models(a,train,val,norm,names,np):
    gram=np.zeros((47,47));rhs=np.zeros(47)
    for ix in batches(train,32768):
        z=transform(a['features'][ix],norm,np);y=a['target'][ix]-norm['target_mean']
        gram+=z.T@z;rhs+=z.T@y
    specs={'constant':dict(kind='constant',value=norm['target_mean'])}
    for label,columns in [('complexity_ridge',[i for i,n in enumerate(names) if n in COMPLEXITY]),('full_ridge',list(range(47)))]:
        best=None
        for alpha in (.1,1.,10.):
            coef=np.linalg.solve(gram[np.ix_(columns,columns)]+alpha*np.eye(len(columns)),rhs[columns]);error=0.
            for ix in batches(val,32768):
                z=transform(a['features'][ix],norm,np);p=z[:,columns]@coef+norm['target_mean'];error+=float(np.sum((p-a['target'][ix])**2))
            candidate=dict(kind='ridge',indices=columns,coefficients=coef.tolist(),intercept=norm['target_mean'],alpha=alpha,validation_mse=error/len(val))
            if best is None or candidate['validation_mse']<best['validation_mse']:best=candidate
        specs[label]=best
    return specs


def baseline_predict(spec,a,indices,norm,np):
    pred=np.empty(len(indices),dtype=np.float64);cursor=0
    for ix in batches(indices,32768):
        value=np.full(len(ix),spec['value']) if spec['kind']=='constant' else transform(a['features'][ix],norm,np)[:,spec['indices']]@np.asarray(spec['coefficients'])+spec['intercept']
        pred[cursor:cursor+len(ix)]=value;cursor+=len(ix)
    return pred


def network(torch,width,n_features=47):
    nn=torch.nn
    return nn.Sequential(nn.Linear(n_features,width),nn.ReLU(),nn.Linear(width,width),nn.ReLU(),nn.Linear(width,1))


def predict_network(net,a,indices,norm,np,torch,device,columns=None,batch=8192):
    output=np.empty(len(indices),dtype=np.float64);cursor=0;net.eval()
    with torch.no_grad():
        for ix in batches(indices,batch):
            x=a['features'][ix];x=x if columns is None else x[:,columns]
            z=transform(x,norm,np).astype(np.float32);tensor=torch.as_tensor(z,device=device)
            pred=net(tensor).flatten().cpu().numpy().astype(np.float64)
            output[cursor:cursor+len(ix)]=pred*norm['target_scale']+norm['target_mean'];cursor+=len(ix)
    return output


def selection_key(loss_kind,mse,rank):
    return (-rank,mse) if loss_kind=='tail_weighted_mse' else (mse,)


def fit_seed(a,train,val,norm,width,seed,loss_kind,config,output,np,torch,device,update):
    torch.manual_seed(seed)
    if device.startswith('cuda'):torch.cuda.manual_seed_all(seed)
    rng=np.random.default_rng(seed);net=network(torch,width).to(device)
    optimizer=torch.optim.AdamW(net.parameters(),lr=config['learning_rate'],weight_decay=config['weight_decay'])
    best_key=None;best_state=None;best_epoch=0;stale=0;started=time.monotonic();best_mse=None;best_rank=None
    yval=np.asarray(a['target'][val]);strata=a['stratum'][val]
    for epoch in range(1,config['maximum_epochs']+1):
        order=rng.permutation(len(train));net.train()
        for positions in batches(order,config['batch_size']):
            ix=train[positions];z=transform(a['features'][ix],norm,np).astype(np.float32);true=np.asarray(a['target'][ix])
            x=torch.as_tensor(z,device=device);y=torch.as_tensor(((true-norm['target_mean'])/norm['target_scale']).astype(np.float32),device=device)
            optimizer.zero_grad(set_to_none=True);error=net(x).flatten()-y
            if loss_kind=='tail_weighted_mse':
                weights=torch.as_tensor(np.where(true>=20.,5.,1.).astype(np.float32),device=device);loss=(weights*error.square()).mean()
            else:loss=error.square().mean()
            if not torch.isfinite(loss):raise ArithmeticError('Nonfinite model loss')
            loss.backward();optimizer.step()
        pred=predict_network(net,a,val,norm,np,torch,device,batch=config['batch_size'])
        mse=float(np.mean((pred-yval)**2));rank=macro_top_mean(yval,pred,strata,np)
        key=selection_key(loss_kind,mse,rank)
        if best_key is None or key<best_key:
            best_key=key;best_mse=mse;best_rank=rank;best_epoch=epoch;stale=0
            best_state={k:v.detach().cpu().clone() for k,v in net.state_dict().items()}
        else:stale+=1
        if epoch%5==0:update(epoch=epoch,width=width,seed=seed,validation_mse=mse,validation_macro_top5_mean=rank)
        if stale>=config['early_stopping_patience']:break
    if best_state is None:raise ArithmeticError('No finite checkpoint')
    torch.save(best_state,output)
    return dict(width=width,seed=seed,best_epoch=best_epoch,epochs_run=epoch,hit_epoch_cap=epoch==config['maximum_epochs'],
        validation_mse=best_mse,validation_macro_top5_mean=best_rank,weights=output.name,sha256=digest(output),seconds=time.monotonic()-started)


def ensemble_predict(spec,a,indices,norm,folder,np,torch,device,columns=None):
    total=np.zeros(len(indices),dtype=np.float64)
    width=spec['width']
    for member in spec['members']:
        path=Path(folder)/member['weights']
        if digest(path)!=member['sha256']:raise ValueError('Checkpoint changed')
        net=network(torch,width,len(norm['mean'])).to(device)
        net.load_state_dict(torch.load(path,map_location=device,weights_only=True))
        total+=predict_network(net,a,indices,norm,np,torch,device,columns=columns)
        del net
    return total/len(spec['members'])


def metrics(y,pred,cohort,strata,threshold,np,comparison=None):
    error=pred-y;result=dict(rows=len(y),rmse=float(np.sqrt(np.mean(error**2))),mae=float(np.mean(np.abs(error))),ranking={})
    for fraction in (.01,.05,.2):
        ix=top_indices(pred,fraction,np);item=dict(selected_count=len(ix),mean_closeness_bits=float(y[ix].mean()),thresholds={})
        for name,cut in [('20bits',20.),('30bits',30.),('40bits',40.),('training80percentile',threshold)]:
            hits=int(np.sum(y[ix]>=cut));all_hits=int(np.sum(y>=cut))
            item['thresholds'][name]=dict(hits=hits,total_available=all_hits,recall=hits/all_hits if all_hits else None)
        result['ranking'][str(fraction)]=item
    result['macro_top5_mean_closeness_bits']=macro_top_mean(y,pred,strata,np)
    if comparison is not None:
        delta=error**2-(comparison-y)**2;result['mse_difference_vs_comparison']=float(delta.mean())
        groups,inv=np.unique(cohort,return_inverse=True);sums=np.bincount(inv,weights=delta);counts=np.bincount(inv)
        rng=np.random.default_rng(99173);draws=rng.integers(0,len(groups),size=(500,len(groups)))
        boot=sums[draws].sum(1)/counts[draws].sum(1)
        result['paired_cohort_bootstrap']=dict(iterations=500,cohorts=len(groups),confidence=.95,
            mse_difference_interval=np.quantile(boot,[.025,.975]).tolist())
        order=np.argsort(cohort,kind='stable');cuts=np.concatenate(([0],np.flatnonzero(np.diff(cohort[order]))+1,[len(order)]))
        rank_delta=[]
        for lo,hi in zip(cuts[:-1],cuts[1:]):
            ix=order[lo:hi]
            selected=top_indices(pred[ix],.05,np);reference=top_indices(comparison[ix],.05,np)
            rank_delta.append(float(y[ix][selected].mean()-y[ix][reference].mean()))
        rank_delta=np.asarray(rank_delta);rank_boot=rank_delta[draws].mean(1)
        result['paired_cohort_local_top5']=dict(mean_closeness_difference=float(rank_delta.mean()),
            confidence=.95,interval=np.quantile(rank_boot,[.025,.975]).tolist(),
            policy='Select top5% separately within each held-out cohort; this interval is not a global top5% cutoff interval.')
    return result


def save_array(path,array,np):
    with Path(path).open('wb') as f:np.save(f,array,allow_pickle=False);f.flush();os.fsync(f.fileno())
    return dict(path=Path(path).name,sha256=digest(path),shape=list(array.shape),dtype=str(array.dtype))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--dataset',type=Path,required=True)
    parser.add_argument('--asset-root',type=Path);parser.add_argument('--device',default='cuda:0')
    parser.add_argument('--out-dir',type=Path,default=BASE/'models/fleet_run_001');args=parser.parse_args()
    status_path=BASE/'work/training_status.json';out=args.out_dir.resolve();started=time.monotonic()
    current={}
    def update(**value):
        current.update(value);atomic(status_path,dict(at=now(),output_directory=str(out),coverage_credit=False,**current))
        if (BASE/'CANDIDATE_HALT.json').exists():raise RuntimeError('Preserved candidate blocks ordinary model work')
    try:
        if not os.environ.get('INVOCATION_ID'):raise RuntimeError('Owned unit INVOCATION_ID required')
        p=protocol(args.asset_root);update(status='PREPARING',phase='VERIFYING_ARRAYS',completed_arms=[])
        import numpy as np
        a,m=load_arrays(args.dataset,np)
        if m.get('source_plan_sha256')!=PLAN_SHA or m.get('acquisition_protocol_sha256')!=ACQUISITION_SHA:
            raise ValueError('Wrong fleet acquisition provenance')
        if m.get('training_protocol_sha256')!=PROTOCOL_SHA or m.get('training_addendum_sha256')!=ADDENDUM_SHA:
            raise ValueError('Wrong training protocol provenance')
        out.mkdir(parents=True,exist_ok=False);atomic(out/'census.json',m)
        parts=split_indices(a,m['cohorts'],np);minimum=p['split']['minima'];valid=parts['fleet_validation'];test=parts['fleet_test']
        failures=[]
        for name,indices,limit in [('train_rows',parts['train'],minimum['train_rows']),('fleet_validation_rows',valid,minimum['fleet_validation_rows']),('fleet_test_rows',test,minimum['fleet_test_rows'])]:
            if len(indices)<limit:failures.append(name)
        if len(np.unique(a['cohort'][test]))<minimum['fleet_test_cohorts']:failures.append('fleet_test_cohorts')
        split=dict(status='COMPLETE' if not failures else 'HOLD',counts={k:len(v) for k,v in parts.items()},failures=failures,
            arrays={k:save_array(out/('split_'+k+'.npy'),v,np) for k,v in parts.items()},
            null_inputs=int(np.sum(~np.isfinite(a['target']))),protocol_sha256=PROTOCOL_SHA,addendum_sha256=ADDENDUM_SHA)
        atomic(out/'splits.json',split)
        if failures:raise ValueError('Insufficient disjoint data: '+repr(failures))
        atomic(out/'input_freeze.json',dict(at=now(),dataset_manifest_sha256=digest(args.dataset),splits_sha256=digest(out/'splits.json'),
            protocol_sha256=PROTOCOL_SHA,addendum_sha256=ADDENDUM_SHA,driver_sha256=digest(__file__)))
        os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
        import torch
        torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
        if args.device.startswith('cuda'):
            if not torch.cuda.is_available():raise RuntimeError('Requested GPU unavailable')
            torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
        names=m['feature_names'];lookup={int(c['code']):c for c in m['cohorts']}
        threshold=float(np.quantile(a['target'][parts['train']],.8));y=np.asarray(a['target'][test]);cohort=a['cohort'][test];strata=a['stratum'][test]
        legacy_columns=[i for i,n in enumerate(names) if n not in ('factor_log2_12','factor_exponent_12')]
        legacy_eligible=(a['features'][test,names.index('distinct_primes')]<=12)&(a['features'][test,names.index('factor_exponent_12')]==0)&(a['features'][test,names.index('factor_log2_12')]==0)
        legacy_ix=test[legacy_eligible];previous={};previous_meta={}
        historical=parts['test'][a['source'][parts['test']]!=2]
        controls=[]
        with asset_path(p['matson']['path'],args.asset_root).open() as f:
            for line in f:
                r=json.loads(line)
                if r.get('source')=='matson':controls.append(r)
        if len(controls)!=2:raise ValueError('Two selected Matson diagnostics required')
        control_features=np.asarray([[r['features'].get(name,0) for name in names] for r in controls],dtype=np.float32)
        if any(r['features']['distinct_primes']>12 or not r['complete'] or r['target_closeness_bits'] is None for r in controls):
            raise ValueError('Invalid completed Matson diagnostic')
        for label,reference in p['previous_models'].items():
            path=asset_path(reference['model_path'],args.asset_root);model=read(path)
            if [names[i] for i in legacy_columns]!=model['feature_names']:raise ValueError('Legacy named feature order mismatch')
            previous[label]=ensemble_predict(model['neural_model'],a,legacy_ix,model['normalizer'],path.parent,np,torch,args.device,columns=legacy_columns)
            families=np.asarray([hashlib.sha256(value.encode('ascii')).hexdigest() for value in model['training_family_ids']],dtype='S64')
            previous_meta[label]=dict(eligible_test_rows=len(legacy_ix),excluded13factor_rows=len(test)-len(legacy_ix),
                training_family_overlap_rows=int(np.isin(a['family'][legacy_ix],families).sum()))
        run=dict(status='TRAINING',at=now(),protocol_sha256=PROTOCOL_SHA,addendum_sha256=ADDENDUM_SHA,driver_sha256=digest(__file__),
            training_invocation=os.environ['INVOCATION_ID'],dataset_manifest_sha256=digest(args.dataset),source_plan_sha256=PLAN_SHA,
            source_manifest_sha256=m['source_manifest_sha256'],
            feature_names=names,device=args.device,versions=dict(python=platform.python_version(),numpy=np.__version__,torch=torch.__version__,cuda=torch.version.cuda),
            primary_evaluation='fresh_fleet_test',train_threshold_closeness_bits=threshold,split_counts=split['counts'],
            previous_model_overlap=previous_meta,arms={},coverage_credit=False)
        atomic(out/'run.json',run)
        for arm in p['modeling']['arms']:
            arm_name=arm['id'];folder=out/arm_name;folder.mkdir();train=cohort_subset(parts['train'],arm['fraction'],a,lookup,p['protocol_id'],np)
            update(status='TRAINING',phase='FITTING',arm=arm_name,completed_arms=list(run['arms']),training_rows=len(train))
            norm=normalizer(a,train,np);baseline=ridge_models(a,train,valid,norm,names,np);trials=[]
            for width in arm['widths']:
                members=[fit_seed(a,train,valid,norm,width,seed,arm['loss'],p['modeling']['neural_network'],folder/f'mlp_w{width}_seed{seed}.pt',np,torch,args.device,update)
                    for seed in p['modeling']['neural_network']['seeds']]
                trials.append(dict(kind='neural_ensemble',width=width,members=members,
                    validation_mse=float(np.mean([v['validation_mse'] for v in members])),
                    validation_macro_top5_mean=float(np.mean([v['validation_macro_top5_mean'] for v in members]))))
            choose=lambda t:selection_key(arm['loss'],t['validation_mse'],t['validation_macro_top5_mean'])
            chosen=min(trials,key=choose);update(phase='EVALUATING',arm=arm_name)
            pred={label:baseline_predict(spec,a,test,norm,np) for label,spec in baseline.items()}
            pred['neural_ensemble']=ensemble_predict(chosen,a,test,norm,folder,np,torch,args.device)
            all_metrics={label:metrics(y,values,cohort,strata,threshold,np,comparison=pred['full_ridge']) for label,values in pred.items()}
            matched={label:metrics(y[legacy_eligible],values[legacy_eligible],cohort[legacy_eligible],strata[legacy_eligible],threshold,np,
                comparison=previous['spatial']) for label,values in pred.items()}
            for label,values in previous.items():matched['frozen_previous_'+label]=metrics(y[legacy_eligible],values,cohort[legacy_eligible],strata[legacy_eligible],threshold,np,comparison=previous['spatial'])
            matched_previous_combined={label:metrics(y[legacy_eligible],values[legacy_eligible],cohort[legacy_eligible],strata[legacy_eligible],threshold,np,
                comparison=previous['combined'])['paired_cohort_bootstrap'] for label,values in pred.items()}
            historical_pred={label:baseline_predict(spec,a,historical,norm,np) for label,spec in baseline.items()}
            historical_pred['neural_ensemble']=ensemble_predict(chosen,a,historical,norm,folder,np,torch,args.device)
            historical_metrics={label:metrics(np.asarray(a['target'][historical]),values,a['cohort'][historical],a['stratum'][historical],threshold,np,
                comparison=historical_pred['full_ridge']) for label,values in historical_pred.items()}
            cp=ensemble_predict(chosen,{'features':control_features},np.arange(2),norm,folder,np,torch,args.device)
            control_diagnostics=[dict(id=r['id'],x=r['x'],actual=r['target_closeness_bits'],predicted=float(value),
                interpretation='Selected whole-input Matson diagnostic; not a random or independent population sample.') for r,value in zip(controls,cp)]
            per_band={str(code):{label:metrics(y[strata==code],values[strata==code],cohort[strata==code],strata[strata==code],threshold,np) for label,values in pred.items()} for code in np.unique(strata)}
            diagnostics13={label:metrics(y[~legacy_eligible],values[~legacy_eligible],cohort[~legacy_eligible],strata[~legacy_eligible],threshold,np) for label,values in pred.items()} if (~legacy_eligible).any() else dict(status='NO13FACTOR_TEST_CASES')
            family_ref=save_array(folder/'training_families.npy',np.unique(a['family'][train]),np);train_ref=save_array(folder/'training_indices.npy',train,np)
            prediction_refs={label:save_array(folder/('test_predictions_'+label+'.npy'),values,np) for label,values in pred.items()}
            model=dict(normalizer=norm,baseline_models=baseline,neural_model=chosen,trials=trials,feature_names=names,
                training_indices=train_ref,training_families=family_ref,family_encoding=m['family_encoding'],loss=arm['loss'],fraction=arm['fraction'],test_metrics=all_metrics,
                matched_legacy_test_metrics=matched,paired_vs_previous_combined=matched_previous_combined,
                historical_reused_test_metrics=historical_metrics,matson_diagnostics=control_diagnostics,
                per_band_test_metrics=per_band,thirteen_factor_metrics=diagnostics13,
                protocol_sha256=PROTOCOL_SHA,addendum_sha256=ADDENDUM_SHA)
            atomic(folder/'model.json',model)
            run['arms'][arm_name]=dict(model_path=arm_name+'/model.json',model_sha256=digest(folder/'model.json'),training_count=len(train),
                selected_width=chosen['width'],loss=arm['loss'],test_metrics=all_metrics,matched_legacy_test_metrics=matched,
                paired_vs_previous_combined=matched_previous_combined,historical_reused_test_metrics=historical_metrics,matson_diagnostics=control_diagnostics,
                predictions=prediction_refs,epoch_cap_members=sum(v['hit_epoch_cap'] for t in trials for v in t['members']))
            atomic(out/'run.json',run)
        run.update(status='COMPLETE',completed_at=now(),training_wall_seconds=time.monotonic()-started)
        atomic(out/'run.json',run);atomic(out/'status.json',dict(status='COMPLETE',at=now()))
        update(status='COMPLETE',phase='COMPLETE',completed_arms=list(run['arms']),training_wall_seconds=run['training_wall_seconds'],run_sha256=digest(out/'run.json'))
        print(json.dumps(dict(status='COMPLETE',output=str(out),training_wall_seconds=run['training_wall_seconds'])),flush=True)
    except BaseException as exc:
        atomic(status_path,dict(status='HOLD',at=now(),error=type(exc).__name__+': '+str(exc),coverage_credit=False));raise

if __name__=='__main__':main()
