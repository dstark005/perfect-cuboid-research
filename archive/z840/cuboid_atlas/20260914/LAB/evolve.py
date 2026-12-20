#!/usr/bin/env python3
"""AlphaEvolve-style program search for cuboid search-guidance rules.

A local LLM (Qwen via llama-server, OpenAI-compatible API) proposes Python/numpy functions
    def priority(F): -> score per candidate partner pair
Each program is scored EXACTLY on the validation pair universe (edges in [2^31, 2^32), objects new at
that scale): fitness = mean over budgets 1e-4,1e-3,1e-2 of sqrt(recall_EulerBrick * recall_FaceCuboid),
because a perfect cuboid is a pair that is simultaneously both. Island populations keep diversity.
The held-out test band [1e11, 2e11] is evaluated only for reporting champions, never for selection.
Generated code is AST-restricted (no imports, no dunder access, no I/O) and run in a forked
subprocess with a timeout.
"""
import argparse,ast,hashlib,json,multiprocessing as mp,random,re,threading,time,traceback,urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
import numpy as np

from pair_scoreboard import load,new_only,score

FEATURE_DOC={
 'log2x':'log2 of the edge x','log2y':'log2 of smaller partner y','log2z':'log2 of larger partner z',
 'log2ratio':'log2(z/y) >= 0','n_primes_N':'number of distinct primes of N (N=x^2, or x^2/4 for even x)',
 'total_exp_N':'sum of prime exponents of N','interior_count':'primes where a partner divisor takes a strictly partial power (summed over both partners)',
 'both_interior':'primes where BOTH partner divisors take a partial power (primitive pairs have 0)',
 'frac_same_alloc':'fraction of primes where both divisors take the same power','frac_mirror_alloc':'fraction of primes where the two powers sum to the full exponent',
 'alloc_L1':'normalized L1 distance between the two divisors exponent vectors','log2gcd_yz':'log2 gcd(y,z)','log2gcd_d':'log2 gcd of the two divisors',
 'v2y':'2-adic valuation of y','v2z':'2-adic valuation of z','y_mod8':'y mod 8','z_mod8':'z mod 8','x_mod8':'x mod 8',
 '3|y':'1 if 3 divides y','5|y':'1 if 5 divides y','7|y':'1 if 7 divides y','11|y':'1 if 11 divides y','13|y':'1 if 13 divides y',
 '3|z':'1 if 3 divides z','5|z':'1 if 5 divides z','7|z':'1 if 7 divides z','11|z':'1 if 11 divides z','13|z':'1 if 13 divides z',
 'v3x':'3-adic valuation of x','v5x':'5-adic valuation of x','v7x':'7-adic valuation of x','v11x':'11-adic valuation of x','v13x':'13-adic valuation of x',
 'y_mod3':'y mod 3','z_mod3':'z mod 3','y_mod5':'y mod 5','z_mod5':'z mod 5','primitive':'1 if gcd(x,y,z)=1',
}

SEEDS=[
 "def priority(F):\n    # exact primitivity filter, then partners of similar size\n    return F['primitive']*1000.0 - np.abs(F['log2ratio'])\n",
 "def priority(F):\n    # primitive pairs with no shared interior prime, larger common factor first\n    return F['primitive']*1000.0 - 100.0*F['both_interior'] + F['log2gcd_yz']\n",
 "def priority(F):\n    # primitive, balanced sizes, even partners\n    return F['primitive']*1000.0 - np.abs(F['log2ratio']) + 0.5*(F['v2y']+F['v2z'])\n",
]

BANNED_NAMES={'open','exec','eval','compile','__import__','globals','locals','vars','getattr','setattr','delattr','input',
              'breakpoint','exit','quit','os','sys','subprocess','socket','pathlib','shutil','importlib','memoryview','type','object'}
SAFE_BUILTINS={k:__builtins__[k] if isinstance(__builtins__,dict) else getattr(__builtins__,k) for k in
               ('abs','min','max','range','len','float','int','sum','enumerate','zip','round','bool','list','tuple','dict','pow')}


def check_code(code):
    tree=ast.parse(code)
    fns=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
    if not any(f.name=='priority' for f in fns):raise ValueError('no priority(F) function')
    for n in ast.walk(tree):
        if isinstance(n,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal,ast.With,ast.AsyncWith,ast.Lambda)) and not isinstance(n,ast.Lambda):
            raise ValueError(f'forbidden syntax {type(n).__name__}')
        if isinstance(n,ast.Name) and (n.id in BANNED_NAMES or (n.id.startswith('_') and n.id!='_')):raise ValueError(f'forbidden name {n.id}')
        if isinstance(n,ast.Attribute) and n.attr.startswith('_'):raise ValueError('forbidden attribute')
        if isinstance(n,ast.Constant) and isinstance(n.value,str) and '__' in n.value:raise ValueError('forbidden string')
    return True


