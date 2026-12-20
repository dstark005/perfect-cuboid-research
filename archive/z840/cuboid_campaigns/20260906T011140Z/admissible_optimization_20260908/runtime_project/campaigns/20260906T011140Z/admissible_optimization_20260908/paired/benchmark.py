#!/usr/bin/env python3
"""Matched whole-process benchmark, to be run under the EXCLUSIVE CPU lock.

No timings run at import. All methods receive the SAME requested coefficient
box and body bound; certified height pruning is independently toggled. The
reference is exact single-side enumeration/hash join, and a stronger reference
adds single-side modular image tests. Incomplete runs never earn a speed ratio.
"""
import argparse,hashlib,json,pathlib,statistics,subprocess,sys,time
HERE=pathlib.Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-dir',type=pathlib.Path,required=True)
    p.add_argument('--config',type=pathlib.Path,default=HERE/'sample_17_16.json')
    p.add_argument('--height-certificates',type=pathlib.Path,default=HERE/'sample_height_certificates.json')
    p.add_argument('--bound',type=int,default=8)
    p.add_argument('--body-max',type=int,default=(100000000000000**2+1)//2)
    p.add_argument('--rounds',type=int,default=3)
    p.add_argument('--primes',default='7,11,13,17,19,23,29,31,37,41,43')
    a=p.parse_args()
    if not 1<=a.rounds<=20 or a.bound<0 or a.body_max<=0:raise ValueError('invalid benchmark bounds')
    a.output_dir.mkdir(parents=True,exist_ok=False)
    rows=[];expected=None
    variants=[(method,height) for height in ('off','required') for method in ('exact','independent','paired')]
    summary={'status':'RUNNING','scope':'same requested subgroup box and primitive body bound; zero odd-edge interval credit',
             'bound':a.bound,'body_max':str(a.body_max),'rounds':a.rounds,'rows':rows}
    try:
        for rep in range(a.rounds):
            order=variants if rep%2==0 else list(reversed(variants))
            for method,height in order:
                tag=f'{rep:02d}_{method}_{height}';out=a.output_dir/tag
                cmd=[sys.executable,str(HERE/'paired_search.py'),'--config',str(a.config),
                     '--output-dir',str(out),'--method',method,'--height-cap',height,
                     '--bound',str(a.bound),'--body-max',str(a.body_max),'--primes',a.primes,
                     '--height-certificates',str(a.height_certificates),'--seconds','120']
                start=time.monotonic()
                r=subprocess.run(cmd,capture_output=True,text=True,timeout=150)
                elapsed=time.monotonic()-start
                (a.output_dir/(tag+'.stdout')).write_text(r.stdout)
                (a.output_dir/(tag+'.stderr')).write_text(r.stderr)
                if r.returncode==42:
                    summary['status']='WITNESS_STOP';summary['witness_artifacts']=str(out)
                    print(json.dumps(summary),flush=True);return 42
                data=json.loads((out/'result.json').read_text())
                row={'method':method,'height_cap':height,'round':rep,'process_wall_seconds':elapsed,
                     'command':cmd,'returncode':r.returncode,'result':data}
                rows.append(row)
                if r.returncode or data['status']!='COMPLETE_STATED_SUBGROUP_BOX' or data['pending_pairs']!=0:
                    raise RuntimeError('incomplete benchmark case: '+tag)
                common=[]
                for line in (out/'exact_checks.jsonl').read_text().splitlines():
                    record=json.loads(line)
                    if record['status']=='BOUNDARY':common.append(json.dumps(record,sort_keys=True))
                common.sort()
                if expected is None:expected=common
                if common!=expected:raise ArithmeticError('exact final coefficient-pair sets differ')
        summary['medians']=[]
        for method,height in variants:
            selected=[r for r in rows if (r['method'],r['height_cap'])==(method,height)]
            summary['medians'].append({'method':method,'height_cap':height,
                'process_wall_seconds':statistics.median(r['process_wall_seconds'] for r in selected),
                'thread_cpu_seconds':statistics.median(r['result']['thread_cpu_seconds'] for r in selected),
                'exact_points':selected[0]['result']['exact_points'],
                'common_pairs':selected[0]['result']['exact_common_pairs'],
                'retained_bounds':selected[0]['result']['retained_coefficient_bounds']})
        summary['status']='PASS_MATCHED_COMPLETE_DOMAINS'
        summary['driver_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
        print(json.dumps({k:v for k,v in summary.items() if k!='rows'},indent=2));return 0
    except Exception as exc:
        summary['status']='INCOMPLETE';summary['error']=str(exc);raise
    finally:
        (a.output_dir/'result.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':raise SystemExit(main())
