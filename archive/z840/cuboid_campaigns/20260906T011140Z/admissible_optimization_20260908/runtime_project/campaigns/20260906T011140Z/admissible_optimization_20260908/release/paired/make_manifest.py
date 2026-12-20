#!/usr/bin/env python3
"""Freeze release metadata only; never changes the approved paired runtime."""
import hashlib,json,pathlib
HERE=pathlib.Path(__file__).resolve().parent
STAGE=HERE.parents[1];ROOT=STAGE.parents[2]
from launch import EXPECTED_BUNDLE,checked_runtime


def main():
    runtime,manifest,_=checked_runtime(STAGE/'paired')
    files=[]
    def add(path,role):
        raw=path.read_bytes();files.append({'path':str(path.relative_to(ROOT)),
            'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'mode':oct(path.stat().st_mode&0o777),'role':role})
    for name in ('launch.py','witness_adapter.py','paired_job.sh','review.py','README.md','profile.json','make_manifest.py'):
        add(HERE/name,'release')
    for row in manifest['files']:add(runtime/row['path'],'frozen_runtime')
    add(runtime/'SOURCE_MANIFEST.json','runtime_manifest')
    controls=HERE/'TEST_ONLY_RELEASE_REVIEW_4g9a4u1g/result.json'
    add(controls,'validation_evidence')
    verifier=ROOT/'campaigns/20260906T011140Z/code/verify_cuboid_gmp'
    if hashlib.sha256(verifier.read_bytes()).hexdigest()!='16e597ae9c36454a5a93055b418af939ee1f4bb1ebc34356afe6cdfe0a132d10':
        raise ValueError('approved packaged GMP verifier changed')
    add(verifier,'independent_verifier');add(verifier.with_suffix('.cpp'),'independent_verifier_source')
    release_rows=[r for r in files if r['role']=='release']
    bundle=hashlib.sha256(''.join(r['path']+' '+r['sha256']+'\n' for r in release_rows).encode()).hexdigest()
    result={'schema_version':1,'status':'READY_FOR_TRUSTED_HOST_PACKAGING',
        'release_bundle_sha256':bundle,'frozen_runtime_bundle_sha256':EXPECTED_BUNDLE,
        'files':files,'recommended_profile':json.loads((HERE/'profile.json').read_text()),
        'validation':{'status':'PASS','groups':16,'result':str(controls.relative_to(ROOT)),
                      'no_fake_perfect_cuboid_control':True},
        'dependencies':{'runtime':'Python3.11+ stdlib (tested3.12)',
                        'live_fibres':'current project data/trackB/live_fibers.txt; preserve authoritative file',
                        'GMP_verifier':'packaged generic executable; approved path/SHA defaults in paired_job.sh, explicit overrides supported'},
        'preserve_existing':['CURRENT_ENGINE.json','CONSTRUCTIVE_ENGINES.json','data/trackB/live_fibers.txt',
                             'code/kroute/capped.sh','campaign configs, credentials, receipts, workloads and services'],
        'candidate_notifications':'none; outer operator/coordinator owns notification',
        'campaign_interval_credit':False,'remote_or_GPU_actions_in_this_release':False}
    (HERE/'RELEASE_MANIFEST.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'release_bundle_sha256':bundle,'files':len(files),
                      'manifest':str(HERE/'RELEASE_MANIFEST.json')},indent=2))


if __name__=='__main__':main()
