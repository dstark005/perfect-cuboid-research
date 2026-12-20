#!/usr/bin/env python3
"""Exact Fraction and finite-ring oracles for the native p² gate."""
from fractions import Fraction
from pathlib import Path
from itertools import product
from math import prod
import hashlib,json,tempfile
import geometry_tables as tab
from prime_power_lift import LiftGroup,prepare_table
from review import execute,expected_stages,FixedFaceCharacters


def exact_point(data,n,m,offset):
    a,b,c=data['face']
    P=tab.add(tab.multiply(n,data['seeds'][0],a,b),tab.multiply(m,data['seeds'][1],a,b),a,b)
    return tab.add(P,None if offset=='identity' else data['torsion'],a,b)


def direct_body(P,data,p,power):
    if P is None or not P[1]:return True
    a,b,c=data['face'];x,y=P;z=(x*x-a*a*b*b)/(2*y)
    if not z:return True
    residual=z*z+c*c;q=p**power
    # A rational square with integral reduced numerator requires this numerator
    # to be a square moduloq. The reduced denominator of z²+c² is a square.
    return residual.numerator%q in {r*r%q for r in range(q)}


def main():
    out=Path(tempfile.mkdtemp(prefix='TEST_ONLY_LIFT_REVIEW_',dir=tab.HERE));checks=[];doc,seeds,live=tab.load_config()
    G=LiftGroup(483,44,13);p=13;q=169
    expected={(x,y) for x in range(q) for y in range(q) if (y*y-G.f(x))%q==0}
    actual={G.affine((i,k)) for i in range(1,G.N) for k in range(p)}
    if actual!=expected or len(actual)!=(G.N-1)*p:raise AssertionError('finite affine ring points incomplete')
    for i,j,k in product(range(G.N),repeat=3):
        if G.add(G.add((i,0),(j,0)),(k,0))!=G.add((i,0),G.add((j,0),(k,0))):raise AssertionError('section cocycle associativity')
    body_false=None;body_positive=None;unknown=0
    for i,k in product(range(G.N),range(p)):
        point=(i,k)
        if G.multiply(point,p*G.N)!=(0,0):raise AssertionError('period bound failed')
        allowed,reason=G.body_allowed(point,'p2');affine=G.affine(point)
        if affine is not None:
            x,y=affine;kappas=[(485+sa*483)*(485+sb*44) for sa,sb in ((-1,-1),(-1,1),(1,-1),(1,1))]
            F=prod(x+v for v in kappas)%q
            if allowed!=(F in {r*r%q for r in range(q)}):raise AssertionError('independent split quartic disagreement')
            if reason=='nonsingular_prime_square_lift':
                row={'base':G.base[i],'formal_lift':k,'affine_mod169':affine,'F_mod169':F}
                if allowed and body_positive is None:body_positive=row
                if not allowed and body_false is None:body_false=row
    if body_false is None or body_positive is None:raise AssertionError('missing positive/false lift control')
    checks.append({'name':'full_ring_and_cocycle','group_size':G.N*p,'affine_points':len(actual),'associativity_cases':G.N**3,'positive_lift':body_positive,'false_lift':body_false})
    # Non-Pythagorean internal model deliberately supplies a singular F-root
    # with an impossible p² residue; the conservative branch must still pass.
    singular=LiftGroup(2,3,13);singular_false=0
    for i,k in product(range(singular.N),range(13)):
        allowed,reason=singular.body_allowed((i,k),'p2')
        if reason.startswith('UNKNOWN'):
            if not allowed:raise AssertionError('singular branch rejected')
            affine=singular.affine((i,k));x,y=affine;F=((x*x-singular.B)**2+4*singular.A*y*y)%169
            singular_false+=F not in {r*r%169 for r in range(169)}
    if not singular_false:raise AssertionError('singular pass-through negative control absent')
    checks.append({'name':'singular_unknown_survives','otherwise_nonsquare_ring_points_retained':singular_false})
    # Exact rational group operations are independent of the finite-ring
    # cocycle code, and include negative coefficients and formal-pole charts.
    fraction_controls=0;formal_nonzero=0;rejected_nonzero=0
    for generator in ('doubled','original'):
        data=tab.model(doc,seeds,generator);P,Q=map(G.reduce_rational,data['seeds'])
        for offset in ('identity','order_four'):
            T=(0,0) if offset=='identity' else G.reduce_rational(data['torsion'])
            for n,m in product(range(-6,7),repeat=2):
                point=exact_point(data,n,m,offset);reduced=G.reduce_rational(point)
                expected=G.add(G.add(G.multiply(P,n),G.multiply(Q,m)),T)
                if reduced!=expected:raise AssertionError(('Fraction group mismatch',generator,offset,n,m,reduced,expected))
                formal_nonzero+=reduced[0]==0 and reduced[1]!=0
                for power,mode in ((1,'p'),(2,'p2')):
                    allowed,reason=G.body_allowed(reduced,mode)
                    if allowed!=direct_body(point,data,13,power):raise AssertionError(('Fraction body mismatch',generator,offset,n,m))
                    rejected_nonzero+=power==2 and not allowed and (n,m)!=(0,0)
                fraction_controls+=1
    if not formal_nonzero or not rejected_nonzero:raise AssertionError('Fraction controls were vacuous')
    checks.append({'name':'independent_fraction_points','points':fraction_controls,'nonzero_formal_chart_occurrences':formal_nonzero,'nonzero_rejected_coefficients':rejected_nonzero})
    native_controls=0;native_nonzero=0
    for generator,images in product(('doubled','original'),('cyclic','full')):
        data,rows,_=tab.prepare(doc,seeds,generator_mode=generator,torsion='both',images=images,prime_policy='fixed',count=7)
        for offset,base_tables in rows.items():
            filt=FixedFaceCharacters(*data['face'],[t['prime'] for t in base_tables])
            for block in (0,1):
                _,base=expected_stages(filt,base_tables,12,block)
                body={point:direct_body(exact_point(data,*point,offset),data,13,2) for point in base}
                for mode,position in product(('p','p2'),('first','last')):
                    gate,stats=prepare_table(data,offset,13,mode);local=[gate]+base_tables if position=='first' else base_tables+[gate]
                    expected=base if mode=='p' else [point for point in base if body[point]]
                    name=f'native_{native_controls}';r,points,summary,_,_,_=execute(tab.HERE/'native_geometry',out,name,data,local,12,block)
                    if r.returncode or sorted(points)!=expected:raise AssertionError((name,r.stderr,summary,points,expected))
                    native_nonzero+=sum(point!=(0,0) for point in points);native_controls+=1
    if not native_nonzero:raise AssertionError('native comparisons contained only boundary')
    checks.append({'name':'native_integration','cases':native_controls,'nonzero_survivor_occurrences':native_nonzero,'positions':['first','last'],'support':[0,1],'images':['cyclic','full']})
    data=tab.model(doc,seeds,'original');gate,stats=prepare_table(data,'identity',17,'p2')
    if stats['status']!='BYPASSED_UNKNOWN' or gate['labels']!=[0]:raise AssertionError('bad reduction was not conservative')
    checks.append({'name':'bad_reduction_bypass','prime':17,'status':stats['status']})
    result={'status':'PASS','checks':checks,'artifacts':str(out),'live_fibre_sha256':live,'module_sha256':hashlib.sha256((tab.HERE/'prime_power_lift.py').read_bytes()).hexdigest(),'native_source_sha256':hashlib.sha256((tab.HERE/'native_geometry.cpp').read_bytes()).hexdigest(),'no_perfect_cuboid_claim':True}
    (tab.HERE/'lift_review.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
