#!/usr/bin/env python3
"""Exact body-cofactor angular elimination worker (Korec-type architecture).

Coverage for a COMPLETE task: every primitive cuboid with body D=m*p,
p prime, p=1 mod 4, gcd(p,m)=1, for the explicitly factored cofactor m.
All integer rotation norms are additionally reconstructed as witness attempts;
that enhancement does not cover every composite-block allocation.

Only Python's standard library is used. Arbitrary-precision integers are
decisive throughout. Input factor primes up to 2**32 are proved by trial
division; larger inputs remain unsupported rather than using probable primes.
"""
from __future__ import annotations
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import combinations, product
import json
from math import gcd, isqrt, prod
import os
from pathlib import Path
import time
import traceback


SQUARE64=sum(1<<r for r in {n*n%64 for n in range(64)})
SQUARE63=sum(1<<r for r in {n*n%63 for n in range(63)})
SQUARE65=sum(1<<r for r in {n*n%65 for n in range(65)})
VERSION="body-angular-mask-groups-v1"


class TaskOpen(Exception):
    pass


class CuboidFound(Exception):
    pass


@lru_cache(maxsize=4096)
def proven_prime(p: int) -> bool:
    if p<2:return False
    if p==2:return True
    if p%2==0:return False
    if p>2**32:raise TaskOpen("Input primes above 2**32 need a separate proof adapter")
    return all(p%d for d in range(3,isqrt(p)+1,2))


def normalized_factors(task: dict) -> tuple[tuple[int,int],...]:
    raw=task["factors"]
    fs={}
    for item in raw:
        p,e=(int(item[0]),int(item[1]))
        if e<1:raise ValueError("Factor exponents must be positive")
        if p%4!=1 or not proven_prime(p):
            raise ValueError(f"Cofactor input {p} is not a proved prime congruent to 1 mod 4")
        fs[p]=fs.get(p,0)+e
    if not fs:raise ValueError("This worker requires a nontrivial factored cofactor")
    return tuple(sorted(fs.items()))


def describe_task(task: dict) -> dict:
    fs=normalized_factors(task)
    N=prod(2*e+1 for _,e in fs)
    m=prod(p**e for p,e in fs)
    central=(N-1)//2
    return {"id":task.get("id"),"factors":[list(z) for z in fs],"m":str(m),
            "m_bits":m.bit_length(),"gaussian_label_count":N,
            "naive_ordered_endpoint_pairs":N*N,
            "support_compatible_ordered_endpoint_pairs":prod(8*e for _,e in fs),
            "naive_ordered_endpoint_triples":N**3,
            "support_compatible_ordered_endpoint_triples":prod(24*e-4 for _,e in fs),
            "old_all_configuration_count":N*(N+1)//2*N+central*N*N+N*(N+1)//2*central,
            "quadratic_coefficient_bits_bound":(3*m*m).bit_length(),
            "scaled_discriminant_bits_bound":(9*m**4).bit_length()}


def gm(z: tuple[int,int],w: tuple[int,int]) -> tuple[int,int]:
    return z[0]*w[0]-z[1]*w[1],z[0]*w[1]+z[1]*w[0]


