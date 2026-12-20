#!/usr/bin/env python3
"""Pinned, relocatable paired search plus independent GMP witness boundary.

Run under the repository CPU resource wrapper. No GPU, remote API, service,
campaign lease or interval receipt is accessed by this launcher.
"""
import argparse,hashlib,json,os,pathlib,selectors,signal,subprocess,sys,time,types
from fractions import Fraction as F
from witness_adapter import append,canonical,directory_sync,inspect_verifier,normalize_record,save,sha,verify

HERE=pathlib.Path(__file__).resolve().parent
EXPECTED_BUNDLE='e720656d2ef6ab9d39619f5dce060f2f31ceb6709c66f4563805262d1b0d12b3'
EXPECTED_FILES={'paired_search.py','paired_core.py','paired_ec.py','paired_models.py',
    'height_certificate.py','sample_17_16.json','sample_height_certificates.json',
    'README.md','benchmark.py','review.py','io_review.py','make_fixture.py','freeze.py'}
MAX_STREAM=64*1024*1024
MAX_LINE=8*1024*1024


def read_json(path,cap=4*1024*1024):
    path=pathlib.Path(path)
    if path.stat().st_size>cap:raise ValueError('JSON input size cap')
    return json.loads(path.read_bytes())


def checked_runtime(folder):
    folder=pathlib.Path(folder).absolute()
    for part in (folder,*folder.parents):
        if part.is_symlink():raise ValueError('symlink runtime directory')
    manifest=read_json(folder/'SOURCE_MANIFEST.json')
    rows=manifest.get('files',[])
    if len(rows)!=len(EXPECTED_FILES) or {r.get('path') for r in rows}!=EXPECTED_FILES:
        raise ValueError('runtime source asset set differs from approved release')
    if any(type(r.get('bytes')) is not int or not 0<=r['bytes']<=4*1024*1024 for r in rows):
        raise ValueError('runtime source size declaration')
    data={}
    for row in rows:
        path=folder/row['path']
        if path.is_symlink() or not path.is_file():raise ValueError('runtime asset must be a regular file')
        if path.stat().st_size!=row['bytes']:raise ValueError('runtime source size mismatch: '+row['path'])
        value=path.read_bytes()
        if len(value)!=row['bytes'] or hashlib.sha256(value).hexdigest()!=row['sha256']:
            raise ValueError('runtime source pin mismatch: '+row['path'])
        data[row['path']]=value
    bundle=hashlib.sha256(''.join(r['path']+' '+r['sha256']+'\n' for r in rows).encode()).hexdigest()
    if manifest.get('source_bundle_sha256')!=EXPECTED_BUNDLE or bundle!=EXPECTED_BUNDLE:
        raise ValueError('wrong frozen runtime bundle')
    return folder,manifest,data


def checked_load(name,source,path):
    # Compile the verified source bytes; never execute an unchecked .pyc.
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(source,str(path),'exec'),module.__dict__)
    return module


def automatic_bound(runtime,verified,config_path,cert_path,body_max):
    model_module=checked_load('paired_models',verified['paired_models.py'],runtime/'paired_models.py')
    height=checked_load('height_certificate',verified['height_certificate.py'],runtime/'height_certificate.py')
    data=read_json(config_path);certs=read_json(cert_path)
    bounds={}
    for side in ('P','Q'):
        spec=data['groups'][side]
        if len(spec['generators'])!=1:raise ValueError('automatic body profile requires one supplied generator per side; provide explicit --bound for other scopes')
        model=model_module.axis_model(*data['fiber'],side)
        seed=tuple(map(F,spec['generators'][0]))
        checked_model,checked_seed=height.verify_rank_one(certs[side])
        if checked_model!=model or checked_seed!=seed:raise ValueError('automatic bound certificate/model/seed mismatch')
        offsets=[None if p is None else tuple(map(F,p)) for p in spec.get('offsets',[None])]
        bounds[side]=height.coefficient_cap(certs[side],body_max,offsets=offsets)['coefficient_abs_max']
    return max(bounds.values()),bounds


