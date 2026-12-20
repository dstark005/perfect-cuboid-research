"""Integer certificates for a supplied subgroup with several MW directions.

Write q(P)=2*canonical_height(P)/log(2). The duplication certificate gives
|q(P)-h_x(2^s P)/(4^s log(2))| <= ceil(log2(C))/(3*4^s).
Intervals for q(G_i) and q(G_i+G_j) enclose the full Gram matrix. A positive
Gershgorin lower bound then certifies a coefficient ball. No independence,
rank, saturation or full-group coverage is assumed from the input labels.
"""
from fractions import Fraction as F
from math import isqrt

from height_certificate import build_duplication, ceil_log2, verify_duplication
from paired_models import Incomplete, axis_model, point_bits


def point_json(point):
    return None if point is None else [str(F(x)) for x in point]


def parse_point(raw, bit_cap):
    if raw is None:
        return None
    if not isinstance(raw, list) or len(raw) != 2 or any(not isinstance(x,str) or len(x)>100000 for x in raw):
        raise ValueError('bounded rational point required')
    point=tuple(map(F,raw))
    if point_bits(point)>bit_cap:
        raise ValueError('point exceeds bit cap')
    return point


def anchor_interval(doubled, constant_bits):
    if doubled is None:
        # A finite power of two annihilated this point, proving torsion.
        return 0,0
    x=F(doubled[0]);height=max(abs(x.numerator),x.denominator)
    return 3*(height.bit_length()-1)-constant_bits,3*ceil_log2(height)+constant_bits


def matrix_bounds(dimension, intervals):
    # Common denominator is6*4^s. Off-diagonal numerators use polarization.
    diagonal=[(2*intervals[(i,)][0],2*intervals[(i,)][1]) for i in range(dimension)]
    off={}
    for i in range(dimension):
        for j in range(i+1,dimension):
            lo,hi=intervals[(i,j)];li,ui=intervals[(i,)];lj,uj=intervals[(j,)]
            off[(i,j)]=(lo-ui-uj,hi-li-lj)
    row_lower=[]
    for i in range(dimension):
        radius=sum(max(abs(lo),abs(hi)) for pair,(lo,hi) in off.items() if i in pair)
        row_lower.append(diagonal[i][0]-radius)
    return diagonal,off,row_lower


def build_gram(model, generators, steps=4, bit_cap=262144):
    if type(steps)is not int or not 0<=steps<=6 or not 1<=len(generators)<=4:
        raise ValueError('bounded steps and1–4 supplied directions required')
    if any(g is None or point_bits(g)>4096 or not model.contains(g) for g in generators):
        raise ValueError('bounded exact nonzero generators required')
    duplication=build_duplication(model);bits=ceil_log2(duplication['C'])
    anchors=[];intervals={}
    indices=[(i,) for i in range(len(generators))]+[(i,j) for i in range(len(generators)) for j in range(i+1,len(generators))]
    for index in indices:
        point=generators[index[0]] if len(index)==1 else model.add(generators[index[0]],generators[index[1]],bit_cap)
        doubled=model.multiply(1<<steps,point,bit_cap)
        lo,hi=anchor_interval(doubled,bits);intervals[index]=(lo,hi)
        anchors.append(dict(index=list(index),doubling_point=point_json(doubled),lower=lo,upper=hi))
    diagonal,off,row_lower=matrix_bounds(len(generators),intervals)
    if min(row_lower)<=0:
        raise Incomplete('Gram lower enclosure is not positive; no coefficient pruning authorized')
    cert=dict(kind='gram_body_height_v1',m=model.m,n=model.n,axis=model.which,
              generators=[point_json(g) for g in generators],steps=steps,duplication=duplication,anchors=anchors,
              matrix_denominator=6*4**steps,diagonal_intervals=[list(x) for x in diagonal],
              offdiagonal_intervals=[dict(indices=list(k),lower=v[0],upper=v[1]) for k,v in sorted(off.items())],
              gershgorin_row_lower=row_lower,gershgorin_lower=min(row_lower),
              scope='supplied subgroup plus separately verified torsion; no full basis claim')
    verify_gram(cert,bit_cap)
    return cert


