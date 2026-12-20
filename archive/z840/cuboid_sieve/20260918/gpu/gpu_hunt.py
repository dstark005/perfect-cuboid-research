#!/usr/bin/env python3
"""GPU sweep of the dGH-2 both-odd branch: the V100 rejects, the CPU decides what survives.

The GPU applies the residue sieve (validated survivor-for-survivor against the CPU sieve) and streams back the few
parameters it cannot reject. Each of those gets the exact big-integer test here - E(p,q) is a perfect square exactly
when the family yields a PERFECT CUBOID. Output goes in the same files the CPU sweep writes, so the dashboard picks
it up with no changes.
"""
import json,math,os,subprocess,sys,time
HERE=os.path.dirname(os.path.abspath(__file__))
for p_ in (HERE,os.path.join(HERE,'..'),'/home/researcher/cuboid_sieve/20260918/lab'):
    if p_ not in sys.path:sys.path.insert(0,p_)
import perfect_rules as pr

GPU=os.environ.get('GPU_BIN') or os.path.join(HERE,'dgh_sieve')
SHARDS=int(os.environ.get('GPU_SHARDS','1'));SHARD=int(os.environ.get('GPU_SHARD','0'))
FAMILY=os.environ.get('GPU_FAMILY','dgh2-gpu')
MODS=[31,37,41,43,47,53,59,61,64,67,73]
SCALE=5

def E(p,q):
    return -((p**4-4*p*p*q*q-q**4)*(p**4+4*p*p*q*q-q**4)*(3*p**4+q**4)*(p**4+3*q**4))

def family(p,q):
    P1=p**4+2*p**3*q+2*p**2*q**2-2*p*q**3+q**4
    P2=p**4-2*p**3*q+2*p**2*q**2+2*p*q**3+q**4
    return (p*p-q*q)*P1*P2, 4*p*q*(p**4-q**4)**2, 4*p*p*q*q*E(p,q)

def isq(n):
    if n<0:return False
    r=math.isqrt(n);return r*r==n

def main():
    base=sys.argv[1];start=int(sys.argv[2]) if len(sys.argv)>2 else 2001
    total=float(sys.argv[3]) if len(sys.argv)>3 else 259200
    chunk=float(os.environ.get('GPU_CHUNK','20'))
    os.makedirs(base,exist_ok=True)
    ck=os.path.join(base,'position.json');q=start|1
    if os.path.exists(ck):
        try:q=max(q,json.load(open(ck))['next'])|1
        except Exception:pass
    cand=open(os.path.join(base,'candidates.jsonl'),'a');hits=open(os.path.join(base,'hits.jsonl'),'a')
    env=dict(os.environ);env['CUDA_DEVICE_ORDER']='PCI_BUS_ID';env['CUDA_VISIBLE_DEVICES']=os.environ.get('GPU_DEV','3')
    t0=time.time();tested=0;surv=0;live=0;n_since=0;gpu_secs=0.0
    stats={'family':FAMILY,'device':os.environ.get('GPU_NAME','Tesla V100 (GPU 3)'),'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
           'start_param':q,'published_bound':None,'note':'GPU sieve, exact test on the CPU'}
    while time.time()-t0<total:
        g0=time.time()
        args=[GPU,str(q),'0',str(chunk),','.join(map(str,MODS))]
        if SHARDS>1:args+=[str(SHARDS),str(SHARD)]
        r=subprocess.run(args,capture_output=True,text=True,timeout=chunk+300,env=env)
        gpu_secs+=time.time()-g0
        for line in r.stdout.splitlines():
            if line.startswith('S '):
                _,ps,qs=line.split();p=int(ps);qq=int(qs)
                surv+=1
                a,b,c2=family(p,qq)
                if c2<=0:continue
                a>>=SCALE;b>>=SCALE;c2>>=2*SCALE
                if isq(c2):
                    hits.write(json.dumps({'PERFECT_CUBOID':True,'family':FAMILY,'param':[p,qq],'a':str(a),'b':str(b),
                        'c':str(math.isqrt(c2)),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})+'\n');hits.flush()
                why=pr.congruence_excluded([a*a,b*b,c2]) or pr.family_excluded('E',tuple(sorted((a*a,b*b,c2))))
                if why:continue
                live+=1;n_since+=1
                if n_since>=200:
                    n_since=0
                    cand.write(json.dumps({'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'family':FAMILY,
                        'param':[p,qq],'x':str(a),'y':str(b),'z':'sqrt(%s)'%c2,'digits':len(str(max(a,b))),
                        'beyond_bounds':min(a,b)>500_000_000_000,'smallest_edge':'%.3e'%min(a,b)})+'\n');cand.flush()
            elif line.startswith('DONE'):
                for kv in line.split()[1:]:
                    k,v=kv.split('=')
                    if k=='tested':tested+=int(v)
                    elif k=='q_reached':q=max(q,int(v))|1
        dt=time.time()-t0
        stats.update({'next':q,'params_done':tested,'live':live,'survivors':surv,'beyond_bounds':tested,
                      'seconds':round(dt,1),'rate':round(tested/max(gpu_secs,1e-9),1),
                      'live_rate':round(live/max(dt,1e-9),1),'gpu_seconds':round(gpu_secs,1),
                      'keep_fraction':surv/max(tested,1),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
        json.dump(stats,open(os.path.join(base,'coverage.json'),'w'),indent=1)
        json.dump({'next':q},open(ck,'w'))
    print(json.dumps(stats))

main()
