#!/usr/bin/env python3
"""Isolated paired global coefficient search; no campaign or interval receipts.

The output directory must be new. A successful exact cuboid is saved and
fsynced before exit42. Every capacity/time/chart uncertainty is conservative.
"""
import argparse,hashlib,json,math,os,pathlib,signal,sys,time
from fractions import Fraction as F

HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[3]
# Paired mathematical helper is separately owned/reviewed. A frozen local copy
# is preferred when a release bundle is prepared; source hash is always saved.
MODEL_PATH=HERE/'paired_models.py'
if not MODEL_PATH.exists():
    MODEL_PATH=HERE.parent/'geometry/paired_models.py'
sys.path.insert(0,str(MODEL_PATH.parent))
from paired_models import axis_model
from paired_ec import Incomplete,integer,point_json
from paired_core import (Budget,ExactCache,Group,INF,Limits,all_coefficients,
                         exact_hash_matches,generate_cosets,generated_vectors,
                         independent_modular_filter,prepare)


def encoded(data):
    return (json.dumps(data,sort_keys=True,separators=(',',':'))+'\n').encode()


def sync_directory(folder):
    fd=os.open(folder,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)


def save(path,data):
    tmp=path.with_name(path.name+'.tmp')
    fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as f:
        f.write(encoded(data));f.flush();os.fsync(f.fileno())
    os.replace(tmp,path);sync_directory(path.parent)


class Journal:
    def __init__(self,path):
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        self.file=os.fdopen(fd,'wb');self.path=path

    def write(self,record,durable=False):
        self.file.write(encoded(record))
        if durable:
            self.file.flush();os.fsync(self.file.fileno());sync_directory(self.path.parent)

    def close(self):
        self.file.flush();os.fsync(self.file.fileno());self.file.close();sync_directory(self.path.parent)


def witness_from_t(a,b,c,t):
    """Independent integer arithmetic after the two exact rational maps."""
    if t is None or t in (0,1,-1):
        return None
    t=abs(F(t));t=min(t,1/t)
    B,A=t.numerator,t.denominator
    u=A*A-B*B;v=2*A*B
    edges=[a*u,a*v,b*u]
    norms=[edges[0]**2+edges[1]**2,edges[0]**2+edges[2]**2,
           edges[1]**2+edges[2]**2,sum(q*q for q in edges)]
    diagonals=[math.isqrt(q) for q in norms]
    if any(r*r!=q for r,q in zip(diagonals,norms)):
        raise ArithmeticError('a nonboundary exact common parameter failed the four cuboid equations')
    g=math.gcd(*edges)
    if min(edges+diagonals)<=0 or any(q%g for q in diagonals):
        raise ArithmeticError('nonpositive/nonintegral primitive reconstruction')
    edges=[q//g for q in edges];diagonals=[q//g for q in diagonals]
    # Fresh final check on the actual seven integers being preserved.
    x,y,z=edges;dxy,dxz,dyz,D=diagonals
    if math.gcd(x,y,z)!=1 or (x*x+y*y,x*x+z*z,y*y+z*z,x*x+y*y+z*z)!=(dxy*dxy,dxz*dxz,dyz*dyz,D*D):
        raise ArithmeticError('primitive seven-length verification failed')
    return {'edges':list(map(str,edges)),'face_diagonals':list(map(str,diagonals[:3])),
            'body_diagonal':str(D),'parameter':str(t),'primitive':True,
            'verification':'Python exact integer isqrt + four equalities; independent GMP wrapper still required'}


def default_limits(args):
    values={name:getattr(args,name) for name in Limits.__dataclass_fields__}
    result=Limits(**values);result.validate();return result


def load_config(path,args,limits):
    raw=path.read_bytes()
    if len(raw)>2*1024*1024:
        raise ValueError('input file size cap')
    data=json.loads(raw)
    if not isinstance(data,dict) or set(data)-{'schema_version','fiber','groups','provenance'} or data.get('schema_version')!=1:
        raise ValueError('unsupported configuration schema')
    m,n=data['fiber']
    if any(type(v) is not int for v in (m,n)) or not (m>n>0) or math.gcd(m,n)!=1 or (m-n)%2!=1 or m.bit_length()>32:
        raise ValueError('invalid primitive Pythagorean fibre')
    if set(data['groups'])!={'P','Q'}:
        raise ValueError('both and only P/Q subgroup specifications required')
    live=ROOT/'data/trackB/live_fibers.txt'
    live_raw=live.read_bytes()
    selected={tuple(map(int,line.split())) for line in live_raw.decode().splitlines() if line.strip() and not line.lstrip().startswith('#')}
    if (m,n) not in selected:
        raise ValueError('fibre is not in the current selected live list')
    groups=[]
    for side in ('P','Q'):
        spec=dict(data['groups'][side])
        if args.bound is not None:
            spec['bounds']=[args.bound]*len(spec['generators'])
        groups.append(Group.parse(axis_model(m,n,side),spec,8,limits))
    return data,groups,{'input_sha256':hashlib.sha256(raw).hexdigest(),
                        'live_fibres_sha256':hashlib.sha256(live_raw).hexdigest(),
                        'model_helper_sha256':hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()}


def source_pins():
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [HERE/'paired_search.py',HERE/'paired_core.py',HERE/'paired_ec.py',MODEL_PATH]}


