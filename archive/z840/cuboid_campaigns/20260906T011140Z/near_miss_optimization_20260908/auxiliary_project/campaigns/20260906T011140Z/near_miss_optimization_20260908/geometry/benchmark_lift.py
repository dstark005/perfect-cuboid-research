#!/usr/bin/env python3
"""Cold full-driver comparisons, including exact reconstruction and durability.

Caller must reserve the exclusive near-miss implementation CPU lock for timings.
"""
from pathlib import Path
from collections import Counter
import argparse,hashlib,json,statistics,subprocess,sys,tempfile,time
import geometry_tables as tab


CASES={'short':(24,7,0),'moderate':(48,7,0),'closed':(1000000,32,1)}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--repeats',type=int,default=3);p.add_argument('--cases',nargs='+',choices=tuple(CASES),default=list(CASES))
    a=p.parse_args()
    if a.output.exists() or not 1<=a.repeats<=5:raise ValueError('new output and1..5repeats required')
    work=Path(tempfile.mkdtemp(prefix='BENCHMARK_LIFT_',dir=tab.HERE));rows=[]
    for case in a.cases:
        bound,primes,block=CASES[case]
        for repeat in range(a.repeats):
            measurements={}
            for mode in (('off','p','p2') if repeat%2==0 else ('p2','p','off')):
                output=work/f'{case}_{repeat}_{mode}'
                command=[sys.executable,str(tab.HERE/'geometry_driver.py'),'--output-dir',str(output),
                    '--generator-mode','original','--torsion','both','--images','full','--prime-policy','fixed',
                    '--prime-count',str(primes),'--one-block',str(block),'--bound',str(bound),
                    '--prime-power-lift',mode,'--lift-prime','13','--max-reconstructions','10000',
                    '--max-reconstruction-bits','1000000','--reconstruction-seconds','90']
                start=time.perf_counter();run=subprocess.run(command,capture_output=True,text=True,timeout=180);elapsed=time.perf_counter()-start
                (work/(output.name+'.stdout')).write_text(run.stdout);(work/(output.name+'.stderr')).write_text(run.stderr)
                if run.returncode==42:print(run.stdout,flush=True);raise SystemExit(42)
                result=json.loads((output/'result.json').read_text()) if (output/'result.json').exists() else {}
                if run.returncode or result.get('status')!='COMPLETE_STATED_COEFFICIENT_SEARCH':
                    a.output.write_text(json.dumps({'status':'INCOMPLETE','completed_runs':rows,'failed_case':output.name,'returncode':run.returncode,'result':result},indent=2)+'\n')
                    raise RuntimeError((output.name,run.returncode,result,run.stderr))
                exact=[json.loads(line) for line in (output/'exact_checks.jsonl').read_text().splitlines()]
                points={(r['offset'],r['n'],r['m']):r['status'] for r in exact}
                if len(points)!=len(exact):raise AssertionError('duplicate exact results')
                plan=json.loads((output/'plan.json').read_text())
                row={'case':case,'repeat':repeat,'mode':mode,'process_seconds':elapsed,'driver_seconds':result['total_seconds'],
                     'exact_reconstruction_seconds':result['exact_reconstruction_seconds'],'native_seconds':sum(c['native_summary']['native_seconds'] for c in result['cosets']),
                     'native_process_seconds':sum(c['native_process_seconds'] for c in result['cosets']),
                     'lift_preparation_seconds':sum(c['seconds'] for c in plan['prime_power_lift']),
                     'coefficients':len(points),'exact_rejections':result['exact_rejections'],'boundaries':result['boundaries'],'pending':result['pending_reconstruction'],'path':str(output)}
                rows.append(row);measurements[mode]=points;print(json.dumps(row),flush=True)
            if measurements['off']!=measurements['p']:raise AssertionError('p13 baseline was not identical to unfiltered subgroup')
            if not measurements['p2'].keys()<=measurements['off'].keys():raise AssertionError('lift introduced coefficients')
            omitted=measurements['off'].keys()-measurements['p2'].keys()
            if any(measurements['off'][point]!='EXACT_REJECTION' for point in omitted):raise AssertionError('gate removed an unrejected exact point')
    summary=[]
    for case in a.cases:
        for mode in ('off','p','p2'):
            selected=[r for r in rows if r['case']==case and r['mode']==mode]
            summary.append({'case':case,'mode':mode,'runs':len(selected),'coefficients':selected[0]['coefficients'],
                **{field:statistics.median(r[field] for r in selected) for field in ('process_seconds','driver_seconds','exact_reconstruction_seconds','native_seconds','native_process_seconds','lift_preparation_seconds')}})
    result={'status':'PASS','scope':'same finite coefficient domains; original generators,both torsion representatives,full images; all emitted exact reconstructions completed','rows':rows,'summary':summary,
            'pins':{name:hashlib.sha256((tab.HERE/name).read_bytes()).hexdigest() for name in ('prime_power_lift.py','geometry_driver.py','native_geometry.cpp','native_geometry')},'artifacts':str(work),'GPU_executed':False,'coverage_credited':0}
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':'PASS','summary':summary},indent=2),flush=True)


if __name__=='__main__':main()
