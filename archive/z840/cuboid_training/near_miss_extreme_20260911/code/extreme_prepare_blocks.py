#!/usr/bin/env python3
"""Freeze 5,000 reproducible constructive cases, without prime assumptions."""
from pathlib import Path
import time

import extreme_blocks
from extreme_runner import atomic,read,digest,validate_task

BASE=Path(__file__).resolve().parents[1]
SEED="extreme-blocks-20260911-v1"


def main():
    b=BASE
    plan_path=b/'plan.json'
    if not plan_path.exists():
        atomic(plan_path,dict(schema_version=1,experiment_id="extreme-coprime-blocks-20260911-v3",created_epoch=time.time(),
            seed=SEED,levels=[dict(height_exponent=h,target_inputs=1000,
                sampling_arm="Balanced coprime integer blocks",
                factor_structure="Four independently generated, pairwise coprime odd blocks; possibly composite",
                full_partner_set=False) for h in (40,1000,10000,100000,1000000)],
            published_mersenne_exponents=[],pair_cap=1000000,partner_cap=2000,overall_seconds=8*3600,
            per_input_seconds=1800,thresholds=list(range(30,101,10)),coverage_credit=False,
            construction_version=extreme_blocks.VERSION,
            selection="Exactly 40 constructed partners and their 780 pairs per input; other divisors/partners may exist",
            hardware="40 physical Broadwell CPU cores using GMP; GPU kernels not used",
            candidate_verification="Durable coordinates, independent Python integer roots for all three faces and body"))
    plan=read(plan_path)
    if plan['experiment_id']!="extreme-coprime-blocks-20260911-v3" or plan['seed']!=SEED:
        raise ValueError('Different frozen plan already exists')
    plan_hash=digest(plan_path)
    gates={}
    for h in (100000,1000000):
        p=b/f'audit/block_benchmark/height_{h}_case_0/SUMMARY.json'
        summary=read(p)
        if not summary:
            raise ValueError(f'Missing real-size block benchmark at {h} digits')
        if summary.get('status')!='COMPLETE' or summary.get('full_partner_set') is not False or summary.get('complete_selected_pairs') is not True or summary.get('pairs_processed')!=780 or summary.get('primitive_pairs_processed')!=504:
            raise ValueError('Large-size control did not complete its declared selected scope')
        if summary.get('scorer_sha256')!=digest(b/'code/extreme_block_math.py'):
            raise ValueError('Large-size control used a different scorer')
        if summary['recipe_total_wall_seconds']>=plan['per_input_seconds']:
            raise ValueError('Measured single-input cost exceeds the job limit')
        gates[str(h)]=dict(path=str(p.relative_to(b)),sha256=digest(p),summary=summary)
    state=dict(status='COMPLETE',levels={},updated_at=time.time())
    for level_index,spec in enumerate(plan['levels']):
        h=spec['height_exponent']
        for i in range(spec['target_inputs']):
            task=dict(id=f'h{h}_{i:04d}',height_exponent=h,index=i,plan_sha256=plan_hash,
                sampling_arm=spec['sampling_arm'],full_partner_set=False,scorer_source='extreme_block_math.py',
                block_recipe=extreme_blocks.recipe(h,i,SEED),proof_status='VERIFIED_CONSTRUCTION',
                validation_basis='Exact block product, pairwise coprimality, divisor identities and right-triangle identities are checked on every generated input; no primality claim',
                expected_partners=40,expected_pairs=780,admission_priority=i*5+level_index)
            validate_task(task,plan,plan_hash)
            p=b/'work/cases'/(task['id']+'.json')
            if p.exists() and read(p)!=task:
                raise ValueError('Frozen recipe changed')
            if not p.exists():
                atomic(p,task)
        state['levels'][str(h)]=dict(status='ADMITTED',admitted=1000,actual_decimal_digits_min=h,actual_decimal_digits_max=h,
            certificate=dict(status='CONSTRUCTION_RULE_VALIDATED',verified=0,total=1000,
                basis='Independent construction tests passed; each input receives exact coprimality/product/divisor checks before it is counted'))
    atomic(b/'work/preparation.json',state)
    atomic(b/'work/admission.json',dict(plan_sha256=plan_hash,status='COMPLETE',case_sha256={p.stem:digest(p) for p in sorted((b/'work/cases').glob('*.json'))}))
    atomic(b/'audit/block_admission_gate.json',dict(status='PASS',plan_sha256=plan_hash,
        source_sha256={name:digest(b/'code'/name) for name in ('extreme_blocks.py','extreme_block_math.py','extreme_recipe_math.py')},
        benchmarks=gates,full_partner_set=False))
    print('Frozen 5,000 selected-family recipes; per-input construction is verified by workers.')


if __name__=='__main__':main()