def apply_height_caps(args,groups,budget,out):
    """Certified pruning only; failed optional certificates keep the old box."""
    report={'mode':args.height_cap,'body_max':str(args.body_max),'axes':[]}
    if args.height_cap=='off':
        return report
    if not args.body_max:
        if args.height_cap=='required':
            raise ValueError('required height cap needs positive --body-max')
        report['fallback']='no_body_bound';return report
    from height_certificate import build_rank_one,coefficient_cap,verify_rank_one
    helper=pathlib.Path(sys.modules['height_certificate'].__file__)
    report['helper_sha256']=hashlib.sha256(helper.read_bytes()).hexdigest()
    supplied={}
    if args.height_certificates:
        raw=args.height_certificates.read_bytes()
        if len(raw)>4*1024*1024:raise ValueError('height certificate file size cap')
        supplied=json.loads(raw)
        if not isinstance(supplied,dict) or set(supplied)-{'P','Q'}:raise ValueError('height certificate keys must be P/Q')
        report['certificate_file_sha256']=hashlib.sha256(raw).hexdigest()
    before=time.monotonic()
    used={}
    for side,group in zip(('P','Q'),groups):
        budget.check()
        row={'side':side,'requested_bounds':list(group.bounds)}
        try:
            if group.rank!=1:raise Incomplete('rank-one certificate cannot constrain several supplied directions')
            cert=supplied.get(side)
            if cert is None:cert=build_rank_one(group.model,group.generators[0])
            model,seed=verify_rank_one(cert)
            if model!=group.model or tuple(seed)!=tuple(group.generators[0]):
                raise ValueError('height certificate does not describe the actual subgroup seed/model')
            cap=coefficient_cap(cert,args.body_max,offsets=group.offsets)
            group.bounds=[min(group.bounds[0],cap['coefficient_abs_max'])]
            row.update(certificate=cap,retained_bounds=list(group.bounds),
                       requested_box_contains_complete_body_cap=row['requested_bounds'][0]>=cap['coefficient_abs_max'])
            used[side]=cert
        except Exception as exc:
            if args.height_cap=='required':raise Incomplete('required height certificate: '+str(exc)) from exc
            row['fallback']=type(exc).__name__+': '+str(exc)
        report['axes'].append(row)
    report['seconds']=time.monotonic()-before
    report['covers_full_declared_cyclic_groups_within_body_bound']=len(report['axes'])==2 and all(row.get('requested_box_contains_complete_body_cap',False) for row in report['axes'])
    save(out/'height_certificates.json',used)
    save(out/'height_caps.json',report)
    return report


