#!/usr/bin/env python3
"""Bounded installed CPU acceptance; fresh durable artifacts; no coverage credit."""
import argparse,hashlib,json,os,pathlib,subprocess,sys,tempfile
ROOT=pathlib.Path(__file__).resolve().parent
STAGE=ROOT/'campaigns/20260906T011140Z/near_miss_optimization_20260908'

def main():
    p=argparse.ArgumentParser();p.add_argument('--output-dir',type=pathlib.Path)
    a=p.parse_args();work=a.output_dir or pathlib.Path(tempfile.mkdtemp(prefix='TEST_ONLY_HOST_SMOKE_',dir=ROOT))
    if a.output_dir:work.mkdir(parents=True,exist_ok=False)
    result={'status':'RUNNING','coverage_credited':0,'GPU_used':False,'services_changed':False,'checks':[]}
    def save():
        with (work/'result.json').open('w') as out:json.dump(result,out,indent=2);out.flush();os.fsync(out.fileno())
    def call(tag,cmd):
        with (work/(tag+'.stdout')).open('w') as out,(work/(tag+'.stderr')).open('w') as err:
            c=subprocess.run(cmd,stdout=out,stderr=err,timeout=120)
        if c.returncode==42:raise RuntimeError('WITNESS_STOP: exact candidate remains in durable outputs')
        if c.returncode:raise RuntimeError(tag+' failed with exit '+str(c.returncode))
        return (work/(tag+'.stdout')).read_text()
    save()
    try:
        import sympy,mpmath
        if (sympy.__version__,mpmath.__version__)!=('1.14.0','1.3.0'):raise RuntimeError('dependency version mismatch')
        result['dependencies']={'sympy':sympy.__version__,'mpmath':mpmath.__version__}
        geometry=STAGE/'geometry';fixtures=json.loads((geometry/'fixtures/manifest.json').read_text())
        pins=json.loads((geometry/'source_bundle_manifest.json').read_text())
        for row in pins['files']:
            if hashlib.sha256((geometry/row['path']).read_bytes()).hexdigest()!=row['sha256']:raise RuntimeError('geometry pin mismatch')
        for row in fixtures['items']:
            output=work/(row['offset']+'.jsonl')
            call('native_'+row['offset'],[str(geometry/'native_geometry'),'--input',str(geometry/'fixtures'/row['path']),
                 '--output',str(output),'--bound',str(row['bound']),'--one-block',str(row['one_block'])])
            records=[json.loads(s) for s in output.read_text().splitlines()]
            coords=sorted([r['n'],r['m']] for r in records if r.get('type')=='coefficient')
            if coords!=row['expected_coefficients'] or records[-1].get('status')!='SIEVE_COMPLETE':raise RuntimeError('native fixture mismatch')
            result['checks'].append({'name':'native_'+row['offset'],'status':'PASS','coefficient_count':len(coords)})
        driver_out=work/'driver'
        call('driver',[sys.executable,str(geometry/'geometry_driver.py'),'--output-dir',str(driver_out),
             '--generator-mode','original','--torsion','both','--images','full','--prime-policy','fixed',
             '--prime-count','7','--bound','24','--prime-power-lift','p2','--one-block','0',
             '--max-reconstructions','100','--max-reconstruction-bits','1000000','--reconstruction-seconds','90'])
        completed=json.loads((driver_out/'result.json').read_text())
        if completed['status']!='COMPLETE_STATED_COEFFICIENT_SEARCH' or completed['pending_reconstruction'] or completed['verified_cuboids']:
            raise RuntimeError('driver failed to finish finite fixture')
        if completed['exact_rejections']!=14 or completed['boundaries']!=2:raise RuntimeError('exact classification mismatch')
        for row in fixtures['items']:
            records=[json.loads(s) for s in (driver_out/(row['offset']+'.coefficients.jsonl')).read_text().splitlines()]
            coords=sorted([r['n'],r['m']] for r in records if r.get('type')=='coefficient')
            if coords!=row['expected_coefficients']:raise RuntimeError('fresh lifted table mismatch')
        result['checks'].append({'name':'driver_live_fibre_exact_reconstruction','status':'PASS','exact_rejections':14,'boundaries':2})
        native=json.loads(call('auxiliary',[sys.executable,str(STAGE/'auxiliary/smoke.py')]))
        if native['status']!='PASS':raise RuntimeError('six-length auxiliary smoke failed')
        result['checks'].append({'name':'six_length_native_and_C_ABI','status':'PASS','details':native})
        result['native_geometry_sha256']=hashlib.sha256((geometry/'native_geometry').read_bytes()).hexdigest()
        result['live_fibre_sha256']=hashlib.sha256((ROOT/'data/trackB/live_fibers.txt').read_bytes()).hexdigest()
        result['status']='PASS'
    except Exception as exc:
        result['status']='INCOMPLETE';result['error']=str(exc);save();raise
    save();print(json.dumps(dict(result,artifacts=str(work)),indent=2));return 0

if __name__=='__main__':raise SystemExit(main())
