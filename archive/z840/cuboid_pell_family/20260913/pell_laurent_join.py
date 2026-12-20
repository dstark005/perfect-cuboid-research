#!/usr/bin/env python3
"""Exact bounded Pell-Laurent constant-defect family join; not an edge scan.

Ring elements are integer pairs a+b*sqrt(D), and Laurent coefficients are
exact integers. Only even total root allocation is included in this chart.
Default multipliers are1/3,1/2,2/3,1,3/2,2,3 with common scale L=6.
No candidate is accepted from an encoded equality alone: full Laurent
coefficients are independently rechecked, then integer specializations are
checked with all three through-edge roots and the physical edge gcd.
"""
from fractions import Fraction
from itertools import product
from math import gcd,isqrt,lcm,prod
from pathlib import Path
import argparse,hashlib,json,os,resource,time

ZERO=(0,0);ONE=(1,0)
DEFAULT_LAMBDAS=(Fraction(1,3),Fraction(1,2),Fraction(2,3),Fraction(1),Fraction(3,2),Fraction(2),Fraction(3))

def qa(x,y):return x[0]+y[0],x[1]+y[1]
def qn(x):return -x[0],-x[1]
def qm(x,y,D):return x[0]*y[0]+D*x[1]*y[1],x[0]*y[1]+x[1]*y[0]
def qp(x,n,D):
    if n<0:x=(x[0],-x[1]);n=-n
    out=ONE
    while n:
        if n&1:out=qm(out,x,D)
        x=qm(x,x,D);n//=2
    return out
def qsign(x,D):
    a,b=x
    if not b:return (a>0)-(a<0)
    if not a:return (b>0)-(b<0)
    if a>0 and b>0:return 1
    if a<0 and b<0:return -1
    if a>0:return 1 if a*a>D*b*b else -1
    return 1 if D*b*b>a*a else -1
def clean(p):return {k:v for k,v in p.items() if v!=ZERO}
def pa(p,q,sign=1):
    out=dict(p)
    for k,v in q.items():out[k]=qa(out.get(k,ZERO),v if sign==1 else qn(v))
    return clean(out)
def ps(p,c,D):return clean({k:qm(v,c,D) for k,v in p.items()})
def pm(p,q,D):
    out={}
    for i,a in p.items():
        for j,b in q.items():out[i+j]=qa(out.get(i+j,ZERO),qm(a,b,D))
    return clean(out)
def shift(p,n):return {k+n:v for k,v in p.items()}
def invariant(p):return p=={-k:(a,-b) for k,(a,b) in p.items()}
def key(p):return tuple((k,*p[k]) for k in sorted(p))
def serialize(p):return [list(row) for row in key(p)]
def evaluate(p,n,unit,D):
    out=ZERO
    for k,v in p.items():out=qa(out,qm(v,qp(unit,2*n*k,D),D))
    assert out[1]==0,('not rational at specialization',out)
    return out[0]
def fundamental(D):
    for q in range(1,1000001):
        p=isqrt(1+D*q*q)
        if p*p-D*q*q==1:return p,q
    raise ValueError('fundamental-unit search exceeded bounded q capability')
def pair_gcd(edges):return gcd(gcd(abs(edges[0]),abs(edges[1])),abs(edges[2]))

