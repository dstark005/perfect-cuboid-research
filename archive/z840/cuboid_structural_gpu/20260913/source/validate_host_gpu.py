#!/usr/bin/env python3
"""One approved GPU's frozen host-port controls. No services or campaign work.

Writes only beneath the supplied new fleet base. Any terminated subprocess
group was created by this validator. All runs have zero search coverage credit.
"""
from pathlib import Path
import argparse
import ctypes as C
import hashlib
import json
import os
import re
import signal
import socket
import subprocess
import sys
import time

KEYS=('complete','coverage_type','domain','divisors','alpha_bounds','counts','audit','hits')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def normal(row):return {key:row[key] for key in KEYS}
def save(path,value):
    with path.open('x') as stream:
        json.dump(value,stream,sort_keys=True,indent=2)
        stream.write('\n');stream.flush();os.fsync(stream.fileno())


def observed_device(expected):
    path='/usr/lib/wsl/lib/libcuda.so.1' if Path('/usr/lib/wsl/lib/libcuda.so.1').exists() else 'libcuda.so.1'
    driver=C.CDLL(path)
    driver.cuInit.argtypes=[C.c_uint]
    driver.cuDeviceGetCount.argtypes=[C.POINTER(C.c_int)]
    driver.cuDeviceGet.argtypes=[C.POINTER(C.c_int),C.c_int]
    driver.cuDeviceComputeCapability.argtypes=[C.POINTER(C.c_int),C.POINTER(C.c_int),C.c_int]
    driver.cuDriverGetVersion.argtypes=[C.POINTER(C.c_int)]
    class Uuid(C.Structure):_fields_=[('bytes',C.c_ubyte*16)]
    uuid_fn=getattr(driver,'cuDeviceGetUuid_v2',driver.cuDeviceGetUuid)
    uuid_fn.argtypes=[C.POINTER(Uuid),C.c_int]
    assert driver.cuInit(0)==0,'CUDA driver initialization failed'
    count=C.c_int();assert driver.cuDeviceGetCount(C.byref(count))==0
    assert count.value==1,('UUID mask did not expose exactly one GPU',count.value)
    device=C.c_int();assert driver.cuDeviceGet(C.byref(device),0)==0
    value=Uuid();assert uuid_fn(C.byref(value),device)==0
    h=bytes(value.bytes).hex()
    actual='GPU-'+h[:8]+'-'+h[8:12]+'-'+h[12:16]+'-'+h[16:20]+'-'+h[20:]
    assert actual==expected,('actual CUDA UUID mismatch',actual,expected)
    major=C.c_int();minor=C.c_int();version=C.c_int()
    assert driver.cuDeviceComputeCapability(C.byref(major),C.byref(minor),device)==0
    assert driver.cuDriverGetVersion(C.byref(version))==0
    return dict(uuid=actual,visible_count=count.value,compute_capability=[major.value,minor.value],
                cuda_driver_version=version.value,driver_library=path)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path,required=True)
    parser.add_argument('--gpu-uuid',required=True)
    parser.add_argument('--label',required=True)
    parser.add_argument('--native-check',action='store_true')
    args=parser.parse_args()
    assert re.fullmatch(r'GPU-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',args.gpu_uuid)
    assert re.fullmatch(r'[a-z0-9_]+',args.label)
    base=args.base.resolve()
    assert str(base) in ('/home/researcher/cuboid_structural_gpu/20260913','/home/researcher/cuboid_structural_gpu/20260913')
    output=base/'validation'/args.label;output.mkdir(exist_ok=False)
    (output/'cuda_cache').mkdir();(output/'tmp').mkdir()
    os.environ['CUDA_VISIBLE_DEVICES']=args.gpu_uuid
    os.environ['LD_LIBRARY_PATH']=str(base/'lib')+':/usr/lib/wsl/lib'
    os.environ['CUDA_CACHE_PATH']=str(output/'cuda_cache')
    os.environ['TMPDIR']=str(output/'tmp')
    os.environ['PYTHONDONTWRITEBYTECODE']='1'
    pins=json.loads((base/'plans/provision_pins.json').read_text())
    controls=json.loads((base/'plans/validation_controls.json').read_text())
    started=time.perf_counter()
    result=dict(status='RUNNING',host=socket.gethostname(),gpu_uuid=args.gpu_uuid,
                label=args.label,base=str(base),expected_hashes=pins,
                pilot_coverage_credit=0,host_search_threads=2,
                no_driver_or_service_changes=True)
    candidate_path=output/'VERIFIED_CANDIDATES.jsonl'

    def execute(label,command,limit=90):
        stdout=output/(label+'.stdout');stderr=output/(label+'.stderr')
        begin=time.perf_counter();timed_out=False
        with stdout.open('x') as outstream,stderr.open('x') as errstream:
            child=subprocess.Popen(command,stdout=outstream,stderr=errstream,env=os.environ.copy(),
                                   start_new_session=True)
            try:child.wait(timeout=limit)
            except subprocess.TimeoutExpired:
                timed_out=True;os.killpg(child.pid,signal.SIGTERM)
                try:child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid,signal.SIGKILL);child.wait()
            outstream.flush();errstream.flush();os.fsync(outstream.fileno());os.fsync(errstream.fileno())
        outtext=stdout.read_text();errtext=stderr.read_text()
        record=dict(command=list(map(str,command)),returncode=child.returncode,timed_out=timed_out,
                    elapsed_seconds=time.perf_counter()-begin,
                    stdout_path=str(stdout),stderr_path=str(stderr),stdout_sha256=sha(stdout),stderr_sha256=sha(stderr))
        save(output/(label+'.process.json'),record)
        if child.returncode==42 or 'VERIFIED_CANDIDATE' in outtext+errtext:
            save(output/'CANDIDATE_PROCESS_RECORD.json',record)
            raise RuntimeError('VERIFIED CANDIDATE indication preserved; stop all further validation')
        assert child.returncode==0 and not timed_out and not errtext,(label,record,errtext[-2000:])
        return outtext,record

    try:
        assert all(sha(base/path)==value for path,value in pins.items()),'staged file hash mismatch'
        result['observed_cuda_device']=observed_device(args.gpu_uuid)
        nvidia='/usr/lib/wsl/lib/nvidia-smi' if Path('/usr/lib/wsl/lib/nvidia-smi').exists() else 'nvidia-smi'
        text,record=execute('gpu_identity',[nvidia,'-i',args.gpu_uuid,'--query-gpu=uuid,name,driver_version,memory.total',
                            '--format=csv,noheader,nounits'])
        assert text.strip().startswith(args.gpu_uuid+',')
        result['nvidia_smi_identity']=text.strip()
        oracle,record=execute('kernel_oracle',[sys.executable,'-B',str(base/'source/test_gpu_pair_oracle.py'),
            '--run-gpu','--library',str(base/'lib/libgpu_pair_fleet.so'),'--device','0'])
        oracle=json.loads(oracle)
        assert oracle['cases']==92 and oracle['gpu']['status']=='GPU_ARRAY_AND_COUNTERS_PASS'
        assert oracle['nonempty_output_cases']==85 and oracle['total_expected_triples']==7090
        assert oracle['gpu']['invalid_input_controls']==4 and oracle['gpu']['overflow_controls']==3
        result['kernel_oracle']=dict(status=oracle['gpu']['status'],cases=92,nonempty=85,triples=7090,
                                    process=record)
        cpus=sorted(os.sched_getaffinity(0));preferred=[c for c in (0,2) if c in cpus]
        selected=preferred if len(preferred)==2 else cpus[:2]
        assert selected
        result['cpu_affinity']=selected
        if args.native_check:
            native_rows=[]
            for index,job in enumerate(controls['jobs']):
                command=['taskset','-c',str(selected[0]),str(base/'bin/balanced_native_t1'),
                         '--factors',','.join(f'{p}:{e}' for p,e in job['factors']),
                         '--lo',str(job['lo']),'--hi',str(job['hi']),'--audit',
                         '--candidate-log',str(candidate_path)]
                if job.get('canonical'):command.append('--canonical')
                text,_=execute(f'native_{index:02}',command)
                native_rows.append(normal(json.loads(text)))
            assert native_rows==controls['expected'],'host native reference mismatch'
            result['native_reference_replay']=dict(status='EXACT_MATCH',jobs=len(native_rows))
        command=['taskset','-c',','.join(map(str,selected)),str(base/'bin/balanced_gpu_parallel'),
                 '--threads','2','--gpu','--audit','--batch-file',str(base/'plans/validation23.batch'),
                 '--candidate-log',str(candidate_path)]
        text,record=execute('full_search_audit',command)
        rows=[json.loads(line) for line in text.splitlines()]
        assert len(rows)==23 and [normal(row) for row in rows]==controls['expected'], 'GPU full-audit reference mismatch'
        assert not candidate_path.exists(),'unexpected candidate file'
        result['full_search_audit']=dict(status='EXACT_FULL_ARRAY_AND_COUNTER_MATCH',jobs=len(rows),
            process=record,nonempty_audit_totals={key:sum(len(row['audit'][key]) for row in rows)
                                                for key in rows[0]['audit']},
            max_squared_label_bits=max((math_product(j['factors'])**4).bit_length() for j in controls['jobs']
                                       if j.get('check_width',True)))
        result['status']='PASS'
    except BaseException as error:
        result['status']='FAILED';result['error']=repr(error)
    result['elapsed_seconds']=time.perf_counter()-started
    result['observed_staged_hashes']={path:sha(base/path) for path in pins if (base/path).is_file()}
    save(output/'SUMMARY.json',result)
    print(json.dumps(result,sort_keys=True),flush=True)
    return 0 if result['status']=='PASS' else 2


def math_product(factors):
    value=1
    for p,e in factors:value*=p**e
    return value


if __name__=='__main__':raise SystemExit(main())
