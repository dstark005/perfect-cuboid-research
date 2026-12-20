#!/usr/bin/env python3
"""Exact independent counts and witnesses; not a second exhaustive minima scan."""
from bisect import bisect_left
from fractions import Fraction
import argparse,hashlib,itertools,json,math,os,random,struct,sys,time
from pathlib import Path

STAGE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(STAGE/'code'))
import matson_math_fleet as oracle


def nearest(sq,i,j):
    k=bisect_left(sq,sq[i]+sq[j]);a=k-1;b=k
    while a>=0 and a in (i,j):a-=1
    while b<len(sq) and b in (i,j):b+=1
    return [q for q in (a,b) if 0<=q<len(sq)]


def target_count(sq):
    n=len(sq)
    if n<3:return 0
    lo,hi=0,n-1;above=0;limit=sq[-1]
    while lo<hi:
        if sq[lo]+sq[hi]>limit:above+=hi-lo;hi-=1
        else:lo+=1
    return n*(n-1)-above-int(sq[0]+sq[1]<=sq[2])


def keys(sq,indices):
    i,j,k=indices;n=sq[i]+sq[j];t=sq[k];d=abs(n-t)
    width=max(n.bit_length(),t.bit_length());matched=width-(n^t).bit_length()
    relative=Fraction(d,t);prefix=Fraction(matched,width)
    return (d,relative,-prefix,i,j,k),(relative,d,-prefix,i,j,k),(-prefix,relative,d,i,j,k)


def selftest():
    rng=random.Random(202609111012)
    for n in range(1,64):
        for _ in range(8):
            sq=sorted(rng.sample(range(1,100000),n))
            assert target_count(sq)==sum(len(nearest(sq,i,j)) for i in range(n) for j in range(i+1,n))
    return 63*8


def publish(path,value):
    path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_name('.'+path.name+'.tmp')
    with tmp.open('w') as f:json.dump(value,f);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)


def candidate(x,partners,i,j):
    edges=[x,partners[i][0],partners[j][0]];a,b,c=edges
    norms=(a*a+b*b,a*a+c*c,b*b+c*c,a*a+b*b+c*c)
    rs=[math.isqrt(v) for v in norms]
    if all(r*r==v for r,v in zip(rs,norms)):
        payload=dict(status='CANDIDATE_PENDING',origin='independent_hard_input_audit',edges=list(map(str,edges)),diagonals=list(map(str,rs)),source_sample_x=str(x),coverage_credit=False)
        publish(STAGE/'CANDIDATE_HALT.json',payload)
        raise RuntimeError('Exact candidate preserved in stage CANDIDATE_HALT.json')
    raise AssertionError('Exact target failed independent four-square reconstruction')


