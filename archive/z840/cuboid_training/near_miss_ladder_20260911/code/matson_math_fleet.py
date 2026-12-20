"""Bounded, exact Matson-style analysis; proved PARI factors, no campaign writes.

Domain: positive odd3<=x<2^136. Retain nonprimitive physical pairs. No cuboid-
only filter, body-height gate, or triangle rejection is applied. For each
unordered physical pair, examine the closest distinct target square on each
side of its sum. Return topK of THESE comparisons, not all target triples.
Rank by leading-prefix fraction descending, target-relative error ascending,
absolute residual ascending, then y,z,c ascending. Threshold is STRICT >.

Time budgets measure this thread's CPU time plus GP-reported child CPU time,
with a separate wall cap on each PARI request. Any capacity/time/factor failure is INCOMPLETE and
retains available records. A verified positive immediately returns
CANDIDATE_FOUND; the caller must durably preserve and independently verify it.
This module does not claim odd-edge interval coverage or emit alerts itself.
"""
from bisect import bisect_left
from fractions import Fraction
from math import gcd, isfinite, isqrt, lcm
import time
import hashlib
import importlib.util
from pathlib import Path

_CPU_CLOCK = getattr(time, 'thread_time', time.process_time)
_SMALL = (3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)
_MR_BASES = (2,325,9375,28178,450775,9780504,1795265022)
_MR_BASES_73 = (2,3,5,7,11,13,17,19,23,29,31,37)
# Sorenson and Webster, Strong Pseudoprimes to Twelve Prime Bases,
# Theorem 1.1: https://arxiv.org/pdf/1509.00864 . The bound is STRICT.
# These twelve bases determine primality unconditionally below psi_12.
_MR12_EXCLUSIVE_BOUND = 318665857834031151167461
X_EXCLUSIVE_BOUND = 1 << 136
_LEGACY_EXCLUSIVE_BOUND = 1 << 73
assert _LEGACY_EXCLUSIVE_BOUND < _MR12_EXCLUSIVE_BOUND
PARI_HELPER_SHA = '57ce199ae9026c47ea3872bfc25278763bd40dccd6ce41bda4c0238d0c2d8fad'
PARI_FACTOR_WALL_SECONDS = 60.0
_PARI_CACHE = None


