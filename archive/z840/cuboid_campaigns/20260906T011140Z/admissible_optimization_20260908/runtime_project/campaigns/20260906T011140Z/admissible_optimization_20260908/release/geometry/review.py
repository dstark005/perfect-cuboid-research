#!/usr/bin/env python3
"""Bounded release routing/pin/profile controls; no GPU or benchmark."""
import argparse,importlib.util,json,pathlib,shutil,subprocess,sys,tempfile
from fractions import Fraction as F
HERE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('geometry_release',HERE/'launch.py')
release=importlib.util.module_from_spec(spec);spec.loader.exec_module(release)
RUNTIME=HERE.parents[1]/'geometry_direct'
H='5000000000000000000000000000'

def main():
    sys.set_int_max_str_digits(0)
    work=pathlib.Path(tempfile.mkdtemp(prefix='TEST_ONLY_GEOMETRY_RELEASE_',dir=HERE));checks=[];seq=0
    def parsed(flags):
        p=argparse.ArgumentParser(add_help=False);p.add_argument('--engine');p.add_argument('--height-cap');p.add_argument('--height-certificate');p.add_argument('--generator-mode',default='doubled')
        return p.parse_known_args(flags)[0]
    cases=[([],('native','off',None)),
        (['--bound','1'],('native','off',None)),
        (['--body-max',H],('auto','auto','direct_height_doubled.json')),
        (['--body-max',H,'--generator-mode','original'],('auto','auto','direct_height_original.json')),
        (['--body-max',H,'--config','custom.json'],('native','auto',None)),
        (['--body-max',H,'--engine','native','--height-cap','off'],('native','off','direct_height_doubled.json')),
        (['--engine','exact'],('exact','off',None)),
        (['--body-max',H,'--generator-mode','original','--generator-mode=doubled','--height-certificate=custom.json'],('auto','auto','custom.json'))]
    for args,expected in cases:
        forwarded,_=release.profile_arguments(args,RUNTIME);got=parsed(forwarded)
        actual=(got.engine,got.height_cap,pathlib.Path(got.height_certificate).name if got.height_certificate else None)
        assert actual==expected,(args,actual,expected)
    checks.append({'name':'eight_argument_profiles_explicit_overrides_win','status':'PASS'})
    def call(tag,args,code=0):
        nonlocal seq
        out=work/(str(seq)+'_'+tag);seq+=1
        p=subprocess.run([sys.executable,'-I','-B',str(HERE/'launch.py'),'--output-dir',str(out),*args],capture_output=True,text=True,timeout=60)
        (work/(out.name+'.stdout')).write_text(p.stdout);(work/(out.name+'.stderr')).write_text(p.stderr)
        assert p.returncode==code,(p.returncode,p.stdout,p.stderr,args)
        result=json.loads((out/'status.json').read_text()) if (out/'status.json').exists() else None
        return result,out
    run,out=call('body_profile',['--body-max',H,'--generator-mode','original','--torsion','both','--bound','8'])
    assert run['status']=='COMPLETE_AUXILIARY_DIRECT_DOMAIN'
    engine=run['engine_result'];assert engine['engine']=='exact' and engine['effective_bound']==3
    assert not engine['SymPy_imported'] and not engine['native_executed'] and engine['pending_reconstruction']==0
    checks.append({'name':'bounded_body_profile_actual_stdlib_exact_driver','status':'PASS','effective_bound':3,'points':engine['processed']})
    run,_=call('no_body',['--bound','1','--images','full','--prime-policy','fixed','--prime-count','2'])
    assert run['status']=='COMPLETE_AUXILIARY_DIRECT_DOMAIN' and run['engine_result']['engine']=='native'
    assert run['engine_result']['height_pruning']['mode']=='off'
    checks.append({'name':'no_body_bound_preserves_native_fallback','status':'PASS'})
    config={'fiber':[22,1],'face':[483,44,485],
        'generators':[['1636404/25','4537748292/125'],['-10164','4319700']],
        'scope':'TEST_ONLY swapped actual generators for certificate-mismatch control'}
    custom=work/'custom.json';custom.write_text(json.dumps(config))
    args=['--config',str(custom),'--generator-mode','original','--body-max',H,'--bound','1',
          '--height-certificate',str(RUNTIME/'direct_height_original.json'),'--prime-count','2']
    run,_=call('custom_auto',args)
    assert run['status']=='COMPLETE_AUXILIARY_DIRECT_DOMAIN' and run['engine_result']['engine']=='native'
    assert run['engine_result']['height_pruning']['fallback'] and run['engine_result']['effective_bound']==1
    failed,_=call('custom_required',args+['--height-cap','on'],code=3)
    assert failed['status']=='INCOMPLETE'
    checks.append({'name':'custom_mismatch_auto_native_and_explicit_on_fail_closed','status':'PASS'})
    fake=work/'forged_runtime';fake.mkdir()
    manifest=json.loads((RUNTIME/'DIRECT_BUNDLE.json').read_text())
    for row in manifest['files']:shutil.copy2(RUNTIME/row['path'],fake/row['path'])
    shutil.copy2(RUNTIME/'DIRECT_BUNDLE.json',fake/'DIRECT_BUNDLE.json')
    (fake/'direct_tiny.py').write_text((fake/'direct_tiny.py').read_text()+'\n# TEST_ONLY tamper\n')
    bad,_=call('forged_source',['--runtime-dir',str(fake),'--dry-run'],code=3);assert bad is None
    # Even coordinated source+manifest rewrites are refused by the pinned
    # complete DIRECT_BUNDLE manifest digest.
    import hashlib
    for row in manifest['files']:
        if row['path']=='direct_tiny.py':
            raw=(fake/row['path']).read_bytes();row['sha256']=hashlib.sha256(raw).hexdigest();row['bytes']=len(raw)
    (fake/'DIRECT_BUNDLE.json').write_text(json.dumps(manifest))
    bad,_=call('forged_manifest',['--runtime-dir',str(fake),'--dry-run'],code=3);assert bad is None
    checks.append({'name':'forged_source_and_rewritten_manifest_refused','status':'PASS'})
    adapter,_=release.helpers()
    # Real Euler brick, independently rejected by GMP as body-irrational.
    record={'status':'TEST_ONLY_KNOWN_EULER_BRICK','integer_lengths':['44','117','240','125','244','267','270']}
    answer=adapter.verify(record,release.ROOT/'campaigns/20260906T011140Z/code/verify_cuboid_gmp',
        release.DEFAULT_GMP_SHA,work/'geometry_GMP_negative',claimed_perfect=False)
    assert answer['status']=='REJECTED_BY_BOTH'
    checks.append({'name':'direct_seven_length_schema_real_GMP_negative','status':'PASS'})
    result={'status':'PASS','checks':checks,'artifacts':str(work),'runtime_bundle':release.EXPECTED_BUNDLE,
            'runtime_manifest_sha256':release.EXPECTED_MANIFEST,'vendor_pins':release.VENDOR,
            'services_changed':False,'registries_changed':False,'GPU_used':False,'campaign_interval_credit':False}
    (HERE/'RELEASE_REVIEW.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
