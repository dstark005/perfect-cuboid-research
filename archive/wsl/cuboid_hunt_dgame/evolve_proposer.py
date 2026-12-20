#!/usr/bin/env python3
"""AlphaEvolve-style evolution of the SEARCH HEURISTIC itself, scored by running the exact search.

The LLM (Qwen via llama-server) writes   def propose(rng): -> (pattern, rough)
  pattern = exponents of the 25 primes <= 97; rough = number of prime factors > 97 (0..3).
The harness realizes each proposal as a concrete edge of random size in the evaluation band
[1e7, 1e10] (Rathbun-complete, so every find is audited), runs hunt256 exactly (primitive pairs,
3-bit size window) under a fixed compute budget with common random numbers, and scores
  fitness = (distinct Euler bricks + distinct face cuboids + 0.5 * distinct edge/imaginary) per core-minute.
Any audit failure (a find not in Rathbun's table) is logged as a correctness alarm. The current
champion is written to CHAMPION.json and used live as the `evolved` arm of the frontier/far hunts.
"""
import argparse,ast,hashlib,json,math,multiprocessing as mp,random,re,subprocess,threading,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path

from hunt_loop import SMALLP,realize,canonical,smallest_side
from sandbox import check_program,SAFE_BUILTINS
import perfect_rules

JUDGE_VERSION=5   # 5 = balanced brick x face scoring; finds count only if compatible with every proven perfect-cuboid condition (perfect_rules.py); random prime > 97; scale gate

SEEDS=[
'def propose(rng):\n    # resample the 60 most common prime patterns of real object edges (weighted by frequency)\n    table=[[[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 188], [[2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 130], [[0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 110], [[0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 91], [[0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 90], [[0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 88], [[2, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 85], [[0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 82], [[0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 82], [[2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 81], [[2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 78], [[0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 77], [[0, 2, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 73], [[0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 71], [[2, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 69], [[0, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 69], [[0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 68], [[0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 66], [[2, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 66], [[2, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 65], [[2, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 64], [[2, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 64], [[0, 2, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 63], [[0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 62], [[0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 62], [[2, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 61], [[0, 2, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 61], [[0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 61], [[5, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 60], [[2, 2, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 60], [[0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 59], [[2, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 59], [[2, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 59], [[0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 58], [[0, 2, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 58], [[4, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 57], [[4, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 57], [[4, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 54], [[0, 2, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 54], [[2, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 53], [[0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 52], [[2, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 51], [[0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 51], [[2, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 51], [[0, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 51], [[0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 51], [[0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 50], [[0, 2, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 50], [[0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 49], [[4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 49], [[0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 47], [[2, 1, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 47], [[2, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 46], [[4, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 46], [[0, 3, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 46], [[0, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 46], [[0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 46], [[0, 1, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 46], [[2, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 45], [[2, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 3, 45]]\n    weights=[t[2] for t in table]\n    t=rng.choices(table,weights=weights)[0]\n    return list(t[0]), max(1,t[1])\n',
"""def propose(rng):
    # control: a few random small primes with random exponents
    pattern=[0]*25
    for _ in range(rng.randint(3,12)):
        pattern[rng.randrange(25)]+=1
    return pattern, rng.choice([1,2])
""",
"""def propose(rng):
    # smooth: favour the smallest primes geometrically
    pattern=[0]*25
    for _ in range(rng.randint(4,18)):
        pattern[min(int(rng.expovariate(0.25)),24)]+=1
    return pattern, rng.choice([1,1,2])
""",
"""def propose(rng):
    # follow the divisibility frequencies of known object edges; exponent of 2 is 0 or >= 2
    freq=[0.70,0.70,0.54,0.44,0.44,0.35,0.25,0.26,0.20,0.18,0.15,0.14,0.12,0.11,0.09,0.09,0.08,0.08,0.06,0.06,0.06,0.05,0.05,0.05,0.05]
    pattern=[0]*25
    for i,f in enumerate(freq):
        if rng.random()<f:
            pattern[i]=1+int(rng.expovariate(1.2))
    if pattern[0]==1:pattern[0]=2
    return pattern, rng.choice([0,1,1,2,2])
""",
]