def _pari_helper():
    global _PARI_CACHE
    if _PARI_CACHE is None:
        path=Path(__file__).with_name('pari_exact.py')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=PARI_HELPER_SHA:
            raise ArithmeticError('Exact PARI helper pin changed')
        spec=importlib.util.spec_from_file_location('pc_pari_exact_136',path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        _PARI_CACHE=module
    return _PARI_CACHE


def _pari_call(kind,n,budget):
    budget.check('pari_'+kind)
    remaining=budget.seconds-(_CPU_CLOCK()-budget.cpu0)
    started=time.monotonic()
    try:
        value,cpu_seconds=getattr(_pari_helper(),kind)(n,timeout=min(PARI_FACTOR_WALL_SECONDS,remaining))
    except Exception as exc:
        raise _Limit('pari_'+kind+'_incomplete:'+type(exc).__name__+': '+str(exc)) from exc
    # GP reports CPU milliseconds, including its terminal-factor primality
    # proofs. Charge child CPU to the existing budget/adapter timing formula.
    # The wall clock is independently bounded; its exact elapsed time is kept
    # by the pre-existing budget.wall0 / prepared wall timestamps.
    budget.cpu0-=cpu_seconds
    budget.check('pari_'+kind+'_complete')
    return value


class _Limit(Exception):
    pass


class _Budget:
    def __init__(self,seconds):
        self.cpu0=_CPU_CLOCK();self.wall0=time.monotonic();self.seconds=seconds;self.ops=0
    def check(self,stage):
        if _CPU_CLOCK()-self.cpu0>=self.seconds:
            raise _Limit('cpu_time_budget:'+stage)
    def tick(self,stage):
        self.ops+=1
        if self.ops%64==0:self.check(stage)


def _prime(n,budget):
    budget.check('primality')
    if type(n) is not int:raise TypeError('integer primality input required')
    if n<2:return False
    if n>=X_EXCLUSIVE_BOUND:raise ValueError('primality domain requires n<2^136')
    if n%2==0:return n==2
    if n>=_LEGACY_EXCLUSIVE_BOUND:return _pari_call('is_prime',n,budget)
    d=n-1;s=0
    while d%2==0:s+=1;d//=2
    for a in (_MR_BASES if n<1<<64 else _MR_BASES_73):
        if a%n==0:continue
        v=pow(a,d,n)
        if v in (1,n-1):continue
        for _ in range(s-1):
            v=v*v%n
            if v==n-1:break
        else:return False
    return True


def _rho(n,budget):
    """Deterministic-seed Brent rho; MR certifies each terminal factor."""
    for attempt in range(1,33):
        budget.check('factorization')
        y=2+attempt;c=2*attempt+1;r=1;g=1
        while g==1:
            x=y
            for _ in range(r):
                y=(y*y+c)%n;budget.tick('factorization')
            k=0
            while k<r and g==1:
                ys=y;q=1
                for _ in range(min(64,r-k)):
                    y=(y*y+c)%n;q=q*abs(x-y)%n;budget.tick('factorization')
                g=gcd(q,n);k+=64
            r*=2
        if g==n:
            g=1
            while g==1:
                ys=(ys*ys+c)%n;g=gcd(abs(x-ys),n);budget.tick('factorization')
        if 1<g<n:return g
    raise _Limit('deterministic_factor_attempt_cap')


def _factor(x,budget):
    if type(x) is not int or not 3<=x<X_EXCLUSIVE_BOUND or x%2==0:
        raise ValueError('odd integer3<=x<2^136 required')
    if x>=_LEGACY_EXCLUSIVE_BOUND:return _pari_call('factor',x,budget)
    result={};n=x
    for p in _SMALL:
        budget.check('trial_division')
        while n%p==0:result[p]=result.get(p,0)+1;n//=p
    pending=[n] if n>1 else []
    while pending:
        n=pending.pop();budget.check('factorization')
        if _prime(n,budget):result[n]=result.get(n,0)+1
        else:
            d=_rho(n,budget);pending.extend((d,n//d))
    product=1
    for p,e in result.items():
        if not _prime(p,budget):raise ArithmeticError('terminal factor failed primality')
        product*=p**e
    if product!=x:raise ArithmeticError('factor product mismatch')
    return dict(sorted(result.items()))


def nearest_target_indices(sorted_square16,N16,physical_i,physical_j):
    """Closest target on each side; skip only the two physical indices.

    The supplied array must be strictly increasing. At exact equality the
    equal target is returned, together with the strict predecessor if any.
    """
    k=bisect_left(sorted_square16,N16)
    low=k-1;high=k;n=len(sorted_square16)
    while low>=0 and low in (physical_i,physical_j):low-=1
    while high<n and high in (physical_i,physical_j):high+=1
    return tuple(i for i in (low,high) if 0<=i<n)


def _fraction(q):
    return dict(numerator=str(q.numerator),denominator=str(q.denominator))


def _verify_candidate(x,y,z,origin):
    if min(x,y,z)<=0 or len({x,y,z})!=3:return None
    norms=(x*x+y*y,x*x+z*z,y*y+z*z,x*x+y*y+z*z)
    rs=tuple(isqrt(v) for v in norms)
    if any(r*r!=v for r,v in zip(rs,norms)):return None
    g=gcd(x,gcd(y,z))
    return dict(status='EXACT_VERIFIED_CANDIDATE_PENDING_INDEPENDENT_VERIFICATION',
                origin=origin,edges=list(map(str,(x,y,z))),diagonals=list(map(str,rs)),
                integer_lengths=list(map(str,(x,y,z,*rs))),gcd_physical=str(g),
                primitive_edges=list(map(str,(x//g,y//g,z//g))))


def _family(a,b,c,xfactors):
    """Exact algebraic triage; no new factorization of labels or discriminant."""
    H=(a*b*c)**2;A=(a*a+b*b)*c*c-a*a*b*b;beta=a*a+b*b-c*c
    W=(a*a+b*b)*(a*a-c*c)*(b*b-c*c)
    if H-A*beta!=W or A%8!=1:raise ArithmeticError('odd-label algebra mismatch')
    g=gcd(a,gcd(b,c));label_exponents=[];maxes={};K=1
    for label in (a,b,c):
        rest=label;row={}
        for p,e in xfactors.items():
            k=0
            while rest%p==0:rest//=p;k+=1
            if k>2*e:raise ArithmeticError('label valuation exceeds x square')
            if k:row[p]=k;maxes[p]=max(maxes.get(p,0),k)
        if rest!=1:raise ArithmeticError('label outside supplied factor support')
        label_exponents.append(row)
    for p,e in maxes.items():K*=p**((e+1)//2)
    first=(max(a,b,c)//K)+1
    if first%2==0:first+=1
    result=dict(labels_normalized=list(map(str,(a//g,b//g,c//g))),label_content=str(g),
                A=str(A),H=str(H),beta=str(beta),W=str(W),
                lattice_K=str(K),lattice_odd_spacing=str(2*K),first_positive_label_lattice_x=str(K*first),
                ordered_physical_chart=c<min(a,b),relative_limit=_fraction(Fraction(A,a*a*b*b)),
                rational_T_roots=[],rational_x_roots=[],ray_cache_valid=False)
    if W<0:
        result.update(status='NO_REAL_T',ray_cache_valid=True);return result,[]
    r=isqrt(W);result['W_floor_root']=str(r)
    if r*r!=W:
        result.update(status='NO_RATIONAL_T',ray_cache_valid=True);return result,[]
    ts=sorted({Fraction(H+s*a*b*c*r,A) for s in (-1,1)})
    result['rational_T_roots']=[_fraction(v) for v in ts]
    xs=[];found=[]
    for T in ts:
        if T<=0:continue
        u,v=isqrt(T.numerator),isqrt(T.denominator)
        if u*u!=T.numerator or v*v!=T.denominator:continue
        x=Fraction(u,v);xs.append(x)
        y,z,target=(abs((T/d-d)/2) for d in (a,b,c))
        if not y or not z or y==z or y*y+z*z!=target*target:continue
        scale=lcm(x.denominator,y.denominator,z.denominator)
        candidate=_verify_candidate(int(x*scale),int(y*scale),int(z*scale),'family_rational_root')
        if candidate is None:raise ArithmeticError('rational-root reconstruction failed')
        found.append(candidate)
        break
    result['rational_x_roots']=[_fraction(v) for v in xs]
    result.update(status='RATIONAL_X_ROOTS_PRESENT' if xs else 'NO_RATIONAL_X',ray_cache_valid=not xs)
    return result,found


def _record(x,ys,zs,cs,xfactors,with_family=True):
    y,a,dy=ys;z,b,dz=zs;c,d,dc=cs
    N=y*y+z*z;T=c*c;delta=N-T
    if (N|T)%16:raise ArithmeticError('nonintegral /16 comparison')
    P,Q=N//16,T//16;L=max(P.bit_length(),Q.bit_length());M=L-(P^Q).bit_length()
    body=x*x+N;norms=(x*x+y*y,x*x+z*z,N,body)
    roots=tuple(isqrt(v) for v in norms)
    record=dict(x=str(x),y=str(y),z=str(z),c=str(c),labels=dict(a=str(a),b=str(b),c=str(d)),
                signed_delta=str(delta),absolute_delta=str(abs(delta)),relative_fracT=_fraction(Fraction(abs(delta),T)),
                norm=str(N),target_square=str(T),norm_div16=str(P),target_square_div16=str(Q),
                msb=dict(matched=M,width=L,percent=100*M/L),gcd_physical=str(gcd(x,gcd(y,z))),
                triangle_compatible=max(y,z)<c<y+z,physical_face_diagonals=list(map(str,(dy,dz))),
                target_body_diagonal=str(dc),four_square_flags=[r*r==v for r,v in zip(roots,norms)],
                comparison_scope='distinct Sx members; no PC-only pruning')
    if x*x+c*c!=dc*dc or x*x+y*y!=dy*dy or x*x+z*z!=dz*dz:
        raise ArithmeticError('partner identity failed')
    if body-dc*dc!=delta:raise ArithmeticError('coherent body residual mismatch')
    found=[]
    if with_family:record['family'],found=_family(a,b,d,xfactors)
    else:record['family']=dict(status='NOT_COMPUTED_FOR_THIS_RECORD')
    return record,found


def _validate(x,pair_cap,partner_cap,time_budget_s,top_k,threshold):
    if type(x) is not int or not 3<=x<X_EXCLUSIVE_BOUND or x%2==0:raise ValueError('odd integer3<=x<2^136 required')
    for name,value,limit in (('pair_cap',pair_cap,10**10),('partner_cap',partner_cap,10**6),('top_k',top_k,1000)):
        if type(value) is not int or not 0<=value<=limit:raise ValueError('invalid '+name)
    if isinstance(time_budget_s,bool) or not isinstance(time_budget_s,(int,float)) or not isfinite(time_budget_s) or time_budget_s<0:
        raise ValueError('finite nonnegative CPU time budget required')
    if threshold is None:return None
    if isinstance(threshold,bool) or not isinstance(threshold,(int,float)) or not isfinite(threshold) or not 0<=threshold<=100:
        raise ValueError('threshold must be0..100 or None')
    return Fraction(str(threshold))


def _base(x,budget,scope):
    return dict(status='COMPLETE',complete=True,x=str(x),records=[],verified_candidates=[],factors=None,
                best_by_metric=dict(absolute_residual=None,relative_fracT=None,msb_fraction=None),
                counts=dict(partners_expected=None,partners_generated=0,pairs_total=None,pairs_processed=0,
                            target_comparisons=0,threshold_comparisons=0),incomplete_reason=None,
                scope=scope,budget_clock=('thread_cpu_plus_PARI_reported_CPU_ms; PARI_wall_cap60s' if x>=_LEGACY_EXCLUSIVE_BOUND else ('thread_cpu' if hasattr(time,'thread_time') else 'process_cpu')))


def _finish(result,budget):
    result['cpu_seconds']=_CPU_CLOCK()-budget.cpu0;result['wall_seconds']=time.monotonic()-budget.wall0
    result['factor_iteration_ticks']=budget.ops
    return result


def analyze_x(x, *, pair_cap=200000, partner_cap=2048, time_budget_s=2.0,
              top_k=3, msb_min_percent=60):
    """Analyze one complete partner set subject to explicit CPU/work caps.

    ``msb_min_percent=None`` disables reporting threshold for oracle controls.
    COMPLETE means all physical pairs' nearest-on-each-side targets were
    checked, not all triples or a campaign coverage receipt. INCOMPLETE
    records are partial observations. No candidate is hidden by threshold.
    """
    threshold=_validate(x,pair_cap,partner_cap,time_budget_s,top_k,msb_min_percent)
    budget=_Budget(time_budget_s);result=_base(x,budget,'topK nearest-on-each-side comparisons only; NOT all threshold-passing triples; no interval credit')
    result['limits']=dict(pair_cap=pair_cap,partner_cap=partner_cap,time_budget_cpu_s=time_budget_s,top_k=top_k,msb_min_percent=msb_min_percent)
    factors=None;partners=[];best=[];counts=result['counts'];metric_raw={}
    def better(new,old,which):
        # (i,j,k,absolute_scaled_delta,target_scaled_square,matched,width).
        # Cross products avoid per-comparison Fraction allocations.
        if old is None:return True
        i,j,k,d,t,m,l=new;I,J,K,D,T,M,L=old
        relative=d*T-D*t;prefix=m*L-M*l
        tests=(d-D,relative,-prefix) if which=='absolute_residual' else ((relative,d-D,-prefix) if which=='relative_fracT' else (-prefix,relative,d-D))
        for v in tests:
            if v:return v<0
        return (i,j,k)<(I,J,K)
    try:
        budget.check('start');factors=_factor(x,budget);result['factors']=[[str(p),e] for p,e in factors.items()]
        tau=1
        for e in factors.values():tau*=2*e+1
        n=(tau-1)//2;counts['partners_expected']=n;counts['pairs_total']=n*(n-1)//2
        if n>partner_cap:raise _Limit('partner_cap')
        divisors=[1]
        for p,e in factors.items():
            new=[]
            for d in divisors:
                power=1
                for _ in range(2*e+1):new.append(d*power);power*=p;budget.tick('divisor_generation')
            divisors=new
        X=x*x
        for d in divisors:
            if d<x:
                v=X//d;partners.append(((v-d)//2,d,(v+d)//2))
        partners.sort();counts['partners_generated']=len(partners)
        if len(partners)!=n or any(y%4 for y,_,_ in partners):raise ArithmeticError('partner cardinality/parity mismatch')
        sq=[(y//4)**2 for y,_,_ in partners]
        if any(a>=b for a,b in zip(sq,sq[1:])):raise ArithmeticError('partner uniqueness failed')
        for i in range(n):
            for j in range(i+1,n):
                if counts['pairs_processed']>=pair_cap:raise _Limit('pair_cap')
                if counts['pairs_processed']%64==0:budget.check('pair_search')
                N=sq[i]+sq[j];NL=N.bit_length()
                for k in nearest_target_indices(sq,N,i,j):
                    counts['target_comparisons']+=1;T=sq[k];delta=N-T
                    if delta==0:
                        cand=_verify_candidate(x,partners[i][0],partners[j][0],'sampled_pair_exact_target')
                        if cand is None:raise ArithmeticError('exact target failed original squares')
                        rec,_=_record(x,partners[i],partners[j],partners[k],factors,False)
                        result.update(status='CANDIDATE_FOUND',complete=False,records=[rec],verified_candidates=[cand],
                                      best_by_metric={key:rec for key in result['best_by_metric']})
                        return _finish(result,budget)
                    L=max(NL,T.bit_length());M=L-(N^T).bit_length()
                    raw=(i,j,k,abs(delta),T,M,L)
                    for which in result['best_by_metric']:
                        if better(raw,metric_raw.get(which),which):metric_raw[which]=raw
                    if threshold is not None and 100*M*threshold.denominator<=threshold.numerator*L:continue
                    counts['threshold_comparisons']+=1
                    if top_k==0:continue
                    key=(-Fraction(M,L),Fraction(abs(delta),T),abs(delta)*16,partners[i][0],partners[j][0],partners[k][0])
                    if len(best)<top_k or key<best[-1][0]:
                        best.append((key,(i,j,k)));best.sort(key=lambda item:item[0]);del best[top_k:]
                counts['pairs_processed']+=1
        budget.check('search_complete')
    except _Limit as exc:
        result.update(status='INCOMPLETE',complete=False,incomplete_reason=str(exc))
    except (ArithmeticError,MemoryError) as exc:
        result.update(status='INCOMPLETE',complete=False,incomplete_reason=type(exc).__name__+': '+str(exc))
    # At most top_k tiny annotations after a budget stop; never restart search.
    try:
        cache={}
        for _,(i,j,k) in best:
            rec,found=_record(x,partners[i],partners[j],partners[k],factors)
            result['records'].append(rec);cache[i,j,k]=rec
            if found:
                result.update(status='CANDIDATE_FOUND',complete=False,verified_candidates=found)
                return _finish(result,budget)
        for which,raw in metric_raw.items():
            i,j,k=raw[:3]
            if (i,j,k) not in cache:
                cache[i,j,k]=_record(x,partners[i],partners[j],partners[k],factors,False)[0]
            result['best_by_metric'][which]=cache[i,j,k]
    except (ArithmeticError,MemoryError) as exc:
        result.update(status='INCOMPLETE',complete=False,incomplete_reason='annotation:'+type(exc).__name__)
    return _finish(result,budget)


def analyze_pair(x,y,z,c, *, time_budget_s=2.0):
    """One specified comparison, including Matson's large known fixture.

    This avoids pretending to exhaust its5.38million physical pairs. Inputs
    must be three distinct positive members of S_x; nonprimitive is allowed.
    """
    _validate(x,1,3,time_budget_s,1,None)
    if any(type(v) is not int or v<=0 for v in (y,z,c)) or len({y,z,c})!=3:
        raise ValueError('three distinct positive integer partners required')
    if any(v>(x*x-1)//2 for v in (y,z,c)):
        raise ValueError('supplied length exceeds the exact Sx maximum')
    budget=_Budget(time_budget_s);result=_base(x,budget,'ONE supplied physical pair and target only; no all-x or nearest-target claim')
    try:
        factors=_factor(x,budget);result['factors']=[[str(p),e] for p,e in factors.items()]
        entries=[]
        for v in (*sorted((y,z)),c):
            h=isqrt(x*x+v*v)
            if h*h!=x*x+v*v:raise ValueError('supplied length is not in S_x')
            d=h-v
            if not 0<d<x or x*x%d:raise ArithmeticError('supplied partner label invalid')
            entries.append((v,d,h))
        candidate=_verify_candidate(x,y,z,'specified_comparison')
        record,found=_record(x,*entries,factors,not bool(candidate))
        result['records']=[record];result['best_by_metric']={key:record for key in result['best_by_metric']}
        result['counts'].update(pairs_processed=1,target_comparisons=1)
        if candidate or found:result.update(status='CANDIDATE_FOUND',complete=False,verified_candidates=[candidate] if candidate else found)
        else:budget.check('specified_comparison_complete')
    except _Limit as exc:result.update(status='INCOMPLETE',complete=False,incomplete_reason=str(exc))
    except (ArithmeticError,MemoryError) as exc:result.update(status='INCOMPLETE',complete=False,incomplete_reason=type(exc).__name__+': '+str(exc))
    return _finish(result,budget)