BOOTSTRAP=r'''
import hashlib,json,pathlib,sys,types
runtime=pathlib.Path(sys.argv[1]);pins=json.loads(sys.argv[2]);arguments=sys.argv[3:]
sources={}
for name,pin in pins.items():
 raw=(runtime/name).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise SystemExit('source changed after launcher validation')
 sources[name]=raw
for name in ('paired_models','height_certificate','paired_ec','paired_core'):
 mod=types.ModuleType(name);mod.__file__=str(runtime/(name+'.py'));sys.modules[name]=mod
 exec(compile(sources[name+'.py'],mod.__file__,'exec'),mod.__dict__)
sys.argv=[str(runtime/'paired_search.py'),*arguments]
scope={'__name__':'__main__','__file__':str(runtime/'paired_search.py'),'__package__':None}
exec(compile(sources['paired_search.py'],scope['__file__'],'exec'),scope)
'''


def new_directory(path):
    path=pathlib.Path(path).absolute()
    for part in (path,*path.parents):
        if part.is_symlink():raise ValueError('symlink output directory')
    path.mkdir(parents=True,mode=0o700,exist_ok=False);directory_sync(path.parent)
    return path


def math_key(record):
    try:record=normalize_record(record)
    except (ValueError,TypeError):return hashlib.sha256(canonical(record)).hexdigest()
    value={k:record.get(k) for k in ('edges','face_diagonals','body_diagonal')}
    return hashlib.sha256(canonical(value)).hexdigest()


