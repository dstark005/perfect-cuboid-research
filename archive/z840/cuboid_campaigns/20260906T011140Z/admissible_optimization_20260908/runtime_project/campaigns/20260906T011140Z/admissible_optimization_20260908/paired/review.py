#!/usr/bin/env python3
"""Bounded exact independent controls; no GPU, remote work or fake cuboid.

The positive join control joins an actual quartic to itself. It tests real
nonboundary coordinate matches, but is never sent to the perfect-cuboid CLI.
"""
import argparse,copy,hashlib,json,math,pathlib,subprocess,sys,tempfile,time
from fractions import Fraction as F
from itertools import product
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'geometry'))
from paired_models import axis_model,selected_seed
from paired_ec import Curve,Incomplete,parse_point
from paired_core import (Budget,ExactCache,Group,INF,Limits,all_coefficients,
    crt_axis,exact_hash_matches,generate_cosets,generated_vectors,local_group,
    modular_pair,prepare,projective)


def require(v,message):
    if not v:raise AssertionError(message)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output-dir',type=pathlib.Path)
    args=parser.parse_args()
    work=args.output_dir or pathlib.Path(tempfile.mkdtemp(prefix='TEST_ONLY_REVIEW_',dir=HERE))
    if args.output_dir:work.mkdir(exist_ok=False,parents=True)
    result={'status':'RUNNING','checks':[],'GPU_used':False,'campaign_interval_credit':False}
    def record(name,**extra):result['checks'].append(dict(name=name,status='PASS',**extra))
    def keep():
        (work/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    keep()
    try:
        # Independent brute solution sets for non-coprime CRT and signed boxes.
        nc=0
        for m,n in product(range(1,10),repeat=2):
            period=math.lcm(m,n)
            for a,b in product(range(m),range(n)):
                expected=[k for k in range(period) if k%m==a and k%n==b]
                actual=crt_axis(a,m,b,n)
                require(expected==([] if actual is None else [actual]),'CRT oracle')
                nc+=1
        record('generalized_CRT_brute',cases=nc)
        groups=[]
        for side in ('P','Q'):
            model=axis_model(17,16,side)
            groups.append(Group(model,[selected_seed(side)],list(model.torsion_points()),[3]))
        limits=Limits(seconds=60);budget=Budget(limits)
        primes=[2,3,5,7,11,13,17,19,23,29,31,37,41,43]
        images,skips=prepare(*groups,primes,limits,budget)
        plans,trace=generate_cosets(*groups,images,limits,budget)
        actual=set(generated_vectors(*groups,images,plans,limits,budget))
        expected={ (oi,a,oj,b) for oi,a in all_coefficients(groups[0]) for oj,b in all_coefficients(groups[1]) if modular_pair(images,oi,oj,a,b) }
        require(actual==expected,'same global modular predicate')
        record('CRT_vs_independent_cartesian_modular_oracle',vectors_tested=groups[0].size*groups[1].size,survivors=len(actual),skipped=skips)
        # Helper-owned exact group implementation is independent from paired_ec.
        points_checked=0
        for group in groups:
            for oi,coeff in all_coefficients(group):
                independent=group.model.add(group.offsets[oi],group.model.multiply(coeff[0],group.generators[0]))
                actual_point=group.curve.linear(group.offsets[oi],group.generators,coeff)
                require(actual_point==independent,'exact group oracle')
                for image in images:
                    p=image['p'];red=group.curve.reduce(actual_point,p)
                    exact_label=projective(group.model.exact_t(actual_point))
                    n,d=exact_label
                    label=(n*pow(d,-1,p)%p,1) if d%p else INF
                    require(label==group.model.mod_t(red,p),'projective t reduction')
                points_checked+=1
        record('exact_group_and_all_projective_charts',points=points_checked)
        # Actual positive nonboundary matches without pretending a cuboid exists.
        one=groups[0];same=Group(one.model,one.generators,one.offsets,[2])
        bp=Budget(limits);ims,_=prepare(same,same,[5,13,19,23,29],limits,bp)
        plan,_=generate_cosets(same,same,ims,limits,bp)
        candidates=list(generated_vectors(same,same,ims,plan,limits,bp))
        cache=ExactCache(same,same,limits,bp)
        got={v for v in candidates if cache.get(0,v[0],v[1])[1]==cache.get(1,v[2],v[3])[1]}
        oracle=set(exact_hash_matches(same,same,ExactCache(same,same,limits,bp)))
        require(got==oracle,'nonempty exact same-curve join')
        nonboundary=sum(cache.get(0,v[0],v[1])[1] not in (INF,(0,1),(1,1),(-1,1)) for v in got)
        require(nonboundary>0,'nonboundary positive controls absent')
        record('real_same_quartic_positive_join',exact_pairs=len(got),nonboundary_pairs=nonboundary,perfect_cuboid_claim=False)
        # Several declared directions; dependence never silently drops a column.
        two=Group(one.model,[one.generators[0],one.curve.mul(one.generators[0],2)],one.offsets[:2],[1,1])
        other=Group(one.model,one.generators,one.offsets[:2],[2])
        bp=Budget(limits);ims,_=prepare(two,other,[5,13,19],limits,bp)
        plan,_=generate_cosets(two,other,ims,limits,bp)
        got=set(generated_vectors(two,other,ims,plan,limits,bp))
        oracle={(oi,a,oj,b) for oi,a in all_coefficients(two) for oj,b in all_coefficients(other) if modular_pair(ims,oi,oj,a,b)}
        require(got==oracle,'three-coordinate CRT')
        record('all_declared_directions_and_dependencies',dimensions=3,survivors=len(got))
        repeated=Group(one.model,[one.generators[0],one.generators[0]],[None],[1,1])
        bp=Budget(limits);ims,_=prepare(repeated,other,[5,13],limits,bp)
        plan,_=generate_cosets(repeated,other,ims,limits,bp)
        got=set(generated_vectors(repeated,other,ims,plan,limits,bp))
        oracle={(oi,a,oj,b) for oi,a in all_coefficients(repeated) for oj,b in all_coefficients(other) if modular_pair(ims,oi,oj,a,b)}
        require(got==oracle,'repeated generator columns dropped')
        record('repeated_generator_directions',survivors=len(got))
        # 2G on the P curve has denominator divisible by the good prime5.
        multiple=one.curve.mul(one.generators[0],2)
        require(multiple[0].denominator%5==0,'denominator control premise')
        require(one.curve.reduce(multiple,5) is None,'rational reduction to infinity')
        period_one=Group(one.model,[multiple],[None],[2])
        loc,error=local_group(period_one,5,limits,Budget(limits))
        require(error is None and loc['periods']==(1,), 'identity reduction order1')
        record('good_prime_denominator_and_period_one')
        class UnknownMap:
            def __getattr__(self,n):return getattr(one.model,n)
            def mod_t(self,pt,p):return None
        unknown=Group(UnknownMap(),one.generators,[None],[1])
        ims,skips=prepare(unknown,other,[13],limits,Budget(limits))
        require(not ims and skips[0]['reason']=='unknown_parameter_chart','unknown chart lost candidates')
        record('unknown_chart_conservative_prime_skip')
        expired=Budget(limits);expired.start-=limits.seconds+1
        try:
            prepare(*groups,[13],limits,expired)
            raise AssertionError('expired budget accepted')
        except Incomplete:pass
        record('time_budget_incomplete')
        cfg=HERE/'sample_17_16.json'
        def cli(tag,extra,expected_status='COMPLETE_STATED_SUBGROUP_BOX'):
            destination=work/tag
            command=[sys.executable,str(HERE/'paired_search.py'),'--config',str(cfg),'--output-dir',str(destination),'--bound','3',*extra]
            started=time.monotonic()
            r=subprocess.run(command,capture_output=True,text=True,timeout=90)
            (work/(tag+'.stdout')).write_text(r.stdout);(work/(tag+'.stderr')).write_text(r.stderr)
            require(r.returncode!=42,'real witness: stop review and independently verify')
            if not (destination/'result.json').exists():raise AssertionError(tag+': '+r.stderr)
            data=json.loads((destination/'result.json').read_text())
            require(data['status']==expected_status,tag+': '+str(data))
            require((r.returncode==0)==(expected_status=='COMPLETE_STATED_SUBGROUP_BOX'),'CLI exit status')
            record('cli_'+tag,status_field=data['status'],exact_points=data['exact_points'],seconds=time.monotonic()-started)
            return data,destination
        outputs={}
        for method in ('exact','independent','paired'):
            data,path=cli(method,['--method',method])
            rows=[json.loads(s) for s in (path/'exact_checks.jsonl').read_text().splitlines()]
            outputs[method]={(tuple(r['P'][1]),r['P'][0],tuple(r['Q'][1]),r['Q'][0]) for r in rows if r['status']=='BOUNDARY'}
            require(data['verified_cuboids']==0 and data['exact_common_pairs']==16,'real fibre classification')
        require(outputs['paired']==outputs['exact']==outputs['independent'],'same-domain exact output sets')
        record('three_methods_same_final_match_set',boundary_pairs=16)
        for flag in ('--max-table','--max-local-pairs','--max-join-work','--max-image-entries'):
            data,_=cli('fallback_'+flag[6:],['--method','paired',flag,'1'])
            require(data['exact_common_pairs']==16,'conservative fallback changed exact matches')
        data,path=cli('candidate_cap',['--max-candidates','1'],'INCOMPLETE')
        require((path/'cosets.json').exists() and data['pending_pairs'] is None,'coset cap evidence lost')
        data,path=cli('exact_cap',['--max-exact-points','1'],'INCOMPLETE')
        require(data['pending_pairs']==16 and len((path/'modular_candidates.jsonl').read_text().splitlines())==16,'pending exact candidates lost')
        data,_=cli('storage_cap',['--max-exact-storage-bits','1'],'INCOMPLETE')
        require(data['pending_pairs']==16,'exact memory cap loses count')
        # A single modest prime retains false pairs; low bit limit fails safely.
        cli('coordinate_cap',['--primes','13','--max-bits','32'],'INCOMPLETE')
        # Proper hash-enumeration baseline survives height filtering identically.
        height=str((100000000000000**2+1)//2)
        baseline,_=cli('height_off',['--method','exact','--bound','6','--body-max',height])
        reduced,path=cli('height_required',['--method','exact','--bound','6','--body-max',height,'--height-cap','required','--height-certificates',str(HERE/'sample_height_certificates.json')])
        require(reduced['height_pruning']['covers_full_declared_cyclic_groups_within_body_bound'],'certified subgroup height scope')
        require(reduced['retained_coefficient_bounds']==[[5],[3]],'expected rigorous caps')
        require(baseline['exact_common_pairs']==reduced['exact_common_pairs'],'certified height changed admissible matches')
        certs=path/'height_certificates.json'
        for method in ('independent','paired'):
            data,_=cli('height_'+method,['--method',method,'--bound','6','--body-max',height,'--height-cap','required','--height-certificates',str(certs)])
            require(data['exact_common_pairs']==16 and data['retained_coefficient_bounds']==[[5],[3]],'height/method composition')
        # Preserve the exact archive and every source pin without changing originals.
        result['sources']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')}
        result['status']='PASS';keep();print(json.dumps(dict(result,artifact_directory=str(work)),indent=2))
    except Exception as exc:
        result['status']='FAIL';result['error']=type(exc).__name__+': '+str(exc);keep();raise


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    main()
