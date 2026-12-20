"""Reproducible huge odd edges with proved selected divisors, no prime claims.

Four balanced, pairwise-coprime odd blocks yield 81 distinct known divisors of
x^2 and 40 selected right-triangle partners. Composite blocks can hide further
divisors: this is explicitly a partial search at each input, not a factorization.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time

import gmpy2

VERSION = "coprime-balanced-blocks-v1"
SELECTION_SCOPE = "40 selected partners from four coprime odd integer blocks; hidden divisors not enumerated; no primality or full-input coverage claim"


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()


def encode(value):
    return "0x"+gmpy2.mpz(value).digits(16)


def _integer_bytes(value):
    n=int(value)
    return n.to_bytes(max(1,(n.bit_length()+7)//8),"big")


def _hash_integer(digest,value):
    raw=_integer_bytes(value)
    digest.update(len(raw).to_bytes(8,"big"));digest.update(raw)


def recipe(height,index,seed):
    if type(height) is not int or height<16 or height%4:
        raise ValueError("height must be decimal digits, a multiple of four >=16")
    if type(index) is not int or not 0<=index<1000:
        raise ValueError("index must be an integer in0..999")
    if not isinstance(seed,str) or not seed:
        raise ValueError("seed must be a nonempty string")
    return dict(version=VERSION,height=height,index=index,seed=seed)


def case_digest(x,blocks,construction_recipe):
    digest=hashlib.sha256(canonical(construction_recipe))
    for value in [*blocks,x]:_hash_integer(digest,value)
    return digest.hexdigest()


def verify_blocks(x,blocks):
    x=gmpy2.mpz(x);blocks=tuple(gmpy2.mpz(v) for v in blocks)
    if len(blocks)!=4 or any(b<=1 or b%2==0 for b in blocks):
        raise ValueError("Exactly four positive odd blocks greater than one required")
    product=gmpy2.mpz(1)
    for block in blocks:
        if gmpy2.gcd(block,product)!=1:
            raise ValueError("Blocks are not pairwise coprime")
        product*=block
    if product!=x:raise ValueError("Block product disagrees with x")
    return blocks


def generate_blocks(height,index,seed,*,max_attempts_per_block=10000,deadline_monotonic=None):
    """Return mpz x/blocks, immutable recipe, digest and exact proof metadata.

    SHAKE rejection samples odd blocks in [.8,.95)*10^(height/4). The
    non-overlapping case recipes replace a reused factor bank. Coprimality
    conditioning and product construction still define a selected population.
    """
    specification=recipe(height,index,seed)
    if type(max_attempts_per_block) is not int or max_attempts_per_block<1:
        raise ValueError("Positive integer attempt limit required")
    start=time.monotonic();cpu0=time.process_time()
    digits=height//4
    ten=gmpy2.mpz(10)**(digits-2)
    low,high=80*ten,95*ten
    first=low+1  # low is even; all selected values are odd.
    count=(high-1-first)//2+1
    width=count.bit_length();byte_count=(width+7)//8
    mask=(1<<width)-1
    blocks=[];attempts=[];range_rejections=[];gcd_rejections=[]
    product=gmpy2.mpz(1)
    for slot in range(4):
        rejected_range=0;rejected_gcd=0
        for attempt in range(max_attempts_per_block):
            if deadline_monotonic is not None and time.monotonic()>=deadline_monotonic:
                raise TimeoutError("Frozen block recipe exceeded its generation deadline; no substitute case")
            tag={**specification,"slot":slot,"attempt":attempt}
            random=int.from_bytes(hashlib.shake_256(canonical(tag)).digest(byte_count),"big") & mask
            if random>=count:
                rejected_range+=1;continue
            block=first+2*gmpy2.mpz(random)
            if gmpy2.gcd(block,product)!=1:
                rejected_gcd+=1;continue
            assert low<=block<high and block%2==1
            blocks.append(block);product*=block
            attempts.append(attempt+1);range_rejections.append(rejected_range);gcd_rejections.append(rejected_gcd)
            break
        else:
            raise RuntimeError("Frozen block recipe exhausted its attempt budget; no substitute case")
    verify_blocks(product,blocks)
    upper=gmpy2.mpz(10)**height
    assert upper//10<=product<upper
    metadata=dict(proof_kind="EXACT_BLOCK_PRODUCT_AND_PAIRWISE_COPRIMALITY",
        primality_claim=False,complete_prime_factorization_known=False,all_partners_enumerated=False,
        known_selected_divisors=81,selected_partners=40,selected_pairs=780,
        selected_primitive_physical_pairs=504,selection_scope=SELECTION_SCOPE,
        block_decimal_digits=digits,input_decimal_digits=height,
        attempts_per_block=attempts,range_rejections_per_block=range_rejections,
        gcd_rejections_per_block=gcd_rejections,
        generation_wall_seconds=time.monotonic()-start,generation_cpu_seconds=time.process_time()-cpu0)
    return dict(x=product,blocks=blocks,recipe=specification,proof_metadata=metadata,
                digest=case_digest(product,blocks,specification))


def selected_partners(x,blocks):
    """Small-control/reference construction of all 40 selected partners."""
    x=gmpy2.mpz(x);blocks=verify_blocks(x,blocks)
    divisors=[gmpy2.mpz(1)]
    for b in blocks:divisors=[d*b**e for d in divisors for e in (0,1,2)]
    if len(set(divisors))!=81:raise ArithmeticError("Selected divisor uniqueness failed")
    square=x*x
    rows=[]
    for d in divisors:
        if d<x:
            if square%d:raise ArithmeticError("Selected divisor is not a divisor of x squared")
            complement=square//d
            y=(complement-d)//2;diagonal=(complement+d)//2
            if y<=0 or y%4 or x*x+y*y!=diagonal*diagonal:
                raise ArithmeticError("Right-triangle witness failed")
            rows.append((y,d,diagonal))
    if len(rows)!=40:raise ArithmeticError("Expected40selected partners")
    return sorted(rows)


def serializable(case,include_values=False):
    out={key:case[key] for key in ("recipe","digest","proof_metadata")}
    out["x_bits"]=case["x"].bit_length()
    out["block_bits"]=[b.bit_length() for b in case["blocks"]]
    if include_values:
        out["x_hex"]=encode(case["x"]);out["blocks_hex"]=[encode(b) for b in case["blocks"]]
    return out


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--height",type=int,required=True)
    parser.add_argument("--index",type=int,default=0)
    parser.add_argument("--seed",default="extreme-blocks-20260911-v1")
    parser.add_argument("--output",type=Path)
    parser.add_argument("--include-values",action="store_true")
    args=parser.parse_args()
    out=serializable(generate_blocks(args.height,args.index,args.seed),args.include_values)
    raw=canonical(out)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_bytes(raw)
    print(json.dumps({k:v for k,v in out.items() if k not in ("x_hex","blocks_hex")},sort_keys=True))


if __name__=="__main__":main()