@lru_cache(maxsize=4096)
def gaussian_prime(p: int) -> tuple[int,int]:
    """Cornacchia with a proved input prime; returns odd real/even imaginary."""
    assert p%4==1 and proven_prime(p)
    nonres=2
    while pow(nonres,(p-1)//2,p)!=p-1:nonres+=1
    r=pow(nonres,(p-1)//4,p)
    for start in (r,p-r):
        a,b=p,start
        while b*b>p:a,b=b,a%b
        c=isqrt(p-b*b)
        if b*b+c*c==p:
            if b%2==0:b,c=c,b
            assert b%2==1 and c%2==0 and b>0 and c>0
            return b,c
    raise ArithmeticError("Cornacchia failed on a proved 1 mod 4 prime")


def gaussian_rows(fs,deadline=None):
    # Row stores U,V,support mask,exact gcd(U,V). Support is generated from
    # allocations, not recovered by trial factoring each large coordinate.
    rows=[(1,0,0,1)]
    for bit,(p,e) in enumerate(fs):
        if deadline is not None and time.time()>=deadline:
            raise TaskOpen("Deadline reached during Gaussian row generation")
        a,b=gaussian_prime(p)
        direct=[(1,0)];conjugate=[(1,0)]
        for _ in range(2*e):
            direct.append(gm(direct[-1],(a,b)))
            conjugate.append(gm(conjugate[-1],(a,-b)))
        choices=[]
        for k in range(2*e+1):
            u,v=gm(direct[k],conjugate[2*e-k])
            choices.append((u,v,(1<<bit) if 0<k<2*e else 0,p**min(k,2*e-k)))
        expanded=[]
        for u,v,mask,gg in rows:
            for a,b,localmask,localg in choices:
                uu,vv=gm((u,v),(a,b))
                if uu<0:uu,vv=-uu,-vv
                assert uu>0 and uu%2 and vv%4==0
                expanded.append((uu,vv,mask|localmask,gg*localg))
        rows=expanded
    rows.sort()
    assert len(rows)==prod(2*e+1 for _,e in fs)
    assert len({(u,v) for u,v,_,_ in rows})==len(rows)
    m=prod(p**e for p,e in fs)
    assert all(u*u+v*v==m*m and gcd(u,v)==gg for u,v,_,gg in rows)
    return rows


def independent_cuboid_check(edges):
    if len(edges)!=3 or min(edges)<=0:return None
    g=gcd(*edges)
    es=[v//g for v in edges]
    rad=[es[0]*es[0]+es[1]*es[1],es[0]*es[0]+es[2]*es[2],
         es[1]*es[1]+es[2]*es[2],sum(v*v for v in es)]
    roots=[isqrt(v) for v in rad]
    if not all(r*r==v for r,v in zip(roots,rad)):return None
    assert gcd(*es)==1
    return {"edges":es,"diagonals":roots,"square_radicands":rad,
            "primitive_divisor":g,"verified_original_square_identities":4}


class Kernel:
    def __init__(self,task,callback=None):
        self.task=task
        self.started=time.monotonic()
        self.last_progress=self.started
        self.deadline=task.get("_deadline_epoch")
        self.callback=callback
        self.counts=Counter()
        self.hits=[]
        self.norm_samples=[]
        self.rational_samples=[]
        self.all_roots=[] if task.get("capture_all_intermediates") else None
        self.sample_limit=int(task.get("sample_limit",12))
        self.sieve=bool(task.get("square_sieve",True))
        self.info=describe_task(task)
        if self.info["gaussian_label_count"]>int(task.get("max_label_rows",200000)):
            raise TaskOpen("Explicit Gaussian-label memory cap exceeded")
        self.fs=tuple(map(tuple,self.info["factors"]))
        self.m=int(self.info["m"])
        self.rows=gaussian_rows(self.fs,self.deadline)
        self.U=[r[0] for r in self.rows]
        self.V=[r[1] for r in self.rows]
        self.mask=[r[2] for r in self.rows]
        self.U2=[u*u for u in self.U]
        self.V16=[(v//4)**2 for v in self.V]
        self.UV4=[u*(v//4) for u,v in zip(self.U,self.V)]
        lookup={(u,v):i for i,(u,v,_,_) in enumerate(self.rows)}
        self.conj=[lookup[u,-v] for u,v in zip(self.U,self.V)]
        self.groups={}
        self.central_groups={}
        for i,(_,v,mask,_) in enumerate(self.rows):
            self.groups.setdefault(mask,[]).append(i)
            if v>0:self.central_groups.setdefault(mask,[]).append(i)
        self.allowed={}
        self.central_allowed={}
        full=(1<<len(self.fs))-1
        # Only compatible support subsets are concatenated. Total endpoint
        # list storage across all unions is prod(2e+3), not N*2**r.
        for union in range(full+1):
            free=full^union
            indices=[];central=[]
            sub=free
            while True:
                indices.extend(self.groups.get(sub,()))
                central.extend(self.central_groups.get(sub,()))
                if sub==0:break
                sub=(sub-1)&free
            self.allowed[union]=indices
            self.central_allowed[union]=central
        assert sum(map(len,self.allowed.values()))==prod(2*e+3 for _,e in self.fs)
        self.counts["gaussian_labels"]=len(self.rows)
        self.counts["support_mask_groups"]=len(self.groups)
        self.counts["cached_compatible_third_indices"]=sum(map(len,self.allowed.values()))
        self.progress(force=True,phase="rows_complete")

    def progress(self,force=False,phase="quadratic_search"):
        now=time.monotonic()
        if self.deadline is not None and time.time()>=float(self.deadline):
            raise TaskOpen("Campaign deadline reached before complete cofactor coverage")
        if not force and now-self.last_progress<2:return
        self.last_progress=now
        payload={"task_id":self.task.get("id"),"status":"RUNNING","phase":phase,
                 "pid":os.getpid(),"elapsed_seconds":now-self.started,
                 "counters":dict(self.counts),"m":str(self.m)}
        if self.callback:self.callback(payload)
        destination=self.task.get("_progress_path")
        if destination:
            path=Path(destination)
            path.parent.mkdir(parents=True,exist_ok=True)
            tmp=path.with_name(path.name+f".tmp.{os.getpid()}")
            tmp.write_text(json.dumps(payload,separators=(",",":"))+"\n")
            os.replace(tmp,path)

    def slope(self,kind,indices,num,den):
        if den<0:num,den=-num,-den
        gg=gcd(num,den)
        num//=gg;den//=gg
        self.counts["rational_slopes"]+=1
        rec={"kind":kind,"labels":[list(self.rows[i][:2]) for i in indices],
             "slope_numerator":num,"slope_denominator":den}
        if len(self.rational_samples)<self.sample_limit:self.rational_samples.append(rec)
        if self.all_roots is not None:self.all_roots.append(rec)
        c,s=den,abs(num)
        h2=c*c+s*s
        self.counts["integer_norm_square_tests"]+=1
        H=isqrt(h2)
        if H*H!=h2:return
        self.counts["integer_norm_lifts"]+=1
        if s==0:self.counts["zero_slope_norm_lifts"]+=1
        if c%2==0 or s%2:self.counts["non_prime_chart_parity_norm_lifts"]+=1
        if gcd(H,self.m)>1:self.counts["norm_lifts_sharing_cofactor_primes"]+=1
        # Conjugate every endpoint for a negative slope. Central rows retain
        # their positive-V representative. This preserves each physical length.
        labels=[]
        for k,i in zip(kind,indices):
            u,v=self.U[i],self.V[i]
            if num<0 and k=="E":v=-v
            labels.append((u,v))
        even=[];other=[]
        for k,(u,v) in zip(kind,labels):
            if k=="C":
                even.append(H*abs(v));other.append(H*u)
            else:
                even.append(abs(v*c+u*s));other.append(abs(u*c-v*s))
        D=self.m*H
        assert all(e*e+h*h==D*D for e,h in zip(even,other))
        assert even[0]*even[0]+even[1]*even[1]==even[2]*even[2]
        sample={**rec,"normalized_labels":[list(z) for z in labels],
                "c":c,"s":s,"H":H,"body":D,"partners":even,
                "complementary_roots":other,
                "prime_chart_shape":c%2==1 and s%2==0 and H>1,
                "gcd_H_m":gcd(H,self.m)}
        edges=[other[2],even[0],even[1]]
        if min(*edges,even[2])<=0:
            self.counts["degenerate_integer_norm_lifts"]+=1
            sample["outcome"]="DEGENERATE_ORIGINAL_COORDINATES"
        else:
            hit=independent_cuboid_check(edges)
            if hit is None:raise ArithmeticError("Positive exact reconstruction failed original cuboid verification")
            hit.update({"m":self.m,"rotation_norm":H,"kind":kind,
                        "labels":[list(z) for z in labels],"rotation":[c,s],
                        "coverage_note":"Witness checked before any primality or coprimality classification"})
            self.hits.append(hit)
            self.counts["verified_perfect_cuboids"]+=1
            sample["outcome"]="VERIFIED_PERFECT_CUBOID"
            notice={"task_id":self.task.get("id"),"status":"CANDIDATE_REQUIRES_INDEPENDENT_AUDIT","hits":[hit]}
            candidate_path=self.task.get("_candidate_path")
            if candidate_path:
                path=Path(candidate_path)
                path.parent.mkdir(parents=True,exist_ok=True)
                tmp=path.with_name(path.name+f".tmp.{os.getpid()}")
                tmp.write_text(json.dumps(notice,separators=(",",":"))+"\n")
                os.replace(tmp,path)
            if self.callback:self.callback(notice)
        if len(self.norm_samples)<self.sample_limit:self.norm_samples.append(sample)
        if self.hits:
            raise CuboidFound("Verified candidate returned immediately for independent controller audit")

    def polynomial(self,kind,indices,a,b,c):
        # A=16a, B=4b in A*c0^2+2B*c0*s+C*s^2.
        self.counts["quadratics_evaluated"]+=1
        self.counts["quadratics_"+kind]+=1
        number=self.counts["quadratics_evaluated"]
        if number&8191==0:self.progress()
        assert 16*a+c>0
        if c==0:
            self.counts["linear_polynomials"]+=1
            if b:self.slope(kind,indices,-2*a,b)
            return
        delta=b*b-a*c
        if delta<0:
            self.counts["negative_discriminants"]+=1;return
        if self.sieve and (not ((SQUARE64>>(delta&63))&1) or
                           not ((SQUARE63>>(delta%63))&1) or
                           not ((SQUARE65>>(delta%65))&1)):
            self.counts["discriminant_residue_rejections"]+=1;return
        self.counts["discriminant_isqrt_tests"]+=1
        r=isqrt(delta)
        if r*r!=delta:return
        self.counts["square_discriminants"]+=1
        self.slope(kind,indices,4*(-b+r),c)
        if r:self.slope(kind,indices,4*(-b-r),c)

    def search(self):
        masks=sorted(self.groups)
        # Endpoint physical pair, unordered. Generate only disjoint SUPPORT
        # GROUP pairs; never form the full N-by-N row Cartesian product.
        for ma in masks:
            for mb in masks:
                if mb<ma or ma&mb:continue
                self.counts["compatible_endpoint_mask_pairs"]+=1
                pairs=(combinations(self.groups[ma],2) if ma==mb else
                       product(self.groups[ma],self.groups[mb]))
                third=self.allowed[ma|mb]
                centers=self.central_allowed[ma|mb]
                for i,j in pairs:
                    self.counts["compatible_endpoint_pairs"]+=1
                    ci,cj=self.conj[i],self.conj[j]
                    if ma==mb and ci>cj:ci,cj=cj,ci
                    if (i,j)>(ci,cj):
                        self.counts["conjugate_endpoint_pairs_skipped"]+=1;continue
                    symmetric=(i,j)==(ci,cj)
                    a=self.V16[i]+self.V16[j]
                    b=self.UV4[i]+self.UV4[j]
                    c=self.U2[i]+self.U2[j]
                    for k in third:
                        if k==i or k==j:continue
                        if symmetric and k>self.conj[k]:continue
                        self.polynomial("EEE",(i,j,k),a-self.V16[k],b-self.UV4[k],c-self.U2[k])
                    for k in centers:
                        self.polynomial("EEC",(i,j,k),a-self.V16[k],b,c-16*self.V16[k])
        # Central physical edge first; the other physical edge and target are
        # endpoints. Their roles are not interchangeable.
        for ma,centers in self.central_groups.items():
            for mb in masks:
                if ma&mb:continue
                self.counts["compatible_central_endpoint_mask_pairs"]+=1
                third=self.allowed[ma|mb]
                for i in centers:
                    a0=self.V16[i]
                    for j in self.groups[mb]:
                        self.counts["compatible_central_endpoint_pairs"]+=1
                        cj=self.conj[j]
                        if j>cj:continue
                        symmetric=j==cj
                        a=a0+self.V16[j]
                        b=self.UV4[j]
                        c=16*a0+self.U2[j]
                        for k in third:
                            if k==j:continue
                            if symmetric and k>self.conj[k]:continue
                            self.polynomial("CEE",(i,j,k),a-self.V16[k],b-self.UV4[k],c-self.U2[k])
        self.progress(force=True,phase="complete")

    def result(self,status,reason=None):
        report={"id":self.task.get("id"),"status":status,"kernel_version":VERSION,
                **self.info,"counters":dict(self.counts),"hits":self.hits,
                "rational_root_samples":self.rational_samples,
                "integer_norm_samples":self.norm_samples,
                "elapsed_seconds":time.monotonic()-self.started,
                "coverage":{"type":"structural_body_cofactor",
                            "complete":status=="COMPLETE",
                            "body":"D=m*p, prime p=1 mod4 and gcd(p,m)=1",
                            "external_prime_bound":None,
                            "cofactor_factors":[list(z) for z in self.fs],
                            "complement":"Unprocessed cofactors and bodies without an exponent-one prime are not covered.",
                            "extra_witness_attempts":"All integer rotation norms of retained configurations, including zero slope H=1, are reconstructed before prime/coprimality classification; no complete composite-block coverage claimed."}}
        if reason:report["reason"]=reason
        if self.all_roots is not None:report["all_rational_roots"]=self.all_roots
        return report


def run_task(task: dict,progress_callback=None) -> dict:
    kernel=None;started=time.monotonic()
    try:
        kernel=Kernel(dict(task),progress_callback)
        kernel.search()
        return kernel.result("COMPLETE")
    except CuboidFound as exc:
        return kernel.result("OPEN",str(exc))
    except TaskOpen as exc:
        if kernel:return kernel.result("OPEN",str(exc))
        return {"id":task.get("id"),"status":"OPEN","reason":str(exc),
                "counters":{},"hits":[],"elapsed_seconds":time.monotonic()-started}
    except Exception as exc:
        if kernel:
            result=kernel.result("ERROR",str(exc))
        else:
            result={"id":task.get("id"),"status":"ERROR","reason":str(exc),"counters":{},"hits":[]}
        result["traceback"]=traceback.format_exc()
        return result


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--task-json",type=Path)
    parser.add_argument("--factors",help="Comma-separated prime:exponent entries")
    parser.add_argument("--output",type=Path)
    parser.add_argument("--describe",action="store_true")
    args=parser.parse_args()
    if args.task_json:task=json.loads(args.task_json.read_text())
    elif args.factors:
        task={"id":args.factors,"factors":[list(map(int,item.split(":"))) for item in args.factors.split(",")]}
    else:parser.error("Supply --task-json or --factors")
    result=describe_task(task) if args.describe else run_task(task)
    result["source_sha256"]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if args.output:args.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
