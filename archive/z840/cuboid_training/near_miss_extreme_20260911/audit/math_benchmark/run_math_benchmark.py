#!/usr/bin/env python3
"""Bounded selected-factor GMP CPU benchmark; no jobs/GPU changes."""
import argparse,gzip,hashlib,json,os,statistics,sys,tempfile,time
from pathlib import Path
BASE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(BASE/'code'))
import extreme_math as m
import extreme_inputs as inputs

def atomic(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    fd,tmp=tempfile.mkstemp(prefix='.'+path.name,dir=path.parent)
    with os.fdopen(fd,'wb') as f:f.write(gzip.compress(raw,mtime=0) if path.suffix=='.gz' else raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)

def rawhex(v):
    if isinstance(v,m.gmpy2.mpz):return m.encode(v)
    if isinstance(v,dict):return {k:rawhex(x) for k,x in v.items()}
    if isinstance(v,(tuple,list)):return [rawhex(x) for x in v]
    return v

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--case',required=True);ap.add_argument('--seconds',type=float,default=180);ap.add_argument('--core',type=int,default=14);ap.add_argument('--repeats',type=int,default=1);ap.add_argument('--checkpoint-pairs',type=int,default=4096);ap.add_argument('--tag',default='');ap.add_argument('--max-pairs',type=int);a=ap.parse_args()
    os.sched_setaffinity(0,{a.core});out=BASE/'audit/math_benchmark'/(a.case+('_'+a.tag if a.tag else ''));out.mkdir(exist_ok=True)
    if a.case.startswith('retained_'):
        ident=a.case[len('retained_'):]
        source=BASE.parent/'near_miss_ladder_20260911/audit/extrapolation_20260911T133212Z/known_factor_cpu_cases_and_certificates.json'
        case=next(c for c in json.loads(source.read_bytes())['cases'] if c['id']==ident)
        x=m.integer(case['x']);factors=[(m.integer(p),int(e)) for p,e in case['factors']]
        for c in case['certificates']:
            p,k=m.integer(c['prime']),m.integer(c['k']);power=m.integer(1)<<c['m']
            assert k%2 and 0<k<power and p==k*power+1 and power*power>p
            assert m.gmpy2.powmod(c['witness'],(p-1)//2,p)==p-1
        provenance={'type':'retained independently rechecked Proth certificates','source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest()}
    elif a.case=='balanced_10000':
        case=inputs.generate_case(10000,0,'extreme-20260911-v1',BASE/'audit/input_generator_pilot')
        x=m.integer(case['x']);factors=[(m.integer(p),e) for p,e in case['factors']]
        provenance={'type':'independently certified Pocklington balanced bank','certificate_refs':case['certificate_refs'],'sampling':case['sampling'],'bank_sha256':case['bank_sha256']}
    elif a.case in ('published_101k','published_1m'):
        exponents=(216091,110503,9689) if a.case=='published_101k' else (3021377,216091,86243)
        factors=[((m.integer(1)<<p)-1,1) for p in exponents]+[(m.integer(1009),1)]
        assert all(1009%p for p in range(2,32))
        x=m.integer(1)
        for p,e in factors:x*=p**e
        provenance={'type':'published proven Mersenne primes plus trial-proven 1009; no local Lucas-Lehmer replay','mersenne_exponents':list(exponents),'registry_url':'https://www.mersenne.org/primes/','shape':'three very unequal Mersenne primes and one small prime; selected and biased'}
    else:raise ValueError('Unknown case')
    plan={'case':a.case,'x_hex':m.encode(x),'factors_hex':[[m.encode(p),e] for p,e in factors],'provenance':provenance,'cpu_affinity':[a.core],'wall_budget_each_seconds':a.seconds,'repeats':a.repeats,'checkpoint_pairs':a.checkpoint_pairs,'source_sha256':hashlib.sha256((BASE/'code/extreme_math.py').read_bytes()).hexdigest(),'gmpy2':m.gmpy2.version(),'gmp':m.gmpy2.mp_version(),'coverage_credit':False}
    atomic(out/'plan.json.gz',plan)
    runs=[]
    for rep in range(a.repeats):
        start=time.monotonic()
        def progress(ev):
            atomic(out/'progress.json',{'case':a.case,'repeat':rep,**ev})
            if ev['phase']!='PREPARED':print(json.dumps({'case':a.case,'repeat':rep,'phase':ev['phase'],'pairs':ev['pairs_processed'],'seconds':ev['wall_seconds']}),flush=True)
            return time.monotonic()-start<a.seconds
        def candidate(ev):atomic(out/('ZERO_'+ev['phase']+'.json.gz'),rawhex(ev))
        result=m.score(x,factors,factors_proven=True,progress=progress,checkpoint_pairs=a.checkpoint_pairs,candidate_callback=candidate,max_pairs_this_call=a.max_pairs)
        atomic(out/('result_'+str(rep)+'.json.gz'),result)
        runs.append({'status':result['status'],'partners':result['partners'],'pairs_processed':result['pairs_processed'],'pairs_total':result['pairs_total'],'target_comparisons':result['target_comparisons'],'timing':result['timing'],'best_bits':result['best_by_metric']['relative_fracT']['approximate_closeness_bits'] if result['best_by_metric']['relative_fracT'] else None,'primitive_best_bits':result['best_relative_primitive']['approximate_closeness_bits'] if result['best_relative_primitive'] else None,'result_bytes':(out/('result_'+str(rep)+'.json.gz')).stat().st_size})
        if not result['complete']:break
    summary={'status':'COMPLETE' if all(r['status']=='COMPLETE' for r in runs) else 'BOUNDED_PARTIAL','case':a.case,'x_bits':x.bit_length(),'decimal_digits':len(x.digits(10)),'runs':runs,'median_total_wall_seconds':statistics.median(r['timing']['total_wall_seconds'] for r in runs),'median_total_cpu_seconds':statistics.median(r['timing']['total_cpu_seconds'] for r in runs),'source_sha256':plan['source_sha256'],'coverage_credit':False,'provenance':provenance}
    atomic(out/'SUMMARY.json',summary);print(json.dumps(summary),flush=True)
if __name__=='__main__':main()
