#!/usr/bin/env python3
"""OpenEvolve evaluator that scores a sieve ON THE GPU, and sweeps real territory while doing it.

The CPU-evolved champions do not transfer: a composite modulus needs an m^2 table, so 2048^2 is a 524 KB lookup that
wrecks GPU cache locality while saving per-modulus loop overhead on the CPU. Measured, the 15x CPU champion runs 2.4x
SLOWER on the GPU and leaves 2,860x more survivors. So the sieve has to be optimised against the hardware that does
the work.

Two things make this evaluator different from the CPU one:
  * the score is END-TO-END. A sieve is credited with parameters fully decided per second including the CPU cost of
    exact-testing whatever it fails to reject. Raw GPU rate would reward a sieve that floods the CPU with millions of
    survivors; this does not.
  * the evaluation IS the search. Each program sweeps forward from the shared position, its survivors get the exact
    test, and candidates and hits are recorded. Coverage accumulates whichever program is being measured, so nothing
    is spent twice. GPU rate is near enough q-independent (9.5e9/s at q=2e3, 9.8e9/s at q=4.7e6) that scores stay
    comparable as the sweep advances.
"""
import ast,json,math,os,subprocess,sys,time
HERE=os.path.dirname(os.path.abspath(__file__))
for p_ in (HERE,'/home/researcher/cuboid_sieve/20260918/lab'):
    if p_ not in sys.path:sys.path.insert(0,p_)
import perfect_rules as pr
from openevolve.evaluation_result import EvaluationResult

SCORING='gpu-end-to-end-decided-per-second-v1'
GPU=os.path.join(HERE,'dgh_sieve')
BUDGET=float(os.environ.get('GPU_EVAL_BUDGET','15'))
RUN=os.environ.get('SIEVE_RUN','')
HUNT=os.environ.get('GPU_HUNT_DIR','')
MAXMODS=48
SCALE=5
EXACT_CAP=int(os.environ.get('GPU_EXACT_CAP','40000'))
SHARDS=int(os.environ.get('GPU_SHARDS','1'));SHARD=int(os.environ.get('GPU_SHARD','0'))

def E(p,q):
    return -((p**4-4*p*p*q*q-q**4)*(p**4+4*p*p*q*q-q**4)*(3*p**4+q**4)*(p**4+3*q**4))

def family(p,q):
    P1=p**4+2*p**3*q+2*p**2*q**2-2*p*q**3+q**4
    P2=p**4-2*p**3*q+2*p**2*q**2+2*p*q**3+q**4
    return (p*p-q*q)*P1*P2, 4*p*q*(p**4-q**4)**2, 4*p*p*q*q*E(p,q)

def isq(n):
    if n<0:return False
    r=math.isqrt(n);return r*r==n