def verify_gram(cert,bit_cap=262144):
    if cert.get('kind')!='gram_body_height_v1':
        raise ValueError('unsupported Gram certificate')
    model=axis_model(cert['m'],cert['n'],cert['axis']);steps=cert['steps']
    if type(steps)is not int or not 0<=steps<=6:
        raise ValueError('doubling steps outside capability')
    generators=[parse_point(p,bit_cap) for p in cert['generators']]
    if not 1<=len(generators)<=4 or any(p is None or point_bits(p)>4096 or not model.contains(p) for p in generators):
        raise ValueError('invalid bounded supplied directions')
    verify_duplication(model,cert['duplication']);bits=ceil_log2(cert['duplication']['C'])
    indices=[(i,) for i in range(len(generators))]+[(i,j) for i in range(len(generators)) for j in range(i+1,len(generators))]
    if len(cert['anchors'])!=len(indices):
        raise ValueError('anchor count mismatch')
    intervals={}
    for index,row in zip(indices,cert['anchors']):
        if row['index']!=list(index):
            raise ValueError('anchor index mismatch')
        point=generators[index[0]] if len(index)==1 else model.add(generators[index[0]],generators[index[1]],bit_cap)
        doubled=model.multiply(1<<steps,point,bit_cap)
        if doubled!=parse_point(row['doubling_point'],bit_cap):
            raise ValueError('Gram doubling identity failed')
        interval=anchor_interval(doubled,bits)
        if interval!=(row['lower'],row['upper']):
            raise ValueError('Gram anchor height enclosure failed')
        intervals[index]=interval
    diagonal,off,row_lower=matrix_bounds(len(generators),intervals)
    expected_off=[dict(indices=list(k),lower=v[0],upper=v[1]) for k,v in sorted(off.items())]
    if cert['matrix_denominator']!=6*4**steps or cert['diagonal_intervals']!=[list(x) for x in diagonal] or cert['offdiagonal_intervals']!=expected_off:
        raise ValueError('Gram matrix enclosure mismatch')
    if min(row_lower)<=0 or cert['gershgorin_row_lower']!=row_lower or cert['gershgorin_lower']!=min(row_lower):
        raise ValueError('Gram positive lower bound failed')
    return model,generators


def gram_coefficient_cap(cert,body_max,*,offsets=(None,),torsion_multiple=24):
    if type(body_max)is not int or not 0<body_max<1<<4096:
        raise ValueError('body height capacity')
    model,generators=verify_gram(cert)
    if not 1<=len(offsets)<=64 or type(torsion_multiple)is not int or not 1<=torsion_multiple<=4096:
        raise ValueError('torsion verification capacity')
    for offset in offsets:
        if point_bits(offset)>4096 or not model.contains(offset):
            raise ValueError('invalid bounded offset')
        if model.multiply(torsion_multiple,offset) is not None:
            raise Incomplete('non-torsion offset requires an affine height certificate')
    kmap=max(model.L*(max(model.U,model.L)+model.L),2)
    upper=3*ceil_log2(2*kmap*body_max)+ceil_log2(cert['duplication']['C'])
    rhs=2*4**cert['steps']*upper;lower=cert['gershgorin_lower']
    radius_squared=rhs//lower
    return dict(coefficient_abs_max=isqrt(radius_squared),coefficient_sum_squares_max=radius_squared,
                dimensions=len(generators),body_max=body_max,map_height_constant=kmap,
                integer_inequality=dict(sum_squares_multiplier=lower,right_side=rhs),
                offsets=[point_json(p) for p in offsets],torsion_multiple_verified=torsion_multiple,
                scope='necessary coefficient ball within supplied subgroup plus torsion',
                actual_candidate_height_certificate=False,full_basis_claimed=False)