PROMPT="""You are evolving the edge-proposal heuristic of an exact perfect-cuboid search.

The search takes an integer edge x, lists every partner y with x^2+y^2 a perfect square (from the divisors
of x^2), and tests pairs of partners exactly for Euler bricks (y^2+z^2 square) and face cuboids
(x^2+y^2+z^2 square). A perfect cuboid is a pair that is both. Objects are rare; which edges get searched
decides everything. Your function chooses the prime structure of the next edge:

    def propose(rng):  # rng is a random.Random
        return pattern, rough
    pattern: list of 25 non-negative ints = exponents of primes [2,3,5,...,97]; rough: 0..3 = number of prime
    factors > 97 (the harness picks them at random so the edge lands at a random size in the band).

Score = distinct real objects found per core-minute of exact search (bricks and face cuboids count 1, edge
cuboids 0.5), measured by actually running the search. Edges with too many small primes cost a lot of
compute; edges with too few have almost no partners. Balance matters.

Statistics of 315,176 real object edges (Rathbun's complete table):
{stats}

Here are previous programs with their measured scores (higher is better):
{parents}

Write an improved `propose(rng)`. Use only `rng` and arithmetic (no imports, no I/O). Keep it under 40 lines,
with a one-line comment stating the idea. Reply with a single ```python code block."""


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


def _gen(code,seed,n,q):
    try:
        ns={'__builtins__':SAFE_BUILTINS};exec(compile(code,'<proposer>','exec'),ns)
        rng=random.Random(seed);out=[]
        for _ in range(n):
            pat,rough=ns['propose'](rng)
            pat=[max(0,min(int(v),40)) for v in list(pat)[:25]]+[0]*max(0,25-len(pat));out.append((pat,max(0,min(int(rough),3))))
        q.put(('ok',out))
    except Exception as e:q.put(('error',f'{type(e).__name__}: {e}'[:300]))


class Evaluator:
    def __init__(s,binary,cpus,rathbun,lo,hi,core_seconds,edge_budget):
        s.kernels=[subprocess.Popen(['taskset','-c',str(c),binary],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1) for c in cpus]
        s.rathbun=rathbun;s.lo=lo;s.hi=hi;s.core_seconds=core_seconds;s.edge_budget=edge_budget;s.lock=threading.Lock()

    def evaluate(s,code,seed=12345,lo=None,hi=None,core_seconds=None):
        try:
            check_program(code,'propose')
        except Exception as e:return None,f'rejected: {e}'
        budget=core_seconds or s.core_seconds
        lo=lo or s.lo;hi=hi or s.hi
        def batch(b):
            ctx=mp.get_context('fork');q=ctx.Queue();pr=ctx.Process(target=_gen,args=(code,seed*1000+b,50000,q));pr.start()
            try:status,props=q.get(timeout=30)
            except Exception:pr.kill();pr.join();return None,'timeout'
            pr.join(5)
            if status!='ok':return None,props
            rng=random.Random(seed*1000+b+1);edges=[]
            for pat,rough in props:
                x=realize(pat,lo,hi,rng,max(1,rough),require_rough=True)   # judge guard: every scored edge carries a random prime > 97
                if x:edges.append(x)
            return edges,None
        first,err=batch(0)
        if first is None:return None,err
        if not first:return None,'no valid edges in band'
        found={};used=0.0;n_edges=0;audit_fail=0;lockq=threading.Lock()
        pending={'it':iter(first),'b':0,'done':False}
        def next_edge():
            # keep drawing fresh proposal batches until the compute budget is spent (at most 60 batches)
            while True:
                try:return next(pending['it'])
                except StopIteration:
                    if pending['done'] or pending['b']>=60:pending['done']=True;return None
                    pending['b']+=1;more,_=batch(pending['b'])
                    if not more:pending['done']=True;return None
                    pending['it']=iter(more)
        def work(k):
            nonlocal used,n_edges,audit_fail
            while True:
                with lockq:
                    if used>=budget:return
                    x=next_edge()
                    if x is None:return
                k.stdin.write(f'{x} 1 3.0 {s.edge_budget}\n');k.stdin.flush();d=json.loads(k.stdout.readline())
                with lockq:
                    used+=d.get('seconds',0.0)+2e-4;n_edges+=1
                    for h in d.get('hits',[]):
                        if h[0]=='P':found[('P',x,h[1],h[2])]=1;continue
                        key=canonical(h[0],x,int(h[1]),int(h[2]))
                        if key not in found:
                            found[key]=1
                            if smallest_side(h[0],key)<=200_000_000_000 and (h[0],key[1]) not in s.rathbun:audit_fail+=1
        with s.lock:
            ts=[threading.Thread(target=work,args=(k,)) for k in s.kernels]
            for t in ts:t.start()
            for t in ts:t.join()
        c={t:sum(1 for k in found if k[0]==t) for t in 'BFEIP'}
        # size-weighted (max(1, log10(smallest side) - 6)); balanced: a perfect cuboid is a brick AND a face cuboid at once,
        # so score sqrt((bricks+1)(faces+1)) - 1, plus a small edge-cuboid bonus; finds incompatible with any proven perfect-cuboid condition score 0
        wB=wF=wE=0.0;excl={}
        for k in found:
            if k[0]=='P':continue
            why=perfect_rules.excluded(k[0],k[1])
            if why:excl[why]=excl.get(why,0)+1;continue
            w=max(1.0,math.log10(max(10,smallest_side(k[0],k)))-6)
            if k[0]=='B':wB+=w
            elif k[0]=='F':wF+=w
            else:wE+=w
        # fixed denominator: the whole compute budget, so finishing early cannot inflate a program's rate
        fit=(math.sqrt((wB+1)*(wF+1))-1+0.25*wE)/(max(used,budget)/60)
        return fit,{'counts':c,'core_seconds':round(used,2),'edges':n_edges,'batches':pending['b']+1,'audit_failures':audit_fail,'distinct':len(found),'excluded':excl,
                    'weighted':{'B':round(wB,2),'F':round(wF,2),'E':round(wE,2)}}