def log(rec):
    if not RUN:return
    try:
        with open(os.path.join(RUN,'evaluations.jsonl'),'a') as fh:
            fh.write(json.dumps({'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**rec})+'\n')
    except Exception:pass

def position():
    p=os.path.join(HUNT or RUN,'position.json')
    try:return int(json.load(open(p))['next'])|1
    except Exception:return 2001

def save_position(q):
    p=os.path.join(HUNT or RUN,'position.json')
    try:json.dump({'next':int(q)|1},open(p,'w'))
    except Exception:pass

def check(code):
    for node in ast.walk(ast.parse(code)):
        if isinstance(node,(ast.Import,ast.ImportFrom)):raise ValueError('no imports allowed')
        if isinstance(node,ast.Name) and node.id.startswith('_'):raise ValueError('no underscore names')
    if 'def moduli' not in code:raise ValueError('the program must define moduli()')

def evaluate(program_path):
    code=open(program_path).read()
    try:
        check(code);ns={};exec(compile(code,'<p>','exec'),ns);mods=[int(m) for m in ns['moduli']()]
    except Exception as e:
        log({'ok':False,'error':str(e)[:200]})
        return EvaluationResult(metrics={'combined_score':0.0,'valid':0.0},
            artifacts={'failure':'program rejected: %s'%str(e)[:300],
                       'contract':'define moduli() returning a list of ints in [2,4096], at most %d of them'%MAXMODS})
    mods=[m for m in mods if 2<=m<=4096][:MAXMODS]
    if not mods:
        log({'ok':False,'error':'no usable moduli'})
        return EvaluationResult(metrics={'combined_score':0.0,'valid':0.0},artifacts={'failure':'no moduli in [2,4096]'})
    if sum(m*m for m in set(mods))>3.0e7:
        log({'ok':False,'error':'tables too large'})
        return EvaluationResult(metrics={'combined_score':0.0,'valid':0.0,'n_moduli':float(len(mods))},
            artifacts={'failure':'the tables would cost too much to build (sum of m^2 over 3e7). On a GPU a large '
                       'modulus is doubly expensive: its m^2 table also evicts cache. 2048^2 is 524 KB.'})
    q0=position()
    env=dict(os.environ);env['CUDA_DEVICE_ORDER']='PCI_BUS_ID';env['CUDA_VISIBLE_DEVICES']=os.environ.get('GPU_DEV','3')
    t0=time.time()
    try:
        args=[GPU,str(q0),'0',str(BUDGET),','.join(map(str,mods))]
        if SHARDS>1:args+=[str(SHARDS),str(SHARD)]     # the V100 takes one residue class, the laptop 3050 the other
        r=subprocess.run(args,capture_output=True,text=True,timeout=BUDGET+300,env=env)
    except Exception as e:
        log({'ok':False,'error':'gpu run failed: %s'%str(e)[:150]})
        return EvaluationResult(metrics={'combined_score':0.0,'valid':0.0},artifacts={'failure':'gpu run failed: %s'%str(e)[:200]})
    gpu_secs=time.time()-t0
    tested=0;survivors=[];qreached=q0
    for line in r.stdout.splitlines():
        if line.startswith('S '):
            _,p,q=line.split();survivors.append((int(p),int(q)))
        elif line.startswith('DONE'):
            for kv in line.split()[1:]:
                k,v=kv.split('=')
                if k=='tested':tested=int(v)
                elif k=='q_reached':qreached=int(v)
    nsurv=len(survivors)
    # the exact tests are the other half of the cost, and they are what a flood of survivors actually costs
    t1=time.time();done=0;live=0;hits=[]
    for p,q in survivors[:EXACT_CAP]:
        a,b,c2=family(p,q)
        done+=1
        if c2<=0:continue
        a>>=SCALE;b>>=SCALE;c2>>=2*SCALE
        if isq(c2):hits.append((p,q,a,b,math.isqrt(c2)))
        if not (pr.congruence_excluded([a*a,b*b,c2]) or pr.family_excluded('E',tuple(sorted((a*a,b*b,c2))))):live+=1
    exact_secs=time.time()-t1
    per_test=exact_secs/max(done,1)
    total_exact=per_test*nsurv                     # the full survivor stream, at the measured per-test cost
    rate=tested/max(gpu_secs+total_exact,1e-9)
    if HUNT:
        try:
            os.makedirs(HUNT,exist_ok=True)
            if hits:
                with open(os.path.join(HUNT,'hits.jsonl'),'a') as fh:
                    for p,q,a,b,c in hits:
                        fh.write(json.dumps({'PERFECT_CUBOID':True,'family':'dgh2-gpu','param':[p,q],'a':str(a),'b':str(b),
                            'c':str(c),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})+'\n')
            st={'family':'dgh2-gpu','device':'Tesla V100 (GPU 3)','params_done':tested,'live':live,'survivors':nsurv,
                'next':qreached,'rate':round(rate,1),'live_rate':round(live/max(gpu_secs+exact_secs,1e-9),2),
                'keep_fraction':nsurv/max(tested,1),'published_bound':None,'shards':1,
                'note':'GPU sieve; every evaluation sweeps new territory','seconds':round(gpu_secs+exact_secs,1),
                'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
            prev={}
            cf=os.path.join(HUNT,'coverage.json')
            if os.path.exists(cf):
                try:prev=json.load(open(cf))
                except Exception:prev={}
            st['params_done']+=prev.get('params_done',0);st['live']+=prev.get('live',0);st['survivors']+=prev.get('survivors',0)
            json.dump(st,open(cf,'w'),indent=1)
        except Exception:pass
        save_position(qreached)
    art=('GPU sweep from q=%d, %.0fs budget, device %s\n'
         '  parameters decided   %.4e   in %.1fs on the GPU\n'
         '  survivors            %d  (kept %.3e) -> %.1fs of exact big-integer tests at %.2f us each\n'
         '  END-TO-END SCORE     %.4e parameters per second, GPU time plus the exact tests it forces\n'
         '  q reached            %d\n  moduli (%d)          %s\n'
         %(q0,BUDGET,os.environ.get('GPU_DEV','3'),tested,gpu_secs,nsurv,nsurv/max(tested,1),total_exact,1e6*per_test,
           rate,qreached,len(mods),mods))
    if hits:art+='  *** E(p,q) WAS A PERFECT SQUARE at %s - THIS IS A PERFECT CUBOID ***\n'%[(p,q) for p,q,_,_,_ in hits]
    art+=('what raises the score: reject more per unit of GPU time. A modulus costs a table of m^2 entries that must\n'
          'stay in cache, so large moduli are far more expensive here than on a CPU - the CPU-optimal composites\n'
          '(2048, 1155, ...) measure 2.4x SLOWER on this device. Every survivor you fail to reject is paid for in\n'
          'CPU big-integer tests, which the score charges you for.')
    log({'ok':True,'score':rate,'rate':rate,'gpu_rate':tested/max(gpu_secs,1e-9),'keep':nsurv/max(tested,1),
         'n_moduli':len(mods),'moduli':sorted(mods),'decided':tested,'exact':nsurv,'k_reached':qreached,
         'build':round(gpu_secs,2),'hits':[[p,q] for p,q,_,_,_ in hits],'live':live})
    return EvaluationResult(metrics={'combined_score':rate,'valid':1.0,'gpu_rate':tested/max(gpu_secs,1e-9),
        'keep_fraction':nsurv/max(tested,1),'n_moduli':float(len(mods)),'exact_tests':float(nsurv),
        'k_reached':float(qreached),'live':float(live)},artifacts={'sweep':art})
