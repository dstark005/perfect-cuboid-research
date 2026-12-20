#!/usr/bin/env python3
"""Consolidated catalog of every new near-miss object the campaign has found, across all hunts and the judge's runs.

Reads objects.jsonl from each hunt directory (and judge_finds.jsonl), de-duplicates by (kind, sorted squared edges),
recomputes the bound flags and the rule-compatibility verdict with the current perfect_rules, verifies each object's
defining equations with exact integer arithmetic, and writes:
  <out>/catalog.jsonl   one line per distinct object (kind, edges, key, first seen, arms/bands that found it, flags, verdict)
  <out>/catalog_summary.json   counts by kind, band, compatibility and bound
Anything that fails exact verification is written to <out>/catalog_rejects.jsonl and counted.
"""
import argparse,json,os,sys
from math import isqrt
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import perfect_rules                                            # noqa: E402
from hunt_loop import canonical,novelty_flags,smallest_side     # noqa: E402


def sq(n):return n>=0 and isqrt(n)**2==n


def verify(kind,x,y,z):
    """Exact check of the six-of-seven definition for the object kind (as hunt256 reports it)."""
    X,Y,Z=x*x,y*y,z*z
    if kind=='B':return sq(X+Y) and sq(X+Z) and sq(Y+Z)
    if kind=='F':return sq(X+Y) and sq(X+Z) and sq(X+Y+Z)
    if kind=='E':return sq(X+Y) and sq(X+Z) and sq(X+Z-Y)
    if kind=='I':return sq(X+Y) and sq(X+Z) and X+Y-Z!=0 and sq(abs(X+Y-Z))
    return False


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--hunts',required=True);ap.add_argument('--judge-finds',default='');ap.add_argument('--out',required=True)
    a=ap.parse_args();os.makedirs(a.out,exist_ok=True)
    cat={};rejects=[]
    def add(o,source):
        kind=o['kind'];x,y,z=int(o['x']),int(o['y']),int(o['z'])
        if not verify(kind,x,y,z):rejects.append({'source':source,**o});return
        key=canonical(kind,x,y,z);k=(kind,key[1])
        rec=cat.get(k)
        if rec is None:
            fl=novelty_flags(key)
            fl['perfect_compatible']=kind!='I' and perfect_rules.excluded(kind,key[1]) is None
            fl['excluded_by']=None if fl['perfect_compatible'] else (perfect_rules.excluded(kind,key[1]) if kind!='I' else 'imaginary_edge')
            rec=cat[k]={'kind':kind,'x':str(x),'y':str(y),'z':str(z),'key':[str(v) for v in key[1]],'smallest_integer_edge':str(smallest_side(kind,key)),
                        'first_seen':o.get('utc'),'found_by':[],'flags':fl,'factors_x':o.get('factors')}
        rec['found_by'].append({'source':source,'arm':o.get('arm'),'utc':o.get('utc')})
        if o.get('utc') and (rec['first_seen'] is None or o['utc']<rec['first_seen']):rec['first_seen']=o['utc']
    for d in a.hunts.split(','):
        p=Path(d)/'objects.jsonl'
        if not p.exists():continue
        for line in open(p):
            try:o=json.loads(line)
            except Exception:continue
            if o.get('status')=='NEW':add(o,Path(d).name)
    if a.judge_finds and os.path.exists(a.judge_finds):
        for line in open(a.judge_finds):
            try:o=json.loads(line)
            except Exception:continue
            if o.get('kind') in ('B','F','E','I'):add({'kind':o['kind'],'x':o['x'],'y':o['y'],'z':o['z'],'utc':o.get('utc'),'arm':'judge'},'judge')
    with open(Path(a.out)/'catalog.jsonl','w') as fh:
        for rec in sorted(cat.values(),key=lambda r:int(r['smallest_integer_edge'])):fh.write(json.dumps(rec)+'\n')
    with open(Path(a.out)/'catalog_rejects.jsonl','w') as fh:
        for r in rejects:fh.write(json.dumps(r)+'\n')
    from collections import Counter
    recs=list(cat.values())
    summ={'objects':len(recs),'rejected_by_exact_check':len(rejects),'by_kind':dict(Counter(r['kind'] for r in recs)),
          'rule_compatible':sum(1 for r in recs if r['flags']['perfect_compatible']),
          'beyond_matson_smallest_edge':sum(1 for r in recs if r['flags']['beyond_matson_smallest_edge']),
          'odd_edge_beyond_project':sum(1 for r in recs if r['flags']['odd_edge_beyond_project']),
          'body_beyond_yoyo_perfect':sum(1 for r in recs if r['flags']['body_beyond_yoyo_perfect']),
          'beyond_all_bounds':sum(1 for r in recs if r['flags']['beyond_all']),
          'compatible_and_beyond_all':sum(1 for r in recs if r['flags']['beyond_all'] and r['flags']['perfect_compatible']),
          'by_source':dict(Counter(f['source'] for r in recs for f in r['found_by'][:1])),
          'excluded_by':dict(Counter(r['flags']['excluded_by'] for r in recs if r['flags']['excluded_by']))}
    json.dump(summ,open(Path(a.out)/'catalog_summary.json','w'),indent=1)
    print(json.dumps(summ,indent=1))


if __name__=='__main__':main()