UNIV={}


def _child(code,which,q):
    try:
        U=UNIV[which];F={n:U['X'][:,i] for i,n in enumerate(U['feature_names'])}
        ns={'np':np,'__builtins__':SAFE_BUILTINS};exec(compile(code,'<candidate>','exec'),ns)
        p=np.asarray(ns['priority'](F),dtype=np.float64)
        if p.shape!=(len(U['label']),):p=np.broadcast_to(p,(len(U['label']),)).astype(np.float64)
        if not np.all(np.isfinite(p)):p=np.nan_to_num(p,nan=-1e300,posinf=1e300,neginf=-1e300)
        res={}
        for t,name in ((None,'all'),([1],'B'),([2],'F'),([3],'E'),([4],'I')):res[name],_=score(U,p,t)
        q.put(('ok',res))
    except Exception as e:
        q.put(('error',f'{type(e).__name__}: {e}'[:400]))


def evaluate(code,which='val',timeout=60):
    try:check_code(code)
    except Exception as e:return None,f'rejected: {e}'
    ctx=mp.get_context('fork');q=ctx.Queue();pr=ctx.Process(target=_child,args=(code,which,q));pr.start()
    try:
        status,payload=q.get(timeout=timeout)
    except Exception:
        pr.kill();pr.join();return None,'timeout'
    pr.join(5)
    if status!='ok':return None,payload
    res=payload
    fit=float(np.mean([np.sqrt(res['B'][b]['recall']*res['F'][b]['recall']) for b in ('0.0001','0.001','0.01')]))
    return fit,res


PROMPT_HEAD="""You are improving a search-priority rule for an exact perfect-cuboid search.

For an integer edge x, its partners are all y with x^2+y^2 a perfect square; each partner comes from a
divisor d of N (N = x^2 for odd x, x^2/4 for even x). The search tests pairs y<z of partners exactly:
 - Euler brick: y^2+z^2 is a square;  - face cuboid: x^2+y^2+z^2 is a square;
 - a PERFECT CUBOID is a pair that is both at once.
There are ~10^15 pairs per band; objects are extremely rare. Your function assigns a priority to every
candidate pair so that real Euler bricks AND face cuboids are reached after as few tests as possible.
Fitness = mean over budgets (1e-4, 1e-3, 1e-2 of all pair tests) of sqrt(recall_bricks * recall_faces),
measured exactly on held-out data. Only primitive objects count (gcd(x,y,z)=1).

Available features F[name] (numpy float arrays, one entry per pair):
{features}

Rules: write ONE function `def priority(F):` returning a numpy array (same length). Use only `np` and
arithmetic; no imports, no loops over rows (vectorize), no I/O. Keep it under 40 lines. Explain the
idea in a one-line comment. Aim for genuinely new arithmetic structure (congruences, valuations,
allocation patterns, size relations), not just re-weighting.
"""


def build_prompt(parents,features):
    s=PROMPT_HEAD.format(features='\n'.join(f" - {k}: {v}" for k,v in features.items()))
    s+="\nHere are previous programs with their measured scores (higher is better):\n"
    for p in parents:
        m=p['metrics']
        s+=(f"\n# fitness={p['fitness']:.5f}  bricks recall@1e-3={m['B']['0.001']['recall']:.3f}  faces recall@1e-3={m['F']['0.001']['recall']:.3f}"
            f"  faces recall@1e-2={m['F']['0.01']['recall']:.3f}\n```python\n{p['code']}```\n")
    s+="\nWrite an improved `priority(F)`. Reply with a single ```python code block."
    return s


def ask_llm(url,key,prompt,temperature):
    body=json.dumps({'model':'qwen','messages':[{'role':'user','content':prompt}],'temperature':temperature,'top_p':0.95,
                     'max_tokens':1500,'chat_template_kwargs':{'enable_thinking':False}}).encode()
    req=urllib.request.Request(url+'/v1/chat/completions',data=body,headers={'Content-Type':'application/json','Authorization':'Bearer '+key})
    with urllib.request.urlopen(req,timeout=600) as r:d=json.load(r)
    txt=d['choices'][0]['message'].get('content') or ''
    m=re.findall(r"```(?:python)?\n(.*?)```",txt,re.S)
    return (m[-1] if m else txt),d.get('usage',{})