def _eval_worker(conn,binary,cpus,rathbun,lo,hi,core_seconds,edge_budget):
    ev=Evaluator(binary,cpus,rathbun,lo,hi,core_seconds,edge_budget)
    while True:
        try:msg=conn.recv()
        except EOFError:break
        if msg is None:break
        try:res=ev.evaluate(*msg[0],**msg[1])
        except Exception as e:res=(None,f'evaluator error: {type(e).__name__}: {e}'[:300])
        conn.send(res)


class EvalPool:
    """Several evaluators on disjoint CPU groups, each in its own process (one Python process cannot feed 40 kernels: the GIL
    starved them). evaluate() runs on whichever evaluator is free, so programs are scored in parallel; each run is the same
    measurement as before (same kernels-per-run scale, fixed core-second budget). Create before starting any threads."""
    def __init__(s,binary,groups,rathbun,lo,hi,core_seconds,edge_budget):
        import queue
        ctx=mp.get_context('fork');s.all=[];s.q=queue.Queue()
        for g in groups:
            parent,child=ctx.Pipe()
            pr=ctx.Process(target=_eval_worker,args=(child,binary,g,rathbun,lo,hi,core_seconds,edge_budget),daemon=False);pr.start()
            s.all.append((parent,pr));s.q.put(parent)

    def evaluate(s,*a,**k):
        c=s.q.get()
        try:
            c.send((a,k));return c.recv()
        finally:s.q.put(c)

    def close(s):
        for c,pr in s.all:
            try:c.send(None)
            except Exception:pass
        for c,pr in s.all:pr.join(30)


