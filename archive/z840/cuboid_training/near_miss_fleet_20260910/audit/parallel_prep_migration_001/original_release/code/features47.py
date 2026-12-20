"""Version2 pre-search feature schema; no model, GPU or search calls."""
import math

RESIDUES=(3,5,7,11,13,17,19,23,29,31,37,41,43)
SLOTS=13
FEATURE_NAMES=['log2_x','distinct_primes','exponent_sum','max_exponent',
 'log2_tau_x_squared','log2_partners_plus1','log2_pairs_plus1','prime_log_entropy'] + [
 name for i in range(SLOTS) for name in (f'factor_log2_{i:02}',f'factor_exponent_{i:02}')] + [f'x_residue_{p}' for p in RESIDUES]
LEGACY_NAMES=[n for n in FEATURE_NAMES if n not in ('factor_log2_12','factor_exponent_12')]


def log2_integer(n):
    n=int(n)
    if n<=0:raise ValueError('Positive integer required')
    shift=max(0,n.bit_length()-53)
    return math.log2(n>>shift)+shift


def features_for(x,factors):
    x=int(x);factors=sorted((int(p),int(e)) for p,e in factors)
    if not 3<=x<(1<<57) or x%2!=1:raise ValueError('Expected odd3<=x<2^57')
    if (not factors or len(factors)>SLOTS or len({p for p,e in factors})!=len(factors)
        or any(p<3 or p%2==0 or e<1 for p,e in factors) or math.prod(p**e for p,e in factors)!=x):
        raise ValueError('Factor feature integrity failure')
    tau=math.prod(2*e+1 for _,e in factors);partners=(tau-1)//2;lx=log2_integer(x)
    shares=[e*log2_integer(p)/lx for p,e in factors]
    values=[lx,len(factors),sum(e for _,e in factors),max(e for _,e in factors),
        log2_integer(tau),log2_integer(partners+1),log2_integer(partners*(partners-1)//2+1),
        -sum(q*math.log2(q) for q in shares)]
    for i in range(SLOTS):values.extend([log2_integer(factors[i][0]),factors[i][1]] if i<len(factors) else [0,0])
    values.extend((x%p)/p for p in RESIDUES)
    result=dict(zip(FEATURE_NAMES,values,strict=True))
    if not all(math.isfinite(float(v)) for v in result.values()):raise ValueError('Nonfinite feature')
    return result


def upgrade_legacy(features):
    if set(features)!=set(LEGACY_NAMES) or int(features['distinct_primes'])>12:
        raise ValueError('Expected complete eligible45-feature legacy row')
    return {n:features.get(n,0) for n in FEATURE_NAMES}


def legacy_projection(features):
    if set(features)!=set(FEATURE_NAMES):raise ValueError('Expected47-feature row')
    if int(features['distinct_primes'])>12 or features['factor_log2_12']!=0 or features['factor_exponent_12']!=0:
        raise ValueError('13-factor input is ineligible for45-feature frozen baseline')
    return {n:features[n] for n in LEGACY_NAMES}
