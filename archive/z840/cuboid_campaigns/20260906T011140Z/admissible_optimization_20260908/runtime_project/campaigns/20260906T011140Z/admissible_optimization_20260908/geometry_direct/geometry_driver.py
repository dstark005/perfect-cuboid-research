#!/usr/bin/env python3
"""Auxiliary constructive engine: native modular sieve, then exact verification.

Use geometry_job.sh for the prescribed locked/capped local CPU invocation.
No result here updates a physical odd-edge search ledger.
"""
from pathlib import Path
from time import perf_counter
import argparse,hashlib,json,os,subprocess,sys
from direct_height import prepare_cap
from direct_tiny import load_input,run_exact
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sync_directory(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)


def save(path,value):
    temporary=path.with_suffix(path.suffix+'.writing')
    with temporary.open('w') as out:json.dump(value,out,indent=2);out.write('\n');out.flush();os.fsync(out.fileno())
    os.replace(temporary,path)
    sync_directory(path.parent)


def append(path,value):
    existed=path.exists()
    with path.open('a') as out:out.write(json.dumps(value)+'\n');out.flush();os.fsync(out.fileno())
    if not existed:sync_directory(path.parent)


def parse_native(path,returncode):
    records=[];summary=None;scope=None
    if not path.exists():return [],{'status':'INCOMPLETE','reason':'native_output_missing'}
    with path.open() as source:
        for line in source:
            try:row=json.loads(line)
            except json.JSONDecodeError:return records,{'status':'INCOMPLETE','reason':'truncated_native_record'}
            if row.get('type')=='scope':scope=row
            elif row.get('type')=='coefficient':records.append((row['n'],row['m']))
            elif row.get('type')=='summary':summary=row
            else:raise ValueError('unknown native record')
    if len(records)!=len(set(records)):raise ValueError('duplicate native coefficient')
    if returncode!=0 or not scope or not summary or summary.get('status')!='SIEVE_COMPLETE' or summary.get('coefficient_count')!=len(records):
        return records,{'status':'INCOMPLETE','native_returncode':returncode,'native_summary':summary}
    return records,summary


def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',type=Path)
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--binary',type=Path,default=HERE/'native_geometry')
    p.add_argument('--generator-mode',choices=('doubled','original'),default='doubled')
    p.add_argument('--torsion',choices=('identity','both'),default='identity')
    p.add_argument('--images',choices=('cyclic','full'),default='cyclic')
    p.add_argument('--prime-policy',choices=('legacy','fixed'),default='legacy')
    p.add_argument('--prime-count',type=int,default=32)
    p.add_argument('--order',choices=('cyclic-first','size'),default='cyclic-first')
    p.add_argument('--one-block',type=int,choices=(0,1),default=0)
    p.add_argument('--prime-power-lift',choices=('off','p','p2'),default='off')
    p.add_argument('--lift-prime',type=int,default=13)
    p.add_argument('--lift-position',choices=('first','last'),default='first')
    p.add_argument('--bound',type=int,default=1000000)
    p.add_argument('--body-max',type=int,default=0,help='primitive body upper bound;0 disables it')
    p.add_argument('--height-cap',choices=('off','on','auto'),default='off')
    p.add_argument('--height-certificate',type=Path,help='prebuilt Gram certificate for actual normalized seeds')
    p.add_argument('--engine',choices=('native','exact','auto'),default='native')
    p.add_argument('--exact-threshold',type=int,default=256,help='auto exact-path maximum coefficient points')
    p.add_argument('--state-cap',type=int,default=100000)
    p.add_argument('--point-cap',type=int,default=100000)
    p.add_argument('--branch-cap',type=int,default=100000)
    p.add_argument('--native-timeout',type=float,default=60)
    p.add_argument('--reconstruct',choices=('bounded','none'),default='bounded')
    p.add_argument('--max-reconstructions',type=int,default=1000)
    p.add_argument('--max-reconstruction-bits',type=int,default=65536)
    p.add_argument('--reconstruction-seconds',type=float,default=30)
    p.add_argument('--audit-states',action='store_true')
    return p