def ask(url,key,prompt,temp):
    body=json.dumps({'model':'qwen','messages':[{'role':'user','content':prompt}],'temperature':temp,'top_p':0.95,'max_tokens':1500,
                     'chat_template_kwargs':{'enable_thinking':False}}).encode()
    req=urllib.request.Request(url+'/v1/chat/completions',data=body,headers={'Content-Type':'application/json','Authorization':'Bearer '+key})
    d=json.load(urllib.request.urlopen(req,timeout=600));txt=d['choices'][0]['message'].get('content') or ''
    m=re.findall(r"```(?:python)?\n(.*?)```",txt,re.S);return (m[-1] if m else txt),d.get('usage',{})


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True);ap.add_argument('--binary',required=True);ap.add_argument('--rathbun-keys',required=True)
    ap.add_argument('--stats',required=True);ap.add_argument('--cpus',default='42,43,86,87');ap.add_argument('--hours',type=float,default=12)
    ap.add_argument('--core-seconds',type=float,default=60);ap.add_argument('--llm',default='http://127.0.0.1:8081');ap.add_argument('--key',default='local-qwen-evolve')
    ap.add_argument('--opus-every',type=int,default=4);ap.add_argument('--opus-backlog',type=int,default=3);ap.add_argument('--fable-every',type=int,default=10);ap.add_argument('--fable-backlog',type=int,default=3);ap.add_argument('--islands',type=int,default=3);ap.add_argument('--island-size',type=int,default=8);ap.add_argument('--concurrency',type=int,default=3)
    a=ap.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    rathbun=set((k[0],tuple(int(v) for v in k[1])) for k in json.load(open(a.rathbun_keys)))
    groups=[[int(c) for c in g.split(',')] for g in a.cpus.split(';') if g]   # ';' separates evaluator CPU groups
    ev=EvalPool(a.binary,groups,rathbun,10**7,10**10,a.core_seconds,30_000_000)
    LLMS=a.llm.split(',');inflight={u:0 for u in LLMS};llm_bad={u:0.0 for u in LLMS}
    stats=open(a.stats).read();rng=random.Random(11);lock=threading.Lock()
    islands=[[] for _ in range(a.islands)];log=open(out/'candidates.jsonl','a')
    st={'started':now(),'evaluated':0,'rejected':0,'best':None,'history':[],'audit_failures':0}
    def add(i,code,scores,info,origin,gate=True):
        fit=sum(scores)/len(scores)
        rec={'code':code,'fitness':fit,'scores':scores,'n_evals':len(scores),'info':info,'origin':origin,'sha':hashlib.sha256(code.encode()).hexdigest()[:16],'utc':now()}
        with lock:
            st['audit_failures']+=info.get('audit_failures',0)
            pool=islands[i]
            if any(p['sha']==rec['sha'] for p in pool):return
            pool.append(rec);pool.sort(key=lambda p:-p['fitness']);del pool[a.island_size:]
            if len(scores)>=3 and (st['best'] is None or fit>st['best']['fitness']):
                st['best']=rec;st['history'].append({'utc':rec['utc'],'fitness':fit,'scores':scores,'evaluated':st['evaluated'],'author':origin})
                if gate:gate_queue.append(rec)
    deadline0=time.time()+a.hours*3600
    DL=lambda:run_until(out.parent/'RUN_UNTIL.json',deadline0)
    gate_queue=[];st['deployed']=None;st['gate_results']=[]
    def scale_gate(rec):
        """Deploy a new leader only if it matches or beats the deployed champion at larger scale (edges 1e9-1e11, the top of the scoring range),
        with common random numbers and twice the scoring budget each."""
        st['gate_running']=True
        cur=st['deployed']
        # 3 paired runs (same random numbers for challenger and champion): one run each was too noisy to rank programs
        runs_new=[];runs_cur=[];i_new=None
        for _ in range(3):
            seed=random.randrange(1,10**9)
            fn,i_new=ev.evaluate(rec['code'],seed=seed,lo=10**9,hi=10**11,core_seconds=2*a.core_seconds)
            if fn is None:runs_new=None;break
            runs_new.append(fn)
            if cur:
                fc,_=ev.evaluate(cur['code'],seed=seed,lo=10**9,hi=10**11,core_seconds=2*a.core_seconds)
                runs_cur.append(fc or 0.0)
        f_new=None if not runs_new else sum(runs_new)/len(runs_new)
        f_cur=(sum(runs_cur)/len(runs_cur) if runs_cur else 0.0) if cur else 0.0
        passed=f_new is not None and (cur is None or f_new>=0.9*f_cur)
        res={'utc':now(),'challenger':rec['sha'],'challenger_author':rec['origin'],'challenger_small_scale':round(rec['fitness'],2),
             'challenger_large_scale':None if f_new is None else round(f_new,2),'champion':cur['sha'] if cur else None,
             'champion_large_scale':None if f_cur is None else round(f_cur,2),'passed':passed,
             'challenger_counts':(i_new or {}).get('counts') if isinstance(i_new,dict) else None,
             'challenger_runs':[round(v,2) for v in runs_new] if runs_new else None,'champion_runs':[round(v,2) for v in runs_cur]}
        with lock:
            st['gate_results'].append(res);st['gate_results']=st['gate_results'][-30:]
            if passed:
                st['deployed']=dict(rec,large_scale=f_new)
                tmp=out/'CHAMPION.json.tmp';tmp.write_text(json.dumps(st['deployed'],indent=1));tmp.replace(out/'CHAMPION.json')
        log.write(json.dumps({'utc':now(),'gate':res,'judge':JUDGE_VERSION})+'\n');log.flush()
        st['gate_running']=False
    def status():
        with lock:
            d={'state':'RUNNING' if time.time()<DL() else 'DONE','updated':now(),**st,
               'islands':[[{'fitness':round(p['fitness'],2),'n_evals':p.get('n_evals',1),'origin':p['origin'],'sha':p['sha']} for p in isl] for isl in islands],
               'evaluation':'distinct audited objects per core-minute of exact search, edges in [1e7,1e10]; fixed compute budget per run; balanced sqrt((bricks+1)(faces+1))-1 + 0.25*edge cuboids, size-weighted; finds must satisfy every proven perfect-cuboid condition; leaders confirmed by the mean of 3 runs; deployment requires passing a scale gate at edges 1e9-1e11 (mean of 3 paired runs vs the deployed champion)','evaluators':len(ev.all),'llm_servers':LLMS}
        tmp=out/'PROPOSER_STATUS.json.tmp';tmp.write_text(json.dumps(d,indent=1));tmp.replace(out/'PROPOSER_STATUS.json')
    prev=[json.loads(l) for l in open(out/'candidates.jsonl')] if (out/'candidates.jsonl').exists() else []
    prev=[c for c in prev if 'code' in c]
    seen=set();prev_best=[]
    for c in sorted([c for c in prev if c.get('fitness') is not None],key=lambda c:(-(c.get('fitness_version',1)),-c['fitness'])):
        h_=hashlib.sha256(c['code'].encode()).hexdigest()
        if h_ not in seen:seen.add(h_);prev_best.append(c)
    st['evaluated']=len(prev);st['fitness_version']=2
    # Restore the population from the log. Under the current judge a program's measurements are still valid, so the best
    # CONFIRMED programs (>= 3 runs, ranked by mean) go straight back into the islands without re-scoring. (Ranking by a single
    # logged score, as before, restored lucky one-run programs and dropped the confirmed ~4.1 leaders.)
    agg={}
    for c in prev:
        if c.get('judge')!=JUDGE_VERSION or not c.get('scores'):continue
        h16=hashlib.sha256(c['code'].encode()).hexdigest()[:16]
        g=agg.setdefault(h16,{'code':c['code'],'origin':c.get('author') or 'qwen','longest':[],'rescored':[],'info':c.get('info') or {}})
        if c.get('restart_rescore'):g['rescored']+=c['scores']          # independent fresh runs
        elif len(c['scores'])>=len(g['longest']):g['longest']=c['scores']  # child + champion re-checks (cumulative list)
        g['info']=c.get('info') or g['info']
    confirmed=sorted([(sum(v['longest']+v['rescored'])/len(v['longest']+v['rescored']),h,v) for h,v in agg.items() if len(v['longest']+v['rescored'])>=3],key=lambda t:-t[0])
    champ_file=out/'CHAMPION.json'
    if champ_file.exists():
        try:
            st['deployed']=json.load(open(champ_file))   # the gate compares new leaders against what the hunt is actually running
        except Exception:pass
    for rank,(m,h,v) in enumerate([t for t in confirmed if t[2]['origin']!='seed'][:a.islands*6]):
        add(rank%a.islands,v['code'],v['longest']+v['rescored'],v['info'],v['origin'],gate=False)
    if st['deployed'] and st['deployed'].get('sha') in agg:
        v=agg[st['deployed']['sha']]
        for i in range(a.islands):add(i,v['code'],v['longest']+v['rescored'],v['info'],v['origin'],gate=False)
    restored_seeds=set()
    for m,h,v in confirmed:
        if v['origin']=='seed':
            restored_seeds.add(v['code'])
            for i in range(a.islands):add(i,v['code'],v['longest']+v['rescored'],v['info'],'seed',gate=False)
    st['restored']={'confirmed_programs':len([t for t in confirmed if t[2]['origin']!='seed']),'best_restored':round(confirmed[0][0],2) if confirmed else None,
                    'deployed':(st['deployed'] or {}).get('sha')}
    # only programs without current-judge measurements are re-scored (starting programs on a fresh run, or after a judge change)
    restart=[(code,'seed') for code in SEEDS if code not in restored_seeds]+([(c['code'],c.get('author','qwen')) for c in prev_best[:6]] if not confirmed else [])
    def rescore(item):
        n_,(code,origin)=item;sc=[];info=None
        for sd in (12345,random.randrange(1,10**9),random.randrange(1,10**9)):
            f_,info=ev.evaluate(code,seed=sd)
            if f_ is None:break
            sc.append(f_)
        return n_,code,origin,sc,info
    with ThreadPoolExecutor(len(ev.all)) as rex:
      for n_,code,origin,sc,info in rex.map(rescore,list(enumerate(restart))):
        if len(sc)==3:
            log.write(json.dumps({'utc':now(),'island':n_%a.islands,'author':origin,'fitness':sum(sc)/3,'scores':sc,'fitness_version':2,'judge':JUDGE_VERSION,
                                  'restart_rescore':True,'info':info,'code':code})+'\n');log.flush()
            for i in (range(a.islands) if origin=='seed' else [n_%a.islands]):add(i,code,sc,info,origin)
        status()
    status()
    qdir=out/'opus_queue';qdir.mkdir(exist_ok=True)
    fdir=out/'fable_queue';fdir.mkdir(exist_ok=True)
    QUEUES={'opus':(qdir,a.opus_backlog),'fable':(fdir,a.fable_backlog)}
    def route(k):
        """Fable gets slot k%10==5 (odd k), Opus gets k%4==0 (even k): disjoint, so exactly 10% Fable, 25% Opus, 65% Qwen."""
        if a.fable_every and k%a.fable_every==a.fable_every//2:return 'fable'
        if a.opus_every and k%a.opus_every==0:return 'opus'
        return 'qwen'
    def one(k):
        i=k%a.islands
        with lock:pool=list(islands[i])
        parents=sorted(rng.sample(pool,min(3,len(pool))),key=lambda p:p['fitness'])
        ptxt=''.join(f"\n# score={p['fitness']:.1f} objects/core-min  counts={p['info']['counts']}\n```python\n{p['code']}```\n" for p in parents)
        prompt=PROMPT.format(stats=stats,parents=ptxt)
        who=route(k)
        if who!='qwen':
            # Claude queries (Opus 1 in 4, Fable 1 in 10) go out asynchronously, no timeout; the collector evaluates answers when they arrive
            qd,backlog=QUEUES[who]
            if len(list(qd.glob('req_*.json')))<backlog:
                rid=f'{int(time.time()*1000)}_{k}';tmp=qd/f'.req_{rid}.tmp';tmp.write_text(json.dumps({'id':rid,'prompt':prompt,'island':i,'model':who}))
                tmp.replace(qd/f'req_{rid}.json')
                with lock:st[who+'_requests']=st.get(who+'_requests',0)+1
            else:
                with lock:st[who+'_backlog_full']=st.get(who+'_backlog_full',0)+1
            return
        with lock:
            ok=[u for u in LLMS if time.time()-llm_bad[u]>120] or LLMS
            u=min(ok,key=lambda v:inflight[v]);inflight[u]+=1;temp=rng.choice([0.7,0.9,1.1])
        try:code,usage=ask(u,a.key,prompt,temp)
        except Exception:
            with lock:llm_bad[u]=time.time();st['llm_errors']=st.get('llm_errors',0)+1
            time.sleep(10);return
        finally:
            with lock:inflight[u]-=1
        finish(i,code,'qwen')

    def finish(i,code,author):
        fit,info=ev.evaluate(code)
        scores=[fit] if fit is not None else None
        if fit is not None:
            with lock:bar=st['best']['fitness'] if st['best'] else 0.0
            if fit>=0.8*bar:   # promising: confirm with two independent random draws before it can become champion
                for extra in range(2):
                    f2,_=ev.evaluate(code,seed=random.randrange(1,10**9))
                    if f2 is None:break
                    scores.append(f2)
            fit=sum(scores)/len(scores)
        with lock:
            st['evaluated']+=1
            if fit is None:st['rejected']+=1
        with lock:
            bo=st.setdefault('by_author',{}).setdefault(author,{'evaluated':0,'valid':0,'best':None,'became_champion':0})
            bo['evaluated']+=1
            if fit is not None:
                bo['valid']+=1;bo['best']=fit if bo['best'] is None else max(bo['best'],fit)
                if len(scores)>=3 and (st['best'] is None or fit>st['best']['fitness']):bo['became_champion']+=1
        log.write(json.dumps({'utc':now(),'island':i,'author':author,'fitness':fit,'scores':scores,'fitness_version':2,'judge':JUDGE_VERSION,'info':info,'code':code})+'\n');log.flush()
        if fit is not None:add(i,code,scores,info,author)
        with lock:
            st['since_recheck']=st.get('since_recheck',0)+1;due=st['since_recheck']>=25 and st['best'] is not None
            if due:st['since_recheck']=0;champ=dict(st['best'])
        if due:   # re-test the reigning champion with a fresh draw so a lucky score decays toward its true mean
            f3,_=ev.evaluate(champ['code'],seed=random.randrange(1,10**9))
            if f3 is not None:
                with lock:
                    sc=champ['scores']+[f3];newfit=sum(sc)/len(sc)
                    for isl in islands:
                        for p_ in isl:
                            if p_['sha']==champ['sha']:p_['scores']=sc;p_['fitness']=newfit;p_['n_evals']=len(sc)
                    for isl in islands:isl.sort(key=lambda p:-p['fitness'])
                    cands=[p_ for isl in islands for p_ in isl if p_.get('n_evals',1)>=3]
                    st['best']=max(cands,key=lambda p:p['fitness']) if cands else None
                    st['rechecks']=st.get('rechecks',0)+1
                    log.write(json.dumps({'utc':now(),'island':-1,'author':champ['origin'],'fitness':newfit,'scores':sc,'fitness_version':2,'judge':JUDGE_VERSION,
                                          'champion_recheck':True,'info':champ['info'],'code':champ['code']})+'\n');log.flush()
                    if st['best']:
                        tmp=out/'CHAMPION.json.tmp';tmp.write_text(json.dumps(st['best'],indent=1));tmp.replace(out/'CHAMPION.json')
    def collector():
        while time.time()<DL():
            for who,(qd,_) in QUEUES.items():
                for r in sorted(qd.glob('resp_*.json')):
                    try:d=json.loads(r.read_text())
                    except Exception:continue
                    r.unlink()
                    with lock:st[who+'_answered']=st.get(who+'_answered',0)+1
                    if d.get('code'):finish(int(d.get('island',0))%a.islands,d['code'],who)
                    else:
                        with lock:st[who+'_empty']=st.get(who+'_empty',0)+1
            time.sleep(10)
    threading.Thread(target=collector,daemon=True).start()
    k=0
    with ThreadPoolExecutor(a.concurrency) as ex:
        futs=set()
        while time.time()<DL():
            while len(futs)<a.concurrency:futs.add(ex.submit(one,k));k+=1
            for f in [f for f in futs if f.done()]:futs.discard(f)
            if k%30==0:
                with lock:
                    i,j=rng.sample(range(a.islands),2)
                    if islands[i] and islands[j] and all(p['sha']!=islands[i][0]['sha'] for p in islands[j]):
                        islands[j][-1]=dict(islands[i][0]);islands[j].sort(key=lambda p:-p['fitness'])
            if gate_queue:
                with lock:rec_=gate_queue.pop(0)
                threading.Thread(target=scale_gate,args=(rec_,),daemon=True).start() if not st.get('gate_running') else gate_queue.insert(0,rec_)
            status();time.sleep(2)
    status()
    ev.close()


if __name__=='__main__':main()
