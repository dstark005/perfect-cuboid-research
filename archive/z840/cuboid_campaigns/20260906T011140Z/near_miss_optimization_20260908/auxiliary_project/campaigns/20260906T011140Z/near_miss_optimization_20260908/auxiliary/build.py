#!/usr/bin/env python3
"""Freeze and compile an isolated CPU-only auxiliary build. Never runs a GPU."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,time
HERE=pathlib.Path(__file__).resolve().parent
FILES=['six_length.hpp','auxiliary_check.cpp','auxiliary_c.cpp']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--name',required=True)
    ap.add_argument('--architecture',choices=['generic','tigerlake','broadwell'],default='generic')
    ap.add_argument('--sanitize',action='store_true');a=ap.parse_args()
    if os.sched_getaffinity(0)!={0}:raise RuntimeError('compile on CPU0 under the shared lock and1GiB cap')
    if not a.name.replace('_','').isalnum():raise ValueError('simple build name required')
    out=HERE/'builds'/a.name;out.mkdir(parents=True,exist_ok=False);source=out/'source';source.mkdir()
    for n in FILES:shutil.copy2(HERE/n,source/n)
    pins={n:sha(source/n) for n in FILES};bundle=hashlib.sha256(json.dumps(pins,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    flags=['-std=c++17','-O3','-Wall','-Wextra','-pthread']
    if a.architecture!='generic':flags+=['-march='+a.architecture]
    if a.sanitize:flags+=['-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer']
    manifest=dict(status='INCOMPLETE',architecture=a.architecture,sanitized=a.sanitize,source_sha256=pins,
                  bundle_sha256=bundle,builds=[],compiler=subprocess.check_output(['g++','--version'],text=True).splitlines()[0])
    for n,extra,target in [('auxiliary_check.cpp',[],out/'auxiliary_check'),('auxiliary_c.cpp',['-fPIC','-shared'],out/'libcuboid_auxiliary.so')]:
        argv=['g++',*flags,*extra,'-DAUXILIARY_SOURCE_SHA256="'+bundle+'"',str(source/n),'-lgmpxx','-lgmp','-o',str(target)]
        started=time.monotonic()
        with (out/(target.name+'.compile.log')).open('x') as log:
            rc=subprocess.run(argv,stdout=log,stderr=subprocess.STDOUT,timeout=120).returncode
        row=dict(binary=str(target),compile_argv=argv,returncode=rc,seconds=time.monotonic()-started)
        if rc==0:row['binary_sha256']=sha(target)
        manifest['builds'].append(row)
        if rc:break
    if all(r['returncode']==0 for r in manifest['builds']) and len(manifest['builds'])==2:manifest['status']='COMPILED'
    (out/'build_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(status=manifest['status'],manifest=str(out/'build_manifest.json'),bundle=bundle)))
    if manifest['status']!='COMPILED':raise SystemExit(1)
if __name__=='__main__':main()
