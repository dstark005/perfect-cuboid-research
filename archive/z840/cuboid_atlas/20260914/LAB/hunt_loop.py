#!/usr/bin/env python3
"""Closed-loop hunt in unexplored territory (PatternBoost-style generate -> exact search -> retrain).

Territory: edges x in [1e14, 1e17] - every edge exceeds the published odd-edge search bound
(Matson 2.5e13, project contiguous 6.49e13) and Rathbun's complete smallest-side bound (2e11).
Each proposal arm picks edges; hunt256 enumerates the primitive pairs within a size window of 2^W
and tests them exactly. Arms (fixed budget shares so their yields are directly comparable):
  random       log-uniform random edge (control)
  smooth       product of random small primes with a random prime cofactor (structural baseline)
  seedpattern  small-prime exponent pattern of a real object edge, re-realized at target size
  generator    patterns sampled from the transformer trained on known + newly found objects
  mutate       local search: small edits to edges that produced new objects (or seeds)
Every hit is classified: NEW (all real edges > 2e11, never seen before), AUDIT (smallest side
<= 2e11: must already be in Rathbun's complete table - a mismatch is a correctness alarm), or a
PERFECT CUBOID candidate (independently re-verified with Python big integers, then flagged).
"""
import argparse,json,math,os,queue,random,subprocess,threading,time
from collections import Counter,defaultdict
from datetime import datetime,timezone
from math import gcd,isqrt,prod
from pathlib import Path

SMALLP=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97]
RATHBUN_SS=200_000_000_000


def now():return datetime.now(timezone.utc).isoformat()

_RU={'t':0,'v':None}


def run_until(path,default):
    """Live end time: RUN_UNTIL.json {"until_utc": ISO-8601} next to the run directory overrides the start-up end time.
    Re-read every 30 s, and every 2 s within a minute of stopping, so a campaign can be extended or shortened
    without restarting anything."""
    import time as _t,json as _j
    from datetime import datetime as _dt
    now_=_t.time();eff=_RU['v'] if _RU['v'] is not None else default
    if now_-_RU['t']>30 or (now_>eff-60 and now_-_RU['t']>2):
        _RU['t']=now_
        try:_RU['v']=_dt.fromisoformat(_j.loads(open(path).read())['until_utc'].replace('Z','+00:00')).timestamp()
        except Exception:_RU['v']=None
    return _RU['v'] if _RU['v'] is not None else default


def is_prime(n):
    if n<2:return False
    for p in SMALLP:
        if n%p==0:return n==p
    d=n-1;s=0
    while d%2==0:d//=2;s+=1
    for a in (2,325,9375,28178,450775,9780504,1795265022):
        a%=n
        if a==0:continue
        x=pow(a,d,n)
        if x in (1,n-1):continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1:break
        else:return False
    return True


def next_prime(n):
    n=max(n,101)|1
    while not is_prime(n):n+=2
    return n


def realize(pattern,lo,hi,rng,rough_count=1,require_rough=False):
    """pattern: exponent list over SMALLP. Returns an edge in [lo,hi) with that smooth part, or None.
    require_rough=True forbids pure-smooth edges, so a proposer cannot select exact edges (anti-memorization)."""
    S=prod(p**e for p,e in zip(SMALLP,pattern))
    if S>=hi:return None
    T=math.exp(rng.uniform(math.log(max(lo,S)),math.log(hi)))
    R=T/S
    if R<101:
        if require_rough:return None
        x=S
        return x if lo<=x<hi else None
    k=max(1,min(rough_count,int(math.log(R)/math.log(101))))
    parts=[]
    rem=R
    for i in range(k-1):
        sz=math.exp(rng.uniform(math.log(101),math.log(rem)/ (k-i)*1.0+1e-9)) if rem>101**(k-i) else 101
        parts.append(next_prime(int(sz)));rem/=parts[-1]
    parts.append(next_prime(int(rem)))
    x=S*prod(parts)
    return x if lo<=x<hi and x<(1<<63) else None


def canonical(kind,x,y,z):
    if kind in 'BF':return kind,tuple(sorted((x*x,y*y,z*z)))
    if kind=='E':return kind,tuple(sorted((x*x,y*y,z*z-y*y)))
    if kind=='I':return kind,tuple(sorted((x*x,z*z,y*y-z*z)))
    return kind,(x,y,z)


