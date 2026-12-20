#!/usr/bin/env python3
"""Production sweep of the OPEN parametric Euler-brick families: generate, filter, record, and test the open condition.

For each parameter value a family returns an Euler brick for the cost of a polynomial evaluation. This records three
different things, because they matter for different reasons:

  coverage.json    how far each family has been swept. In a parametric family the useful statement is not "we found
                   bricks" - bricks are free - but "this stretch of parameter space contains no perfect cuboid".
                   Raines swept HK to k <= 700,000, so this starts at 700,001: everything it covers is new ground.
  candidates.jsonl a sample of live candidates with their actual edges, so there is something concrete to look at.
                   Recording all of them is pointless (they arrive by the thousand per second and are determined by
                   their parameters); a periodic sample plus every record-breaker is the informative part.
  hits.jsonl       a parameter where the body diagonal came out a perfect square. That is a PERFECT CUBOID, and it is
                   written before anything else happens.

Resumable: the sweep position is checkpointed, so restarting continues rather than redoing.
"""
import json,math,os,sys,time
HERE=os.path.dirname(os.path.abspath(__file__))
for p_ in (HERE,os.path.join(HERE,'..'),'/home/researcher/perfect_cuboid_1000/research/nn_constraint_atlas_20260914',
           '/home/researcher/perfect_cuboid_1000/research/generator_20260918'):
    if p_ not in sys.path:sys.path.insert(0,p_)
import perfect_rules as pr
from families import OPEN

B_SMALL=500_000_000_000
B_BODY=1<<53
PUBLISHED={'hk':700000}          # Raines' published coverage; everything past it is new

def isq(n):
    if n<0:return False
    r=math.isqrt(n);return r*r==n

def params_hk(k):
    lo=int(0.441519*k)+1;hi=int(2.236067*k)+1
    for h in range(lo,hi):
        if h!=k and math.gcd(h,k)==1:yield (h,k)

def sweep(name,base,start,seconds,sample_every=20000):
    f=OPEN[name]
    os.makedirs(base,exist_ok=True)
    ck=os.path.join(base,'position.json')
    pos=start
    if os.path.exists(ck):
        try:pos=max(pos,json.load(open(ck))['next'])
        except Exception:pass
    cand=open(os.path.join(base,'candidates.jsonl'),'a')
    hits=open(os.path.join(base,'hits.jsonl'),'a')
    t0=time.time();gen=0;live=0;beyond=0;biggest=0;n_since=0;last_ck=[0.0]
    stats={'family':name,'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'start_param':pos}
    while time.time()-t0<seconds:
        block=params_hk(pos) if name=='hk' else [(pos,)]
        for p in block:
            if time.time()-t0>=seconds:break
            t=f(*p)
            if not t:continue
            x,y,z=t;gen+=1;n_since+=1
            body2=x*x+y*y+z*z
            nb=x>B_SMALL and body2>B_BODY*B_BODY
            if nb:beyond+=1
            why=pr.congruence_excluded([x*x,y*y,z*z]) or pr.family_excluded('B',tuple(sorted((x*x,y*y,z*z))))
            if isq(body2):
                rec={'PERFECT_CUBOID':True,'family':name,'param':list(p),'x':str(x),'y':str(y),'z':str(z),
                     'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
                hits.write(json.dumps(rec)+'\n');hits.flush()
            if why:continue
            live+=1
            if n_since>=sample_every or z>biggest*4:
                biggest=max(biggest,z)
                cand.write(json.dumps({'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'family':name,
                    'param':list(p),'x':str(x),'y':str(y),'z':str(z),'digits':len(str(z)),
                    'beyond_bounds':nb,'smallest_edge':'%.3e'%x})+'\n');cand.flush();n_since=0
        pos+=1
        if time.time()-last_ck[0]>8 or time.time()-t0>=seconds:
            last_ck[0]=time.time()
            dt=time.time()-t0
            stats.update({'next':pos,'params_done':gen,'live':live,'beyond_bounds':beyond,'seconds':round(dt,1),
                          'rate':round(gen/max(dt,1e-9),1),'live_rate':round(live/max(dt,1e-9),1),
                          'published_bound':PUBLISHED.get(name),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
            json.dump(stats,open(os.path.join(base,'coverage.json'),'w'),indent=1)
            json.dump({'next':pos},open(ck,'w'))
    cand.close();hits.close()
    print(json.dumps(stats))

if __name__=='__main__':
    name=sys.argv[1];base=sys.argv[2]
    start=int(sys.argv[3]) if len(sys.argv)>3 else (700001 if name=='hk' else 2)
    secs=float(sys.argv[4]) if len(sys.argv)>4 else 3600
    sweep(name,base,start,secs)
