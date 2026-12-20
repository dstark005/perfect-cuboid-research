#!/usr/bin/env python3
"""Small installed-runtime acceptance; never submits campaign receipts."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-dir',type=Path,required=True)
    a=p.parse_args();root=Path(__file__).resolve().parent
    out=a.output_dir.resolve();out.mkdir(parents=True,exist_ok=False)
    stage=root/'campaigns/20260906T011140Z/admissible_optimization_20260908'
    manifest=json.loads((root/'MANIFEST.json').read_text())
    for row in manifest['files']:
        file=root/row['path']
        if file.is_symlink() or not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest()!=row['sha256']:
            raise ValueError('installed file pin mismatch: '+row['path'])
    records=[]
    def run(name,command,expected=0):
        cp=subprocess.run(list(map(str,command)),capture_output=True,text=True,timeout=45)
        (out/(name+'.stdout')).write_text(cp.stdout);(out/(name+'.stderr')).write_text(cp.stderr)
        records.append(dict(name=name,returncode=cp.returncode,expected_exit=expected))
        if cp.returncode!=expected:raise RuntimeError(name+' failed; inspect preserved stdout/stderr')
        return cp
    verifier=root/'campaigns/20260906T011140Z/code/verify_cuboid_gmp'
    verifier_sha=hashlib.sha256(verifier.read_bytes()).hexdigest()
    arithmetic=json.loads(run('gmp_selftest',[verifier,'--selftest'],10).stdout)
    assert arithmetic['status']=='SELFTEST_PASSED' and arithmetic['perfect_cuboid'] is False
    near=json.loads(run('gmp_real_euler_negative',[verifier,117,44,240],1).stdout)
    assert near['status']=='REJECTED' and near['square_flags']==[True,True,True,False]
    H=(100000000000000**2+1)//2
    run('paired',[sys.executable,stage/'release/paired/launch.py','run','--output-dir',out/'paired',
                  '--body-max',H,'--verifier',verifier,'--verifier-sha256',verifier_sha])
    paired=json.loads((out/'paired/status.json').read_text())
    assert paired['status']=='COMPLETE_AUXILIARY_SUBGROUP_DOMAIN'
    assert paired['automatic_rank_one_caps']=={'P':5,'Q':3}
    assert paired['engine_result']['pending_pairs']==0 and paired['engine_result']['verified_cuboids']==0
    run('geometry',[sys.executable,stage/'release/geometry/launch.py','--output-dir',out/'geometry',
                    '--body-max',H,'--generator-mode','original','--torsion','both',
                    '--verifier',verifier,'--verifier-sha256',verifier_sha])
    geometry=json.loads((out/'geometry/status.json').read_text())
    assert geometry['status']=='COMPLETE_AUXILIARY_DIRECT_DOMAIN'
    assert geometry['engine_result']['engine']=='exact' and geometry['engine_result']['effective_bound']==3
    assert geometry['engine_result']['pending_reconstruction']==0 and geometry['engine_result']['verified_cuboids']==0
    family=stage/'cofactor/family_job.py'
    args=[sys.executable,family,'--factors','3:2,5:1,7:1,65537:1','--x0',50000000000001,'--x1',75000000000001]
    plan=json.loads(run('family_profile',[*args,'--dry-run']).stdout)
    assert plan['profile']=='scan' and plan['effective_options']['target-mode']==4
    assert plan['effective_options']['body-min']==2**53
    actual=json.loads(run('family_actual',args).stdout)
    assert actual['status']=='complete' and actual['target_mode']==4 and actual['counts']['pairs']>0
    small=json.loads(run('family_small',[sys.executable,family,'--factors','3:1,5:1,7:1','--x0',3,'--x1',1000001,
                                         '--annulus',1,'--body-min',0,'--audit-roots',1]).stdout)
    assert small['status']=='complete' and small['root_count']>0
    result=dict(status='PASS',files_verified=len(manifest['files']),tests=records,
                paired_caps=paired['automatic_rank_one_caps'],geometry_bound=geometry['engine_result']['effective_bound'],
                family_profile=plan['profile'],family_small_root_count=small['root_count'],
                coverage_credited=0,services_changed=False,verifier_sha256=verifier_sha)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