def smallest_side(kind,key):
    """Rathbun's convention: the smallest INTEGER edge. For edge and imaginary-edge cuboids the non-integer edge is not a
    side (verified on the table: all 2,887 edge cuboids whose irrational edge is shortest list the smaller integer edge)."""
    sq=key[1]
    return min(isqrt(v) for v in sq if v>0 and isqrt(v)**2==v)


BOUNDS={'rathbun_smallest_side':200_000_000_000,'matson_smallest_edge':500_000_000_000,'matson_odd_edge':25_000_000_000_000,
        'project_odd_edge':64_927_388_743_686,'yoyo_catalog_body':1<<50,'yoyo_perfect_body':1<<53}


def novelty_flags(key):
    """Where an object sits relative to published bounds. key = (kind, sorted squared edges)."""
    sq=key[1];ints=[isqrt(v) for v in sq if v>0 and isqrt(v)**2==v];body2=sum(sq)
    odd=[e for e in ints if e%2]
    smallest=min(isqrt(abs(v)) for v in sq if v>0)
    return {'beyond_rathbun':smallest>BOUNDS['rathbun_smallest_side'],'beyond_matson_smallest_edge':smallest>BOUNDS['matson_smallest_edge'],
            'odd_edge_beyond_matson':bool(odd) and min(odd)>BOUNDS['matson_odd_edge'],'odd_edge_beyond_project':bool(odd) and min(odd)>BOUNDS['project_odd_edge'],
            'body_beyond_yoyo_catalog':body2>BOUNDS['yoyo_catalog_body']**2,'body_beyond_yoyo_perfect':body2>BOUNDS['yoyo_perfect_body']**2,
            'beyond_all':smallest>BOUNDS['matson_smallest_edge'] and bool(odd) and min(odd)>BOUNDS['project_odd_edge'] and body2>BOUNDS['yoyo_perfect_body']**2}


def object_flags(o):
    """Bound flags of a stored object, filling in anything recorded before a flag existed. perfect_compatible is
    True only for bricks, face cuboids and edge cuboids that pass every proven rule: imaginary-edge objects (kind I)
    have no real completion and no rules applied, so they never count as compatible."""
    fl=dict(o.get('bounds') or {})
    key=tuple(int(v) for v in o['key'])
    if 'beyond_all' not in fl:fl.update(novelty_flags((o['kind'],key)))
    if fl.get('perfect_compatible') is None or o['kind']=='I':
        try:
            import perfect_rules
            fl['perfect_compatible']=o['kind']!='I' and perfect_rules.excluded(o['kind'],key) is None
        except Exception:fl['perfect_compatible']=None
    o['bounds']=fl
    return fl


def verify_perfect(x,y,z):
    """Independent big-integer check of both perfect-cuboid charts; returns the 7 lengths or None."""
    def sq(n):return n>0 and isqrt(n)**2==n
    for a,b,c in ((x,y,z),):
        if sq(a*a+b*b) and sq(a*a+c*c) and sq(b*b+c*c) and sq(a*a+b*b+c*c):
            return [a,b,c,isqrt(a*a+b*b),isqrt(a*a+c*c),isqrt(b*b+c*c),isqrt(a*a+b*b+c*c)]
    t=z*z-y*y
    if sq(t):
        c=isqrt(t)
        if sq(x*x+y*y) and sq(x*x+c*c) and sq(y*y+c*c) and sq(x*x+y*y+c*c):
            return [x,y,c,isqrt(x*x+y*y),isqrt(x*x+c*c),isqrt(y*y+c*c),isqrt(x*x+y*y+c*c)]
    return None


