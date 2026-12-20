"""Exact target-centered minima on a selected divisor construction.

Each target uses a monotone two-pointer walk of pair sums. Physical pair-tail
counts and primitive-only minima are deliberately not computed. COMPLETE means
exact global absolute, relative and aligned-prefix minima in the constructed
partner set, never all partners of x unless independently proved elsewhere.

Comparison/witness/candidate helpers are unchanged from frozen GMP core
1e684a6781452c00fabf97cd3b5453b3337595be898148a968d2620284beaf65.
"""
import hashlib
import json
import time
import gmpy2

VERSION="gmp-target-walk-v1"
THRESHOLDS=(30,40,50,60,70,80,90,100)
METRICS=("absolute_residual","relative_fracT","msb_fraction")

def integer(value):
    if isinstance(value, bool):
        raise ValueError("Boolean is not an integer input")
    if isinstance(value, str):
        return gmpy2.mpz(value, 16 if value.lower().lstrip('-').startswith('0x') else 10)
    if not isinstance(value, (int, gmpy2.mpz)):
        raise ValueError("Expected an exact integer or integer string")
    return gmpy2.mpz(value)

def encode(value):
    value = integer(value)
    return ("-0x" if value < 0 else "0x") + abs(value).digits(16)

def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()

def _hash(value):
    return hashlib.sha256(_canonical(value)).hexdigest()