def run(args):
    if type(args.body_max)is not int or not 0<=args.body_max<1<<4096:raise ValueError('body bound capability')
    if not 1<=args.exact_threshold<=200000:raise ValueError('exact threshold capability')
    if not 0<=args.bound<=100000000:raise ValueError('coefficient bound outside native domain')
    if not 1<=args.state_cap<=100000 or not 1<=args.point_cap<=200000 or not 1<=args.branch_cap<=100000:raise ValueError('capacity bounds')
    if not 64<=args.max_reconstruction_bits<=1000000 or not 0<=args.max_reconstructions<=200000:raise ValueError('reconstruction capacity')
    if not 0<args.native_timeout<=3600 or not 0<=args.reconstruction_seconds<=3600:raise ValueError('time budget')
    sys.set_int_max_str_digits(0)  # All integer inputs and intermediate points have explicit size caps.
    args.output_dir.mkdir(parents=True,exist_ok=False)
    args._created_output=True
    sync_directory(args.output_dir.parent)
    manifest=json.loads((HERE/'build_manifest.json').read_text())
    native=next(row for row in manifest['builds'] if row['source']=='native_geometry.cpp')
    if digest(args.binary)!=native['binary_sha256'] or digest(HERE/'native_geometry.cpp')!=native['source_sha256'] or digest(HERE/'geometry_tables.py')!=manifest['geometry_tables_sha256'] or digest(HERE/'prime_power_lift.py')!=manifest['prime_power_lift_sha256']:
        raise ValueError('source or executable digest differs from reviewed build')
    for filename,expected in manifest['direct_height_sources'].items():
        if digest(HERE/filename)!=expected:raise ValueError('direct height source pin mismatch: '+filename)
    config,original,live_hash,data=load_input(args.config,args.generator_mode)
    started=perf_counter()
    height_info,height_cert=prepare_cap(config,data,args)
    effective_bound=height_info['effective_bound']
    save(args.output_dir/'height_caps.json',height_info)
    if height_cert is not None:save(args.output_dir/'height_certificate.json',height_cert)
    exact_count=(2*effective_bound+1)**2*(2 if args.torsion=='both' else 1)
    if args.engine=='exact' or (args.engine=='auto' and args.reconstruct!='none' and exact_count<=min(args.exact_threshold,args.max_reconstructions)):
        return run_exact(args,config,data,live_hash,height_info,started,native,manifest,save,append)
    # Heavy optional table dependencies are loaded only for the native route.
    from geometry_tables import ReconstructionLimit,prepare,native_input,exact_reconstruct
    from prime_power_lift import prepare_table as prepare_lift
    prepared,tables,prep=prepare(config,original,generator_mode=args.generator_mode,
        torsion=args.torsion,images=args.images,count=args.prime_count,prime_policy=args.prime_policy,order=args.order)
    if any(prepared[k]!=data[k] for k in ('face','seeds','torsion')):raise ArithmeticError('native/direct normalized domain mismatch')
    data=prepared
    lift_stats=[]
    if args.prime_power_lift!='off':
        for offset,local in tables.items():
            gate,stats=prepare_lift(data,offset,args.lift_prime,args.prime_power_lift)
            lift_stats.append(stats)
            if args.lift_position=='first':local.insert(0,gate)
            else:local.append(gate)
    plan={'format':1,'scope':config,'options':{k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items() if not k.startswith('_')},
          'live_manifest_sha256':live_hash,'binary_sha256':digest(args.binary),'source_sha256':native['source_sha256'],
          'table_source_sha256':digest(HERE/'geometry_tables.py'),'driver_sha256':digest(__file__),
          'effective_positive_generators':[[str(v) for v in p] for p in data['seeds']],
          'torsion_offsets':list(tables),'table_preparation':prep,'prime_power_lift':lift_stats,
          'lift_source_sha256':digest(HERE/'prime_power_lift.py'),'height_pruning':height_info,
          'direct_height_sources':manifest['direct_height_sources'],
          'meaning':'specified coefficient domains and necessary modular predicate; no physical edge interval or full MW basis claim'}
    save(args.output_dir/'plan.json',plan)
    result={'status':'RUNNING','cosets':[],'verified_cuboids':0,'pending_reconstruction':0,'exact_rejections':0,'boundaries':0,
            'outside_body_bound':0,'body_max':str(args.body_max),'requested_bound':args.bound,'effective_bound':effective_bound,
            'height_pruning':height_info,'campaign_interval_credit':False}
    result['engine']='native';result['native_executed']=True
    save(args.output_dir/'result.json',result)
    reconstructed=0;recon_seconds=0.0;all_complete=True
    for offset,local in tables.items():
        input_path=args.output_dir/(offset+'.input.txt');input_path.write_text(native_input(data,local))
        output=args.output_dir/(offset+'.coefficients.jsonl')
        cmd=[str(args.binary),'--input',str(input_path),'--output',str(output),'--bound',str(effective_bound),
             '--state-cap',str(args.state_cap),'--point-cap',str(args.point_cap),'--branch-cap',str(args.branch_cap),
             '--one-block',str(args.one_block)]
        if args.audit_states:cmd+=['--audit',str(args.output_dir/(offset+'.stages.jsonl'))]
        before=perf_counter()
        with (args.output_dir/(offset+'.stdout')).open('w') as stdout,(args.output_dir/(offset+'.stderr')).open('w') as stderr:
            try:completed=subprocess.run(cmd,stdout=stdout,stderr=stderr,timeout=args.native_timeout);rc=completed.returncode
            except subprocess.TimeoutExpired:rc=-9
        points,summary=parse_native(output,rc)
        all_complete &= summary['status']=='SIEVE_COMPLETE'
        row={'offset':offset,'input_sha256':digest(input_path),'native_process_seconds':perf_counter()-before,
             'native_returncode':rc,'native_summary':summary,'coefficients_seen':len(points)}
        result['cosets'].append(row);save(args.output_dir/'result.json',result)
        for n,m in points:
            record={'offset':offset,'n':n,'m':m,'input_sha256':row['input_sha256'],'binary_sha256':plan['binary_sha256']}
            pending=(args.reconstruct=='none' or reconstructed>=args.max_reconstructions or recon_seconds>=args.reconstruction_seconds)
            if not pending:
                before=perf_counter();reconstructed+=1
                try:verification=exact_reconstruct(data,n,m,offset,args.max_reconstruction_bits,args.body_max)
                except ReconstructionLimit as exc:pending=True;record['reason']=str(exc)
                finally:recon_seconds+=perf_counter()-before
            if pending:
                record['status']='PENDING_EXACT_RECONSTRUCTION';append(args.output_dir/'pending.jsonl',record);result['pending_reconstruction']+=1;continue
            record.update(verification);append(args.output_dir/'exact_checks.jsonl',record)
            if record['status']=='BOUNDARY':result['boundaries']+=1
            elif record['status']=='EXACT_REJECTION':result['exact_rejections']+=1
            elif record['status']=='OUTSIDE_BODY_BOUND':result['outside_body_bound']+=1
            elif record['status']=='VERIFIED_PERFECT_CUBOID':
                append(args.output_dir/'VERIFIED_CANDIDATES.jsonl',record);result['verified_cuboids']+=1
                result['status']='VERIFIED_PERFECT_CUBOID_FOUND_SEARCH_STOPPED'
                result['total_seconds']=perf_counter()-started
                result['complete_physical_edge_interval']=False
                result['full_mordell_weil_basis_claimed']=False
                save(args.output_dir/'result.json',result)
                try:print(json.dumps(record),flush=True)
                except OSError:
                    try:print(json.dumps(record),file=sys.stderr,flush=True)
                    except OSError:pass
                return 42
            else:raise ArithmeticError('unexpected exact verifier result')
    result['status']='INCOMPLETE' if not all_complete else 'SIEVE_COMPLETE_RECONSTRUCTION_PARTIAL' if result['pending_reconstruction'] else 'COMPLETE_STATED_COEFFICIENT_SEARCH'
    if result['status']=='COMPLETE_STATED_COEFFICIENT_SEARCH' and args.body_max:
        result['status']='COMPLETE_STATED_COEFFICIENT_SEARCH_WITH_BODY_BOUND'
    result['total_seconds']=perf_counter()-started
    result['exact_reconstruction_seconds']=recon_seconds
    result['complete_physical_edge_interval']=False;result['full_mordell_weil_basis_claimed']=False
    save(args.output_dir/'result.json',result)
    print(json.dumps(result,indent=2))
    return 3 if not all_complete else 0


def main():
    args=parser().parse_args()
    try:return run(args)
    except Exception as exc:
        if getattr(args,'_created_output',False):
            # Earlier coefficient/verified records remain intact on any failure.
            save(args.output_dir/'failure.json',{'status':'INCOMPLETE','error':str(exc),'exception':type(exc).__name__})
        print('INCOMPLETE: '+str(exc),file=sys.stderr);return 3


if __name__=='__main__':raise SystemExit(main())