def now():return datetime.now(timezone.utc).isoformat()


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--val',required=True);ap.add_argument('--test',required=True);ap.add_argument('--out',required=True)
    ap.add_argument('--llm',default='http://127.0.0.1:8081');ap.add_argument('--key',default='local-qwen-evolve')
    ap.add_argument('--hours',type=float,default=12);ap.add_argument('--islands',type=int,default=4)
    ap.add_argument('--concurrency',type=int,default=4);ap.add_argument('--island-size',type=int,default=10)
    a=ap.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    UNIV['val']=new_only(load(a.val),1<<31);UNIV['test']=new_only(load(a.test),100000000000)
    features={k:FEATURE_DOC.get(k,k) for k in UNIV['val']['feature_names']}
    rng=random.Random(7);lock=threading.Lock()
    islands=[[] for _ in range(a.islands)];log=open(out/'candidates.jsonl','a')
    state={'started':now(),'evaluated':0,'rejected':0,'best':None,'history':[],'test_reports':[],'llm_tokens':0}
    def add(island,code,fit,res,origin):
        rec={'code':code,'fitness':fit,'metrics':res,'origin':origin,'sha':hashlib.sha256(code.encode()).hexdigest()[:16],'utc':now()}
        with lock:
            pool=islands[island]
            if any(p['sha']==rec['sha'] for p in pool):return
            pool.append(rec);pool.sort(key=lambda p:-p['fitness']);del pool[a.island_size:]
            if state['best'] is None or fit>state['best']['fitness']:
                state['best']=dict(rec,island=island);state['history'].append({'utc':rec['utc'],'fitness':fit,'evaluated':state['evaluated']})
                tf,tres=evaluate(code,'test')
                state['test_reports'].append({'utc':rec['utc'],'sha':rec['sha'],'val_fitness':fit,'test_fitness':tf,'test':tres})
    for i,code in enumerate(SEEDS):
        fit,res=evaluate(code)
        for isl in range(a.islands):add(isl,code,fit,res,'seed')
    deadline=time.time()+a.hours*3600
    def write_status():
        with lock:
            s={'state':'RUNNING' if time.time()<deadline else 'DONE','updated':now(),**{k:state[k] for k in ('started','evaluated','rejected','history','llm_tokens')},
               'best':state['best'],'latest_test_report':state['test_reports'][-1] if state['test_reports'] else None,
               'islands':[[{'fitness':p['fitness'],'sha':p['sha'],'origin':p['origin']} for p in isl] for isl in islands],
               'selection_universe':'val: edges [2^31,2^32), objects new at scale','report_universe':'test: edges [1e11,2e11], never used for selection'}
        tmp=out/'EVOLVE_STATUS.json.tmp';tmp.write_text(json.dumps(s,indent=1));tmp.replace(out/'EVOLVE_STATUS.json')
    write_status()
    def one(k):
        isl=k%a.islands
        with lock:
            pool=list(islands[isl])
        parents=sorted(rng.sample(pool,min(3,len(pool))),key=lambda p:p['fitness'])
        try:
            code,usage=ask_llm(a.llm,a.key,build_prompt(parents,features),rng.choice([0.7,0.9,1.1]))
        except Exception as e:
            time.sleep(10);return
        fit,res=evaluate(code)
        with lock:
            state['evaluated']+=1;state['llm_tokens']+=int(usage.get('total_tokens',0))
            if fit is None:state['rejected']+=1
        log.write(json.dumps({'utc':now(),'island':isl,'fitness':fit,'error':None if fit is not None else res,'code':code})+'\n');log.flush()
        if fit is not None:add(isl,code,fit,res,'llm')
    k=0
    with ThreadPoolExecutor(a.concurrency) as ex:
        futs=set()
        while time.time()<deadline:
            while len(futs)<a.concurrency:futs.add(ex.submit(one,k));k+=1
            done=[f for f in futs if f.done()]
            for f in done:
                futs.discard(f)
                if f.exception():traceback.print_exception(f.exception())
            if k%40==0:
                with lock:   # migration: best of a random island replaces worst of another
                    i,j=rng.sample(range(a.islands),2)
                    if islands[i] and islands[j]:
                        best=islands[i][0]
                        if all(p['sha']!=best['sha'] for p in islands[j]):islands[j][-1]=dict(best);islands[j].sort(key=lambda p:-p['fitness'])
            write_status();time.sleep(1)
    write_status()


if __name__=='__main__':main()