def run(args):
    if sys.flags.optimize:
        raise ValueError('optimized Python assertion suppression is unsupported')
    if args.bound is not None and args.bound<0 or args.body_max<0:
        raise ValueError('bounds must be nonnegative')
    limits=default_limits(args)
    config,(left,right),pins=load_config(args.config,args,limits)
    out=args.output_dir.absolute()
    for p in (out,*out.parents):
        if p.is_symlink():raise ValueError('symlink output path')
    out.mkdir(parents=True,mode=0o700,exist_ok=False)
    save(out/'input.json',config)
    budget=Budget(limits);start=time.monotonic();cpu_start=time.thread_time()
    result={'schema_version':1,'status':'RUNNING','method':args.method,'fiber':config['fiber'],
            'scope':'supplied generators, declared offsets and coefficient boxes only',
            'full_Mordell_Weil_basis_certified_by_this_program':False,
            'physical_height_coverage':'box intersection with exact necessary parameter bound; no full-face height certificate',
            'body_max':str(args.body_max),'coefficient_bounds':[left.bounds,right.bounds],
            'supplied_directions':[left.rank,right.rank],'offset_counts':[len(left.offsets),len(right.offsets)],
            'single_side_box_points':[left.size,right.size], 'campaign_interval_credit':False,
            'provenance':config.get('provenance',{}),'pins':pins,'sources':source_pins(),
            'limits':vars(limits),'exact_points':0,'common_boundary_pairs':0,
            'nonmatching_modular_pairs':0,'exact_common_pairs':0,'verified_cuboids':0,
            'candidate_pairs_prepared':0,'candidate_pairs_processed':0,'pending_pairs':None}
    save(out/'result.json',result)
    candidate_log=Journal(out/'modular_candidates.jsonl')
    checks=Journal(out/'exact_checks.jsonl')
    witness_log=None
    try:
        result['height_pruning']=apply_height_caps(args,(left,right),budget,out)
        result['retained_coefficient_bounds']=[left.bounds,right.bounds]
        result['retained_single_side_box_points']=[left.size,right.size]
        if result['height_pruning'].get('covers_full_declared_cyclic_groups_within_body_bound'):
            result['physical_height_coverage']='certified complete for the two supplied cyclic groups and declared torsion offsets within body_max; no full Mordell-Weil or all-face claim'
        image_start=time.monotonic()
        images=[];skipped=[];plans=[]
        if args.method!='exact':
            primes=[int(q) for q in args.primes.split(',') if q]
            images,skipped=prepare(left,right,primes,limits,budget)
        result['prepared_primes']=[q['p'] for q in images];result['skipped_primes']=skipped
        result['local_image_seconds']=time.monotonic()-image_start
        before=time.monotonic()
        cache=ExactCache(left,right,limits,budget,args.body_max)
        if args.method=='paired':
            plans,trace=generate_cosets(left,right,images,limits,budget)
            save(out/'cosets.json',{'schema_version':1,'plans':plans,'trace':trace,
                 'box':[left.bounds,right.bounds],'coordinate_order':'P directions then Q directions',
                 'prime_tables':[{k:v for k,v in image.items() if k=='p'} for image in images]})
            vectors=list(generated_vectors(left,right,images,plans,limits,budget))
            for oi,a,oj,b in vectors:
                candidate_log.write({'P':[oi,list(a)],'Q':[oj,list(b)]})
            candidate_log.close();candidate_log=None
            result['candidate_pairs_prepared']=len(vectors)
            result['candidate_generation_seconds']=time.monotonic()-before
            iterator=iter(vectors)
        else:
            if left.size+right.size>limits.max_candidates:
                raise Incomplete('single-side coefficient scan cap')
            filters=None
            if args.method=='independent':
                filters=(independent_modular_filter(left,right,images,'P'),independent_modular_filter(right,left,images,'Q'))
            iterator=exact_hash_matches(left,right,cache,filters)
            result['candidate_generation_seconds']=0.0
        before=time.monotonic()
        a0,b0,c0=config['fiber'][0]**2-config['fiber'][1]**2,2*config['fiber'][0]*config['fiber'][1],sum(v*v for v in config['fiber'])
        for oi,a,oj,b in iterator:
            budget.check()
            record={'P':[oi,list(a)],'Q':[oj,list(b)]}
            if args.method!='paired':
                result['candidate_pairs_prepared']+=1
                candidate_log.write(record,durable=True)
            p,tp,ep=cache.get(0,oi,a);q,tq,eq=cache.get(1,oj,b)
            record.update(t_P=list(map(str,tp)),t_Q=list(map(str,tq)))
            if tp!=tq:
                if not (ep and eq):
                    record['status']='OUTSIDE_NECESSARY_PARAMETER_HEIGHT'
                else:
                    record['status']='EXACT_PARAMETER_MISMATCH'
                    result['nonmatching_modular_pairs']+=1
            else:
                result['exact_common_pairs']+=1
                t=None if tp==INF else F(*tp)
                if t is None or t in (0,1,-1):
                    record['status']='BOUNDARY';result['common_boundary_pairs']+=1
                else:
                    witness=witness_from_t(a0,b0,c0,t)
                    witness.update(status='VERIFIED_PERFECT_CUBOID',coefficient_pair=record,
                        input_sha256=pins['input_sha256'],sources=result['sources'],
                        within_requested_body_max=not args.body_max or int(witness['body_diagonal'])<=args.body_max)
                    result['found_record']=witness
                    # Preserve a complete independent stream copy even if the
                    # primary witness file cannot be opened or synchronized.
                    try:print(json.dumps(witness),file=sys.stderr,flush=True)
                    except OSError:pass
                    witness_log=Journal(out/'VERIFIED_CANDIDATES.jsonl')
                    witness_log.write(witness,durable=True)
                    result['verified_cuboids']=1;result['status']='VERIFIED_PERFECT_CUBOID_FOUND_SEARCH_STOPPED'
                    record['status']='VERIFIED_PERFECT_CUBOID'
                    checks.write(record,durable=True)
                    result['candidate_pairs_processed']+=1
                    save(out/'result.json',result)
                    try:print(json.dumps(witness),flush=True)
                    except (BrokenPipeError,OSError):
                        try:print(json.dumps(witness),file=sys.stderr,flush=True)
                        except OSError:pass
                    return 42
            checks.write(record)
            result['candidate_pairs_processed']+=1
        result['exact_reconstruction_seconds']=time.monotonic()-before
        result['exact_points']=cache.count;result['parameter_height_rejected_points']=cache.height_rejected
        result['pending_pairs']=0;result['status']='COMPLETE_STATED_SUBGROUP_BOX'
        return 0
    except Incomplete as exc:
        result['status']='INCOMPLETE';result['error']=str(exc)
        if args.method=='paired':
            result['pending_pairs']=result['candidate_pairs_prepared']-result['candidate_pairs_processed'] if result['candidate_pairs_prepared'] else None
        return 3
    except Exception as exc:
        result['status']='INCOMPLETE';result['error']=type(exc).__name__+': '+str(exc)
        return 3
    finally:
        result['wall_seconds']=time.monotonic()-start
        result['thread_cpu_seconds']=time.thread_time()-cpu_start
        if 'cache' in locals():
            result['exact_points']=cache.count
        # Never print or record successful coverage before every durable close.
        try:
            for journal in (candidate_log,checks,witness_log):
                if journal is not None:journal.close()
        except Exception as exc:
            result['status']='INCOMPLETE';result['error']='output durability failure: '+str(exc)
            save(out/'result.json',result)
            raise
        save(out/'result.json',result)


def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',required=True,type=pathlib.Path)
    p.add_argument('--output-dir',required=True,type=pathlib.Path)
    p.add_argument('--method',choices=('paired','independent','exact'),default='paired')
    p.add_argument('--bound',type=int)
    p.add_argument('--body-max',type=int,default=0)
    p.add_argument('--height-cap',choices=('off','auto','required'),default='off')
    p.add_argument('--height-certificates',type=pathlib.Path)
    p.add_argument('--primes',default='7,11,13,17,19,23,29,31,37,41,43')
    for name,field in Limits.__dataclass_fields__.items():
        p.add_argument('--'+name.replace('_','-'),type=int,default=field.default)
    return p


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    signal.signal(signal.SIGPIPE,signal.SIG_IGN)
    args=parser().parse_args()
    try:
        code=run(args)
        try:print((args.output_dir/'result.json').read_text(),end='',flush=True)
        except BrokenPipeError:pass
        raise SystemExit(code)
    except (ValueError,OSError,KeyError,TypeError) as exc:
        print(json.dumps({'status':'INVALID_OR_INCOMPLETE','error':str(exc),'campaign_interval_credit':False}),file=sys.stderr,flush=True)
        raise SystemExit(3)
