#!/usr/bin/env python3
"""Installed runtime smoke: only three known near cuboids; no GPU/services."""
import ctypes,hashlib,json,os,pathlib,subprocess,tempfile
HERE=pathlib.Path(__file__).resolve().parent
build=HERE/'builds/generic_v2';manifest=json.loads((build/'build_manifest.json').read_text())
for row in manifest['builds']:
    path=build/pathlib.Path(row['binary']).name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row['binary_sha256']
exe=build/'auxiliary_check'
folder=pathlib.Path(tempfile.mkdtemp(prefix='TEST_ONLY_AUX_SMOKE_',dir=HERE))
sequence=0
def call(args):
    global sequence
    p=subprocess.run([str(exe),*args],capture_output=True,text=True,timeout=30,cwd=folder)
    with (folder/('run'+str(sequence)+'.json')).open('x') as out:
        json.dump(dict(args=args,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr),out)
        out.flush();os.fsync(out.fileno())
    sequence+=1
    if p.returncode==42:raise RuntimeError('unexpected verified witness preserved; independently verify now')
    assert p.returncode==0,(p.stdout,p.stderr)
    return [json.loads(s) for s in p.stdout.splitlines()]
assert call(['--selftest'])[0]['status']=='PASS'
for mode in ('direct','gcd','p2','combined'):
    records=call(['--input',str(HERE/'smoke.six'),'--mode',mode,'--records','1','--candidate-log',str(folder/'unused.jsonl')])
    assert records[-1]['status']=='complete' and records[-1]['checked']==3
    assert [r['id'] for r in records[:-1]]==['body','face','edge']
    assert all(r['status']=='rejected' for r in records[:-1])
assert not (folder/'unused.jsonl').exists()
module=ctypes.CDLL(str(build/'libcuboid_auxiliary.so'));f=module.cuboid_aux_screen
f.argtypes=[ctypes.c_int,ctypes.POINTER(ctypes.c_char_p),ctypes.c_uint,ctypes.c_uint,ctypes.c_size_t];f.restype=ctypes.c_int
values=(ctypes.c_char_p*6)(b'44',b'117',b'240',b'125',b'244',b'267')
assert f(0,values,0,0,65536)==0
assert f(0,values,1,131,65536)==1
print(json.dumps(dict(status='PASS',native_modes=4,real_near_cuboids=3,C_ABI=True,default_strip=False,default_prime_bound=0,GPU_used=False,artifacts=str(folder))))
