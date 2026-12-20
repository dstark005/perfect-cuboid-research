#!/usr/bin/env python3
"""CPU-only fleet adapter/domain/capacity controls with no service changes."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import pickle
import tempfile
from unittest.mock import patch

import label_backend as b

BASE=Path(__file__).resolve().parents[1]
OLD=BASE.parent/'near_miss_1e31_20260911'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,default=BASE/'bin/exact_nearmiss_sm86')
    p.add_argument('--gpu',action='store_true',help='Requires root GPU reservation; compare real inputs on GPU as well as CPU controls')
    p.add_argument('--output-dir',type=Path,required=True);args=p.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=False)
    old_path=OLD/'code/matson_math_fleet.py'
    assert hashlib.sha256(old_path.read_bytes()).hexdigest()=='18a4a8a7f3652b68d65a34651817e271880584a92cb89d32ea55f8bd98d86848'
    spec=importlib.util.spec_from_file_location('old_domain_reference',old_path);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    # Predeclared examples, not a scan of selected training labels.
    overlap=[3,5,15,21,45,65,85,105,315,25025,10**12+1,(1<<49)-1]
    high=[3**85,5**58,7**48,11**39,((1<<61)-1)*((1<<73)-1),10**40+1,7*10**40-1,87095005967815042740276150010749017653249]
    assert all(3<=x<1<<136 and x%2 for x in overlap+high)
    exact=[];native=[];max_bits=0
    with tempfile.TemporaryDirectory() as temp:
        tmp=Path(temp)
        for x in overlap:
            new=b.oracle(x);prior=old.analyze_x(x,**b.OPTIONS)
            assert b.semantic(new)==b.semantic(prior),('overlap',x)
        for x in overlap+high:
            report=b.preflight(x)
            assert report['status']=='READY',report
            assert math.prod(p**e for p,e in report['factors'].items())==x
            prepared=b.prepare(x)
            assert report['partners']==len(prepared['partners'])
            max_bits=max(max_bits,max((s.bit_length() for s in prepared['scaled_squares']),default=0))
            exact.append(b.oracle(x))
        native=b.evaluate_batch(overlap+high,'gpu' if args.gpu else 'native_cpu',binary=args.binary,workers=1,context_dir=tmp/'all_contexts')
        assert [b.semantic(v) for v in native]==[b.semantic(v) for v in exact]
        # Force real multi-invocation memory packing without changing identities.
        xs=[15,21,33,35,39,51,55,57]
        prepared=[b.prepare(x) for x in xs]
        cap=max(b.capacity_summary(v['x'],v['factors'])['native_work_bytes'] for v in prepared)
        parts=b.native_batches(prepared,cap)
        assert len(parts)==len(xs)
        assert [v['x'] for part in parts for v in part]==xs
        diagnostics={}
        split=b.evaluate_batch(xs,'native_cpu',binary=args.binary,workers=1,context_dir=tmp/'split_contexts',
            max_work_bytes=cap,diagnostics=diagnostics)
        assert [b.semantic(v) for v in split]==[b.semantic(b.oracle(x)) for x in xs]
        assert [c['input_offset'] for c in diagnostics['native_calls']]==list(range(len(xs)))
        assert all(c['input_count']==1 for c in diagnostics['native_calls'])
        # Single selected input over the requested resource cap stays HOLD.
        held=b.preflight(15,max_work_bytes=1)
        assert held['status']=='HOLD' and held['selection_changed'] is False and held['labels_computed'] is False
        assert 'native_work_memory_cap' in held['hold_reasons']
        try:b.native_batches([b.prepare(15)],1)
        except b.CapacityHold as exc:
            roundtrip=pickle.loads(pickle.dumps(exc));assert roundtrip.report==exc.report and roundtrip.report['x']=='15'
        else:raise AssertionError('capacity failure must not become a negative')
        # Arithmetic predicts hard-input work before allocating partner arrays.
        factors={p:1 for p in (3,5,7,11,13,17,19,23,29,31,37,41,43,47)}
        hard=math.prod(factors)
        assert hard<1<<136
        report=b.preflight(hard)
        assert report['status']=='HOLD' and 'partner_cap' in report['hold_reasons']
        with patch.object(b.kernel(),'_factor',side_effect=b.kernel()._Limit('synthetic factor failure')):
            failure=b.preflight(15)
        assert failure['status']=='HOLD' and failure['factors'] is None
        assert failure['x']=='15' and not failure['selection_changed'] and not failure['labels_computed']
        # Candidate storage comes before the caller callback, even if it fails.
        fixture=dict(status='STORAGE_FIXTURE_ONLY',verified_candidates=[dict(storage_fixture=True,verified=False)])
        def fail_callback(x,result):raise RuntimeError('synthetic caller failure')
        with patch.object(b,'oracle',return_value=fixture):
            try:b.evaluate_batch([15],'python',workers=1,context_dir=tmp/'candidate_fixture',candidate_callback=fail_callback)
            except RuntimeError as exc:assert str(exc)=='synthetic caller failure'
            else:raise AssertionError('candidate callback failure was swallowed')
        assert len(list((tmp/'candidate_fixture/candidate_inbox').glob('*.json')))==1
    invalid=0
    for x in (0,1,2,4,True,1<<136,(1<<136)+1):
        try:b.preflight(x)
        except ValueError:invalid+=1
        else:raise AssertionError(('invalid domain accepted',x))
    assert max_bits==538
    report=dict(status='PASS',scope='Exact adapter controls; temporary synthetic storage fixture is not a cuboid claim.',mode='gpu' if args.gpu else 'cpu',
        overlap_identity_inputs=len(overlap),high_domain_inputs=len(high),native_oracle_matches=len(exact),
        max_actual_scaled_square_bits=max_bits,invalid_domain_rejections=invalid,
        forced_memory_subbatches=len(xs),all_inputs_retained=True,capacity_hold_pickle_roundtrip=True,
        hard_x=str(hard),hard_preflight=report,factor_failure_is_hold=True,candidate_saved_before_callback_failure=True,
        kernel_sha256=b.KERNEL_SHA,adapter_sha256=hashlib.sha256(Path(b.__file__).read_bytes()).hexdigest(),
        binary_sha256=hashlib.sha256(args.binary.read_bytes()).hexdigest())
    (args.output_dir/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)


if __name__=='__main__':main()