def exclusive_json(path,value):
    path=Path(path)
    with path.open('x') as f:
        json.dump(value,f,sort_keys=True,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    fd=os.open(str(path.parent),os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)

def run_search(D,indices,lambdas=DEFAULT_LAMBDAS,max_seconds=60,max_pairs=3000000,
               max_matches=1000,formal_primitive_only=False,unit=None,candidate_path=None):
    assert isinstance(D,int) and 1<D<=100 and isqrt(D)**2!=D
    indices=tuple(indices);E=len(indices)
    assert 2<=E<=4 and indices==tuple(sorted(set(indices))) and all(1<=j<=20 for j in indices)
    lambdas=tuple(sorted(set(map(Fraction,lambdas))))
    assert lambdas and all(0<x<=16 and x.numerator<=16 and x.denominator<=16 for x in lambdas)
    assert 0<max_seconds<=3600 and 1<=max_pairs<=100000000 and 1<=max_matches<=10000
    chosen=fundamental(D) if unit is None else tuple(unit)
    assert len(chosen)==2 and all(isinstance(z,int) and z>0 for z in chosen)
    assert chosen[0]**2-D*chosen[1]**2==1
    L=lcm(*(v for q in lambdas for v in (q.numerator,q.denominator)))
    started=time.perf_counter();deadline=time.monotonic()+max_seconds
    stats=dict(allocation_vectors_visited=0,even_allocations=0,partner_polynomials=0,
               all_pair_slots=0,formal_primitive_pair_slots=0,pairs_joined=0,
               encoded_matches=0,constant_identities=0)
    matches=[];X={0:ONE};allocations={};rows=[];pool_hash=None;base=None
    def budget():
        if time.monotonic()>deadline:raise TimeoutError('wall limit: incomplete family search')
    try:
        axes=tuple(j for j0 in indices for j in (j0,-j0));factors=[]
        for j in axes:
            root=qp(chosen,2*j,D);factor={0:qn(root),1:ONE}
            factors.append(({0:ONE},factor,pm(factor,factor,D)))
            X=pm(X,factor,D)
        X=shift(X,-E);assert invariant(X)
        X2=pm(X,X,D);anchor=ps(X,(2*L,0),D);anchor2=pm(anchor,anchor,D)
        for ks in product((0,1,2),repeat=2*E):
            stats['allocation_vectors_visited']+=1
            if sum(ks)%2:continue
            budget();K=sum(ks);J=sum(j*k for j,k in zip(axes,ks));d={0:ONE}
            for choices,k in zip(factors,ks):d=pm(d,choices[k],D)
            d=shift(ps(d,qp(chosen,-J,D),D),-K//2)
            assert invariant(d)
            allocations[ks]=d
        stats['even_allocations']=len(allocations)
        assert len(allocations)==(3**(2*E)+1)//2
        seen={}
        # Exact specialization also crosschecks the independent integer collapse
        # d(n)=(4D)^(K/2)*product Q_(n-j)^k for f^r=P_r+Q_r sqrt(D).
        test_n=max(indices)+1
        for ks,d in allocations.items():
            complement=tuple(2-k for k in ks);q=allocations[complement]
            assert pm(d,q,D)==X2
            collapsed=(4*D)**(sum(ks)//2)*prod(qp(chosen,test_n-j,D)[1]**k for j,k in zip(axes,ks))
            assert evaluate(d,test_n,chosen,D)==collapsed
            for lam in lambdas:
                cq=L*lam.denominator//lam.numerator;cd=L*lam.numerator//lam.denominator
                assert cq*cd==L*L
                Y=pa(ps(q,(cq,0),D),ps(d,(cd,0),D),-1)
                if not Y:continue
                sign=qsign(Y[max(Y)],D)
                if sign<0:Y=ps(Y,(-1,0),D)
                kkey=key(Y)
                if kkey in seen:continue
                H=pa(ps(q,(cq,0),D),ps(d,(cd,0),D))
                assert invariant(Y) and invariant(H)
                square=pm(Y,Y,D)
                assert pa(pm(H,H,D),square,-1)==anchor2
                assert max(square)>0,'unexpected nonzero constant partner'
                mask=sum(1<<i for i,k in enumerate(ks) if k==1)
                seen[kkey]=len(rows)
                rows.append(dict(Y=Y,H=H,square=square,mask=mask,
                    allocation=ks,multiplier=[lam.numerator,lam.denominator],fold_sign=sign))
        stats['partner_polynomials']=len(rows);budget()
        if lambdas==DEFAULT_LAMBDAS:
            assert len(rows)==((3**(2*E)+1)*7-2)//4
        if lambdas==(Fraction(1),):assert len(rows)==(3**(2*E)-1)//4
        max_degree=4*E
        tails=[tuple(v for k in range(1,max_degree+1) for v in r['square'].get(k,ZERO)) for r in rows]
        M=max(abs(z) for tail in tails for z in tail);base=3*M+2
        def encode(tail):
            n=0
            for z in reversed(tail):n=n*base+z
            return n
        encoded=[encode(t) for t in tails];lookup={}
        for i,k in enumerate(encoded):lookup.setdefault(k,[]).append(i)
        pool_hash=hashlib.sha256(json.dumps([serialize(r['Y']) for r in rows],separators=(',',':')).encode()).hexdigest()
        total_pairs=len(rows)*(len(rows)-1)//2
        if not formal_primitive_only and total_pairs>max_pairs:
            raise TimeoutError('declared all-pairs count exceeds exact pair cap; join not launched')
        for i in range(len(rows)):
            if not(i%16):budget()
            for j in range(i+1,len(rows)):
                stats['all_pair_slots']+=1
                primitive=not(rows[i]['mask']&rows[j]['mask'])
                if primitive:stats['formal_primitive_pair_slots']+=1
                if formal_primitive_only and not primitive:continue
                stats['pairs_joined']+=1
                if stats['pairs_joined']>max_pairs:raise TimeoutError('pair cap: incomplete family search')
                for k in lookup.get(encoded[i]+encoded[j],()):
                    if k in (i,j):continue
                    stats['encoded_matches']+=1
                    diff=pa(pa(rows[i]['square'],rows[j]['square']),rows[k]['square'],-1)
                    assert not diff or (set(diff)=={0} and diff[0][1]==0),'Kronecker false match'
                    delta=diff.get(0,ZERO)[0]
                    assert all(a+b==c for a,b,c in zip(tails[i],tails[j],tails[k]))
                    stats['constant_identities']+=1
                    match=dict(indices=[i,j,k],raw_constant_delta=delta,
                        formal_physical_primitive=primitive,
                        anchor_coefficients=serialize(anchor),
                        partners=[{name:serialize(rows[t][name]) for name in ('Y','H')}|
                                  {name:rows[t][name] for name in ('allocation','multiplier','fold_sign','mask')}
                                  for t in (i,j,k)],specializations=[])
                    # A nonzero Y has Laurent support inside[-2E,2E], hence
                    # at most4E zeros at distinct positive T. Among12E+1
                    # distinct n, allthree Y are simultaneously nonzero at
                    # least once. This proves the zero-identity witness loop
                    # cannot accidentally classify a cuboid as degenerate.
                    specialization_count=12*E+1 if delta==0 else 4
                    for n in range(max(indices)+1,max(indices)+specialization_count+1):
                        x=evaluate(anchor,n,chosen,D)
                        ys=[abs(evaluate(rows[t]['Y'],n,chosen,D)) for t in (i,j,k)]
                        hs=[abs(evaluate(rows[t]['H'],n,chosen,D)) for t in (i,j,k)]
                        assert all(x*x+y*y==h*h for y,h in zip(ys,hs))
                        assert ys[0]**2+ys[1]**2-ys[2]**2==delta
                        g=pair_gcd((x,ys[0],ys[1]));g_all=gcd(g,gcd(ys[2],hs[2]))
                        valid=x>0 and min(ys)>0 and len(set(ys))==3
                        sample=dict(n=n,x=x,partners=ys,through_roots=hs,
                            physical_edge_gcd=g,all_coordinates_gcd=g_all,
                            primitive_normalization_keeps_target_integral=bool(g and ys[2]%g==0 and hs[2]%g==0),
                            nondegenerate=valid)
                        if valid and delta==0:
                            edges=[x//g,ys[0]//g,ys[1]//g]
                            sums=[edges[0]**2+edges[1]**2,edges[0]**2+edges[2]**2,
                                  edges[1]**2+edges[2]**2,sum(e*e for e in edges)]
                            assert all(isqrt(s)**2==s for s in sums)
                            sample['verified_cuboid']=dict(edges=edges,diagonals=[isqrt(s) for s in sums])
                        match['specializations'].append(sample)
                        if 'verified_cuboid' in sample:break
                    matches.append(match)
                    if delta==0:
                        witness=next((s for s in match['specializations'] if 'verified_cuboid' in s),None)
                        if witness is None:
                            raise RuntimeError('ERROR: zero identity has no nondegenerate specialization within proved bound')
                        candidate=dict(type='VERIFIED_CUBOID_IDENTITY',D=D,unit=chosen,indices=indices,
                            source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                            identity=match,primitive_witness=witness['verified_cuboid'])
                        print('VERIFIED_CUBOID_IDENTITY '+json.dumps(candidate,sort_keys=True),flush=True)
                        if candidate_path is None:
                            match['candidate_evidence_error']='API caller omitted candidate_path; exact witness retained in stdout/report'
                        else:
                            try:exclusive_json(candidate_path,candidate)
                            except OSError as exc:match['candidate_evidence_error']=repr(exc)
                        raise RuntimeError('VERIFIED_CUBOID_IDENTITY: stop and preserve report')
                    if len(matches)>=max_matches:raise TimeoutError('match cap: incomplete family search')
        status='COMPLETE_BOUNDED_FAMILY_SEARCH';error=None
    except (TimeoutError,RuntimeError) as exc:
        status='CANDIDATE' if str(exc).startswith('VERIFIED_CUBOID') else 'INCOMPLETE'
        error=str(exc)
    return dict(status=status,error=error,parameters=dict(D=D,unit=chosen,E=E,indices=indices,
        lambdas=[str(q) for q in lambdas],common_L=L,even_K_only=True,
        formal_primitive_only=formal_primitive_only,max_seconds=max_seconds,max_pairs=max_pairs,max_matches=max_matches),
        stats=stats,matches=matches,pool_sha256=pool_hash,
        kronecker_base=str(base) if base else None,
        kronecker_proof='Each coordinate in pair-tail minus target is bounded by3M; base=3M+2 makes a nonzero top coordinate exceed the entire lower-coordinate tail.',
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        elapsed_seconds=time.perf_counter()-started,process_peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        scope='Explicit finite root allocations and rational multipliers; no claim about all Pell families or odd-K charts',
        no_integer_edge_campaign_no_native_gpu_service_or_remote_operations=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--D',type=int,required=True);p.add_argument('--E',type=int,choices=(2,3,4),required=True)
    p.add_argument('--indices');p.add_argument('--unit');p.add_argument('--lambda-pool',default='1/3,1/2,2/3,1,3/2,2,3')
    p.add_argument('--max-seconds',type=float,default=60);p.add_argument('--max-pairs',type=int,default=3000000)
    p.add_argument('--max-matches',type=int,default=1000);p.add_argument('--formal-primitive-only',action='store_true')
    p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    indices=tuple(map(int,args.indices.split(','))) if args.indices else tuple(range(1,args.E+1))
    assert len(indices)==args.E
    unit=tuple(map(int,args.unit.split(','))) if args.unit else None
    args.out.parent.mkdir(parents=True,exist_ok=True)
    candidate_path=args.out.with_name(args.out.stem+'.CANDIDATE.json')
    if args.out.exists() or candidate_path.exists():
        p.error('refusing existing result or candidate evidence path before search')
    report=run_search(args.D,indices,tuple(map(Fraction,args.lambda_pool.split(','))),args.max_seconds,
        args.max_pairs,args.max_matches,args.formal_primitive_only,unit,candidate_path)
    try:exclusive_json(args.out,report)
    except OSError as exc:
        print('RESULT_EVIDENCE_WRITE_ERROR '+repr(exc),flush=True)
        return 42 if report['status']=='CANDIDATE' else 3
    print(json.dumps({k:v for k,v in report.items() if k not in ('matches','kronecker_base')},sort_keys=True),flush=True)
    return 42 if report['status']=='CANDIDATE' else 0 if report['status'].startswith('COMPLETE') else 3

if __name__=='__main__':raise SystemExit(main())
