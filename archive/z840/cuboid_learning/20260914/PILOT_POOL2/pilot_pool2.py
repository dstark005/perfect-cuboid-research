#!/usr/bin/env python3
"""Disjoint-prime-pool diversity pilot for the exact-lift learning data.

Question: RUN_01 (pool 5..149) saturated at 124 distinct nonclassical bricks.
Does a disjoint pool of primes = 1 mod 4 yield NEW independent positives at a
rate comparable to RUN_01's matching cohorts? Uses the frozen, hash-pinned
collector unchanged. Data collection only: zero cuboid coverage credit.
"""
import argparse,gzip,hashlib,json,os,random,sys,time
from collections import Counter
from itertools import combinations
from math import gcd,isqrt
from multiprocessing import Pool
from pathlib import Path

POOL2=[157,173,181,193,197,229,233,241,257,269,277,281,293,313,317,337]
SEED='exact-lift-pool2-pilot-20260914-v1'


def tasks(n_four):
    out=[]
    for ps in combinations(POOL2,3):
        out.append({'id':'_'.join(f'q{p}e1' for p in ps),'factors':[[p,1] for p in ps],'cohort':'three_prime_e1'})
    fours=sorted(combinations(POOL2,4),key=lambda ps:hashlib.sha256((SEED+str(ps)).encode()).digest())[:n_four]
    for ps in fours:
        out.append({'id':'_'.join(f'q{p}e1' for p in ps),'factors':[[p,1] for p in ps],'cohort':'four_prime_e1'})
    return out


def work(item):
    task,base,code=item
    sys.path.insert(0,code);import collect_lift_data as data
    d=Path(base)/'tasks'/task['id'];d.mkdir(parents=True,exist_ok=True)
    seed=int(hashlib.sha256((SEED+':'+task['id']).encode()).hexdigest()[:16],16)
    t={'id':task['id'],'factors':task['factors'],'_output_dir':str(d),'sample_seed':seed,
       'max_label_rows':200000,'_candidate_path':str(d/'CANDIDATE.json')}
    r=data.run_task(t)
    bricks={}
    if r['status']=='COMPLETE':
        with gzip.open(d/'records.jsonl.gz','rb') as s:
            next(s)
            for line in s:
                if b'"nonclassical":true' not in line:continue
                row=json.loads(line)
                for root in row['oracle']['roots']:
                    if root.get('nonclassical') is True:
                        bricks[root['canonical_brick_id']]={'edges':root['edges'],'body_N':root['body_N'],
                                                            'family':row['normalized_rotation_family_id']}
    (d/'RESULT.json').write_text(json.dumps(r)+'\n')
    return {'id':task['id'],'cohort':task['cohort'],'status':r['status'],'reason':r.get('reason'),
            'hits':r.get('hits',[]),'counters':r.get('counters',{}),'bricks':bricks}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--base',required=True);ap.add_argument('--code',required=True)
    ap.add_argument('--workers',type=int,default=32);ap.add_argument('--four',type=int,default=300)
    a=ap.parse_args();base=Path(a.base);base.mkdir(parents=True,exist_ok=True)
    assert not (base/'PILOT_SUMMARY.json').exists()
    todo=tasks(a.four);random.Random(SEED).shuffle(todo)
    started=time.time();results=[]
    with Pool(a.workers) as pool:
        for i,r in enumerate(pool.imap_unordered(work,[(t,str(base),a.code) for t in todo]),1):
            results.append(r)
            if r['status']!='COMPLETE' or r['hits']:
                print('ATTENTION',json.dumps({k:r[k] for k in ('id','status','reason','hits')}),flush=True)
            if i%50==0:print(json.dumps({'done':i,'of':len(todo),'elapsed':round(time.time()-started)}),flush=True)
    bricks={};by_cohort={}
    for r in results:
        by_cohort.setdefault(r['cohort'],set()).update(r['bricks'])
        for bid,b in r['bricks'].items():
            g=bricks.setdefault(bid,{**b,'cofactors':0});g['cofactors']+=1
    sq=lambda n:isqrt(n)**2==n;failures=0
    for b in bricks.values():
        x,y,z=map(int,b['edges'])
        failures+=not(min(x,y,z)>0 and gcd(gcd(x,y),z)==1 and sq(x*x+y*y) and sq(x*x+z*z) and sq(y*y+z*z)
                      and not sq(x*x+y*y+z*z) and int(b['body_N'])==x*x+y*y+z*z)
    summary={'status':'POOL2_DIVERSITY_PILOT_DATA_ONLY','pool':POOL2,'elapsed_seconds':time.time()-started,
             'tasks':len(results),'status_counts':dict(Counter(r['status'] for r in results)),
             'hits':[r for r in results if r['hits']],
             'rows':sum(int(r['counters'].get('dataset_configuration_records',0)) for r in results),
             'quadratics':sum(int(r['counters'].get('quadratics_evaluated',0)) for r in results),
             'distinct_nonclassical_bricks':len(bricks),
             'bricks_by_cohort':{k:len(v) for k,v in by_cohort.items()},
             'distinct_positive_families':len({b['family'] for b in bricks.values()}),
             'exact_recheck_failures':failures,'bricks':bricks,'cuboid_coverage_credit':0}
    (base/'PILOT_SUMMARY.json').write_text(json.dumps(summary,indent=1)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k!='bricks'},indent=1))


if __name__=='__main__':main()
