#!/usr/bin/env python3
"""Independent exact A-pair GPU oracle and bounded, nonempty fixtures.

Default: CPU-only oracle cross-checks. GPU use requires BOTH --run-gpu and
--library explicitly; never invoked implicitly. No search coverage is earned.
"""
import argparse
from bisect import bisect_left, bisect_right
import ctypes as C
from itertools import combinations
import json
import math
from pathlib import Path
import random
import time

MASK64 = (1 << 64)-1
LIMIT = 1 << 254


class GpTriple(C.Structure):
    _fields_ = [('i',C.c_uint32),('j',C.c_uint32),('k',C.c_uint32)]


class GpStats(C.Structure):
    _fields_ = [('pair_slots',C.c_uint64),('compatible_pairs',C.c_uint64),
                ('interval_targets',C.c_uint64),('output_count',C.c_uint64),
                ('overflow',C.c_uint32),('reserved',C.c_uint32),
                ('host_validation_ms',C.c_double),('h2d_ms',C.c_double),
                ('kernel_ms',C.c_double),('d2h_ms',C.c_double),
                ('host_sort_ms',C.c_double),('total_ms',C.c_double)]


def validate_case(case):
    values, masks = case['squares'], case['masks']
    assert len(values) == len(masks)
    assert all(isinstance(x,int) and 0 <= x < LIMIT for x in values)
    assert all(a < b for a,b in zip(values,values[1:]))
    assert all(isinstance(x,int) and 0 <= x <= MASK64 for x in masks)
    assert -256 <= case['amin'] <= 256 and -256 <= case['amax'] <= 256


def oracle(case):
    """Cubic direct oracle: tests every k, uses no limb or binary-search code."""
    validate_case(case)
    values, masks = case['squares'], case['masks']
    compatible = interval_targets = 0
    triples = []
    for i,j in combinations(range(len(values)),2):
        if masks[i] & masks[j]:
            continue
        compatible += 1
        for k in range(len(values)):
            alpha = values[i]+values[j]-values[k]
            if case['amin'] <= alpha <= case['amax']:
                interval_targets += 1
                if k not in (i,j) and not (masks[k] & (masks[i] | masks[j])):
                    triples.append((i,j,k))
    return {'pair_slots':len(values)*(len(values)-1)//2,
            'compatible_pairs':compatible,'interval_targets':interval_targets,
            'output_count':len(triples),'triples':triples}


def indexed_oracle(case):
    """Separate Python integer/bisect oracle mirroring the mathematical join."""
    validate_case(case)
    values, masks = case['squares'], case['masks']
    compatible = interval_targets = 0
    triples = []
    for i in range(len(values)):
        for j in range(i+1,len(values)):
            if masks[i] & masks[j]:
                continue
            compatible += 1
            total = values[i]+values[j]
            left = bisect_left(values,total-case['amax'])
            right = bisect_right(values,total-case['amin'])
            interval_targets += max(0,right-left)
            for k in range(left,right):
                if k != i and k != j and not (masks[k] & (masks[i] | masks[j])):
                    triples.append((i,j,k))
    return {'pair_slots':len(values)*(len(values)-1)//2,
            'compatible_pairs':compatible,'interval_targets':interval_targets,
            'output_count':len(triples),'triples':triples}


def limbs(values):
    """Four little-endian64-bit limbs, checked by a separate integer rebuild."""
    words = [x >> (64*i) & MASK64 for x in values for i in range(4)]
    for n,x in enumerate(values):
        assert sum(words[4*n+i] << (64*i) for i in range(4)) == x
    return words


def fixture(name,values,amin=-23,amax=23,masks=None,kind='synthetic unsigned arithmetic'):
    values = sorted(set(values))
    return {'name':name,'squares':values,'masks':[0]*len(values) if masks is None else masks,
            'amin':amin,'amax':amax,'kind':kind}


