#!/usr/bin/env python3
"""Builds the judge-v6 training set from the hunts' own per-edge records.

Reads hunt_results.jsonl from the given hunt directories (streaming; every k-th row plus every row that produced a find),
joins objects.jsonl by edge to attach rule-compatibility, and writes one compact CSV row per edge:
  x, band, arm, np, examined, seconds, complete, new, compatible, factors(json)
Also writes a summary JSON. Runs for a while on 120 GB; progress goes to <out>/progress.json."""
import argparse,json,os,time
from collections import defaultdict


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--hunts',required=True,help='comma list of hunt dirs');ap.add_argument('--out',required=True);ap.add_argument('--every',type=int,default=8)
    a=ap.parse_args();os.makedirs(a.out,exist_ok=True)
    comp=defaultdict(lambda:[0,0])   # x -> [objects, compatible]
    for d in a.hunts.split(','):
        p=d+'/objects.jsonl'
        if not os.path.exists(p):continue
        for line in open(p):
            try:o=json.loads(line)
            except Exception:continue
            if o.get('status')!='NEW':continue
            x=int(o['x']);comp[x][0]+=1;comp[x][1]+=1 if (o.get('bounds') or {}).get('perfect_compatible') else 0
    out=open(a.out+'/edges.csv','w');out.write('x,band,arm,np,examined,seconds,complete,new,compatible,factors\n')
    stats=defaultdict(int);t0=time.time();rows=0;kept=0
    for d in a.hunts.split(','):
        band=os.path.basename(d.rstrip('/'));p=d+'/hunt_results.jsonl'
        if not os.path.exists(p):continue
        size=os.path.getsize(p)
        with open(p,'rb') as fh:
            for i,line in enumerate(fh):
                rows+=1
                if rows%2_000_000==0:
                    json.dump({'rows':rows,'kept':kept,'band':band,'pos':fh.tell(),'size':size,'seconds':round(time.time()-t0)},open(a.out+'/progress.json','w'))
                if (i%a.every) and b'"new": 0,' in line:continue      # fast path: unsampled row without a find, skip the parse
                try:r=json.loads(line)
                except Exception:stats['bad']+=1;continue
                x=r.get('x');new=r.get('new',0) or 0
                if x is None or r.get('np') is None:stats['skipped']+=1;continue
                c=comp.get(x)
                if not new and (i%a.every):continue
                kept+=1
                out.write('%d,%s,%s,%d,%d,%.6f,%d,%d,%d,"%s"\n'%(x,band,r.get('arm',''),r.get('np') or 0,r.get('examined') or 0,r.get('seconds') or 0.0,1 if r.get('complete',True) else 0,new,c[1] if c else 0,json.dumps(r.get('factors') or [])))
    out.close()
    json.dump({'rows':rows,'kept':kept,'objects_edges':len(comp),'compatible_edges':sum(1 for v in comp.values() if v[1]),'stats':dict(stats),'seconds':round(time.time()-t0),'every':a.every,'done':True},open(a.out+'/summary.json','w'),indent=1)


if __name__=='__main__':main()
