#!/usr/bin/env python3
"""Bounded launcher/adapter tests. Every transport fixture is NOT a cuboid."""
import argparse,contextlib,hashlib,io,json,os,pathlib,shutil,subprocess,sys,tempfile
from witness_adapter import normalize_record,python_check,sha,verify
from launch import checked_runtime,stream_engine
HERE=pathlib.Path(__file__).resolve().parent
STAGE=HERE.parents[1];ROOT=STAGE.parents[2]


def require(v,s):
    if not v:raise AssertionError(s)


def main():
    p=argparse.ArgumentParser();p.add_argument('--verifier',type=pathlib.Path,default=ROOT/'campaigns/20260906T011140Z/code/verify_cuboid_gmp')
    args=p.parse_args();exe=args.verifier.absolute();pin=sha(exe)
    work=pathlib.Path(tempfile.mkdtemp(prefix='TEST_ONLY_RELEASE_REVIEW_',dir=HERE))
    result={'status':'RUNNING','checks':[],'no_known_perfect_cuboid_positive':True,'GPU_used':False,'services_changed':False}
    def record(name,**extra):result['checks'].append(dict(name=name,status='PASS',**extra))
    fixture={'status':'TEST_ONLY_NOT_A_CUBOID','edges':['44','117','240'],
             'face_diagonals':['125','244','267'],'body_diagonal':'270','purpose':'negative arithmetic and durable transport'}
    try:
        r=subprocess.run([str(exe),'--selftest'],capture_output=True,text=True,timeout=20)
        require(r.returncode==10 and json.loads(r.stdout)['perfect_cuboid'] is False,'GMP selftest falsely implies witness')
        record('real_GMP_positive_square_selftest',returncode=10)
        for tag,data,claim,want in (
            ('near',fixture,False,'REJECTED_BY_BOTH'),
            ('claimed_near',fixture,True,'DISAGREEMENT'),
            ('wide',dict(fixture,edges=[str(k*((1<<200)+17)) for k in (3,4,7)]),False,'REJECTED_BY_BOTH'),
            ('malformed',dict(fixture,edges=['4x','117','240']),True,'INVALID_CANDIDATE_PENDING')):
            with contextlib.redirect_stdout(io.StringIO()):answer=verify(data,exe,pin,work/tag,claimed_perfect=claim)
            require(answer['status']==want,'adapter '+tag)
            require((work/tag/'CANDIDATE_PENDING.jsonl').exists(),'pending record absent')
            record('adapter_'+tag,status_field=want)
        geometry={'status':'TEST_ONLY_NOT_A_CUBOID','integer_lengths':[44,117,240,125,244,267,270]}
        require(normalize_record(geometry)['edges']==fixture['edges'],'geometry schema conversion')
        with contextlib.redirect_stdout(io.StringIO()):answer=verify(geometry,exe,pin,work/'geometry_schema',claimed_perfect=False)
        require(answer['status']=='REJECTED_BY_BOTH' and answer['candidate']==geometry,'geometry negative preservation')
        try:normalize_record(dict(geometry,edges=['1','2','3']))
        except ValueError:pass
        else:raise AssertionError('conflicting geometry fields silently replaced')
        require(normalize_record({'candidate':geometry})['edges']==fixture['edges'],'pending-envelope recovery')
        record('geometry_seven_length_schema_negative_and_conflict_controls')
        for tag,path,digest in (('missing',work/'absent',pin),('wrong_pin',exe,'0'*64)):
            with contextlib.redirect_stdout(io.StringIO()):answer=verify(fixture,path,digest,work/tag,claimed_perfect=False)
            require(answer['status']=='GMP_VERIFICATION_PENDING','verifier pin/unavailable falsely rejected')
            record('adapter_'+tag,reason=answer['reason'])
        fake=work/'TEST_ONLY_failed_verifier.py'
        fake.write_text('#!'+sys.executable+'\nprint(\'{"status":"TEST_ONLY_FAILURE","perfect_cuboid":false}\')\nraise SystemExit(3)\n');fake.chmod(0o700)
        with contextlib.redirect_stdout(io.StringIO()):answer=verify(fixture,fake,sha(fake),work/'failed',claimed_perfect=False)
        require(answer['status']=='GMP_VERIFICATION_PENDING','verifier failure falsely rejected')
        record('adapter_failed_process')
        sleeper=work/'TEST_ONLY_timeout_verifier.py'
        sleeper.write_text('#!'+sys.executable+'\nimport time;time.sleep(2)\n');sleeper.chmod(0o700)
        with contextlib.redirect_stdout(io.StringIO()):answer=verify(fixture,sleeper,sha(sleeper),work/'timeout',claimed_perfect=False,timeout=1)
        require(answer['status']=='GMP_VERIFICATION_PENDING' and answer['reason']=='GMP_TIMEOUT','timeout semantics')
        record('adapter_timeout')
        # A transport event uses an explicitly TEST_ONLY record, not fake PC math.
        transport=work/'stream';transport.mkdir()
        script='import json,sys;data=json.loads(sys.argv[1]);print(json.dumps({"status":"TEST_ONLY_TRANSPORT","found_record":data}),flush=True);print(json.dumps({"status":"TEST_ONLY_TRANSPORT","found_record":data}),file=sys.stderr,flush=True);raise SystemExit(27)'
        with contextlib.redirect_stdout(io.StringIO()):code,records,error=stream_engine([sys.executable,'-c',script,json.dumps(fixture)],transport,10)
        require(code==27 and error is None and records==[fixture],'dual stream transport/dedup')
        require(json.loads((transport/'CANDIDATES_PENDING.jsonl').read_text())['candidate']==fixture,'pending stream record')
        require((transport/'stdout.raw').stat().st_size and (transport/'stderr.raw').stat().st_size,'raw streams not preserved')
        record('dual_stream_pending_transport_and_non42_exit',perfect_cuboid_claim=False)
        # Fault-inject only fsync of a .raw transcript. The actual witness
        # transport parser must print/save the complete TEST_ONLY record first.
        fault=work/'raw_failure';fault.mkdir();original_fsync=os.fsync
        def failing_fsync(fd):
            if os.readlink('/proc/self/fd/'+str(fd)).endswith('.raw'):raise OSError('TEST_ONLY raw fsync failure')
            return original_fsync(fd)
        capture=io.StringIO();os.fsync=failing_fsync
        try:
            try:
                with contextlib.redirect_stdout(capture),contextlib.redirect_stderr(io.StringIO()):stream_engine([sys.executable,'-c',script,json.dumps(fixture)],fault,10)
            except OSError:pass
            else:raise AssertionError('raw fsync failure not propagated')
        finally:os.fsync=original_fsync
        require('TEST_ONLY_NOT_A_CUBOID' in capture.getvalue(),'received candidate not printed before raw fsync failure')
        require(json.loads((fault/'CANDIDATES_PENDING.jsonl').read_text())['candidate']==fixture,'candidate not durable before raw failure')
        record('actual_raw_fsync_failure_preserves_received_candidate')
        # Source validation and real execution in a NEW relocated project tree.
        source=STAGE/'paired';checked_runtime(source)
        relocated=work/'relocated_project'
        relative=pathlib.Path('campaigns/20260906T011140Z/admissible_optimization_20260908/paired')
        target=relocated/relative;target.mkdir(parents=True)
        manifest=json.loads((source/'SOURCE_MANIFEST.json').read_text())
        for row in manifest['files']:shutil.copy2(source/row['path'],target/row['path'])
        shutil.copy2(source/'SOURCE_MANIFEST.json',target/'SOURCE_MANIFEST.json')
        live=relocated/'data/trackB/live_fibers.txt';live.parent.mkdir(parents=True)
        shutil.copy2(ROOT/'data/trackB/live_fibers.txt',live)
        checked_runtime(target)
        victim=target/'paired_ec.py';original=victim.read_bytes();victim.write_bytes(original+b'\n# TEST_ONLY_TAMPER\n')
        try:checked_runtime(target)
        except ValueError:pass
        else:raise AssertionError('tampered source accepted')
        victim.write_bytes(original);checked_runtime(target)
        record('frozen_source_pin_and_tamper_rejection')
        command=[sys.executable,str(HERE/'launch.py'),'run','--runtime-dir',str(target),
                 '--output-dir',str(work/'launched'),'--body-max','5000000000000000000000000000',
                 '--verifier',str(exe),'--verifier-sha256',pin]
        r=subprocess.run(command,capture_output=True,text=True,timeout=60)
        (work/'launch.stdout').write_text(r.stdout);(work/'launch.stderr').write_text(r.stderr)
        require(r.returncode!=42,'real candidate: stop test and independently verify')
        require(r.returncode==0,r.stderr+' '+r.stdout)
        answer=json.loads((work/'launched/status.json').read_text())
        require(answer['status']=='COMPLETE_AUXILIARY_SUBGROUP_DOMAIN' and answer['automatic_rank_one_caps']=={'P':5,'Q':3},'relocated body profile')
        require(answer['engine_result']['common_boundary_pairs']==16 and answer['campaign_interval_credit'] is False,'unexpected result/scope')
        record('actual_relocated_stdlib_only_default_profile',boundary_pairs=16)
        # In-place output reuse is refused, preserving the completed tree.
        rerun=subprocess.run(command,capture_output=True,text=True,timeout=20)
        require(rerun.returncode==3 and json.loads((work/'launched/status.json').read_text())==answer,'existing output overwritten')
        record('existing_output_preserved')
        # Real negative record through the public recovery adapter: disagreement,
        # never a fake successful cuboid certificate.
        pending=work/'negative_record.jsonl';pending.write_text(json.dumps(fixture)+'\n')
        r=subprocess.run([sys.executable,str(HERE/'launch.py'),'verify-existing','--candidate-file',str(pending),
                          '--output-dir',str(work/'recovered_negative'),'--verifier',str(exe),'--verifier-sha256',pin],capture_output=True,text=True,timeout=30)
        require(r.returncode==44,'recovery negative did not signal disagreement')
        require(json.loads((work/'recovered_negative/status.json').read_text())['status']=='CANDIDATE_DISAGREEMENT_STOPPED','recovery status')
        record('public_existing_candidate_negative_control')
        result.update(status='PASS',verifier_sha256=pin,sources={p.name:sha(p) for p in HERE.glob('*.py')},artifact_directory=str(work))
        print(json.dumps(result,indent=2))
    except Exception as exc:
        result.update(status='FAIL',error=type(exc).__name__+': '+str(exc));raise
    finally:(work/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    sys.set_int_max_str_digits(0);main()
