#!/usr/bin/env python3
"""Independent receipt/linkage and exact combinatorial-work audit.

Imports neither the search kernel nor its controller. This validates mandatory
whole-task work counts, not a second execution of every large-integer test.
Only already COMPLETE receipts are audited; active tasks are left untouched.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from math import prod
from pathlib import Path


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canonical(value):
    raw=(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()
    return hashlib.sha256(raw).hexdigest()


def expected_counts(factors):
    exponents=[int(e) for _,e in factors]
    N=prod(2*e+1 for e in exponents)
    K=prod(24*e-4 for e in exponents)
    F=2**len(exponents)
    L=prod(8*e for e in exponents)
    numerators=[K-3*F*N+3*F,K-F*F,K-F*F-F*(N-1)]
    denominators=[4,8,4]
    assert all(n%d==0 for n,d in zip(numerators,denominators))
    eee,eec,cee=[n//d for n,d in zip(numerators,denominators)]
    return {
        'gaussian_labels':N,'support_mask_groups':F,
        'cached_compatible_third_indices':prod(2*e+3 for e in exponents),
        'compatible_endpoint_pairs':(L-F)//2,
        'compatible_central_endpoint_pairs':(L-F)//2,
        'quadratics_EEE':eee,'quadratics_EEC':eec,'quadratics_CEE':cee,
        'quadratics_evaluated':eee+eec+cee,
    }


def audit(base):
    base=Path(base)
    manifest=json.loads((base/'CAMPAIGN_MANIFEST.json').read_bytes())
    window=json.loads((base/'run/RUN.json').read_bytes())
    mh=canonical(manifest)
    assert window['manifest_hash']==mh
    for name,pinned in manifest['source_hashes'].items():
        assert digest(base/'code'/name)==pinned,('source pin',name)
    tasks={task['id']:task for task in manifest['tasks']}
    assert len(tasks)==len(manifest['tasks'])
    seen=set();quad_total=0;records=[];cofactors=[]
    for path in sorted((base/'run/tasks').glob('*/attempt-*/COMPLETE.json')):
        receipt=json.loads(path.read_bytes())
        task_id=receipt['task_id'];task=tasks[task_id]
        assert task_id not in seen,('duplicate',task_id)
        seen.add(task_id)
        assert receipt['manifest_hash']==mh and receipt['task_hash']==canonical(task)
        assert receipt['source_hashes']==manifest['source_hashes']
        raw_path=path.with_name('RAW_RESULT.json')
        assert digest(raw_path)==receipt['raw_sha256']
        raw=json.loads(raw_path.read_bytes());result=raw['result']
        assert raw['task_id']==task_id and raw['manifest_hash']==mh
        assert raw['source_hashes']==manifest['source_hashes']
        assert window['start_epoch']<=raw['finished_epoch']<=window['deadline_epoch']
        assert result['id']==task_id and result['status']=='COMPLETE' and result['hits']==[]
        assert result['coverage']['complete'] is True
        m=prod(int(p)**int(e) for p,e in task['factors'])
        assert int(result['m'])==m and result['factors']==task['factors']
        actual={k:int(v) for k,v in result['counters'].items()}
        assert actual=={k:int(v) for k,v in receipt['counters'].items()}
        expected=expected_counts(task['factors'])
        for key,value in expected.items():
            assert actual.get(key,0)==value,(task_id,key,value,actual.get(key))
        assert actual.get('integer_norm_square_tests',0)==actual.get('rational_slopes',0)
        assert actual.get('integer_norm_lifts',0)==actual.get('degenerate_integer_norm_lifts',0)
        assert actual.get('verified_perfect_cuboids',0)==0
        quad_total+=expected['quadratics_evaluated'];cofactors.append(m)
        records.append({'task_id':task_id,'receipt_sha256':digest(path),
                        'quadratics':str(expected['quadratics_evaluated'])})
    assert len(set(cofactors))==len(cofactors)
    assert all(int(e)>=2 for task_id in seen for _,e in tasks[task_id]['factors'])
    return {
        'status':'PASS_INDEPENDENT_COMPLETED_RECEIPT_AND_COUNT_AUDIT',
        'utc':datetime.now(timezone.utc).isoformat(),'manifest_hash':mh,
        'auditor_sha256':digest(__file__),
        'completed_cofactors_audited':len(seen),
        'mandatory_quadratic_count_checked':str(quad_total),
        'distinct_prime_branch_families':len(set(cofactors)),
        'records':records,
        'scope':'Source/receipt linkage and independently derived exact full-loop counts; NOT independent re-execution of every production quadratic. Active/unfinished tasks receive no credit.',
    }


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path,required=True)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    result=audit(args.base)
    if args.output:
        with args.output.open('x') as target:
            target.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))
