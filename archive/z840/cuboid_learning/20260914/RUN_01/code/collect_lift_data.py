#!/usr/bin/env python3
"""Exact, weighted configuration data collection; never an NN cuboid oracle.

The frozen body kernel's entire cofactor task is traversed. Every rational-
root configuration is retained; hard/easy no-root configurations are sampled
with deterministic seeded gates of declared inclusion probability.
"""
from __future__ import annotations
import argparse
from collections import Counter
import gzip
import hashlib
import json
from math import gcd,isqrt
import os
from pathlib import Path
import time
import traceback

import body_kernel_frozen as body
import brick_families_frozen as families


HERE=Path(__file__).resolve().parent
SCHEMA="body-lift-config-v1"
MASK64=(1<<64)-1
BODY_SHA="6b72c856ca86ede05c45b341aa1a2c4ff82a1d2efbc4d96f88b08b1d85d23486"
FAMILY_SHA="e26f308228d4ff96d1a528f17da6b3ec50e1cebcf18fa2ddcc913e9e0ad356ea"


def digest_obj(obj):
    return hashlib.sha256(json.dumps(obj,separators=(",",":"),sort_keys=True).encode()).hexdigest()


def file_digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):h.update(block)
    return h.hexdigest()


def mix64(x):
    x=(x+0x9e3779b97f4a7c15)&MASK64
    x=((x^(x>>30))*0xbf58476d1ce4e5b9)&MASK64
    x=((x^(x>>27))*0x94d049bb133111eb)&MASK64
    return x^(x>>31)


class DatasetBudget(body.TaskOpen):
    pass


class BoundedSink:
    """Enforce the actual compressed-byte cap before any underlying write."""
    def __init__(self,path,limit):
        self.file=Path(path).open("xb",buffering=0)
        self.limit=limit;self.count=0
    def write(self,data):
        if self.count+len(data)>self.limit:
            raise DatasetBudget("Compressed dataset byte reservation exhausted")
        n=self.file.write(data)
        self.count+=n
        if n!=len(data):raise OSError("Short dataset write")
        return n
    def flush(self):self.file.flush()
    def tell(self):return self.count
    def close(self):
        if not self.file.closed:
            self.file.flush();os.fsync(self.file.fileno());self.file.close()


