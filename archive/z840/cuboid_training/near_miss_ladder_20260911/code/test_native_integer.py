#!/usr/bin/env python3
"""Independent arbitrary-integer oracle controls; these are NOT cuboid inputs.

Default execution is CPU-only. --gpu requires the root's explicit reservation.
Synthetic zero arrays only test index preservation and never create alerts.
"""
import argparse
from bisect import bisect_left
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import time

BASE=Path(__file__).resolve().parents[1]


def encode_inputs(cases):
    data=bytearray(b'NM544V1\0'+struct.pack('<I',len(cases)))
    for values in cases:
        data+=struct.pack('<I',len(values))
        for value in values:data+=value.to_bytes(68,'little')
    return bytes(data)


def oracle(values):
    n=len(values);count=hits=zeros=0;best=[None]*3;top=[];zero=None
    for i in range(n):
        for j in range(i+1,n):
            N=values[i]+values[j];at=bisect_left(values,N);down=at-1;up=at
            while down>=0 and down in (i,j):down-=1
            while up<n and up in (i,j):up+=1
            for k in [v for v in (down,up) if 0<=v<n]:
                count+=1;T=values[k];d=abs(N-T);L=max(N.bit_length(),T.bit_length());M=L-(N^T).bit_length()
                r=(i,j,k);relative=Fraction(d,T);prefix=-Fraction(M,L)
                keys=((d,relative,prefix,*r),(relative,d,prefix,*r),(prefix,relative,d,*r))
                for metric,key in enumerate(keys):
                    if best[metric] is None or key<best[metric][0]:best[metric]=(key,r)
                if 100*M>60*L:hits+=1;top.append((keys[2],r))
                if d==0:
                    zeros+=1
                    if zero is None or r<zero:zero=r
    return dict(n=n,pairs_processed=n*(n-1)//2,target_comparisons=count,threshold_comparisons=hits,
                zero_comparisons=zeros,best_absolute=list(best[0][1]) if best[0] else None,
                best_relative=list(best[1][1]) if best[1] else None,best_msb=list(best[2][1]) if best[2] else None,
                top=[list(r) for _,r in sorted(top)[:3]],zero=list(zero) if zero else None)