def _small_int(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(name + " must be an integer >= " + str(minimum))
    return value

def _positive_fraction_cmp(an, ad, bn, bd):
    # An L-bit positive times an M-bit positive has L+M-1 or L+M
    # bits. Nonoverlapping ranges decide the order without materializing
    # multi-million-bit products. The overlap case still uses exact GMP.
    if an == 0 or bn == 0:
        return (an > bn)-(an < bn)
    left_bits = an.bit_length()+bd.bit_length()
    right_bits = bn.bit_length()+ad.bit_length()
    if left_bits >= right_bits+2:
        return 1
    if right_bits >= left_bits+2:
        return -1
    if max(left_bits, right_bits) > 512:
        # If q=floor(v/2^s), q*2^s <= v < (q+1)*2^s.
        # Products of the four 64-bit heads give rigorous enclosing intervals.
        # No float estimate is used. Overlap goes to the exact fallback.
        vals = (an, bd, bn, ad)
        shifts = tuple(max(0, v.bit_length()-64) for v in vals)
        heads = tuple(int(v >> s) for v, s in zip(vals, shifts))
        llo, lhi = heads[0]*heads[1], (heads[0]+1)*(heads[1]+1)
        rlo, rhi = heads[2]*heads[3], (heads[2]+1)*(heads[3]+1)
        shift = shifts[0]+shifts[1]-shifts[2]-shifts[3]
        if shift >= 0:
            llo <<= shift; lhi <<= shift
        else:
            rlo <<= -shift; rhi <<= -shift
        if lhi <= rlo:
            return -1
        if rhi <= llo:
            return 1
    left, right = an*bd, bn*ad
    return (left > right)-(left < right)

def _fraction_cmp(a, b):
    an, ad, bn, bd = a[0], a[1], b[0], b[1]
    # Ratios extremely near 1 defeat any fixed leading-head interval. For
    # comparable operand bit lengths, try exact offsets from 1 instead:
    # an/ad - bn/bd = (an-ad)/ad - (bn-bd)/bd.
    # This exposes tiny complements in widely separated factor families.
    if an and bn and abs(an.bit_length()-ad.bit_length()) <= 1 and abs(bn.bit_length()-bd.bit_length()) <= 1:
        ac, bc = an-ad, bn-bd
        if (ac < 0) != (bc < 0):
            return -1 if ac < 0 else 1
        if max(abs(ac).bit_length()-an.bit_length(), abs(bc).bit_length()-bn.bit_length()) < -1:
            return _positive_fraction_cmp(abs(ac), ad, abs(bc), bd) * (-1 if ac < 0 else 1)
    return _positive_fraction_cmp(an, ad, bn, bd)

def _prefix_cmp(a, b):
    left, right = a[2]*b[3], b[2]*a[3]
    return (right > left)-(right < left)

def better(a, b, metric):
    if b is None:
        return True
    for ordering in ((0, 1, 2), (1, 0, 2), (2, 1, 0))[metric]:
        cmp = ((a[0] > b[0])-(a[0] < b[0])) if ordering == 0 else _fraction_cmp(a, b) if ordering == 1 else _prefix_cmp(a, b)
        if cmp:
            return cmp < 0
    return a[4:] < b[4:]

def verify_candidate(x, y, z):
    x, y, z = map(integer, (x, y, z))
    norms = (x*x+y*y, x*x+z*z, y*y+z*z, x*x+y*y+z*z)
    roots = tuple(gmpy2.isqrt(n) for n in norms)
    flags = tuple(r*r == n for r, n in zip(roots, norms))
    return {"verified": min(x, y, z) > 0 and len({x, y, z}) == 3 and all(flags),
            "edges": (x, y, z), "roots": roots, "square_flags": flags}

def _candidate(x, rows, rec, callback):
    i, j, k = rec[4:]
    y, z, c = (rows[t][0] for t in (i, j, k))
    raw = {"phase": "EXACT_ZERO_PENDING", "x": x, "y": y, "z": z, "target": c,
           "indices": (i, j, k), "coverage_credit": False}
    if callback is not None:
        callback(raw)  # Must durably persist before any formatting/verification.
    checked = verify_candidate(x, y, z)
    raw = {**raw, **checked, "phase": "EXACT_ZERO_VERIFIED" if checked["verified"] else "EXACT_ZERO_VERIFICATION_FAILED"}
    if callback is not None:
        callback(raw)
    return {"phase": raw["phase"], "verified": checked["verified"], "indices": [i, j, k],
            "edges_hex": [encode(v) for v in checked["edges"]], "target_hex": encode(c),
            "roots_hex": [encode(v) for v in checked["roots"]], "square_flags": list(checked["square_flags"])}

def _gcd_all(values):
    result = gmpy2.mpz(0)
    for value in values:
        result = gmpy2.gcd(result, value)
    return result

def format_record(x, rows, rec):
    if rec is None:
        return None
    delta, target, matched, width, i, j, k = rec
    y, z, c = (rows[t][0] for t in (i, j, k))
    labels = tuple(rows[t][1] for t in (i, j, k))
    norm = y*y+z*z
    if abs(norm-c*c) != 16*delta or c*c != 16*target:
        raise ArithmeticError("Winning witness reconstruction failed")
    fraction_gcd = gmpy2.gcd(delta, target)
    physical = (x, y, z)
    geometry = (x, y, z, c)
    physical_gcd, geometry_gcd = _gcd_all(physical), _gcd_all(geometry)
    comparison_gcd, label_gcd = _gcd_all((y, z, c)), _gcd_all(labels)
    primitive_physical = sorted(v//physical_gcd for v in physical)
    primitive_geometry = [x//geometry_gcd, *sorted((y//geometry_gcd, z//geometry_gcd)), c//geometry_gcd]
    normalized_labels = [*sorted((labels[0]//label_gcd, labels[1]//label_gcd)), labels[2]//label_gcd]
    # Only the display estimate uses floating point; GMP logs never choose winners.
    bits = None if delta == 0 else float(gmpy2.log2(target)-gmpy2.log2(delta))
    return {"indices": [i, j, k], "x_hex": encode(x), "y_hex": encode(y), "z_hex": encode(z), "c_hex": encode(c),
            "labels_hex": [encode(v) for v in labels], "signed_delta_hex": encode(norm-c*c),
            "absolute_residual_hex": encode(16*delta), "target_square_hex": encode(16*target),
            "relative_numerator_hex": encode(delta//fraction_gcd), "relative_denominator_hex": encode(target//fraction_gcd),
            "matched_leading_bits": matched, "leading_bit_width": width, "approximate_closeness_bits": bits,
            "physical_gcd_hex": encode(physical_gcd), "primitive_edges_hex": [encode(v) for v in primitive_physical],
            "geometry_gcd_hex": encode(geometry_gcd), "primitive_geometry_hex": [encode(v) for v in primitive_geometry],
            "geometry_fingerprint": _hash(["geometry-v1", *[encode(v) for v in primitive_geometry]]),
            "physical_fingerprint": _hash(["physical-v1", *[encode(v) for v in primitive_physical]]),
            "comparison_gcd_hex": encode(comparison_gcd), "primitive_comparison_residual_hex": encode(16*delta//(comparison_gcd*comparison_gcd)),
            "label_content_hex": encode(label_gcd), "normalized_labels_hex": [encode(v) for v in normalized_labels],
            "divisor_family_fingerprint": _hash(["divisor-family-v1", *[encode(v) for v in normalized_labels]]),
            "prefix_scope": "nearest distinct targets on each side only"}


def validate_components(x, components):
    x=integer(x);out=[];product=gmpy2.mpz(1);tau=1
    for entry in components.items() if isinstance(components,dict) else components:
        base,exponent=entry if isinstance(entry,(tuple,list)) else (entry,1)
        base=integer(base);_small_int(exponent,"component exponent",1)
        if base<3 or not base&1 or gmpy2.gcd(base,product)!=1:
            raise ValueError("Components must be odd, >1, and pairwise coprime")
        product*=base**exponent;tau*=2*exponent+1;out.append((base,exponent))
    if not out or product!=x:
        raise ValueError("Component product differs from x")
    return x,sorted(out),(tau-1)//2


def build_partners(x, components):
    divisors=[gmpy2.mpz(1)]
    for base,exponent in components:
        powers=[base**k for k in range(2*exponent+1)]
        divisors=[d*p for d in divisors for p in powers]
    x2=x*x;rows=[]
    for d in divisors:
        if d>=x:continue
        complement,remainder=divmod(x2,d)
        y,h=(complement-d)//2,(complement+d)//2
        if remainder or y<=0 or y%4 or x2+y*y!=h*h:
            raise ArithmeticError("Selected partner identity failed")
        rows.append((y,d,h))
    rows.sort();squares=[(r[0]//4)**2 for r in rows]
    if any(a>=b for a,b in zip(squares,squares[1:])):
        raise ArithmeticError("Selected squares must be strictly increasing")
    return rows,squares


def comparison(squares,i,j,k):
    norm,target=squares[i]+squares[j],squares[k]
    width=max(norm.bit_length(),target.bit_length())
    return (abs(norm-target),target,width-(norm^target).bit_length(),width,i,j,k)


def _target_minima(squares,k,on_zero=None):
    """Return closest below/above sums, honoring exact (i,j) tie order.

    If N<T, every smaller right index in the current row is strictly worse
    below T, so that row can be discarded. If N>T, every larger left index
    in the current column is strictly worse above T, so discard the column.
    Strictly increasing entries ensure all tied nearest sums are visited.
    """
    n=len(squares)
    if n<3:return [],0
    available=[i for i in range(n) if i!=k]
    low_i,low_j=available[:2];high_i,high_j=available[-2:]
    target=squares[k]
    minimum=squares[low_i]+squares[low_j];maximum=squares[high_i]+squares[high_j]
    if target<=minimum:
        rec=comparison(squares,low_i,low_j,k)
        if rec[0]==0 and on_zero is not None:on_zero(rec)
        return [rec],1
    if target>=maximum:
        rec=comparison(squares,high_i,high_j,k)
        if rec[0]==0 and on_zero is not None:on_zero(rec)
        return [rec],1
    lo,hi=0,len(available)-1;below=above=None;steps=0
    while lo<hi:
        i,j=available[lo],available[hi];norm=squares[i]+squares[j];steps+=1
        if norm<target:
            if below is None or norm>below[0] or (norm==below[0] and (i,j)<below[1:]):
                below=(norm,i,j)
            lo+=1
        elif norm>target:
            if above is None or norm<above[0] or (norm==above[0] and (i,j)<above[1:]):
                above=(norm,i,j)
            hi-=1
        else:
            rec=comparison(squares,i,j,k)
            if on_zero is not None:on_zero(rec)
            # In non-candidate test use, keep walking to select the first tie.
            if above is None or above[0]!=target or (i,j)<above[1:]:above=(norm,i,j)
            lo+=1
    return [comparison(squares,v[1],v[2],k) for v in (below,above) if v is not None],steps


def _expected_steps(squares,targets):
    if len(squares)<3:return 0
    count=0;n=len(squares)
    for k in range(targets):
        first=[i for i in range(min(3,n)) if i!=k][:2]
        last=[i for i in range(n-1,max(-1,n-4),-1) if i!=k][:2]
        count+=1 if squares[k]<=squares[first[0]]+squares[first[1]] or squares[k]>=squares[last[0]]+squares[last[1]] else n-2
    return count


def _compact(x,rows,rec,keep_fraction=False):
    if rec is None:return None
    full=format_record(x,rows,rec)
    out={key:full[key] for key in ("indices","matched_leading_bits","leading_bit_width","approximate_closeness_bits",
         "geometry_fingerprint","physical_fingerprint","divisor_family_fingerprint","physical_gcd_hex")}
    out.update(absolute_residual_bits=(rec[0]<<4).bit_length(),primitive_physical=integer(full["physical_gcd_hex"])==1,
               exact_witness_recipe=True,prefix_scope="global aligned-prefix fraction over the selected partner set")
    if keep_fraction:
        out.update(relative_numerator_hex=full["relative_numerator_hex"],relative_denominator_hex=full["relative_denominator_hex"])
    return out


def reconstruct_witness(recipe,indices):
    if recipe.get("version")!=VERSION or recipe.get("full_partner_set") is not False:
        raise ValueError("Recipe scope/version mismatch")
    components=[(integer(v),e) for v,e in recipe["components_hex"]];x=gmpy2.mpz(1)
    for b,e in components:x*=b**e
    x,components,n=validate_components(x,components)
    if hashlib.sha256(encode(x).encode()).hexdigest()!=recipe["x_hex_sha256"]:
        raise ValueError("Recipe product fingerprint mismatch")
    rows,squares=build_partners(x,components)
    if len(indices)!=3 or any(type(i) is not int or not 0<=i<n for i in indices):raise ValueError("Invalid witness indices")
    i,j,k=indices
    if i>=j or k in(i,j):raise ValueError("Witness indices must be distinct")
    return format_record(x,rows,comparison(squares,i,j,k))


class _Found(Exception):
    def __init__(self,record,candidate):self.record,self.candidate=record,candidate


def score_components(x,components,*,thresholds=THRESHOLDS,progress=None,checkpoint=None,
                     candidate_callback=None,max_targets_this_call=None,checkpoint_targets=16,
                     partner_cap=5000,max_work_bytes=512<<20,max_seconds=None):
    """Exact three global minima on the supplied selected-divisor construction.

    No prime factorization is assumed. No pair-tail counts or primitive-only
    minima are reported. Progress/checkpoints occur between completed targets;
    False from progress pauses. A candidate callback receives raw GMP values.
    """
    start,cpu0=time.monotonic(),time.process_time()
    x,components,n=validate_components(x,components)
    thresholds=tuple(thresholds)
    if tuple(sorted(set(thresholds)))!=thresholds or any(type(v) is not int or not 0<=v<=1_000_000 for v in thresholds):raise ValueError("Invalid thresholds")
    for value,name,minimum in ((checkpoint_targets,"checkpoint_targets",1),(partner_cap,"partner_cap",1),(max_work_bytes,"max_work_bytes",1)):_small_int(value,name,minimum)
    if max_targets_this_call is not None:_small_int(max_targets_this_call,"max_targets_this_call")
    if max_seconds is not None and (not isinstance(max_seconds,(int,float)) or not 0<max_seconds<float('inf')):raise ValueError("max_seconds must be finite positive")
    recipe={"version":VERSION,"components_hex":[[encode(b),e] for b,e in components],"x_bits":x.bit_length(),
            "x_hex_sha256":hashlib.sha256(encode(x).encode()).hexdigest(),"full_partner_set":False,
            "divisor_scheme":"d=product(B_i**a_i),0<=a_i<=2e_i,d<x; sorted ascending y=(x*x/d-d)/2"}
    identity=_hash({"recipe":recipe,"thresholds":thresholds})
    estimate=(20*n+32)*((x.bit_length()+7)//8)+2048*n
    base={"version":VERSION,"recipe":recipe,"input_fingerprint":identity,"x_bits":x.bit_length(),
          "component_count":len(components),"selected_partners":n,"selected_pairs_total":n*(n-1)//2,
          "targets_total":n,"full_partner_set":False,"complete_scope":"SELECTED_COMPONENT_DIVISORS",
          "coverage_credit":False,"primality_claim":False,"estimated_peak_work_bytes":estimate,
          "pair_tail_counts":None,"primitive_only_minima":None,
          "scope_note":"Target walk steps are work measurements, not distinct pair/triple counts; no interval coverage"}
    if n>partner_cap or estimate>max_work_bytes:
        return {**base,"status":"HOLD","complete":False,"complete_selected_search":False,"reason":"CAPACITY",
                "targets_processed":0,"target_walk_steps":0,"limits":{"partners":partner_cap,"max_work_bytes":max_work_bytes}}
    rows,squares=build_partners(x,components)
    if len(rows)!=n:raise ArithmeticError("Selected partner census mismatch")
    prepared=time.monotonic();best=[None]*3;done=steps=0;candidate=None
    def zero(rec):raise _Found(rec,_candidate(x,rows,rec,candidate_callback))
    if checkpoint is not None:
        cp=dict(checkpoint);checksum=cp.pop("sha256",None)
        if checksum!=_hash(cp) or cp.pop("version",None)!=VERSION or cp.pop("identity",None)!=identity:raise ValueError("Checkpoint identity/checksum mismatch")
        if set(cp)!={"targets_processed","target_walk_steps","best_indices"}:raise ValueError("Checkpoint fields mismatch")
        done,steps=cp["targets_processed"],cp["target_walk_steps"]
        if type(done) is not int or not 0<=done<=n or type(steps) is not int or steps!=_expected_steps(squares,done) or len(cp["best_indices"])!=3:raise ValueError("Checkpoint work census mismatch")
        checked_targets={}
        for metric,indices in enumerate(cp["best_indices"]):
            if indices is None:continue
            if len(indices)!=3 or any(type(i) is not int or not 0<=i<n for i in indices):raise ValueError("Bad checkpoint indices")
            i,j,k=indices
            if i>=j or k in(i,j) or k>=done:raise ValueError("Checkpoint witness outside completed targets")
            try:
                if k not in checked_targets:checked_targets[k]=_target_minima(squares,k,zero)[0]
            except _Found as found:
                candidate=found.candidate;best=[found.record]*3;break
            if not any(tuple(indices)==v[4:] for v in checked_targets[k]):raise ValueError("Checkpoint witness is not a closest target-side pair")
            best[metric]=comparison(squares,i,j,k)
        if candidate is None and (done>0 and n>=3)!=all(v is not None for v in best):raise ValueError("Checkpoint minima missing")
    begin=done;end=n if max_targets_this_call is None else min(n,done+max_targets_this_call)
    if candidate is not None:end=done
    def snapshot(phase):
        cp={"version":VERSION,"identity":identity,"targets_processed":done,"target_walk_steps":steps,
            "best_indices":[list(v[4:]) if v is not None else None for v in best]}
        cp["sha256"]=_hash(cp)
        return {"phase":phase,"targets_processed":done,"targets_total":n,"target_walk_steps":steps,
                "wall_seconds":time.monotonic()-start,"checkpoint":cp}
    if candidate is None and progress is not None and progress(snapshot("PREPARED")) is False:end=done
    for k in range(begin,end):
        if max_seconds is not None and time.monotonic()-start>=max_seconds:break
        try:candidates,work=_target_minima(squares,k,zero)
        except _Found as found:
            candidate=found.candidate;best=[found.record]*3;break
        steps+=work
        for rec in candidates:
            for metric in range(3):
                if better(rec,best[metric],metric):best[metric]=rec
        done=k+1
        if progress is not None and done%checkpoint_targets==0 and progress(snapshot("SCORING")) is False:break
    status="CANDIDATE_FOUND" if candidate is not None else "COMPLETE" if done==n else "PAUSED"
    if candidate is None and steps!=_expected_steps(squares,done):raise ArithmeticError("Target walk census mismatch")
    event=None if candidate is not None else snapshot(status)
    scored=time.monotonic()
    result={**base,"status":status,"complete":status=="COMPLETE","complete_selected_search":status=="COMPLETE",
            "targets_processed":done,"target_walk_steps":steps,
            "best_by_metric":{name:_compact(x,rows,rec,metric==1) for metric,(name,rec) in enumerate(zip(METRICS,best))},
            "input_tail_flags":{str(b):None if best[1] is None else bool((best[1][0]<<b)<=best[1][1]) for b in thresholds},
            "candidate":candidate,"checkpoint":None if event is None else event["checkpoint"],
            "timing":{"preparation_seconds":prepared-start,"scoring_seconds":scored-prepared,
                      "total_wall_seconds":time.monotonic()-start,"total_cpu_seconds":time.process_time()-cpu0}}
    if progress is not None and event is not None:progress(event)
    return result
