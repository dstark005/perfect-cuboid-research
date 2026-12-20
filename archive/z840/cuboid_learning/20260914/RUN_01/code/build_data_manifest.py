#!/usr/bin/env python3
"""Frozen, outcome-independent selection of exact arithmetic data blocks."""
from collections import Counter
from itertools import combinations
import hashlib
import json
from pathlib import Path
import secrets

from cpu_campaign import make_manifest, write_json

HERE=Path(__file__).resolve().parent
POOL=[5,13,17,29,37,41,53,61,73,89,97,101,109,113,137,149]
SEED='exact-lift-learning-20260914-v1'


def ranking(value):
    return hashlib.sha256((SEED+':'+str(value)).encode()).digest()


def tasks():
    result=[]
    def add(ps,e,cohort):
        factors=[[p,e] for p in ps]
        result.append({'id':'_'.join(f'q{p}e{e}' for p in ps),
                       'factors':factors,'data_cohort':cohort,
                       'sample_limit':0,'max_label_rows':200000,
                       'sample_seed':secrets.token_hex(8)})
    for ps in combinations(POOL,3):
        add(ps,1,'three_prime_e1');add(ps,2,'three_prime_e2')
    fours=list(combinations(POOL,4))
    for ps in fours:add(ps,1,'four_prime_e1')
    for ps in sorted(fours,key=ranking)[:128]:add(ps,2,'four_prime_exponent_stress')
    for ps in sorted(combinations(POOL,5),key=ranking)[:512]:add(ps,1,'five_prime_support_stress')
    assert len(result)==3580 and len({r['id'] for r in result})==3580
    return sorted(result,key=lambda t:ranking(t['id']))


def main():
    selected=tasks()
    scope={
        'coverage_type':'Exact learning-data collection; no new cuboid search coverage credited',
        'definition':(
            'Complete selected cofactor blocks retain every rational-root configuration, '
            'all actual EEE Euler-brick lifts, and deterministic stratified samples of '
            'failures with sampling rates and exact population counts. The proposed NN '
            'target is nonclassical three-face completion, NOT probability of a perfect '
            'cuboid. CEE/EEC partial configurations are separately typed. Known arithmetic '
            'territory is deliberately included for learning and controls.'),
        'omitted':[
            'Unretained common failures are not individually stored; their sampling rates/population counts are retained.',
            'OPEN/interrupted block shards are quarantined and must not enter training.',
            'No final perfect-cuboid positive examples are assumed or fabricated.',
            'No neural model is deployed into the exact search; no learned rejection earns coverage.',
            'No claim of a representative sample of all cuboids, globally novel bricks, or all rational lifts.',
        ],
        'novelty_note':(
            'New data objective: exact shared-point allocation completion beyond recognized '
            'classical families, not another relative-near-miss predictor. Raw outcomes, '
            'predecision inputs, split/group metadata and sampling weights are separate.'),
    }
    config=make_manifest(selected,HERE,scope,
        cpus=list(range(8))+list(range(22,30)),seconds=7200,
        kernel='collect_lift_data.py',
        extra_sources=['body_kernel_frozen.py','brick_families_frozen.py','dashboard.py',
                       'build_data_manifest.py','launch_after_search.py'],
        run_id='exact-lift-learning-data-20260914-v1')
    config['storage_limits']={
        'max_total_bytes':16<<30,'max_total_files':100000,'reserve_free_bytes':20<<30,
        'task_max_bytes':64<<20,'task_max_files':8,'max_result_bytes':2<<20,
    }
    config['experiment']={
        'data_target':'has_nonclassical_eee_lift',
        'target_not':'perfect_cuboid_probability',
        'prime_pool':POOL,'task_selection_seed':SEED,
        'cohorts':dict(Counter(t['data_cohort'] for t in selected)),
        'negative_retention':'Collector-pinned deterministic stratified hash rates; all rational-root configurations retained.',
        'training_authorization':'No model training or production ranking change in this collection job.',
        'max_runtime_seconds':7200,'worker_count':16,
        'start_after_utc':'2026-09-14T19:17:38.709912+00:00',
        'start_after_unit':'cuboid-correlated-rotation-20260914-v1.service',
        'must_preserve_previous_run':True,
        'next_gate':'Independent data audit, leakage-aware split feasibility, then cost-matched NN/baseline evaluation.',
    }
    # Counter names supplied by the collector are also retained unabridged in
    # kernel_counters. Unknown keys are harmlessly absent from the display.
    config['display_counter_keys']=['dataset_records',
        'dataset_nonclassical_eee_configurations',
        'dataset_eee_euler_brick_roots',
        'dataset_eee_nonclassical_root_representations','quadratics_evaluated']
    config['counter_labels']={
        key:{'label':label,'unit':'completed data blocks only'}
        for key,label in {
            'dataset_records':'Retained exact records (includes one header per block)',
            'dataset_nonclassical_eee_configurations':'Nonclassical EEE-positive configurations (not cuboids)',
            'dataset_eee_euler_brick_roots':'Positive Euler-brick lift representations',
            'dataset_eee_nonclassical_root_representations':'Nonclassical lift representations (may repeat)',
            'quadratics_evaluated':'Exact oracle quadratics (data collection)',
        }.items()
    }
    destination=HERE/'DATA_MANIFEST.json'
    write_json(destination,config)
    summary={
        'status':'DATA_MANIFEST_NOT_COMPLETED_DATA',
        'manifest_sha256':hashlib.sha256(destination.read_bytes()).hexdigest(),
        'tasks':len(selected),'cpus':config['cpus'],'duration_seconds':7200,
        'cohorts':config['experiment']['cohorts'],'scope':scope,
    }
    write_json(HERE/'DATA_MANIFEST_SUMMARY.json',summary)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