def divisor_fixture(fs):
    rows = [(1,0)]
    m = math.prod(p**e for p,e in fs)
    for bit,(p,e) in enumerate(fs):
        rows = [(a*p**v, mask | ((1 << bit) if 0 < v < 2*e else 0))
                for a,mask in rows for v in range(2*e+1)]
    rows.sort()
    low = max(3,(m+1)//2,max((p+1 for p,e in fs if e==1),default=1))
    M, L2 = m*m, low*low
    amin = (2*M*L2-2*M*M)//(L2*L2)+1
    amax = (2*M*L2+M*M-1)//(L2*L2)
    return fixture('actual_divisors_'+str(m),[v*v for v,_ in rows],amin,amax,
                   [mask for _,mask in rows],'actual complete divisor-square/mask input')


def fixtures():
    cases = [fixture('empty',[]),fixture('singleton',[1]),
             fixture('nonempty_odd_squares',[x*x for x in range(1,34,2)],kind='positive odd squares'),
             fixture('negative_alpha',[9,25,49],-15,-15,kind='positive odd squares'),
             fixture('zero_alpha_empty_odd_squares',[1,9,25,49,81],0,0,kind='positive odd squares'),
             fixture('reversed_alpha',[1,9,25,49,81],1,-1,kind='positive odd squares'),
             fixture('entire_interval_below_zero',[1,9,25],256,256,kind='positive odd squares'),
             fixture('lower_endpoint_negative',[0,1,2,3,4,5],-2,256),
             fixture('dense_many_targets',range(24),-256,256),
             fixture('inclusive_single_alpha',[1,3,4,5,7],1,1),
             fixture('mask_rejection_and_target_count',[1,9,25,49,81,121,169],-23,23,
                     masks=[0,1,0,1,2,4,8],kind='positive odd squares'),
             fixture('all_pairs_mask_blocked',[1,9,25,49],-23,23,masks=[1,1,1,1],kind='positive odd squares'),
             fixture('high_mask_bits',[1,9,25,49,81,121,169],-23,23,
                     masks=[0,1<<63,1<<62,1<<63,0,1<<61,(1<<63)|(1<<62)],kind='positive odd squares')]
    for bit in [64,128,192,252]:
        B = 1 << bit
        values = [0,1,2,B-3,B-2,B-1,B,B+1,B+2,2*B-3,2*B-2,2*B-1,2*B,2*B+1]
        cases.append(fixture('carry_borrow_'+str(bit),values,-2,2))
        cases.append(fixture('subtract_borrow_'+str(bit),values,1,2))
    cases.append(fixture('near_u254_cap',[0,1,2,(1<<253)-1,1<<253,LIMIT-3,LIMIT-2,LIMIT-1],-256,256))
    # Identity a²+b²-c²=1 supplies a nonempty target at huge bit lengths.
    for bit in [17,33,49,64]:
        a = (1 << bit)-1
        b, c = (a*a-5)//4, (a*a+3)//4
        assert a*a+b*b-c*c == 1 and all(x % 2 for x in [a,b,c])
        case = fixture('large_odd_square_identity_'+str(bit),[x*x for x in [1,3,a,b,c]],
                       -23,23,kind='positive odd squares with forced alpha1 target')
        assert oracle(case)['output_count'] > 0
        cases.append(case)
    for fs in [[(3,1)],[(3,1),(5,1)],[(7,1),(11,1),(13,1)],
               [(3,2),(5,1),(7,1)],[(3,1),(5,1),(7,1),(11,1)],
               [(3,1),(5,1),(7,1),(11,1),(13,1)]]:
        cases.append(divisor_fixture(fs))
    rng = random.Random(20260913)
    for index in range(60):
        bit = [8,32,64,65,128,129,192,193,252,253][index%10]
        values = set(rng.getrandbits(bit) for _ in range(5+index%45))
        # Plant a real index-level target, with all three masks zero.
        a,b = sorted(rng.sample(range(1,500),2))
        alpha = rng.choice([-23,-15,-7,1,9,17])
        target = a+b-alpha
        if target in (a,b) or target < 0:
            target = a+b
            alpha = 0
        values.update([a,b,target])
        values = sorted(values)
        masks = [0 if x in (a,b,target) else rng.getrandbits(8) for x in values]
        cases.append(fixture('random_planted_'+str(index),values,alpha-3,alpha+3,masks))
    return cases


def cpu_self_test(cases):
    began = time.monotonic()
    expected = []
    for case in cases:
        exact = oracle(case)
        assert exact == indexed_oracle(case),case['name']
        assert len(exact['triples']) == len(set(exact['triples']))
        limbs(case['squares'])
        expected.append(exact)
    max_sum_bits = max((max((x+y).bit_length() for x,y in combinations(c['squares'],2))
                        for c in cases if len(c['squares'])>1),default=0)
    odd_case = next(c for c in cases if c['name']=='large_odd_square_identity_64')
    assert max((x+y).bit_length() for x,y in combinations(odd_case['squares'],2)) == 253
    assert any(e['interval_targets']>e['output_count'] for e in expected)
    return expected, {'status':'CPU_ORACLES_PASS','cases':len(cases),
                      'nonempty_output_cases':sum(bool(e['triples']) for e in expected),
                      'total_expected_triples':sum(e['output_count'] for e in expected),
                      'largest_label_count':max(len(c['squares']) for c in cases),
                      'largest_raw_pair_sum_bits':max_sum_bits,
                      'actual_odd_square_sum_253bits_verified':True,
                      'elapsed_seconds':time.monotonic()-began}


class Gpu:
    def __init__(self,path,max_n,max_output,device):
        self.lib = C.CDLL(str(Path(path).resolve()))
        l = self.lib
        l.gp_abi_version.restype = C.c_uint32
        l.gp_sizeof_triple.restype = l.gp_sizeof_stats.restype = C.c_size_t
        assert l.gp_abi_version()==1 and l.gp_sizeof_triple()==C.sizeof(GpTriple)
        assert l.gp_sizeof_stats()==C.sizeof(GpStats)
        l.gp_create.argtypes = [C.c_uint32,C.c_uint64,C.c_int,C.POINTER(C.c_void_p),C.POINTER(C.c_double),C.c_char_p,C.c_size_t]
        l.gp_run.argtypes = [C.c_void_p,C.POINTER(C.c_uint64),C.POINTER(C.c_uint64),C.c_uint32,
                            C.c_int64,C.c_int64,C.POINTER(GpTriple),C.c_uint64,C.POINTER(GpStats)]
        l.gp_last_error.argtypes = [C.c_void_p];l.gp_last_error.restype = C.c_char_p
        l.gp_destroy.argtypes = [C.c_void_p]
        self.handle = C.c_void_p()
        self.cold = C.c_double()
        error = C.create_string_buffer(4096)
        rc = l.gp_create(max_n,max_output,device,C.byref(self.handle),C.byref(self.cold),error,len(error))
        assert rc==0 and self.handle.value,(rc,error.value.decode())

    def run(self,case,capacity):
        values, masks = case['squares'],case['masks']
        words = limbs(values)
        packed = (C.c_uint64*len(words))(*words)
        packed_masks = (C.c_uint64*len(masks))(*masks)
        output = (GpTriple*capacity)() if capacity else None
        if output is not None:
            for t in output:t.i=t.j=t.k=0xDEADBEEF
        before = bytes(output) if output is not None else b''
        stats = GpStats()
        rc = self.lib.gp_run(self.handle,packed,packed_masks,len(values),case['amin'],case['amax'],output,capacity,C.byref(stats))
        if rc:
            assert (bytes(output) if output is not None else b'') == before,'non-success copied a partial tuple result'
        triples = [(output[i].i,output[i].j,output[i].k) for i in range(stats.output_count)] if rc==0 else None
        result = {key:int(getattr(stats,key)) for key in ['pair_slots','compatible_pairs','interval_targets','output_count','overflow']}
        result.update(returncode=rc,triples=triples,error=(self.lib.gp_last_error(self.handle) or b'').decode())
        return result

    def close(self):
        assert self.lib.gp_destroy(self.handle)==0


def gpu_tests(path,device,cases,expected):
    max_n = max(len(c['squares']) for c in cases)
    max_output = max(e['output_count'] for e in expected)+1
    gpu = Gpu(path,max_n,max_output,device)
    results = []
    try:
        for case,exact in zip(cases,expected):
            r = gpu.run(case,exact['output_count'])
            assert r['returncode']==0 and not r['overflow'],(case['name'],r)
            assert r['triples']==exact['triples'],case['name']
            assert all(r[k]==exact[k] for k in ['pair_slots','compatible_pairs','interval_targets','output_count']),case['name']
            results.append({'name':case['name'],'triples':r['output_count']})
        nonempty = next((c,e) for c,e in zip(cases,expected) if e['output_count']>2)
        case,exact = nonempty
        for cap in [0,exact['output_count']-1]:
            r = gpu.run(case,cap)
            assert r['returncode']==3 and r['overflow'] and r['triples'] is None
            assert all(r[k]==exact[k] for k in ['pair_slots','compatible_pairs','interval_targets','output_count'])
        invalids = [dict(case,squares=[1,1],masks=[0,0]),dict(case,squares=[LIMIT],masks=[0]),
                    dict(case,amin=-257),dict(case,amax=257)]
        for bad in invalids:
            r = gpu.run(bad,max_output)
            assert r['returncode']==1 and r['triples'] is None
    finally:
        gpu.close()
    zero = Gpu(path,max_n,0,device)
    try:
        case,exact = next((c,e) for c,e in zip(cases,expected) if e['output_count']>0)
        r = zero.run(case,exact['output_count'])
        assert r['returncode']==3 and r['overflow'] and r['triples'] is None
        assert all(r[k]==exact[k] for k in ['pair_slots','compatible_pairs','interval_targets','output_count'])
    finally:
        zero.close()
    return {'status':'GPU_ARRAY_AND_COUNTERS_PASS','cases':results,
            'invalid_input_controls':4,'overflow_controls':3,'cold_create_ms':gpu.cold.value,
            'scope':'intermediate A-join only; no cuboid search coverage or GPU speed claim'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--library',type=Path)
    parser.add_argument('--run-gpu',action='store_true')
    parser.add_argument('--device',type=int,default=0)
    parser.add_argument('--emit-fixtures',action='store_true')
    args = parser.parse_args()
    if args.run_gpu != bool(args.library):
        parser.error('GPU execution requires both --run-gpu and --library')
    cases = fixtures()
    expected, report = cpu_self_test(cases)
    if args.emit_fixtures:
        report['fixtures'] = [dict(c,squares=list(map(str,c['squares'])),masks=list(map(str,c['masks'])),expected=e)
                              for c,e in zip(cases,expected)]
    if args.run_gpu:
        report['gpu'] = gpu_tests(args.library,args.device,cases,expected)
    else:
        report['gpu_executed'] = False
    print(json.dumps(report,indent=2,sort_keys=True))


if __name__=='__main__':main()