def stream_engine(command,out,timeout):
    """Own one process group; durably preserve BOTH channels before waiting."""
    streams={name:open(out/(name+'.raw'),'xb',buffering=0) for name in ('stdout','stderr')}
    for stream in streams.values():os.chmod(stream.name,0o600)
    process=None;selector=None;candidates={};buffers={'stdout':bytearray(),'stderr':bytearray()}
    total=0;failure=None;interrupted=[False]
    def handle_signal(signum,frame):interrupted[0]=True
    previous={sig:signal.signal(sig,handle_signal) for sig in (signal.SIGTERM,signal.SIGINT)}
    def received(record,origin):
        key=math_key(record)
        if key in candidates:return
        event={'status':'CANDIDATE_PENDING','candidate':record,'origin':origin,
               'campaign_interval_credit':False,'notifications_sent':False}
        try:print(json.dumps(event),flush=True)
        except OSError:
            try:print(json.dumps(event),file=sys.stderr,flush=True)
            except OSError:pass
        append(out/'CANDIDATES_PENDING.jsonl',event)
        candidates[key]=record
    def line(data,origin):
        try:
            record=json.loads(data)
        except (ValueError,UnicodeError):return
        if not isinstance(record,dict):return
        if isinstance(record.get('found_record'),dict):received(record['found_record'],origin)
        if record.get('status')=='VERIFIED_PERFECT_CUBOID' and ('edges' in record or 'integer_lengths' in record):received(record,origin)
    try:
        process=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        selector=selectors.DefaultSelector()
        selector.register(process.stdout,selectors.EVENT_READ,'stdout');selector.register(process.stderr,selectors.EVENT_READ,'stderr')
        start=time.monotonic();terminated=None
        while selector.get_map():
            now=time.monotonic()
            if failure is None and (interrupted[0] or now-start>timeout):failure='INTERRUPTED' if interrupted[0] else 'ENGINE_TIMEOUT'
            if failure and process.poll() is None:
                if terminated is None:
                    try:os.killpg(process.pid,signal.SIGTERM)
                    except ProcessLookupError:pass
                    terminated=now
                elif now-terminated>3:
                    try:os.killpg(process.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
            for key,_ in selector.select(0.25):
                data=os.read(key.fileobj.fileno(),65536);name=key.data
                if not data:
                    if buffers[name]:line(bytes(buffers[name]),name);buffers[name].clear()
                    selector.unregister(key.fileobj);key.fileobj.close();continue
                total+=len(data)
                buffers[name].extend(data)
                while b'\n' in buffers[name]:
                    end=buffers[name].index(b'\n');raw=bytes(buffers[name][:end]);del buffers[name][:end+1]
                    line(raw,name)
                try:
                    streams[name].write(data);os.fsync(streams[name].fileno())
                except OSError:
                    # A complete witness has already been printed/preserved.
                    # Also expose raw bytes if this chunk ended mid-record.
                    try:
                        sys.stderr.buffer.write(data+bytes(buffers[name]));sys.stderr.buffer.flush()
                    except (OSError,AttributeError):pass
                    raise
                if total>MAX_STREAM or len(buffers[name])>MAX_LINE:failure='ENGINE_OUTPUT_CAP'
        selector.close()
        returncode=process.wait(timeout=5)
        return returncode,list(candidates.values()),failure
    finally:
        if process is not None and process.poll() is None:
            try:os.killpg(process.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            process.wait(timeout=5)
        if selector is not None:selector.close()
        if process is not None:
            for pipe in (process.stdout,process.stderr):
                if pipe is not None and not pipe.closed:pipe.close()
        cleanup_error=None
        for stream in streams.values():
            try:os.fsync(stream.fileno())
            except OSError as exc:cleanup_error=exc
            finally:stream.close()
        try:directory_sync(out)
        except OSError as exc:cleanup_error=exc
        for sig,handler in previous.items():signal.signal(sig,handler)
        if cleanup_error is not None and sys.exc_info()[0] is None:raise cleanup_error


def candidate_file(path):
    if not path.exists():return []
    if path.is_symlink() or not path.is_file():raise ValueError('candidate file is not regular')
    if path.stat().st_size>MAX_STREAM:raise ValueError('candidate file transport cap')
    raw=path.read_bytes()
    records=[json.loads(row) for row in raw.splitlines() if row.strip()]
    if any(not isinstance(row,dict) for row in records):raise ValueError('invalid candidate record')
    return records


def finish_candidates(records,args,out,status):
    answers=[]
    for i,record in enumerate(records):
        answer=verify(record,args.verifier,args.verifier_sha256,out/f'verification_{i:03d}',
                      claimed_perfect=True,timeout=args.verifier_timeout)
        answers.append(answer)
    status['verification_results']=answers
    if answers and all(a['status']=='VERIFIED_BY_PYTHON_AND_GMP' for a in answers):
        status['status']='VERIFIED_PERFECT_CUBOID_STOPPED';return 42
    if any(a['status']=='DISAGREEMENT' for a in answers):
        status['status']='CANDIDATE_DISAGREEMENT_STOPPED';return 44
    status['status']='CANDIDATE_VERIFICATION_PENDING_STOPPED';return 43


def main(args):
    if sys.flags.optimize:raise ValueError('Python -O is unsupported')
    if not 1<=args.verifier_timeout<=300:raise ValueError('bounded verifier timeout required')
    out=new_directory(args.output_dir)
    status={'schema_version':1,'status':'STARTING','campaign_interval_credit':False,
            'notifications_sent':False,'services_changed':False,'launcher_sha256':sha(__file__),
            'adapter_sha256':sha(HERE/'witness_adapter.py'),'verifier_expected_sha256':args.verifier_sha256}
    save(out/'status.json',status)
    try:
        if args.operation=='verify-existing':
            records=candidate_file(args.candidate_file)
            if not records:raise ValueError('no existing candidate records')
            status['source_candidate_file_sha256']=sha(args.candidate_file)
            return finish_candidates(records,args,out,status)
        runtime,manifest,verified=checked_runtime(args.runtime_dir)
        config=(args.config or runtime/'sample_17_16.json').absolute()
        certs=(args.height_certificates or runtime/'sample_height_certificates.json').absolute()
        if type(args.body_max) is not int or args.body_max<=0:raise ValueError('positive explicit body bound required')
        bound=args.bound
        if bound is None:
            if args.height_cap!='required':raise ValueError('provide --bound when required height clipping is disabled')
            bound,caps=automatic_bound(runtime,verified,config,certs,args.body_max)
            status['automatic_rank_one_caps']=caps
        if bound<0 or bound.bit_length()>128:raise ValueError('bounded nonnegative coefficients required')
        if not 1<=args.engine_timeout<=3600 or not 1<=args.engine_seconds<args.engine_timeout:raise ValueError('engine deadline must exceed positive runtime seconds')
        status.update(runtime_bundle_sha256=EXPECTED_BUNDLE,config_sha256=sha(config),
                      height_certificates_sha256=sha(certs),body_max=str(args.body_max),bound=bound,
                      method=args.method,height_cap=args.height_cap,
                      verifier_preflight=inspect_verifier(args.verifier,args.verifier_sha256))
        engine_args=['--config',str(config),'--height-certificates',str(certs),'--output-dir',str(out/'engine'),
                     '--method',args.method,'--height-cap',args.height_cap,'--body-max',str(args.body_max),
                     '--bound',str(bound),'--primes',args.primes,'--seconds',str(args.engine_seconds)]
        pins={name:hashlib.sha256(verified[name]).hexdigest() for name in ('paired_models.py','height_certificate.py','paired_ec.py','paired_core.py','paired_search.py')}
        command=[sys.executable,'-I','-S','-B','-c',BOOTSTRAP,str(runtime),json.dumps(pins),*engine_args]
        status['engine_arguments']=engine_args;status['status']='RUNNING';save(out/'status.json',status)
        start=time.monotonic()
        code,records,failure=stream_engine(command,out,args.engine_timeout)
        status.update(engine_returncode=code,engine_seconds=time.monotonic()-start,stream_failure=failure)
        # Even a non42 error can follow a preserved witness. Always examine it.
        by_key={math_key(r):r for r in records}
        witness_path=out/'engine/VERIFIED_CANDIDATES.jsonl'
        candidate_problem=False
        try:
            for row in candidate_file(witness_path):by_key.setdefault(math_key(row),row)
        except (ValueError,OSError) as exc:
            # A truncated native file must not hide a complete record already
            # preserved from stderr/stdout before the native durability attempt.
            candidate_problem=True;status['candidate_file_error']=str(exc)
        records=list(by_key.values())
        if records:return finish_candidates(records,args,out,status)
        if code==42 or witness_path.exists() or candidate_problem:
            status.update(status='CANDIDATE_VERIFICATION_PENDING_STOPPED',error='witness signal without a complete parsed record; preserve raw logs')
            return 43
        result=json.loads((out/'engine/result.json').read_text())
        status['engine_result']=result
        if failure or code or result.get('status')!='COMPLETE_STATED_SUBGROUP_BOX' or result.get('pending_pairs')!=0 or result.get('verified_cuboids')!=0:
            status['status']='INCOMPLETE';return 3
        if result.get('campaign_interval_credit') is not False or result['pins']['input_sha256']!=status['config_sha256']:
            raise ValueError('engine scope/input pin mismatch')
        for name in ('paired_search.py','paired_core.py','paired_ec.py','paired_models.py'):
            if result['sources'].get(name)!=pins[name]:raise ValueError('engine executed-source pins mismatch')
        if args.height_cap=='required' and result['height_pruning'].get('helper_sha256')!=pins['height_certificate.py']:
            raise ValueError('height helper pin mismatch')
        status['status']='COMPLETE_AUXILIARY_SUBGROUP_DOMAIN'
        return 0
    except Exception as exc:
        status.update(status='INCOMPLETE',error=type(exc).__name__+': '+str(exc));return 3
    finally:
        save(out/'status.json',status)
        try:print(json.dumps(status),flush=True)
        except OSError:pass


def parser():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='operation',required=True)
    for name in ('run','verify-existing'):
        q=sub.add_parser(name);q.add_argument('--output-dir',type=pathlib.Path,required=True)
        q.add_argument('--verifier',type=pathlib.Path,required=True);q.add_argument('--verifier-sha256',required=True)
        q.add_argument('--verifier-timeout',type=int,default=30)
        if name=='verify-existing':q.add_argument('--candidate-file',type=pathlib.Path,required=True);continue
        q.add_argument('--runtime-dir',type=pathlib.Path,default=HERE.parents[1]/'paired')
        q.add_argument('--config',type=pathlib.Path);q.add_argument('--height-certificates',type=pathlib.Path)
        q.add_argument('--body-max',type=int,required=True);q.add_argument('--bound',type=int)
        q.add_argument('--method',choices=('paired','independent','exact'),default='paired')
        q.add_argument('--height-cap',choices=('required','auto','off'),default='required')
        q.add_argument('--primes',default='7,11,13,17,19,23,29,31,37,41,43')
        q.add_argument('--engine-seconds',type=int,default=60);q.add_argument('--engine-timeout',type=int,default=90)
    return p


if __name__=='__main__':
    sys.set_int_max_str_digits(0);signal.signal(signal.SIGPIPE,signal.SIG_IGN)
    try:raise SystemExit(main(parser().parse_args()))
    except (ValueError,OSError) as exc:
        print(json.dumps({'status':'INVALID_OR_INCOMPLETE','error':str(exc),'campaign_interval_credit':False}),file=sys.stderr,flush=True)
        raise SystemExit(3)
