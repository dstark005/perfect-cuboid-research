#!/usr/bin/env python3
"""Exact face-switch graph, not an exhaustive cuboid-size search.

Vertices are primitive Euler bricks. Edges are exact double/triple
substitutions at any of three faces, and the global reciprocal involution.
Primary score is ABSOLUTE primitive body defect, never displayed bits.
"""
from fractions import Fraction as F
from math import gcd,isqrt,prod
from itertools import combinations
import hashlib,json

FRONTIER=65309939486392
OPERATORS=tuple(f'{m}:{i}' for m in (2,3) for i in range(3))+('r',)

def canonical(edges):
    v=tuple(abs(int(a)) for a in edges)
    if not min(v):return None
    g=gcd(*v)
    return tuple(sorted(a//g for a in v))

def key(edges):
    return hashlib.sha256(json.dumps(list(map(str,edges)),separators=(',',':')).encode()).digest()

def roots(edges):
    a,b,c=edges
    ns=(a*a+b*b,a*a+c*c,b*b+c*c)
    rs=tuple(map(isqrt,ns))
    assert all(r*r==n for r,n in zip(rs,ns)), 'not an Euler brick'
    return rs

def transform(edges,operator):
    """Raw identities verified before gcd/absolute-value normalization."""
    a,b,c=edges
    if operator=='r':return canonical((a*b,a*c,b*c))
    m,i=map(int,operator.split(':'));assert m in (2,3) and 0<=i<3
    z=edges[i];a,b=[edges[j] for j in range(3) if j!=i]
    h=isqrt(a*a+b*b);r=isqrt(a*a+z*z);s=isqrt(b*b+z*z)
    assert h*h==a*a+b*b and r*r==a*a+z*z and s*s==b*b+z*z
    A=a*a;B=b*b;u=z*z;v=A*B
    if m==2:
        den=2*z*r*s;num=u*u-v
        raw=(a*den,b*den,num)
        ds=(h*den,u*u+2*A*u+v,u*u+2*B*u+v)
    else:
        den=3*u**4+4*(A+B)*u**3+6*v*u*u-v*v
        num=z*(u**4-6*v*u*u-4*(A+B)*v*u-3*v*v)
        if not den:return None
        Na=u**4+4*A*u**3+6*v*u*u+4*A*B*B*u+v*v
        Nb=u**4+4*B*u**3+6*v*u*u+4*A*A*B*u+v*v
        raw=(a*den,b*den,num);ds=(h*den,r*Na,s*Nb)
    if not num:return None
    assert raw[0]**2+raw[1]**2==ds[0]**2
    assert raw[0]**2+raw[2]**2==ds[1]**2
    assert raw[1]**2+raw[2]**2==ds[2]**2
    out=canonical(raw);assert out and gcd(*out)==1
    roots(out)
    return out

def rational_sqrt(v):
    if v<0:return None
    a,b=isqrt(v.numerator),isqrt(v.denominator)
    return F(a,b) if a*a==v.numerator and b*b==v.denominator else None

def saunderson(edges):
    """Exact membership, not absence of a bounded catalogue tag."""
    for i,C in enumerate(edges):
        A,B=[edges[j] for j in range(3) if j!=i]
        H=isqrt(A*A+B*B);assert H*H==A*A+B*B
        if C>=2*H:continue
        plus=rational_sqrt(1+F(C,2*H))
        if plus is None:continue
        minus=rational_sqrt(1-F(C,2*H))
        if minus is None:continue
        u=(plus+minus)/2;v=(plus-minus)/2
        if not (u>0 and v>0):continue
        assert u*u+v*v==1
        test=sorted([abs(u*(4*v*v-1)),abs(v*(4*u*u-1))])
        if test==sorted([F(A,H),F(B,H)]):return True
    return False

def face_parameters(edges):
    result=[]
    for a,b in combinations(edges,2):
        g=gcd(a,b);a//=g;b//=g;h=isqrt(a*a+b*b)
        assert h*h==a*a+b*b
        odd=a if a%2 else b
        m=isqrt((h+odd)//2);n=isqrt((h-odd)//2)
        assert m*m+n*n==h and m*m-n*n==odd and gcd(m,n)==1
        result.append((m,n))
    return tuple(result)

def metrics(edges,with_family=True):
    assert canonical(edges)==edges and len(set(edges))==3
    fs=roots(edges);N=sum(v*v for v in edges)
    lo=isqrt(N)
    # Minimize |N-T²| (not nearest distance |sqrt(N)-T|; state this convention).
    T=lo if N-lo*lo <= (lo+1)**2-N else lo+1
    eps=N-T*T
    odd=[x for x in edges if x%2];assert len(odd)==1
    # Opposite-face square-factor extraction, proven for primitive bricks.
    opposite=(fs[2],fs[1],fs[0])
    factors=[gcd(a,h) for a,h in zip(edges,opposite)]
    G=prod(factors);assert N%(G*G)==0
    reduced=N//(G*G);rr=isqrt(reduced)
    tr=rr if reduced-rr*rr <= (rr+1)**2-reduced else rr+1
    compatible=N-(G*tr)**2
    hit=eps==0
    assert hit==(rr*rr==reduced)
    rec=dict(edges=list(map(str,edges)),face_roots=list(map(str,fs)),
             key=key(edges).hex(),body_norm=str(N),body_floor=str(lo),
             nearest_square_root=str(T),body_defect=str(eps),abs_body_defect=str(abs(eps)),
             squarefactor_G=str(G),reduced_body_norm=str(reduced),
             compatible_root=str(G*tr),compatible_body_defect=str(compatible),
             physical_gcd=1,odd_edge=str(odd[0]),max_edge_bits=edges[-1].bit_length(),
             perfect_cuboid=hit,score_type='absolute primitive body squared defect')
    if with_family:
        rec['saunderson']=saunderson(edges)
        rec['reciprocal_saunderson']=saunderson(canonical((edges[0]*edges[1],edges[0]*edges[2],edges[1]*edges[2])))
        rec['face_parameters']=face_parameters(edges)
    return rec

def independent_hit_check(rec):
    # Independent integer identity check; no acceptance by score/hash/filter.
    a,b,c=map(int,rec['edges']);assert 0<a<b<c and gcd(a,b,c)==1
    vals=[a*a+b*b,a*a+c*c,b*b+c*c,a*a+b*b+c*c]
    rs=[isqrt(v) for v in vals]
    assert all(r*r==v for r,v in zip(rs,vals))
    return dict(edges=list(map(str,(a,b,c))),diagonals=list(map(str,rs)),verified=True)

def prospect_reasons(rec,known):
    reasons=[]
    if bytes.fromhex(rec['key']) in known:reasons.append('prior_catalogue_or_reciprocal')
    if int(rec['odd_edge'])<=FRONTIER:reasons.append('prior_complete_odd_edge_interval')
    if rec['saunderson']:reasons.append('classical_saunderson')
    if rec['reciprocal_saunderson']:reasons.append('reciprocal_classical_saunderson')
    # Conservative selection policy, NOT a newly asserted exclusion theorem.
    if any(m<=100 for m,n in rec['face_parameters']):reasons.append('outside_large_face_search_policy')
    return reasons

def self_test():
    base=(44,117,240)
    assert canonical((440,1170,2400))==base
    assert metrics(base)['body_defect']=='-216'
    assert saunderson(base)
    assert transform(transform(base,'r'),'r')==base
    expected=[(9813375,20130000,24523072),(8430569,38181000,208260000),(9555040,22855959,25407720)]
    for i,e in enumerate(expected):
        assert transform(base,f'2:{i}')==e
        assert not saunderson(e) and not saunderson(transform(e,'r'))
    for op in OPERATORS:
        out=transform(base,op);assert out and not metrics(out)['perfect_cuboid']
    # Synthetic zero flag cannot bypass independent all-four-square check.
    try:independent_hit_check(dict(edges=['44','117','240']))
    except AssertionError:pass
    else:raise AssertionError('Euler brick accepted as cuboid')
    return dict(status='PASS',coverage_credit=0)

if __name__=='__main__':print(json.dumps(self_test()))
