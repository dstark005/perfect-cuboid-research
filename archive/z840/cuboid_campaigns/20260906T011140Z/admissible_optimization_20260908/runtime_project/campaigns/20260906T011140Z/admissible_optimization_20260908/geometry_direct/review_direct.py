#!/usr/bin/env python3
"""Bounded actual-driver controls, no benchmark/interval credit or GPU."""
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
import importlib.util,json,os,subprocess,sys,tempfile
from geometry_tables import exact_reconstruct,model
from direct_tiny import load_input,reconstruct_point
from direct_height import cap_from_certificate
from paired_models import axis_model,primitive_master_lengths

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
OLD=ROOT/'campaigns/20260906T011140Z/near_miss_optimization_20260908/geometry'
H=5000000000000000000000000000

def main():
    sys.set_int_max_str_digits(0) # All helper certificates have explicit size/bit caps.
    work=Path(tempfile.mkdtemp(prefix='TEST_ONLY_DIRECT_',dir=HERE));checks=[];seq=0
    spec=importlib.util.spec_from_file_location('old_direct_tables',OLD/'geometry_tables.py')
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    def call(tag,argv,rc=0,base=HERE):
        nonlocal seq
        folder=work/(str(seq)+'_'+tag);seq+=1
        cmd=[sys.executable,str(base/'geometry_driver.py'),'--output-dir',str(folder),
             '--torsion','both','--images','full','--prime-policy','fixed','--prime-count','2',
             '--bound','4','--max-reconstructions','1000','--max-reconstruction-bits','65536',*argv]
        p=subprocess.run(cmd,capture_output=True,text=True,timeout=45)
        (work/(folder.name+'.stdout')).write_text(p.stdout);(work/(folder.name+'.stderr')).write_text(p.stderr)
        assert p.returncode==rc,(cmd,p.returncode,p.stdout,p.stderr)
        result=json.loads((folder/'result.json').read_text()) if (folder/'result.json').exists() else json.loads((folder/'failure.json').read_text())
        rows=[json.loads(line) for line in (folder/'exact_checks.jsonl').read_text().splitlines()] if (folder/'exact_checks.jsonl').exists() else []
        return result,rows,folder
    def rowkey(row):return row['offset'],row['n'],row['m']
    def inside(rows):return {rowkey(r):r['status'] for r in rows if r['status']!='OUTSIDE_BODY_BOUND'}
    for mode in ('original','doubled'):
        config,original,_,data=load_input(None,mode)
        old_config,old_original,_=old.load_config()
        old_data=old.model(old_config,old_original,mode)
        assert all(data[k]==old_data[k] for k in ('face','seeds','torsion'))
        cert=json.loads((HERE/('direct_height_'+mode+'.json')).read_text())
        curve=axis_model(*config['fiber'],'P')
        cap=cap_from_certificate(cert,curve,data['seeds'],[None,data['torsion']],H)
        for n in range(-4,5):
            for m in range(-4,5):
                for name,T in [('identity',None),('order_four',data['torsion'])]:
                    old_record=old.exact_reconstruct(old_data,n,m,name,65536)
                    assert exact_reconstruct(old_data,n,m,name,65536)==old_record
                    P=curve.add(curve.add(curve.multiply(n,data['seeds'][0]),curve.multiply(m,data['seeds'][1])),T)
                    tiny=reconstruct_point(data['face'],P,H)
                    native=exact_reconstruct(old_data,n,m,name,65536,H)
                    assert tiny==native,(n,m,name,tiny,native)
                    if max(abs(n),abs(m))>cap['coefficient_abs_max']:
                        assert tiny['status']=='OUTSIDE_BODY_BOUND'
        common=['--generator-mode',mode]
        old_result,old_rows,_=call('old_'+mode,common,base=OLD)
        same,same_rows,_=call('same_'+mode,common+['--engine','native'])
        assert old_rows==same_rows and same['status']==old_result['status']
        certarg=['--height-certificate',str(HERE/('direct_height_'+mode+'.json'))]
        for engine in ('native','exact'):
            off,off_rows,_=call(engine+'_off_'+mode,common+['--engine',engine,'--body-max',str(H),'--height-cap','off'])
            on,on_rows,_=call(engine+'_on_'+mode,common+['--engine',engine,'--body-max',str(H),'--height-cap','on',*certarg])
            assert off['status']==on['status']=='COMPLETE_STATED_COEFFICIENT_SEARCH_WITH_BODY_BOUND'
            assert not off['pending_reconstruction'] and not on['pending_reconstruction']
            assert inside(off_rows)==inside(on_rows)
            kept={rowkey(r) for r in on_rows}
            assert all(r['status']=='OUTSIDE_BODY_BOUND' for r in off_rows if rowkey(r) not in kept)
            if engine=='exact':assert not on['native_executed'] and not on['SymPy_imported']
            checks.append({'name':engine+'_height_on_off_'+mode,'status':'PASS',
                'requested_bound':4,'effective_bound':on['effective_bound'],
                'off_records':len(off_rows),'on_records':len(on_rows),'within_body_records':len(inside(on_rows))})
        auto,_,_=call('auto_'+mode,common+['--engine','auto','--body-max',str(H),'--height-cap','on',*certarg])
        assert auto['engine']=='exact' and not auto['SymPy_imported']
        checks.append({'name':'domain_normalization_old_driver_and_auto_'+mode,'status':'PASS'})
    # Explicitly distinguish the direct Euler z from reciprocal C_P z.
    curve=axis_model(6,5,'P');P=(F(75),F(7350))
    direct=reconstruct_point((11,60,61),P,300)
    assert direct['primitive_body_squared']=='73225' and direct['within_requested_body_max']
    assert reconstruct_point((11,60,61),P,270)['status']=='OUTSIDE_BODY_BOUND'
    cp=primitive_master_lengths(6,5,curve.exact_t(P))
    assert cp['norms'][3]!=73225 and cp['norms'][3]>300**2
    checks.append({'name':'known_Euler_brick_direct_map_not_Cp_reciprocal_height','status':'PASS'})
    mismatched=HERE/'direct_height_doubled.json'
    failure,_,_=call('wrong_cert',['--generator-mode','original','--engine','exact','--body-max',str(H),
                    '--height-cap','on','--height-certificate',str(mismatched)],rc=3)
    assert failure['status']=='INCOMPLETE'
    fallback,_,_=call('wrong_cert_auto',['--generator-mode','original','--engine','auto','--body-max',str(H),
                    '--height-cap','auto','--height-certificate',str(mismatched)])
    assert fallback['height_pruning']['fallback'] and fallback['effective_bound']==4
    cap_failure,_,_=call('exact_cap',['--engine','exact','--max-reconstructions','1'],rc=3)
    assert cap_failure['status']=='INCOMPLETE' and cap_failure['pending_reconstruction']>0
    bits_failure,_,_=call('exact_bits',['--engine','exact','--max-reconstruction-bits','64'],rc=3)
    assert bits_failure['status']=='INCOMPLETE'
    checks.append({'name':'wrong_seed_certificate_auto_fallback_exact_count_and_bit_caps','status':'PASS'})
    # A failed final negative-audit fsync must never publish COMPLETE.
    import geometry_driver
    args=geometry_driver.parser().parse_args(['--output-dir',str(work/'negative_fsync_failure'),
              '--engine','exact','--bound','0'])
    real_fsync=os.fsync;injected=[]
    def reject_negative(fd):
        if not injected and os.readlink('/proc/self/fd/'+str(fd)).endswith('/exact_checks.jsonl'):
            injected.append(True);raise OSError('TEST_ONLY negative journal fsync failure')
        return real_fsync(fd)
    os.fsync=reject_negative
    try:
        try:geometry_driver.run(args)
        except OSError:pass
        else:raise AssertionError('durability failure did not stop exact run')
    finally:os.fsync=real_fsync
    assert injected and json.loads((args.output_dir/'result.json').read_text())['status']=='INCOMPLETE'
    checks.append({'name':'negative_audit_fsync_failure_cannot_commit_COMPLETE','status':'PASS'})
    result={'status':'PASS','checks':checks,'point_comparisons_to_original':324,
            'map_discriminator':'direct Euler(44,240,117), body²73225 differs from master reciprocal',
            'native_sha256':sha256((HERE/'native_geometry').read_bytes()).hexdigest(),
            'artifacts':str(work),'interval_credit':False,'GPU_used':False}
    (HERE/'DIRECT_REVIEW.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