class ShardWriter:
    def __init__(self,task):
        if "_output_dir" not in task:raise body.TaskOpen("Controller must supply _output_dir")
        self.directory=Path(task["_output_dir"])
        self.directory.mkdir(parents=True,exist_ok=True)
        if self.directory.is_symlink():raise body.TaskOpen("Dataset output directory cannot be a symlink")
        self.max_bytes=int(task.get("_dataset_max_bytes",64<<20))
        self.max_files=int(task.get("_dataset_max_files",2))
        if self.max_files<2 or self.max_bytes<4096:
            raise DatasetBudget("Dataset reservation requires two files and at least 4096 bytes")
        if any(self.directory.iterdir()):
            raise body.TaskOpen("Refusing to overwrite a nonempty dataset attempt directory")
        self.reserve=min(65536,self.max_bytes//4)
        self.partial=self.directory/"records.jsonl.gz.partial"
        self.final=self.directory/"records.jsonl.gz"
        self.sink=BoundedSink(self.partial,self.max_bytes-self.reserve)
        self.gz=gzip.GzipFile(filename="",mode="wb",fileobj=self.sink,compresslevel=1,mtime=0)
        self.closed=False;self.records=0;self.uncompressed_bytes=0
        self.content_hash=hashlib.sha256()
    def write(self,record):
        if self.closed:raise RuntimeError("Cannot append to a closed shard")
        data=(json.dumps(record,separators=(",",":"),sort_keys=True)+"\n").encode()
        self.gz.write(data)
        self.records+=1;self.uncompressed_bytes+=len(data);self.content_hash.update(data)
    def close(self):
        if self.closed:return
        try:self.gz.close()
        finally:
            self.closed=True;self.sink.close()
    def finish(self,manifest,status):
        close_error=None
        try:self.close()
        except Exception as exc:
            close_error=str(exc);status="OPEN"
        complete=status=="COMPLETE" and close_error is None
        if complete:
            os.replace(self.partial,self.final)
            data_path=self.final
        else:
            if self.final.exists() and not self.partial.exists():
                os.replace(self.final,self.partial)
            data_path=self.partial
        manifest={**manifest,"status":status,
                  "coverage":{"type":"data_collection","complete":complete},
                  "cuboid_coverage_credit":0,
                  "storage":{"records_including_header":self.records,
                             "uncompressed_bytes_submitted":self.uncompressed_bytes,
                             "uncompressed_sha256":self.content_hash.hexdigest(),
                             "max_total_bytes":self.max_bytes},
                  "shard":{"relative_path":data_path.name,"bytes":data_path.stat().st_size,
                           "sha256":file_digest(data_path)}}
        manifest["records_relative_path"]=data_path.name
        manifest["records_bytes"]=manifest["shard"]["bytes"]
        manifest["records_sha256"]=manifest["shard"]["sha256"]
        manifest["records_count"]=max(0,self.records-1)
        if "kernel_counters" in manifest:
            manifest["kernel_counters"]["dataset_compressed_bytes"]=manifest["records_bytes"]
        if close_error:manifest["close_error"]=close_error
        encoded=(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode()
        if len(encoded)>self.reserve:
            raise DatasetBudget("Dataset manifest exceeds reserved metadata bytes")
        mp=self.directory/"manifest.json.partial"
        with mp.open("xb",buffering=0) as f:
            if f.write(encoded)!=len(encoded):raise OSError("Short manifest write")
            os.fsync(f.fileno())
        if complete:
            mf=self.directory/"manifest.json";os.replace(mp,mf)
        else:mf=mp
        directory_fd=os.open(self.directory,os.O_RDONLY|getattr(os,"O_DIRECTORY",0))
        try:os.fsync(directory_fd)
        finally:os.close(directory_fd)
        artifacts=[{"relative_path":p.name,"bytes":p.stat().st_size,"sha256":file_digest(p)}
                   for p in (data_path,mf)]
        assert sum(a["bytes"] for a in artifacts)<=self.max_bytes
        assert len(artifacts)<=self.max_files
        return status,artifacts,manifest


def allocation_vector(row,fs,prime_generators):
    result=[]
    for (p,e),(a,b) in zip(fs,prime_generators):
        u,v=row;valuation=0
        while valuation<2*e:
            nr,ni=u*a+v*b,v*a-u*b
            if nr%p or ni%p:break
            u,v=nr//p,ni//p;valuation+=1
        result.append(valuation)
    return result


def normalized_pair(rows):
    direct=tuple(sorted(tuple(r) for r in rows[:2]))
    conjugate=tuple(sorted((u,-v) for u,v in rows[:2]))
    return min(direct,conjugate)


def rotation_family(rows,m):
    """Exact relative Gaussian ratios; no individual point-subgroup claim."""
    u3,v3=rows[2];ratios=[]
    for u,v in rows[:2]:
        real,imag,den=u*u3+v*v3,v*u3-u*v3,m*m
        g=gcd(real,imag,den);real//=g;imag//=g;den//=g
        if real<0 or (real==0 and imag<0):real,imag=-real,-imag
        ratios.append((real,imag,den))
    direct=tuple(sorted(ratios))
    conjugate=[]
    for real,imag,den in ratios:
        imag=-imag
        if real<0 or (real==0 and imag<0):real,imag=-real,-imag
        conjugate.append((real,imag,den))
    return digest_obj(["EEE-relative-Gaussian",min(direct,tuple(sorted(conjugate)))])


def exact_root_geometry(kind,rows,m,num,den):
    if den<0:num,den=-num,-den
    g=gcd(num,den);num//=g;den//=g
    c,s=den,num;h2=c*c+s*s
    esq=[];ksq=[];ee=[];kk=[]
    for role,(u,v) in zip(kind,rows):
        if role=="E":
            e=abs(v*c+u*s);k=abs(u*c-v*s)
            esq.append(e*e);ksq.append(k*k);ee.append(e);kk.append(k)
        else:
            esq.append(h2*v*v);ksq.append(h2*u*u);ee.append(None);kk.append(None)
    assert esq[0]+esq[1]==esq[2]
    assert all(e+k==m*m*h2 for e,k in zip(esq,ksq))
    edge_squares=[ksq[2],esq[0],esq[1]]
    face_squares=[ksq[1],ksq[0],esq[2]]
    assert edge_squares[0]+edge_squares[1]==face_squares[0]
    assert edge_squares[0]+edge_squares[2]==face_squares[1]
    assert edge_squares[1]+edge_squares[2]==face_squares[2]
    H=isqrt(h2)
    rec={"numerator":str(num),"denominator":str(den),
         "rotation_norm_square":str(h2),"rotation_norm_is_integer_square":H*H==h2,
         "raw_physical_edge_squares":list(map(str,edge_squares)),
         "raw_face_diagonal_squares":list(map(str,face_squares)),
         "raw_body_square":str(m*m*h2),
         "nondegenerate_real":min(edge_squares)>0,
         "is_eee_euler_brick":None,"canonical_brick_id":None}
    if kind!="EEE":return rec
    rec["is_eee_euler_brick"]=False
    if not rec["nondegenerate_real"]:return rec
    raw=[kk[2],ee[0],ee[1]]
    gg=gcd(*raw);edges=tuple(sorted(v//gg for v in raw))
    faces=families.roots(edges)
    N=sum(v*v for v in edges);bodyroot=isqrt(N)
    perfect=bodyroot*bodyroot==N
    # A genuine zero must reach the original hit gate without classification
    # delay or a family-recognizer failure. Completed ordinary data never use
    # these nullable candidate-only tags.
    direct=None if perfect else families.saunderson(edges)
    reciprocal=None if perfect else families.saunderson(families.transform(edges,"r"))
    rec.update({"is_eee_euler_brick":True,"edges":list(map(str,edges)),
                "face_roots":list(map(str,faces)),"primitive_gcd_divisor":str(gg),
                "body_N":str(N),"body_floor":str(bodyroot),
                "is_perfect_cuboid":perfect,"family_tags_evaluated":not perfect,
                "saunderson":direct,"reciprocal_saunderson":reciprocal,
                "nonclassical":None if perfect else not direct and not reciprocal,
                "canonical_brick_id":digest_obj(["primitive-brick",list(map(str,edges))])})
    assert rec["is_perfect_cuboid"]==(H*H==h2)
    return rec


class DataKernel(body.Kernel):
    def __init__(self,task,writer,callback=None):
        self.writer=writer
        self.population=Counter();self.retained=Counter();self.geometry=Counter()
        self.brick_ids=set();self.nonclassical_brick_ids=set()
        self.current=None
        task=dict(task)
        task["sample_limit"]=0;task["capture_all_intermediates"]=False
        task["square_sieve"]=True
        self.hard_den=int(task.get("hard_negative_denominator",64))
        self.easy_den=int(task.get("easy_negative_denominator",1024))
        if any(n<1 or n&(n-1) for n in (self.hard_den,self.easy_den)):
            raise ValueError("Sampling denominators must be positive powers of two")
        if (self.hard_den.bit_length()-1)+(self.easy_den.bit_length()-1)>64:
            raise ValueError("Sampling offset bit lengths must sum to at most 64")
        seed=task.get("sample_seed",0)
        self.sample_seed=int(seed,16) if isinstance(seed,str) else int(seed)
        if not 0<=self.sample_seed<=MASK64:
            raise ValueError("sample_seed must be an unsigned 64-bit integer or hexadecimal string")
        super().__init__(task,callback)
        self.cofactor_id=digest_obj(["cofactor",self.info["factors"]])
        self.salt=int(self.cofactor_id[:16],16)
        self.prime_generators=[body.gaussian_prime(p) for p,e in self.fs]
        self.allocations=[allocation_vector(r[:2],self.fs,self.prime_generators) for r in self.rows]
        assert all(sum((1<<j) for j,(k,(_,e)) in enumerate(zip(a,self.fs)) if 0<k<2*e)==r[2]
                   for a,r in zip(self.allocations,self.rows))
        self.header={"type":"header","schema_version":SCHEMA,"task_id":task.get("id"),
                     "cofactor_id":self.cofactor_id,"m":str(self.m),
                     "factors":self.info["factors"],
                     "gaussian_prime_generators":[list(z) for z in self.prime_generators],
                     "kernel_sha256":BODY_SHA,"family_classifier_sha256":FAMILY_SHA,
                     "collector_sha256":file_digest(__file__),
                     "gaussian_label_count":len(self.rows),
                     "sampling_design":{"kind":"deterministic universal-offset hash gates",
                         "sample_seed_hex":hex(self.sample_seed),
                         "hard_negative_denominator":self.hard_den,
                         "easy_negative_denominator":self.easy_den,
                         "seed_design":"When the recorded seed is sampled uniformly, disjoint low-bit offsets give exact marginal inclusion 1/denominator. Fixed-seed retention is deterministic; observed population counts are recorded.",
                         "positive_configuration_inclusion":1},
                     "scope":"Exhaustive frozen-kernel configuration traversal with weighted record sampling; no new cuboid coverage credit."}
        self.writer.write(self.header)

    def progress(self,force=False,phase="quadratic_search"):
        if hasattr(self,"counts"):
            self.counts["dataset_records"]=self.writer.records
            self.counts["dataset_records_including_header"]=self.writer.records
            self.counts["dataset_configuration_records"]=max(0,self.writer.records-1)
            self.counts["dataset_compressed_bytes"]=self.writer.sink.count
            self.counts["dataset_uncompressed_bytes"]=self.writer.uncompressed_bytes
        super().progress(force,phase)

    def selected(self,ordinal,stratum):
        if stratum=="rational_root":return True,1
        den=self.hard_den if stratum=="hard_negative" else self.easy_den
        bits=self.hard_den.bit_length()-1
        offset=(self.sample_seed if stratum=="hard_negative" else self.sample_seed>>bits)&(den-1)
        value=mix64(ordinal^self.salt)
        return ((value+offset)&(den-1))==0,den

    def slope(self,kind,indices,num,den):
        assert self.current is not None
        gg=gcd(num,den)
        norm=(num//gg)**2+(den//gg)**2
        nh=isqrt(norm)
        delegated=nh*nh==norm
        if delegated:
            # This can persist a real candidate and raise immediately, BEFORE
            # any dataset geometry/classifier processing can obstruct it.
            super().slope(kind,indices,num,den)
        rows=[self.rows[i][:2] for i in indices]
        rec=exact_root_geometry(kind,rows,self.m,num,den)
        self.current["roots"].append(rec)
        self.geometry[kind+":rational_roots"]+=1
        self.geometry[kind+(":nondegenerate_real_roots" if rec["nondegenerate_real"] else ":degenerate_roots")]+=1
        if kind=="EEE" and rec["is_eee_euler_brick"]:
            self.geometry["EEE:euler_brick_roots"]+=1
            self.counts["dataset_eee_euler_brick_roots"]+=1
            self.brick_ids.add(rec["canonical_brick_id"])
            if rec["nonclassical"]:
                self.geometry["EEE:nonclassical_roots"]+=1
                self.counts["dataset_eee_nonclassical_root_representations"]+=1
                self.nonclassical_brick_ids.add(rec["canonical_brick_id"])
            elif rec["nonclassical"] is False:self.geometry["EEE:known_family_roots"]+=1
            else:self.geometry["EEE:body_square_roots"]+=1
            self.counts["dataset_distinct_eee_bricks_in_block"]=len(self.brick_ids)
            self.counts["dataset_distinct_nonclassical_eee_bricks_in_block"]=len(self.nonclassical_brick_ids)
        if not delegated:super().slope(kind,indices,num,den)

    def emit_current(self,stratum):
        ctx=self.current;kind=ctx["kind"];ordinal=ctx["ordinal"]
        key=kind+":"+stratum
        self.population[key]+=1
        self.counts["dataset_population_"+stratum]+=1
        keep,den=self.selected(ordinal,stratum)
        if not keep:return
        indices=ctx["indices"];rows=[self.rows[i][:2] for i in indices]
        roots=ctx["roots"]
        delta=ctx["b"]*ctx["b"]-ctx["a"]*ctx["c"]
        if stratum=="hard_negative":
            assert delta>=0 and ((body.SQUARE64>>(delta&63))&1)
            assert ((body.SQUARE63>>(delta%63))&1) and ((body.SQUARE65>>(delta%65))&1)
            assert isqrt(delta)**2!=delta
        nondeg=(any(r["is_eee_euler_brick"] for r in roots) if kind=="EEE" else None)
        nonclassical=(any(r.get("nonclassical",False) for r in roots) if kind=="EEE" else None)
        if nonclassical:self.counts["dataset_nonclassical_eee_configurations"]+=1
        record={"type":"configuration","schema_version":SCHEMA,
                "record_id":digest_obj([self.cofactor_id,kind,list(indices)]),
                "cofactor_id":self.cofactor_id,"configuration_ordinal":ordinal,
                "branch":kind,"indices":list(indices),
                "labels":[[str(u),str(v)] for u,v in rows],
                "allocation_vectors":[self.allocations[i] for i in indices],
                "support_masks":[self.rows[i][2] for i in indices],
                "shared_pair_id":digest_obj([self.cofactor_id,normalized_pair(rows)]),
                "normalized_rotation_family_id":rotation_family(rows,self.m) if kind=="EEE" else None,
                "canonical_brick_ids":sorted({r["canonical_brick_id"] for r in roots if r["canonical_brick_id"]}),
                "sampling":{"stratum":stratum,"inclusion_numerator":1,
                            "inclusion_denominator":den,"weight":den},
                "has_rational_slope":bool(roots),
                "has_nondegenerate_eee_lift":nondeg,
                "has_nonclassical_eee_lift":nonclassical,
                "oracle":{"A":str(16*ctx["a"]),"B":str(4*ctx["b"]),"C":str(ctx["c"]),
                          "scaled_discriminant":str(delta),"roots":roots}}
        self.writer.write(record)
        self.retained[key]+=1
        self.counts["dataset_retained_"+stratum]+=1

    def polynomial(self,kind,indices,a,b,c):
        assert self.current is None
        self.current={"kind":kind,"indices":indices,"a":a,"b":b,"c":c,
                      "ordinal":self.counts["quadratics_evaluated"]+1,"roots":[]}
        before=self.counts["discriminant_isqrt_tests"]
        try:
            super().polynomial(kind,indices,a,b,c)
        except BaseException:
            if self.current["roots"]:self.emit_current("rational_root")
            self.current=None
            raise
        if self.current["roots"]:stratum="rational_root"
        elif c!=0 and self.counts["discriminant_isqrt_tests"]>before:stratum="hard_negative"
        else:stratum="easy_negative"
        self.emit_current(stratum)
        self.current=None

    def dataset_manifest(self,status,reason=None):
        result={"schema_version":SCHEMA,"task_id":self.task.get("id"),
                "header":self.header,"status":status,
                "kernel_counters":dict(self.counts),
                "population_counts":dict(self.population),
                "retained_counts":dict(self.retained),
                "geometry_counts":dict(self.geometry),
                "population_classified_configurations":sum(self.population.values()),
                "interrupted_unclassified_counter":self.counts["quadratics_evaluated"]-sum(self.population.values()),
                "elapsed_seconds":time.monotonic()-self.started,
                "observed_queries_have_known_inclusion_weights":True}
        if reason:result["reason"]=reason
        return result


def run_task(task,progress_callback=None):
    started=time.monotonic();writer=None;kernel=None;reason=None
    status="ERROR"
    try:
        if file_digest(HERE/"body_kernel_frozen.py")!=BODY_SHA:
            raise RuntimeError("Frozen body kernel source pin mismatch")
        if file_digest(HERE/"brick_families_frozen.py")!=FAMILY_SHA:
            raise RuntimeError("Frozen family classifier source pin mismatch")
        writer=ShardWriter(task)
        kernel=DataKernel(dict(task),writer,progress_callback)
        kernel.search()
        assert sum(kernel.population.values())==kernel.counts["quadratics_evaluated"]
        status="COMPLETE"
    except (body.TaskOpen,body.CuboidFound) as exc:
        status="OPEN";reason=str(exc)
    except Exception as exc:
        status="ERROR";reason=str(exc)
        trace=traceback.format_exc()
    artifacts=[];manifest=None
    if writer is not None:
        base=(kernel.dataset_manifest(status,reason) if kernel is not None and hasattr(kernel,"header")
              else {"schema_version":SCHEMA,"task_id":task.get("id"),"status":status,"reason":reason,
                    "population_counts":{},"retained_counts":{},"geometry_counts":{}})
        try:
            status,artifacts,manifest=writer.finish(base,status)
        except Exception as exc:
            status="OPEN";reason=(reason+"; " if reason else "")+"Dataset finalization: "+str(exc)
            try:
                if writer.final.exists() and not writer.partial.exists():
                    os.replace(writer.final,writer.partial)
            except OSError:pass
            artifacts=[{"relative_path":p.name,"bytes":p.stat().st_size,"sha256":file_digest(p)}
                       for p in writer.directory.iterdir() if p.is_file() and not p.is_symlink()]
    result={"id":task.get("id"),"status":status,"reason":reason,
            "counters":dict(kernel.counts) if kernel is not None else {},
            "hits":kernel.hits if kernel is not None else [],
            "dataset_artifacts":artifacts,
            "coverage":{"type":"data_collection","complete":status=="COMPLETE"},
            "cuboid_coverage_credit":0,"elapsed_seconds":time.monotonic()-started,
            "collector_sha256":file_digest(__file__),
            "kernel_sha256":BODY_SHA,"family_classifier_sha256":FAMILY_SHA}
    if kernel is not None:
        kernel.counts["dataset_compressed_bytes"]=writer.sink.count
        result["counters"]=dict(kernel.counts)
        result.update({"m":str(kernel.m),"factors":kernel.info["factors"],
                       "population_counts":dict(kernel.population),"retained_counts":dict(kernel.retained),
                       "geometry_counts":dict(kernel.geometry)})
    if status=="ERROR":result["traceback"]=locals().get("trace","")
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--task-json",type=Path)
    parser.add_argument("--factors")
    parser.add_argument("--output-dir",type=Path)
    parser.add_argument("--result",type=Path)
    args=parser.parse_args()
    if args.task_json:task=json.loads(args.task_json.read_text())
    else:
        if not args.factors or not args.output_dir:parser.error("Supply task JSON or factors and output directory")
        task={"id":args.factors,"factors":[list(map(int,z.split(":"))) for z in args.factors.split(",")],
              "_output_dir":str(args.output_dir)}
    result=run_task(task)
    if args.result:args.result.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
