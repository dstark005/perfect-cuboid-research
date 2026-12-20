#!/usr/bin/env python3
"""Bounded numerical/split controls; optional separate synthetic GPU smoke."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
import numpy as np

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('streamed_under_test',HERE/'train_streamed.py')
t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)


def fixture(n=240):
    rng=np.random.default_rng(731);x=rng.normal(size=(n,47)).astype(np.float32);x[:,0]=7
    y=(2*x[:,1]-x[:,2]+rng.normal(size=n)*.1).astype(np.float64)
    cohort=np.arange(n,dtype=np.int32)//20;fold=np.asarray([0 if c%5<3 else (1 if c%5==3 else 2) for c in cohort],dtype=np.int8)
    family=np.asarray([('1:2:'+str(i+3)).encode() for i in range(n)],dtype='S64')
    a=dict(features=x,target=y,cohort=cohort,stratum=cohort%2,fold=fold,source=np.full(n,2,dtype=np.int8),
        family=family,id=np.asarray([hashlib.sha256(str(i).encode()).hexdigest() for i in range(n)],dtype='S64'),x=np.arange(3,3+2*n,2,dtype=np.uint64))
    cohorts=[dict(code=i,plan_sha256='planA' if i<6 else 'planB',cohort_id='cohort_'+str(i),index=i,source=2) for i in range((n+19)//20)]
    return a,cohorts


class StreamTests(unittest.TestCase):
    def test_streamed_normalization_dense_equivalence(self):
        a,_=fixture();ix=np.arange(140);norm=t.normalizer(a,ix,np);x=a['features'][ix].astype(np.float64)
        np.testing.assert_allclose(norm['mean'],x.mean(0),rtol=0,atol=1e-12)
        np.testing.assert_allclose(norm['scale'][1:],x.std(0)[1:],rtol=0,atol=1e-12)
        self.assertFalse(norm['active'][0]);self.assertEqual(norm['scale'][0],1.)
        self.assertAlmostEqual(norm['target_mean'],a['target'][ix].mean())
        self.assertAlmostEqual(norm['target_scale'],a['target'][ix].std())
        self.assertTrue((t.transform(x,norm,np)[:,0]==0).all())

    def test_family_purge_and_nulls(self):
        a,c=fixture();a['target'][0]=np.nan;a['family'][0]=b''
        a['family'][1]=a['family'][80]  # training overlaps heldout cohort4
        a['family'][2]=a['family'][60]  # training overlaps validation cohort3
        parts=t.split_indices(a,c,np)
        self.assertNotIn(0,parts['train']);self.assertNotIn(1,parts['train']);self.assertNotIn(2,parts['train'])
        self.assertIn(80,parts['test']);self.assertIn(60,parts['validation'])
        self.assertFalse(np.intersect1d(a['family'][parts['train']],a['family'][parts['test']]).size)

    def test_nested_cohort_curve(self):
        a,c=fixture();parts=t.split_indices(a,c,np);lookup={r['code']:r for r in c}
        quarter=t.cohort_subset(parts['train'],.25,a,lookup,'frozen',np)
        half=t.cohort_subset(parts['train'],.5,a,lookup,'frozen',np)
        full=t.cohort_subset(parts['train'],1.,a,lookup,'frozen',np)
        self.assertTrue(set(quarter)<=set(half)<=set(full));self.assertEqual(set(full),set(parts['train']))
        for code in np.unique(a['cohort'][half]):self.assertTrue(set(parts['train'][a['cohort'][parts['train']]==code])<=set(half))

    def test_fold_change_rejected(self):
        a,c=fixture();a['fold'][0]=2
        with self.assertRaisesRegex(ValueError,'fold'):t.split_indices(a,c,np)

    def test_selection_criterion_and_stable_ties(self):
        self.assertLess(t.selection_key('mse',1.,0.),t.selection_key('mse',2.,100.))
        self.assertLess(t.selection_key('tail_weighted_mse',2.,100.),t.selection_key('tail_weighted_mse',1.,0.))
        np.testing.assert_array_equal(t.top_indices(np.ones(10),.2,np),[0,1])
        self.assertEqual(set(t.top_indices(np.arange(10),.2,np)),{8,9})

    def test_ridge_matches_dense_solution(self):
        a,_=fixture();train=np.arange(160);val=np.arange(160,240);norm=t.normalizer(a,train,np)
        models=t.ridge_models(a,train,val,norm,['log2_x']+['feature'+str(i) for i in range(1,47)],np)
        spec=models['full_ridge'];z=t.transform(a['features'][train],norm,np)
        expected=np.linalg.solve(z.T@z+spec['alpha']*np.eye(47),z.T@(a['target'][train]-norm['target_mean']))
        np.testing.assert_allclose(spec['coefficients'],expected,rtol=1e-10,atol=1e-10)

    def test_paired_metrics_identity(self):
        a,_=fixture();pred=a['target']+.1
        r=t.metrics(a['target'],pred,a['cohort'],a['stratum'],1.,np,comparison=pred)
        self.assertAlmostEqual(r['rmse'],.1)
        self.assertEqual(r['paired_cohort_bootstrap']['mse_difference_interval'],[0.,0.])
        self.assertEqual(r['paired_cohort_local_top5']['interval'],[0.,0.])

    def test_array_integrity_gate(self):
        a,c=fixture()
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder);refs={k:t.save_array(base/(k+'.npy'),v,np) for k,v in a.items()}
            m=dict(status='COMPLETE',rows=len(a['target']),feature_names=['f'+str(i) for i in range(47)],arrays=refs,cohorts=c)
            t.atomic(base/'manifest.json',m);loaded,_=t.load_arrays(base/'manifest.json',np)
            self.assertIsInstance(loaded['features'],np.memmap)
            (base/'target.npy').write_bytes(b'corrupt')
            with self.assertRaisesRegex(ValueError,'changed'):t.load_arrays(base/'manifest.json',np)

    def test_asset_mapping(self):
        self.assertEqual(t.asset_path('/home/researcher/perfect_cuboid_1000/research/file',Path('/assets')),Path('/assets/research/file'))


def smoke(device,out):
    # Explicit synthetic resource smoke only; never a real near-miss model/result.
    os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
    import torch
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    a,_=fixture(120);a['target'][::7]+=25.0
    train=np.arange(80);val=np.arange(80,120);norm=t.normalizer(a,train,np)
    config=dict(learning_rate=.001,weight_decay=.001,batch_size=17,maximum_epochs=2,early_stopping_patience=2)
    records=[];predictions=[]
    for loss in ('mse','tail_weighted_mse'):
        member=t.fit_seed(a,train,val,norm,32,1729,loss,config,out/(loss+'.pt'),np,torch,device,lambda **_:None)
        pred=t.ensemble_predict(dict(width=32,members=[member]),a,val,norm,out,np,torch,device)
        if not np.isfinite(pred).all():raise AssertionError('nonfinite synthetic prediction')
        net=t.network(torch,32).to(device);net.load_state_dict(torch.load(out/member['weights'],map_location=device,weights_only=True));net.eval()
        with torch.no_grad():dense=net(torch.as_tensor(t.transform(a['features'][val],norm,np).astype(np.float32),device=device)).flatten().cpu().numpy()*norm['target_scale']+norm['target_mean']
        np.testing.assert_allclose(pred,dense,rtol=2e-5,atol=2e-5)
        records.append(dict(loss=loss,member=member,max_stream_dense_delta=float(np.max(np.abs(pred-dense)))))
        predictions.append(pred)
    if np.allclose(predictions[0],predictions[1]):raise AssertionError('tailweight fixture did not change the fit')
    report=dict(status='PASS',tail_weighted_training_rows=int(np.sum(a['target'][train]>=20)),synthetic_only=True,device=device,torch=torch.__version__,cuda=torch.version.cuda,
        driver_sha256=t.digest(HERE/'train_streamed.py'),tests=records,real_inputs=0,coverage_credit=False)
    t.atomic(out/'result.json',report);print(json.dumps(report),flush=True)

if __name__=='__main__':
    if '--smoke-device' in sys.argv:
        p=argparse.ArgumentParser();p.add_argument('--smoke-device',required=True);p.add_argument('--output',required=True);args=p.parse_args();smoke(args.smoke_device,args.output)
    else:unittest.main()
