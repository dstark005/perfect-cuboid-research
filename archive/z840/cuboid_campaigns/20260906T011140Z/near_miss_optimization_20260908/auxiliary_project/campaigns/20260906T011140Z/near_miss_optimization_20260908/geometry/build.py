#!/usr/bin/env python3
"""Build isolated CPU geometry binaries inside the prescribed resource scope."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]


def legacy_affine_source():
    """Keep the existing native CPU arithmetic/refinement loop byte-for-byte.

    Remove only the CUDA kernels, GPU dispatch, and separate box-test CLI.
    This comparator requires no CUDA runtime and cannot execute GPU work.
    """
    original=(ROOT/'code/gpu_lattice_port.cu').read_text()
    def section(first,last):
        if original.count(first)!=1 or original.count(last)!=1:raise RuntimeError('legacy extraction anchor changed')
        return original.split(first,1)[1].split(last,1)[0]
    helpers='struct Bits'+section('struct Bits','struct Box')
    extend='HD State extend'+section('HD State extend','__global__ void refine_gpu')
    support='static bool less_state'+section('static bool less_state','int main(int argc,char**argv)')
    parse=' int ns,cap;S bound;'+section(' int ns,cap;S bound;',' std::vector<State> states{{0,0,{0,0}}};')
    cpu='double start=seconds();for'+section(' if(!gpu){double start=seconds();for',' }else{\n  State*a,*b;Step*dsteps;')
    tail=' if(!same(states,expected.back()))'+original.split(' if(!same(states,expected.back()))',1)[1]
    return ('// CPU-only extraction; upstream SHA256 '+hashlib.sha256(original.encode()).hexdigest()+'\n'
            '#include <algorithm>\n#include <chrono>\n#include <cstdint>\n#include <iostream>\n#include <stdexcept>\n#include <string>\n#include <vector>\n'
            'using U=uint64_t;using I=__int128_t;using S=int64_t;\n#define HD\n'+helpers+extend+support+
            'int main(int argc,char**argv){bool gpu=false,audit=argc==3;(void)argv;\n'+parse+
            'std::vector<State> states{{0,0,{0,0}}};std::vector<int> counts;double elapsed=0,alloc=0,kerneltime=0;\n'+cpu+tail)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--sanitize',action='store_true');args=parser.parse_args()
    legacy=HERE/'legacy_row_wheel.cpp'
    expected=(ROOT/'code/radical_lattice_native.cpp').read_bytes()
    if legacy.exists() and legacy.read_bytes()!=expected:raise RuntimeError('legacy source changed; review required')
    if not legacy.exists():legacy.write_bytes(expected)
    affine=HERE/'legacy_affine_cpu.cpp';text=legacy_affine_source()
    if affine.exists() and affine.read_text()!=text:raise RuntimeError('legacy affine extraction changed; review required')
    if not affine.exists():affine.write_text(text)
    flags=['-std=c++17','-O2' if args.sanitize else '-O3','-Wall','-Wextra']
    if args.sanitize:flags+=['-g','-fsanitize=undefined,address','-fno-omit-frame-pointer']
    rows=[]
    for name in ('native_geometry','legacy_row_wheel','legacy_affine_cpu'):
        if args.sanitize and name!='native_geometry':continue
        source=HERE/(name+'.cpp');binary=HERE/(name+('_sanitized' if args.sanitize else ''))
        temporary=binary.with_suffix('.building')
        command=['g++',*flags,str(source),'-o',str(temporary)]
        scoped=['flock','-s','/tmp/cuboid-nearmiss-impl-20260908-cpu.lock',str(ROOT/'code/kroute/capped.sh'),'1','nice','-n','19','taskset','-c','0',*command]
        log=HERE/(binary.name+'_compile.log')
        with log.open('w') as out:subprocess.run(scoped,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=1800)
        os.replace(temporary,binary)
        rows.append({'source':source.name,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
                     'binary':binary.name,'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'command':command})
    doc={'status':'COMPILED','cpu_only':True,'compiler':subprocess.check_output(['g++','--version'],text=True).splitlines()[0],
         'builds':rows,'geometry_tables_sha256':hashlib.sha256((HERE/'geometry_tables.py').read_bytes()).hexdigest(),
         'prime_power_lift_sha256':hashlib.sha256((HERE/'prime_power_lift.py').read_bytes()).hexdigest()}
    target=HERE/('build_sanitized.json' if args.sanitize else 'build_manifest.json')
    target.write_text(json.dumps(doc,indent=2)+'\n');print(json.dumps(doc))


if __name__=='__main__':main()
