"""Deterministic small-prime refinements of proved coprime integer blocks.

Whole p-adic powers stay opaque components with exponent one. Unsplit
remainders are not asserted prime; refinement never claims full factorization.
"""
from dataclasses import dataclass
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import time

import gmpy2

VERSION="coprime-small-prime-refinement-v1"
BASELINE_SHA256="6bf90b303ec022fcd5f75303ee5171240af368c94f2aedb9bc5483e31d7f0bdb"
BASELINE_PATH=Path(__file__).resolve().parents[2]/"near_miss_extreme_20260911/code/extreme_blocks.py"
_TABLES={}
_BASELINE=None


def canonical(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


def integer_digest(n):
    n=int(n)
    if n<0:raise ValueError("Nonnegative integer required")
    raw=n.to_bytes(max(1,(n.bit_length()+7)//8),"big")
    return hashlib.sha256(len(raw).to_bytes(8,"big")+raw).hexdigest()


def pinned_generator():
    global _BASELINE
    if hashlib.sha256(BASELINE_PATH.read_bytes()).hexdigest()!=BASELINE_SHA256:
        raise ValueError("Baseline block generator differs from its immutable pin")
    if _BASELINE is None:
        spec=importlib.util.spec_from_file_location("_refinement_original_blocks",BASELINE_PATH)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);_BASELINE=module
    return _BASELINE


@dataclass(frozen=True)
class ProductNode:
    product: object
    begin: int
    end: int
    left: object=None
    right: object=None


def prime_table(bound):
    """Exact Eratosthenes table of odd primes and its balanced product tree."""
    if type(bound) is not int or not 3<=bound<=1000000:
        raise ValueError("prime_bound must be an integer from3 through1000000")
    if bound in _TABLES:return _TABLES[bound]
    sieve=bytearray(b"\1")*(bound+1);sieve[:2]=b"\0\0"
    for p in range(2,math.isqrt(bound)+1):
        if sieve[p]:sieve[p*p:bound+1:p]=b"\0"*((bound-p*p)//p+1)
    primes=tuple(p for p in range(3,bound+1,2) if sieve[p])
    def tree(lo,hi):
        if hi-lo==1:return ProductNode(gmpy2.mpz(primes[lo]),lo,hi)
        middle=(lo+hi)//2;left=tree(lo,middle);right=tree(middle,hi)
        return ProductNode(left.product*right.product,lo,hi,left,right)
    root=tree(0,len(primes))
    table=dict(bound=bound,primes=primes,tree=root,primorial=root.product,
        table_sha256=hashlib.sha256(canonical(list(primes))).hexdigest())
    _TABLES[bound]=table
    return table


def small_prime_support(block,table):
    """One gcd involving the huge block; subsequent gcds use its tiny part."""
    small=gmpy2.gcd(block,table["primorial"])
    if small==1:return [],small
    out=[]
    def visit(value,node):
        if value==1:return
        if value==node.product:
            out.extend(table["primes"][node.begin:node.end]);return
        if node.end-node.begin==1:
            if value!=node.product:raise ArithmeticError("Product-tree leaf mismatch")
            out.append(table["primes"][node.begin]);return
        left=gmpy2.gcd(value,node.left.product)
        visit(left,node.left);visit(value//left,node.right)
    visit(small,table["tree"])
    if math.prod(out)!=small:raise ArithmeticError("Small-prime support census mismatch")
    return out,small


def _check_deadline(deadline):
    if deadline is not None and time.monotonic()>=deadline:
        raise TimeoutError("Frozen refinement exceeded deadline; no replacement input")


def _validate(blocks):
    if len(blocks)!=4:raise ValueError("Four original blocks required")
    values=[gmpy2.mpz(v) for v in blocks];product=gmpy2.mpz(1)
    for value in values:
        if value<=1 or value%2==0 or gmpy2.gcd(value,product)!=1:
            raise ValueError("Original blocks must be odd, >1, and pairwise coprime")
        product*=value
    return values,product


def _stage(components,origins,original,x):
    # _validate proves initial coprimality; each split checks gcd(children)==1.
    # Coprimality with every other component follows from divisibility into the
    # old parent, so repeating expensive huge gcds at each stage is unnecessary.
    r=len(components);groups=[[j for j,o in enumerate(origins) if o==i] for i in range(4)]
    product=gmpy2.mpz(1)
    for component in components:
        if component<=1 or component%2==0:
            raise ArithmeticError("Refinement produced an invalid component")
        product*=component
    if product!=x:raise ArithmeticError("Refinement changed the odd edge")
    for i,indices in enumerate(groups):
        if math.prod(components[j] for j in indices)!=original[i]:
            raise ArithmeticError("Original block embedding changed")
    n=(3**r-1)//2
    return dict(component_count=r,components=[(v,1) for v in components],original_block_groups=groups,
        partners=n,pairs=n*(n-1)//2,primitive_physical_pairs=8**(r-1)-2**(r-1),
        full_partner_set=False,nested_original_partners=True,
        component_digest=hashlib.sha256(canonical([integer_digest(v) for v in components])).hexdigest())


def refine(blocks,max_components=7,prime_bound=10000,*,deadline_monotonic=None):
    """Return nested r4..r8 selected-component stages and exact split witnesses.

    Order: original block index, then ascending small prime. Candidate scores
    are never consulted. Full p^valuation is isolated as ONE exponent1base.
    """
    if type(max_components) is not int or not 4<=max_components<=8:
        raise ValueError("max_components must be an integer from4 through8")
    started=time.monotonic();cpu0=time.process_time();_check_deadline(deadline_monotonic)
    original,x=_validate(blocks);table=prime_table(prime_bound)
    components=original.copy();origins=list(range(4))
    stages=[_stage(components,origins,original,x)];certificates=[];scans=[];unsplittable=[]
    for block_index,block in enumerate(original):
        if len(components)>=max_components:break
        _check_deadline(deadline_monotonic)
        support,small=small_prime_support(block,table)
        scans.append(dict(original_block_index=block_index,small_gcd_bits=small.bit_length(),small_primes=support))
        remainder=block
        for prime in support:
            if len(components)>=max_components:break
            _check_deadline(deadline_monotonic)
            cofactor,valuation=gmpy2.remove(remainder,prime)
            if valuation<1:raise ArithmeticError("Located prime is absent from current remainder")
            if cofactor==1:
                unsplittable.append(dict(original_block_index=block_index,prime=prime,valuation=valuation,
                    reason="Current remainder is this entire prime power; unit cofactor cannot be a component"))
                break
            power=gmpy2.mpz(prime)**valuation
            if power*cofactor!=remainder or gmpy2.gcd(power,cofactor)!=1:
                raise ArithmeticError("Full-valuation split proof failed")
            position=next(j for j,v in enumerate(components) if origins[j]==block_index and v==remainder)
            cert=dict(original_block_index=block_index,component_index_before=position,prime=prime,valuation=valuation,
                parent_sha256=integer_digest(remainder),prime_power_sha256=integer_digest(power),cofactor_sha256=integer_digest(cofactor),
                parent_equals_prime_power_times_cofactor=True,children_coprime=True,prime_power_component_exponent=1)
            components[position:position+1]=[power,cofactor]
            origins[position:position+1]=[block_index,block_index]
            certificates.append(cert);stages.append(_stage(components,origins,original,x));remainder=cofactor
    achieved=len(components)>=max_components
    return dict(version=VERSION,x=x,stages=stages,split_certificates=certificates,
        status="REQUESTED_COMPONENT_COUNT_REACHED" if achieved else "NO_FURTHER_PROPER_SMALL_PRIME_SPLIT",
        requested_components=max_components,achieved_components=len(components),
        proof_metadata=dict(prime_bound=prime_bound,odd_prime_table_sha256=table["table_sha256"],
            prime_table_method="Exact Eratosthenes sieve",original_blocks=4,
            split_order="original block index ascending, then small prime ascending",
            full_factorization_claim=False,unexamined_large_factors_possible=True,
            prime_power_treatment="Entire p^valuation remains one opaque exponent1 component",
            nesting="Every original exponent choice is reproduced by assigning it to all children of that block"),
        statistics=dict(original_blocks_scanned=len(scans),primorial_bits=table["primorial"].bit_length(),
            scans=scans,prime_power_remainders_not_split=unsplittable,
            wall_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu0))


def generate_refined(height,index,seed="extreme-blocks-20260911-v1",max_components=7,prime_bound=10000,*,deadline_monotonic=None):
    generator=pinned_generator()
    source=generator.generate_blocks(height,index,seed,deadline_monotonic=deadline_monotonic)
    result=refine(source["blocks"],max_components,prime_bound,deadline_monotonic=deadline_monotonic)
    if source["x"]!=result["x"]:raise ArithmeticError("Refinement changed baseline input")
    result["baseline"]=dict(recipe=source["recipe"],input_digest=source["digest"],generator_sha256=BASELINE_SHA256,
        generation_wall_seconds=source["proof_metadata"]["generation_wall_seconds"])
    return result


def serializable(result,include_components=False):
    out={k:v for k,v in result.items() if k not in ("x","stages")}
    out["x_bits"]=result["x"].bit_length();out["x_sha256"]=integer_digest(result["x"])
    out["stages"]=[]
    for stage in result["stages"]:
        row={k:v for k,v in stage.items() if k!="components"}
        row["component_bits"]=[v.bit_length() for v,e in stage["components"]]
        if include_components:row["components_hex"]=[["0x"+v.digits(16),e] for v,e in stage["components"]]
        out["stages"].append(row)
    return out