class Hunt:
    def __init__(s,a):
        s.a=a;s.base=Path(a.base);s.base.mkdir(parents=True,exist_ok=True);s.rng=random.Random(a.seed)
        s.lock=threading.Lock();s.lo=a.lo;s.hi=a.hi
        s.rathbun=set()   # filled in main()
        s.seeds=json.load(open(a.seeds))          # list of {"pattern":[...],"rough":k,"x":int,"weight":w}
        from itertools import accumulate
        s.seed_cum=list(accumulate(q['weight'] for q in s.seeds))
        s.arms=dict(a.arms)
        s.stats={arm:Counter() for arm in s.arms}
        if (s.base/'arm_stats.json').exists():
            for arm,c in json.load(open(s.base/'arm_stats.json')).items():
                if arm in s.stats:
                    s.stats[arm]=Counter(c)
                    if 'examined_tracked' not in c:s.stats[arm]['novel_pairs']=0   # counter baseline must start together
        s.found={};s.success_edges=[];s.alerts=[];s.audit_fail=[];s.recent=[]
        s.generator_patterns=[];s.generator_version=None
        s.gen_dir=Path(a.generator_dir) if a.generator_dir else s.base/'generator'
        s.seed_x=set(q['x'] for q in s.seeds)
        s.share=[Path(d) for d in a.share.split(',') if d];s.shared_edges=[];s.shared_at=0
        s.results=open(s.base/'hunt_results.jsonl','a');s.objects=open(s.base/'objects.jsonl','a')
        s.started=time.time();s.snaps=[];s.last_snap=0
        if (s.base/'timeline.jsonl').exists():
            s.snaps=[json.loads(l) for l in open(s.base/'timeline.jsonl')]
        # resume
        if (s.base/'objects.jsonl').exists():
            for line in open(s.base/'objects.jsonl'):
                o=json.loads(line);s.found[(o['kind'],tuple(int(v) for v in o['key']))]=o
            for key,o in list(s.found.items()):
                # objects mislabelled AUDIT_FAIL by the old smallest_side (it counted a non-integer edge): re-classify once, appending
                # a correction line so the reload is idempotent
                if o['status']=='AUDIT_FAIL' and smallest_side(o['kind'],key)>RATHBUN_SS:
                    o=dict(o,status='NEW',smallest_side=str(smallest_side(o['kind'],key)),reclassified='AUDIT_FAIL->NEW: smallest integer edge beyond Rathbun table')
                    s.found[key]=o;s.objects.write(json.dumps(o)+'\n');s.objects.flush()
                    if o['arm'] in s.stats:
                        c=s.stats[o['arm']];c['AUDIT_FAIL_'+o['kind']]=max(0,c['AUDIT_FAIL_'+o['kind']]-1);c['NEW_'+o['kind']]+=1
            for o in s.found.values():
                if o['status']=='NEW':s.success_edges.append((int(o['x']),o['arm']))
                elif o['status']=='AUDIT_FAIL':s.audit_fail.append(o)

    def load_champion(s):
        if not s.a.champion or time.time()-getattr(s,'champ_at',0)<300:return getattr(s,'champ_fn',None)
        s.champ_at=time.time()
        try:
            rec=json.load(open(s.a.champion));code=rec['code']
            if rec.get('sha')!=getattr(s,'champ_sha',None):
                from sandbox import check_program,SAFE_BUILTINS
                check_program(code,'propose')
                ns={'__builtins__':SAFE_BUILTINS};exec(compile(code,'<champion>','exec'),ns)
                s.champ_fn=ns['propose'];s.champ_sha=rec.get('sha')
        except Exception:pass
        return getattr(s,'champ_fn',None)

    def load_generator(s):
        g=sorted(s.gen_dir.glob('patterns_v*.json'))
        if g and g[-1].name!=s.generator_version:
            d=json.load(open(g[-1]));s.generator_patterns=d['patterns'];s.generator_version=g[-1].name

    def propose(s,arm,rng):
        for _ in range(200):
            if arm=='random':
                x=int(math.exp(rng.uniform(math.log(s.lo),math.log(s.hi))))
            elif arm=='smooth':
                pat=[0]*len(SMALLP)
                for _ in range(rng.randint(4,18)):pat[min(int(rng.expovariate(0.25)),len(SMALLP)-1)]+=1
                x=realize(pat,s.lo,s.hi,rng,rng.choice((1,1,2)))
            elif arm=='seedpattern':
                sd=rng.choices(s.seeds,cum_weights=s.seed_cum)[0]
                x=realize(sd['pattern'],s.lo,s.hi,rng,max(1,sd['rough']))
            elif arm=='generator':
                s.load_generator()
                if not s.generator_patterns:return None
                sd=rng.choice(s.generator_patterns);x=realize(sd['pattern'],s.lo,s.hi,rng,max(1,sd['rough']))
            elif arm=='evolved':
                fn=s.load_champion()
                if fn is None:
                    sd=rng.choices(s.seeds,cum_weights=s.seed_cum)[0];x=realize(sd['pattern'],s.lo,s.hi,rng,max(1,sd['rough']))
                else:
                    try:
                        pat,rough=fn(rng);pat=[max(0,min(int(v),40)) for v in list(pat)[:25]]+[0]*max(0,25-len(pat))
                        x=realize(pat,s.lo,s.hi,rng,max(1,min(int(rough),3)))
                    except Exception:x=None
            elif arm=='mutate':
                with s.lock:
                    if time.time()-s.shared_at>60:
                        s.shared_at=time.time();se=[]
                        for d in s.share:
                            f=d/'objects.jsonl'
                            if f.exists():
                                for line in open(f):
                                    o=json.loads(line)
                                    if o['status']=='NEW':se.append(int(o['x']))
                        s.shared_edges=se[-2000:]
                    pool=[e for e,_ in s.success_edges[-500:]]+s.shared_edges
                parent=rng.choice(pool) if pool else rng.choice(s.seeds)['x']
                x=parent
                for _ in range(rng.randint(1,3)):
                    op=rng.random();p=rng.choice(SMALLP[:12])
                    if op<0.35:x*=p
                    elif op<0.7 and x%p==0:x//=p
                    else:x=x//p*rng.choice(SMALLP[:12]) if x%p==0 else x*p
                while x<s.lo:x*=rng.choice(SMALLP[:8])
                while x>=s.hi:
                    sp=[p for p in SMALLP if x%p==0]
                    x=x//(sp[-1] if sp else 2)
            else:raise ValueError(arm)
            if x and s.lo<=x<s.hi and x<(1<<63) and x not in s.seed_x:return x
        return None

    def record(s,arm,d,wall):
        x=d['x'];st=s.stats[arm]
        if 'error' in d:
            with s.lock:st['kernel_error']+=1
            return
        st['edges']+=1;st['seconds']+=max(d.get('seconds',0.0),wall);   # charge real wall time (proposal + IPC + kernel)
        st['examined']+=d.get('examined',0);st['novel_pairs']+=d.get('novel_pairs',0);st['compatible_pairs']+=d.get('compatible_pairs',0);st['examined_compat_tracked']+=d.get('examined',0) if 'compatible_pairs' in d else 0;st['edges_excluded']+=1 if d.get('edge_excluded') else 0;st['examined_tracked']+=d.get('examined',0) if 'novel_pairs' in d else 0;st['incomplete']+=(not d.get('complete',True))
        if 'skipped' in d:st['skipped']+=1
        new_here=0
        for h in d.get('hits',[]):
            kind=h[0];y=int(h[1]);z=int(h[2])
            if kind=='P':
                lengths=verify_perfect(x,y,z)
                with s.lock:
                    s.alerts.append({'utc':now(),'arm':arm,'x':x,'y':y,'z':z,'independent_verification':lengths,
                                     'bounds':novelty_flags(('P',tuple(sorted(v*v for v in lengths[:3])))) if lengths else None})
                (s.base/'PERFECT_CUBOID_ALERT.json').write_text(json.dumps(s.alerts,indent=1))
                continue
            key=canonical(kind,x,y,z);ss=smallest_side(kind,key)
            with s.lock:
                if key in s.found:st['duplicate']+=1;continue
                status='NEW' if ss>RATHBUN_SS else ('AUDIT_OK' if (kind,key[1]) in s.rathbun_idx() else 'AUDIT_FAIL')
                fl=novelty_flags(key)
                try:
                    import perfect_rules
                    fl['perfect_compatible']=kind!='I' and perfect_rules.excluded(kind,key[1]) is None
                except Exception:fl['perfect_compatible']=None
                o={'utc':now(),'arm':arm,'kind':kind,'x':str(x),'y':str(y),'z':str(z),'dy':h[3],'dz':h[4],'factors':d.get('factors'),
                   'smallest_side':str(ss),'status':status,'key':[str(v) for v in key[1]],'bounds':fl}
                if status=='NEW':
                    for fk,fv in fl.items():
                        if fv:st['flag_'+fk]+=1
                s.found[key]=o;s.objects.write(json.dumps(o)+'\n');s.objects.flush()
                st[f'{status}_{kind}']+=1
                if status=='NEW':new_here+=1;s.success_edges.append((x,arm));s.recent.append(o);s.recent=s.recent[-20:]
                if status=='AUDIT_FAIL':s.audit_fail.append(o)
        s.results.write(json.dumps({'arm':arm,'x':x,'np':d.get('np'),'examined':d.get('examined'),'complete':d.get('complete'),
                                    'seconds':d.get('seconds'),'prim_hits':d.get('prim_hits'),'new':new_here,'factors':d.get('factors'),
                                    'novel':d.get('novel_pairs'),'compat':d.get('compatible_pairs'),'skipped':d.get('skipped'),'excluded':d.get('edge_excluded'),
                                    'policy':d.get('policy_pairs_seen'),'prefilter':d.get('prefilter'),'utc':now()})+'\n')

    def rathbun_idx(s):
        return s.rathbun

    def worker(s,cpu,deadline):
        rng=random.Random(s.a.seed*1000+cpu)
        cmd=['taskset','-c',str(cpu),s.a.binary] if s.a.pin else [s.a.binary]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
        arms=list(s.arms)
        while time.time()<run_until(s.base.parent/'RUN_UNTIL.json',deadline) and not (s.base/'STOP').exists():
            with s.lock:   # equalize compute: expected core-seconds per arm proportional to its share
                w=[s.arms[k]/max(1e-4,(s.stats[k]['seconds']+0.05*20)/(s.stats[k]['edges']+20)) for k in arms]
            arm=rng.choices(arms,weights=w)[0]
            tp=time.time()
            x=s.propose(arm,rng)
            if x is None:time.sleep(0.2);continue
            t0=time.time();p.stdin.write(f'{x} {s.a.mode} {s.a.W} {s.a.budget}\n');p.stdin.flush()
            line=p.stdout.readline()
            if not line:
                with s.lock:s.stats[arm]['kernel_crash']+=1
                p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1);continue
            s.record(arm,json.loads(line),time.time()-tp)
        p.stdin.close();p.wait(10)

    def status(s,deadline):
        with s.lock:
            if time.time()-s.last_snap>=600:
                s.last_snap=time.time()
                snap={'utc':now(),'arms':{arm:{'core_hours':st['seconds']/3600,'new':sum(v for k,v in st.items() if k.startswith('NEW_'))} for arm,st in s.stats.items()}}
                s.snaps.append(snap)
                with open(s.base/'timeline.jsonl','a') as fh:fh.write(json.dumps(snap)+'\n')
            hourly=[]
            for j in range(6,len(s.snaps),6):
                a0,a1=s.snaps[j-6]['arms'],s.snaps[j]['arms'];row={'utc':s.snaps[j]['utc'],'arms':{}}
                tot_new=0;tot_h=0
                for arm in a1:
                    dn=a1[arm]['new']-a0.get(arm,{}).get('new',0);dh=a1[arm]['core_hours']-a0.get(arm,{}).get('core_hours',0)
                    row['arms'][arm]={'new':dn,'core_hours':round(dh,3),'rate':round(dn/dh,3) if dh>0 else None};tot_new+=dn;tot_h+=dh
                row['total']={'new':tot_new,'core_hours':round(tot_h,3),'rate':round(tot_new/tot_h,3) if tot_h>0 else None}
                hourly.append(row)
            arms={}
            for arm,st in s.stats.items():
                core_h=st['seconds']/3600
                new=sum(v for k,v in st.items() if k.startswith('NEW_'))
                arms[arm]={'share':s.arms[arm],'edges':st['edges'],'core_hours':round(core_h,3),'pairs_examined':st['examined'],
                           'new_objects':new,'new_by_type':{t:st.get(f'NEW_{t}',0) for t in 'BFEI'},
                           'audited_known':sum(v for k,v in st.items() if k.startswith('AUDIT_OK')),
                           'audit_failures':sum(v for k,v in st.items() if k.startswith('AUDIT_FAIL')),
                           'new_per_core_hour':round(new/core_h,2) if core_h>0 else None,
                           'new_per_billion_pairs':round(new/(st['examined']/1e9),3) if st['examined'] else None,
                           'incomplete_edges':st['incomplete'],'skipped_edges':st['skipped'],'kernel_crashes':st['kernel_crash'],
                           'new_beyond':{k[5:]:v for k,v in st.items() if k.startswith('flag_')},'novel_pairs':st['novel_pairs']}
            dl=run_until(s.base.parent/'RUN_UNTIL.json',deadline)
            d={'band':s.a.band,'novel_only':s.a.mode==3,'state':'RUNNING' if time.time()<dl else 'DONE','updated':now(),'started':datetime.fromtimestamp(s.started,timezone.utc).isoformat(),
               'deadline':datetime.fromtimestamp(dl,timezone.utc).isoformat(),'territory':[s.lo,s.hi],'window_bits':s.a.W,
               'budget_pairs_per_edge':s.a.budget,'allocation':'compute-balanced by arm share','workers':len(s.a.cpus),'arms':arms,'distinct_objects':len(s.found),
               'new_objects':sum(1 for o in s.found.values() if o['status']=='NEW'),'bounds':BOUNDS,
               'new_beyond':{fk:sum(1 for o in s.found.values() if o['status']=='NEW' and object_flags(o).get(fk)) for fk in
                             ('beyond_rathbun','beyond_matson_smallest_edge','odd_edge_beyond_matson','odd_edge_beyond_project','body_beyond_yoyo_catalog','body_beyond_yoyo_perfect','beyond_all','perfect_compatible')},'generator_version':s.generator_version,
               'hourly':hourly[-24:],'perfect_alerts':s.alerts,
               'compatible_tests':{'total':sum(v['examined_compat_tracked'] for v in s.stats.values()),'compatible':sum(v['compatible_pairs'] for v in s.stats.values()),
                                   'edges_excluded':sum(v['edges_excluded'] for v in s.stats.values()),
                                   'definition':'novel-territory pair tests that also satisfy every proven congruence condition, on edges not excluded by the proven edge theorems'},
               'pair_tests':{'total':sum(v['examined_tracked'] for v in s.stats.values()),'novel_territory':sum(v['novel_pairs'] for v in s.stats.values()),'all_time_pair_tests':sum(v['examined'] for v in s.stats.values()),
                             'definition':'pair tests whose hypothetical perfect cuboid (either chart) has smallest edge > 5e11, exactly one odd edge > 64,927,388,743,686, body > 2^53'},'audit_failures':s.audit_fail[-5:],'recent_new':s.recent[-12:],'champion_sha':getattr(s,'champ_sha',None)}
        tmp=s.base/'HUNT_STATUS.json.tmp';tmp.write_text(json.dumps(d,indent=1));tmp.replace(s.base/'HUNT_STATUS.json')
        with s.lock:
            tmp2=s.base/'arm_stats.json.tmp';tmp2.write_text(json.dumps({k:dict(v) for k,v in s.stats.items()}));tmp2.replace(s.base/'arm_stats.json')


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--base',required=True);ap.add_argument('--binary',required=True);ap.add_argument('--seeds',required=True)
    ap.add_argument('--rathbun-keys',required=True);ap.add_argument('--cpus',required=True);ap.add_argument('--hours',type=float,default=12)
    ap.add_argument('--lo',type=int,default=10**14);ap.add_argument('--hi',type=int,default=10**17);ap.add_argument('--W',type=float,default=3.0)
    ap.add_argument('--budget',type=int,default=500_000_000);ap.add_argument('--seed',type=int,default=20260914);ap.add_argument('--no-pin',action='store_true')
    ap.add_argument('--arms',default='random:0.15,smooth:0.15,seedpattern:0.2,generator:0.3,mutate:0.2')
    ap.add_argument('--champion',default='');ap.add_argument('--mode',type=int,default=1,choices=(1,3,4),help='1: primitive window; 3: only pairs where a perfect cuboid would be beyond all bounds AND passes every proven congruence; 4: only pairs beyond all bounds, every congruence class (near misses do not satisfy the perfect-cuboid congruences, so mode 3 finds almost none)');ap.add_argument('--generator-dir',default='');ap.add_argument('--share',default='');ap.add_argument('--band',default='')
    a=ap.parse_args();a.cpus=[int(c) for c in a.cpus.split(',')];a.pin=not a.no_pin
    a.arms=[(k,float(v)) for k,v in (t.split(':') for t in a.arms.split(','))]
    h=Hunt(a)
    # index Rathbun keys by (kind, sorted squared edges)
    h.rathbun=set((k[0],tuple(int(v) for v in k[1])) for k in json.load(open(a.rathbun_keys)))
    deadline=time.time()+a.hours*3600
    ts=[threading.Thread(target=h.worker,args=(c,deadline),daemon=True) for c in a.cpus]
    for t in ts:t.start()
    while any(t.is_alive() for t in ts):
        h.status(deadline);time.sleep(10)
        if time.time()>run_until(h.base.parent/'RUN_UNTIL.json',deadline)+1200:break   # a worker still blocked 20 min after the end time must not keep the unit alive
    h.status(deadline)


if __name__=='__main__':main()
