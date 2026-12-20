"""Certified coefficient cap for the ORIGINAL direct Euler z(P) map.

This deliberately does not call the C_P parameter-map Kmap bound.
"""
from fractions import Fraction as F
from hashlib import sha256
from math import isqrt
from pathlib import Path
from time import perf_counter
import json
from gram_height_certificate import build_gram,verify_gram
from height_certificate import ceil_log2
from paired_models import axis_model,point_bits,Incomplete

def cap_from_certificate(cert,model,seeds,offsets,body_max):
    if type(body_max)is not int or not 0<body_max<1<<4096:raise ValueError('positive bounded body_max required')
    actual,recorded=verify_gram(cert)
    if actual!=model or tuple(map(tuple,recorded))!=tuple(map(tuple,seeds)):
        raise ValueError('certificate differs from actual normalized model/seeds')
    if not 1<=len(offsets)<=8:raise ValueError('offset count capability')
    for T in offsets:
        if point_bits(T)>4096 or not model.contains(T):raise ValueError('invalid bounded offset')
        if model.multiply(24,T) is not None:raise Incomplete('non-torsion offset needs affine direct-map certificate')
    upper=6*ceil_log2(body_max)+ceil_log2(cert['duplication']['C'])
    multiplier=2*cert['gershgorin_lower'];rhs=4**cert['steps']*upper
    if multiplier<=0:raise Incomplete('no positive certified Gram lower bound')
    radius_squared=rhs//multiplier
    return {'coefficient_abs_max':isqrt(radius_squared),'coefficient_sum_squares_max':radius_squared,
            'body_max':str(body_max),'integer_inequality':{'sum_squares_multiplier':multiplier,'right_side':rhs},
            'formula':'direct Euler z(P)^2=x(2P); q=2hhat/log2 <= (6ceil_log2H+Cbits)/12',
            'offsets_verified_torsion':[None if T is None else list(map(str,T)) for T in offsets],
            'actual_candidate_height_certificate':False,'full_basis_claimed':False}

def prepare_cap(config,data,options):
    started=perf_counter();requested=options.bound
    info={'mode':options.height_cap,'requested_bound':requested,'effective_bound':requested,
          'body_max':str(options.body_max),'full_basis_claimed':False,
          'complete_supplied_subgroup_within_body_bound':False}
    if options.height_cap=='off':return info,None
    try:
        if not options.body_max:raise ValueError('height clipping requires --body-max')
        m,n=config['fiber'];model=axis_model(m,n,'P');seeds=data['seeds']
        if data['face']!=(model.U,model.V,model.W):raise ValueError('direct model/face mismatch')
        offsets=[None]+([data['torsion']] if options.torsion=='both' else [])
        if options.height_certificate:
            path=Path(options.height_certificate)
            if path.stat().st_size>4*1024*1024:raise ValueError('certificate size cap')
            raw=path.read_bytes();cert=json.loads(raw)
            info['certificate_file_sha256']=sha256(raw).hexdigest()
        else:
            cert=build_gram(model,list(seeds),steps=4)
            info['certificate_built_in_run']=True
        cap=cap_from_certificate(cert,model,seeds,offsets,options.body_max)
        info['certificate']=cap
        info['effective_bound']=min(requested,cap['coefficient_abs_max'])
        info['complete_supplied_subgroup_within_body_bound']=requested>=cap['coefficient_abs_max']
        return info,cert
    except Exception as exc:
        if options.height_cap=='on':raise Incomplete('required direct-map height certificate: '+str(exc)) from exc
        info['fallback']=type(exc).__name__+': '+str(exc)
        return info,None
    finally:info['seconds']=perf_counter()-started