def run(directory):
    start=time.monotonic();directory=Path(directory)
    mapping_paths=list((directory/'native_contexts').glob('batch-*/mapping.json'))
    assert len(mapping_paths)==1
    context=mapping_paths[0].parent;mapping=json.loads(mapping_paths[0].read_text())
    raw=(context/'input.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()==mapping['input_sha256']
    assert raw[:8]==b'NM288V1\0' and struct.unpack_from('<I',raw,8)[0]==1
    n=struct.unpack_from('<I',raw,12)[0];assert len(raw)==16+36*n
    sq=[int.from_bytes(raw[16+36*k:52+36*k],'little') for k in range(n)]
    assert all(0<q<1<<286 for q in sq) and all(a<b for a,b in zip(sq,sq[1:]))
    x=int(mapping['inputs'][0]['x']);factors=oracle._factor(x,oracle._Budget(30));X=x*x
    labels=[1]
    for p,e in factors.items():
        labels=[d*(p**k) for d in labels for k in range(2*e+1) if d*(p**k)<x]
    partners=sorted(((X-d*d)//(2*d),d,(X+d*d)//(2*d)) for d in labels)
    assert len(partners)==n==(math.prod(2*e+1 for e in factors.values())-1)//2
    assert all(y%4==0 and q==(y//4)**2 and X+y*y==h*h for q,(y,d,h) in zip(sq,partners))
    native=json.loads((context/'output.json').read_text())['inputs'][0]
    expected_pairs=n*(n-1)//2;expected_targets=target_count(sq)
    assert native['n']==n and native['pairs_processed']==expected_pairs
    assert native['target_comparisons']==expected_targets
    assert 0<=native['threshold_comparisons']<=expected_pairs
    assert native['zero_comparisons']==0 and native['zero'] is None
    result=json.loads((directory/'result.json').read_text())
    assert result['complete'] is True and result['status']=='COMPLETE' and result['x']==str(x)
    native_names=('best_absolute','best_relative','best_msb')
    standard_names=('absolute_residual','relative_fracT','msb_fraction')
    winners=[tuple(native[k]) for k in native_names];tops=[tuple(v) for v in native['top']]
    witnesses=set(winners+tops)
    for indices in witnesses:
        i,j,k=indices
        assert 0<=i<j<n and k in nearest(sq,i,j)
        if sq[i]+sq[j]==sq[k]:candidate(x,partners,i,j)
        records=[]
        for nn,ss in zip(native_names,standard_names):
            if tuple(native[nn])==indices:records.append(result['best_by_metric'][ss])
        records.extend(r for r in result['records'] if (int(r['y']),int(r['z']),int(r['c']))==(partners[i][0],partners[j][0],partners[k][0]))
        assert records
        for r in records:
            ys,zs,cs=partners[i],partners[j],partners[k];N=ys[0]**2+zs[0]**2;T=cs[0]**2;D=N-T
            assert [int(r[q]) for q in ('x','y','z','c')]==[x,ys[0],zs[0],cs[0]]
            assert (int(r['norm']),int(r['target_square']),int(r['signed_delta']),int(r['absolute_delta']))==(N,T,D,abs(D))
            expected=Fraction(abs(D),T);assert r['relative_fracT']==dict(numerator=str(expected.numerator),denominator=str(expected.denominator))
            width=max((N//16).bit_length(),(T//16).bit_length());matched=width-((N//16)^(T//16)).bit_length()
            assert r['msb']['matched']==matched and r['msb']['width']==width
            assert [int(r['labels'][q]) for q in ('a','b','c')]==[ys[1],zs[1],cs[1]]
    assert tops==sorted(tops,key=lambda v:keys(sq,v)[2])
    assert all(100*(-keys(sq,v)[2][0])>60 for v in tops)
    rng=random.Random(202609110101+x);sample={(0,1),(n-2,n-1),(0,n-1)}|{v[:2] for v in witnesses}
    while len(sample)<10000:
        i,j=sorted(rng.sample(range(n),2));sample.add((i,j))
    comparisons=0
    for i,j in sorted(sample):
        for k in nearest(sq,i,j):
            if sq[i]+sq[j]==sq[k]:candidate(x,partners,i,j)
            scores=keys(sq,(i,j,k));comparisons+=1
            for metric,best in enumerate(winners):assert keys(sq,best)[metric]<=scores[metric]
    receipt=dict(status='PASS',x=str(x),all_partner_identities_checked=n,all_pair_census=expected_pairs,
                 all_target_census_independent_linear=expected_targets,reported_winning_triplets_checked=len(witnesses),
                 sampled_physical_pairs=len(sample),sampled_target_comparisons=comparisons,
                 full_independent_cpu_minima_scan=False,independent_proof_of_no_zero=False,
                 scope='Independent exact partner reconstruction, full O(n) target census, returned witnesses, and sampled pair checks; no separate exhaustive CPU minima/zero search.',
                 elapsed_seconds=time.monotonic()-start,kernel_sha256=hashlib.sha256(Path(oracle.__file__).read_bytes()).hexdigest(),
                 input_sha256=mapping['input_sha256'],native_output_sha256=hashlib.sha256((context/'output.json').read_bytes()).hexdigest(),
                 checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    publish(directory/'INDEPENDENT_AUDIT.json',receipt);return receipt


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path);a=p.parse_args()
    controls=selftest()
    print(json.dumps(run(a.directory) if a.directory else dict(status='SELFTEST_PASS',exhaustive_small_target_census_controls=controls)),flush=True)
