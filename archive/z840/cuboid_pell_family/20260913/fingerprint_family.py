#!/usr/bin/env python3
"""Certified linear-fingerprint family generator, CPU native collision join.

A constant-defect identity MUST pass the fingerprint at the SAME three
global polynomial labels. Modular collisions are never accepted without
full exact Laurent reconstruction. No probabilistic rejection or factoring.
"""
import argparse,hashlib,json,os,struct,subprocess,time,sys
from fractions import Fraction as F
from itertools import product
from math import gcd,isqrt,prod
from pathlib import Path
import pell_laurent_join as exact

HERE=Path(__file__).resolve().parent
sys.set_int_max_str_digits(0)
MOD=(1<<61)-1
LAMBDAS=exact.DEFAULT_LAMBDAS

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write_json(path,record):
    with path.open('x') as out:
        json.dump(record,out,indent=2);out.write('\n');out.flush();os.fsync(out.fileno())
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)

def lucas(p,q,maximum,modulus):
    values=[0,q%modulus]
    for _ in range(1,maximum):values.append((2*p*values[-1]-values[-2])%modulus)
    return values

def fingerprints(D,indices,unit):
    E=len(indices);width=2*E;axes=tuple(j for s in indices for j in (s,-s))
    n0=max(indices)+1;n1=n0+1;Q=lucas(*unit,n1+max(indices),MOD)
    qs=[[Q[n-j] for j in axes] for n in (n0,n1)]
    powers=[pow(4*D,k,MOD) for k in range(2*E+1)]
    count=0;maximum_code=3**width-1
    for code,ks in enumerate(product((0,1,2),repeat=width)):
        K=sum(ks)
        if K%2 or code>maximum_code-code:continue
        comp=tuple(2-k for k in ks);ds=[];cs=[]
        for values in qs:
            d=powers[K//2];c=powers[(4*E-K)//2]
            for value,k,other in zip(values,ks,comp):
                d=d*pow(value,k,MOD)%MOD;c=c*pow(value,other,MOD)%MOD
            ds.append(d);cs.append(c)
        for li,lam in enumerate(LAMBDAS):
            ident=7*code+li;complement=7*(maximum_code-code)+(6-li)
            if ident>=complement:continue
            cq=6*lam.denominator//lam.numerator;cd=6*lam.numerator//lam.denominator
            ys=[(cq*c-cd*d)%MOD for d,c in zip(ds,cs)]
            fp=(ys[1]*ys[1]-ys[0]*ys[0])%MOD
            count+=1;yield fp,ident
    assert count==((3**width+1)*7-2)//4

def decode(ident,E):
    code,li=divmod(ident,7);original=code;ks=[]
    for _ in range(2*E):code,k=divmod(code,3);ks.append(k)
    assert code==0
    ks=tuple(reversed(ks));assert sum(ks)%2==0
    assert ident<7*(3**(2*E)-1-original)+(6-li)
    return ks,LAMBDAS[li]

def reconstruct_label(ident,D,indices,unit):
    ks,lam=decode(ident,len(indices));axes=tuple(j for s in indices for j in (s,-s))
    def factor(alloc):
        p={0:exact.ONE}
        for j,k in zip(axes,alloc):
            f={0:exact.qn(exact.qp(unit,2*j,D)),1:exact.ONE}
            for _ in range(k):p=exact.pm(p,f,D)
        J=sum(j*k for j,k in zip(axes,alloc))
        return exact.shift(exact.ps(p,exact.qp(unit,-J,D),D),-sum(alloc)//2)
    d=factor(ks);q=factor(tuple(2-k for k in ks))
    cq=6*lam.denominator//lam.numerator;cd=6*lam.numerator//lam.denominator
    Y=exact.pa(exact.ps(q,(cq,0),D),exact.ps(d,(cd,0),D),-1)
    H=exact.pa(exact.ps(q,(cq,0),D),exact.ps(d,(cd,0),D))
    assert Y and exact.invariant(Y) and exact.invariant(H)
    return dict(id=ident,allocation=ks,multiplier=str(lam),Y=Y,H=H)

def verify_collision(ids,D,indices,unit,candidate_path):
    assert len(set(ids))==3
    rows=[reconstruct_label(int(i),D,indices,unit) for i in ids]
    diff=exact.pa(exact.pa(exact.pm(rows[0]['Y'],rows[0]['Y'],D),exact.pm(rows[1]['Y'],rows[1]['Y'],D)),exact.pm(rows[2]['Y'],rows[2]['Y'],D),-1)
    if diff and (set(diff)!={0} or diff[0][1]):return None
    delta=diff.get(0,exact.ZERO)[0];E=len(indices)
    X={0:exact.ONE}
    for j in indices:
        for sign in (1,-1):X=exact.pm(X,{0:exact.qn(exact.qp(unit,2*sign*j,D)),1:exact.ONE},D)
    X=exact.ps(exact.shift(X,-E),(12,0),D)
    for r in rows:
        assert exact.pa(exact.pm(r['H'],r['H'],D),exact.pm(r['Y'],r['Y'],D),-1)==exact.pm(X,X,D)
    result=dict(ids=list(ids),raw_constant_delta=delta,
                anchor_coefficients=exact.serialize(X),
                partners=[dict(id=r['id'],allocation=r['allocation'],multiplier=r['multiplier'],
                               Y=exact.serialize(r['Y']),H=exact.serialize(r['H'])) for r in rows],specializations=[])
    found=False
    for n in range(max(indices)+1,max(indices)+(12*E+1 if delta==0 else 4)+1):
        x=exact.evaluate(X,n,unit,D)
        ys=[abs(exact.evaluate(r['Y'],n,unit,D)) for r in rows]
        hs=[abs(exact.evaluate(r['H'],n,unit,D)) for r in rows]
        assert all(x*x+y*y==h*h for y,h in zip(ys,hs))
        assert ys[0]**2+ys[1]**2-ys[2]**2==delta
        g=gcd(x,ys[0],ys[1]);valid=x>0 and min(ys)>0
        sample=dict(n=n,x=x,partners=ys,through_roots=hs,physical_edge_gcd=g,
                    normalized_target_integral=bool(g and ys[2]%g==0 and hs[2]%g==0),nondegenerate=valid)
        if delta==0 and valid:
            edges=[x//g,ys[0]//g,ys[1]//g]
            ns=[edges[0]**2+edges[1]**2,edges[0]**2+edges[2]**2,edges[1]**2+edges[2]**2,sum(z*z for z in edges)]
            assert min(edges)>0 and gcd(*edges)==1 and all(isqrt(z)**2==z for z in ns)
            sample['verified_cuboid']=dict(edges=edges,diagonals=[isqrt(z) for z in ns])
            result['specializations'].append(sample);found=True
            try:write_json(candidate_path,result)
            except OSError as exc:
                result['candidate_evidence_error']=repr(exc)
            try:print('VERIFIED_CUBOID_IDENTITY '+json.dumps(sample),flush=True)
            except OSError as exc:result['candidate_stdout_error']=repr(exc)
            break
        result['specializations'].append(sample)
    assert delta!=0 or found,'zero identity failed proved finite specialization bound'
    return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--D',type=int,required=True)
    ap.add_argument('--E',type=int,required=True);ap.add_argument('--indices',required=True);ap.add_argument('--unit',required=True)
    ap.add_argument('--lambda-pool',default=','.join(map(str,LAMBDAS)))
    ap.add_argument('--max-seconds',type=float,default=600);ap.add_argument('--max-pairs',type=int,default=70000000)
    ap.add_argument('--threads',type=int,default=1);ap.add_argument('--capacity',type=int,default=100000)
    ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
    D=args.D;indices=tuple(map(int,args.indices.split(',')));unit=tuple(map(int,args.unit.split(',')))
    assert 2<=args.E<=6 and len(indices)==args.E and indices==tuple(sorted(set(indices))) and min(indices)>0 and max(indices)<=16
    assert 1<D<=100 and isqrt(D)**2!=D and unit[0]>0 and unit[1]>0 and unit[0]**2-D*unit[1]**2==1
    assert tuple(sorted(map(F,args.lambda_pool.split(','))))==LAMBDAS
    assert 1<=args.threads<=44 and 0<args.max_seconds<=3600
    args.out.parent.mkdir(exist_ok=True,parents=True)
    inp=args.out.with_name(args.out.stem+'.fingerprints.bin');candidate=args.out.with_name(args.out.stem+'.CANDIDATE.json')
    assert not any(p.exists() for p in (args.out,inp,candidate))
    start=time.monotonic();N=((3**(2*args.E)+1)*7-2)//4;total=N*(N-1)//2
    assert total<=args.max_pairs
    native=HERE/'family_fp_scan'
    params=dict(D=D,E=args.E,indices=indices,unit=unit,lambdas=list(map(str,LAMBDAS)),common_L=6,even_K_only=True,formal_primitive_only=False)
    stats=dict(partner_polynomials=N,all_pair_slots=total,pairs_joined=0,constant_identities=0,modular_collisions=0)
    matches=[];error=None;status='INCOMPLETE';native_result=None
    try:
        with inp.open('xb') as out:
            out.write(struct.pack('<Q',N));count=0
            for fp,ident in fingerprints(D,indices,unit):
                out.write(struct.pack('<QQ',fp,ident));count+=1
                if count%4096==0 and time.monotonic()-start>args.max_seconds:raise TimeoutError('generation wall limit')
            assert count==N;out.flush();os.fsync(out.fileno())
        generation_seconds=time.monotonic()-start
        remaining=args.max_seconds-generation_seconds
        if remaining<=0:raise TimeoutError('no remaining native budget')
        command=[str(native),'--input',str(inp),'--threads',str(args.threads),'--capacity',str(args.capacity),'--max-pairs',str(args.max_pairs)]
        raw=subprocess.run(command,capture_output=True,text=True,timeout=remaining)
        native_result=json.loads(raw.stdout)
        stats['pairs_joined']=native_result['pairs_visited']
        stats['modular_collisions']=native_result['collisions_seen']
        assert native_result['N']==N
        if (raw.returncode or not native_result['complete'] or not native_result['counts_complete']
                or native_result['overflow'] or stats['pairs_joined']!=total):
            raise RuntimeError('native incomplete: '+str(native_result.get('status')))
        assert native_result['pairs_expected']==total
        assert native_result['candidates_stored']==len(native_result['candidates'])==native_result['collisions_seen']
        for ids in native_result['candidates']:
            if time.monotonic()-start>args.max_seconds:raise TimeoutError('unverified collisions remain at wall limit')
            for ident in ids:decode(int(ident),args.E)
            match=verify_collision(ids,D,indices,unit,candidate)
            if match is not None:
                matches.append(match);stats['constant_identities']+=1
                if match['raw_constant_delta']==0:status='CANDIDATE';break
        else:status='COMPLETE_BOUNDED_FAMILY_SEARCH'
    except (TimeoutError,subprocess.TimeoutExpired,RuntimeError,AssertionError,ValueError,KeyError) as exc:
        error=repr(exc);status='CANDIDATE' if candidate.exists() else 'INCOMPLETE'
    result=dict(status=status,error=error,parameters=params,stats=stats,matches=matches,
                fingerprint_modulus=str(MOD),fingerprint_exponents=[max(indices)+1,max(indices)+2],
                fingerprint_sha256=digest(inp) if inp.exists() else None,
                native_result=native_result,native_sha256=digest(native),
                source_sha256=digest(Path(__file__)),exact_verifier_sha256=digest(Path(exact.__file__)),
                elapsed_seconds=time.monotonic()-start,
                scope='All distinct three-label constant-defect identities in the stated even-allocation/rational-multiplier chart; not isolated zeros or all Pell families',
                zero_fingerprint_collisions_proves_no_constant_identity=True)
    try:write_json(args.out,result)
    except OSError as exc:
        try:
            print('RESULT_EVIDENCE_WRITE_ERROR '+repr(exc),flush=True)
            print(json.dumps(result),flush=True)
        except OSError:pass
        return 42 if status=='CANDIDATE' else 3
    try:print(json.dumps({k:v for k,v in result.items() if k not in ('matches','native_result')},sort_keys=True),flush=True)
    except OSError:
        return 42 if status=='CANDIDATE' else 3
    return 42 if status=='CANDIDATE' else 0 if status=='COMPLETE_BOUNDED_FAMILY_SEARCH' else 3

if __name__=='__main__':raise SystemExit(main())