def controls():
    rng=random.Random(0x544108813620260911)
    cases=[[],[1],[1,2],[1,2,3],[9,16,25],[1,2,4,8,16,32],[2,5,7,12,19]]
    Q=1<<538
    cases.extend([[1,2,Q-2,Q-1],sorted({Q-d for d in (1,2,3,5,7,17,255,257)})])
    for bits in (31,32,33,63,64,65,95,96,97,127,128,129,159,160,161,180,181,190,191,192,193,194,195,201,207,208,209,219,220,221,222,223,224,225,255,256,257,283,284,285,286,287,288,289,319,320,321,351,352,353,383,384,385,415,416,417,418,419,447,448,449,479,480,481,511,512,513,535,536,537):
        a=(1<<bits)-1;b=(1<<(bits-1))+3
        cases.append(sorted({a,b,a+b-1,a+b,a+b+1,a+b+2,1,2,3}))
        cases.append(sorted({(1<<bits)+delta for delta in (-7,-3,-1,0,1,2,5,9)}))
    for _ in range(360):
        n=rng.randrange(1,27);bits=rng.choice([16,32,64,96,128,160,181,182,191,192,193,194,207,208,209,220,221,222,223,224,225,254,255,256,257,284,285,286,287,288,289,318,319,320,321,350,351,352,353,382,383,384,385,414,415,416,417,418,419,446,447,448,449,478,479,480,481,510,511,512,513,534,535,536,537,538])
        cases.append(sorted(rng.sample(range(1,1<<bits),n)) if bits<=32 else sorted({rng.randrange(1,1<<bits) for _ in range(n)}))
    for _ in range(40):
        a=rng.randrange(1<<532,1<<537);b=rng.randrange(1<<529,1<<535);center=a+b
        cases.append(sorted({a,b,*[center+d for d in (-3,-2,-1,0,1,2,3)],a//3,b//7}))
    cases.append(sorted({rng.randrange(1,1<<538) for _ in range(257)}))
    return cases


def width_diagnostics(cases):
    result=dict(max_square_bits=0,max_pair_norm_bits=0,max_crossproduct_bits=0,
                legacy896_order_counterexample=None)
    mask=(1<<896)-1
    for case_index,values in enumerate(cases):
        result['max_square_bits']=max(result['max_square_bits'],max((v.bit_length() for v in values),default=0))
        if len(values)<2:continue
        result['max_pair_norm_bits']=max(result['max_pair_norm_bits'],(values[-1]+values[-2]).bit_length())
        candidates=[];maxD=maxT=0
        for i in range(len(values)):
            for j in range(i+1,len(values)):
                N=values[i]+values[j];at=bisect_left(values,N);down=at-1;up=at
                while down>=0 and down in (i,j):down-=1
                while up<len(values) and up in (i,j):up+=1
                for k in (down,up):
                    if not 0<=k<len(values):continue
                    D,T=abs(N-values[k]),values[k];maxD=max(maxD,D);maxT=max(maxT,T)
                    if len(values)<=30 and result['legacy896_order_counterexample'] is None:
                        for oldD,oldT,oldrec in candidates:
                            left,right=D*oldT,oldD*T
                            exact=(left>right)-(left<right)
                            truncated=((left&mask)>(right&mask))-((left&mask)<(right&mask))
                            if exact!=truncated:
                                result['legacy896_order_counterexample']=dict(case_index=case_index,
                                    comparison_a=[i,j,k],comparison_b=oldrec,
                                    left_product=str(left),right_product=str(right),
                                    exact_order=exact,truncated896_order=truncated)
                                break
                        candidates.append((D,T,[i,j,k]))
        result['max_crossproduct_bits']=max(result['max_crossproduct_bits'],(maxD*maxT).bit_length())
    assert result['max_square_bits']==538 and result['max_pair_norm_bits']==539
    assert result['max_crossproduct_bits']==1077 and result['legacy896_order_counterexample'] is not None
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,default=BASE/'bin/exact_nearmiss_sm86')
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--cpu-threads',type=int,default=1);p.add_argument('--gpu',action='store_true')
    args=p.parse_args();args.output_dir.mkdir(parents=True,exist_ok=False)
    cases=controls();input_path=args.output_dir/'SYNTHETIC_INTEGER_ARRAYS.bin';input_path.write_bytes(encode_inputs(cases))
    (args.output_dir/'SYNTHETIC_SCOPE.json').write_text(json.dumps(dict(scope='Arbitrary scaled integer arrays; not validated Sx, not cuboid candidates. Zero cases test arithmetic and warning durability only.',arrays=[[str(v) for v in values] for values in cases])))
    widths=width_diagnostics(cases)
    expected=[oracle(values) for values in cases];output=args.output_dir/'native.json'
    mode=[] if args.gpu else ['--cpu-reference','--cpu-threads',str(args.cpu_threads)]
    command=[str(args.binary.resolve()),'--input',str(input_path.resolve()),'--output',str(output.resolve()),*mode]
    t0=time.monotonic();proc=subprocess.run(command,capture_output=True,text=True)
    (args.output_dir/'native.stdout.log').write_text(proc.stdout);(args.output_dir/'native.stderr.log').write_text(proc.stderr)
    if proc.returncode:raise RuntimeError('native failed: '+proc.stderr[-2000:])
    got=json.loads(output.read_text())
    if got['inputs']!=expected:
        mismatches=[dict(index=i,expected=a,observed=b) for i,(a,b) in enumerate(zip(expected,got['inputs'])) if a!=b]
        (args.output_dir/'MISMATCH.json').write_text(json.dumps(mismatches,indent=2))
        raise AssertionError('exact native/oracle mismatch')
    # Error controls deliberately remain CPU-only even when comparing CUDA.
    rejected=0
    for index,values in enumerate(([0,1],[1,1],[1,1<<538])):
        path=args.output_dir/f'invalid_{index}.bin';path.write_bytes(encode_inputs([values]))
        r=subprocess.run([str(args.binary.resolve()),'--input',str(path),'--output',str(args.output_dir/f'invalid_{index}.json'),'--cpu-reference'],capture_output=True,text=True)
        assert r.returncode!=0,rejected
        rejected+=1
    large=args.output_dir/'oversize_header.bin';large.write_bytes(b'NM544V1\0'+struct.pack('<II',1,160000))
    r=subprocess.run([str(args.binary.resolve()),'--input',str(large),'--output',str(args.output_dir/'oversize.json'),'--cpu-reference','--max-work-bytes','1'],capture_output=True,text=True)
    assert r.returncode!=0 and 'max-work-bytes' in r.stderr
    legacy=args.output_dir/'legacy192_header.bin';legacy.write_bytes(b'NM192V1\0'+struct.pack('<I',1))
    r=subprocess.run([str(args.binary.resolve()),'--input',str(legacy),'--output',str(args.output_dir/'legacy192.json'),'--cpu-reference'],capture_output=True,text=True)
    assert r.returncode!=0 and 'magic mismatch' in r.stderr
    previous=args.output_dir/'legacy224_header.bin';previous.write_bytes(b'NM224V1\0'+struct.pack('<I',1))
    r=subprocess.run([str(args.binary.resolve()),'--input',str(previous),'--output',str(args.output_dir/'legacy224.json'),'--cpu-reference'],capture_output=True,text=True)
    assert r.returncode!=0 and 'magic mismatch' in r.stderr
    invalid_counts=0
    for count,n,expected_error in ((1000001,None,'input batch count'),(1,1000001,'partner count'),(1,1000000,'truncated binary input')):
        path=args.output_dir/f'invalid_count_{invalid_counts}.bin'
        path.write_bytes(b'NM544V1\0'+struct.pack('<I',count)+(struct.pack('<I',n) if n is not None else b''))
        r=subprocess.run([str(args.binary.resolve()),'--input',str(path),'--output',str(args.output_dir/f'invalid_count_{invalid_counts}.json'),'--cpu-reference'],capture_output=True,text=True)
        assert r.returncode!=0 and expected_error in r.stderr,r.stderr
        invalid_counts+=1
    previous_v2=args.output_dir/'legacy224v2_header.bin';previous_v2.write_bytes(b'NM224V2\0'+struct.pack('<I',1))
    r=subprocess.run([str(args.binary.resolve()),'--input',str(previous_v2),'--output',str(args.output_dir/'legacy224v2.json'),'--cpu-reference'],capture_output=True,text=True)
    assert r.returncode!=0 and 'magic mismatch' in r.stderr
    previous_v3=args.output_dir/'legacy224v3_header.bin';previous_v3.write_bytes(b'NM224V3\0'+struct.pack('<I',1))
    r=subprocess.run([str(args.binary.resolve()),'--input',str(previous_v3),'--output',str(args.output_dir/'legacy224v3.json'),'--cpu-reference'],capture_output=True,text=True)
    assert r.returncode!=0 and 'magic mismatch' in r.stderr
    previous_288=args.output_dir/'legacy288v1_header.bin';previous_288.write_bytes(b'NM288V1\0'+struct.pack('<I',1))
    r=subprocess.run([str(args.binary.resolve()),'--input',str(previous_288),'--output',str(args.output_dir/'legacy288v1.json'),'--cpu-reference'],capture_output=True,text=True)
    assert r.returncode!=0 and 'magic mismatch' in r.stderr
    previous_448=args.output_dir/'legacy448v1_header.bin';previous_448.write_bytes(b'NM448V1\0'+struct.pack('<I',1))
    r=subprocess.run([str(args.binary.resolve()),'--input',str(previous_448),'--output',str(args.output_dir/'legacy448v1.json'),'--cpu-reference'],capture_output=True,text=True)
    assert r.returncode!=0 and 'magic mismatch' in r.stderr
    zero=args.output_dir/'ZERO_SYNTHETIC.bin';zero.write_bytes(encode_inputs([[1,2,3]]))
    r=subprocess.run([str(args.binary.resolve()),'--input',str(zero),'--output',str(args.output_dir/'missing_directory/result.json'),'--cpu-reference'],capture_output=True,text=True)
    assert r.returncode!=0 and 'UNVERIFIED_ZERO_INPUT' in r.stderr
    (args.output_dir/'zero_before_output_failure.stderr.log').write_text(r.stderr)
    report=dict(status='PASS',scope='Synthetic arbitrary-integer exactness and failure controls only',mode='gpu' if args.gpu else 'cpu',cpu_threads=args.cpu_threads,
        cases=len(cases),pairs=sum(r['pairs_processed'] for r in expected),target_comparisons=sum(r['target_comparisons'] for r in expected),
        synthetic_zero_inputs=sum(r['zero'] is not None for r in expected),invalid_domain_rejections=rejected,memory_preflight=True,zero_warning_before_output_failure=True,
        interface='NM544V1',old192bit_interface_rejected=True,old224V1_interface_rejected=True,old224V2_interface_rejected=True,old224V3_interface_rejected=True,old288V1_interface_rejected=True,old448V1_interface_rejected=True,
        invalid_counter_or_launch_rejections=invalid_counts,width_diagnostics=widths,
        binary_sha256=hashlib.sha256(args.binary.read_bytes()).hexdigest(),input_sha256=hashlib.sha256(input_path.read_bytes()).hexdigest(),
        wall_seconds=time.monotonic()-t0,native_timings_ms=got['timings_ms'])
    (args.output_dir/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)


if __name__=='__main__':main()
