#!/usr/bin/env python3
"""Shared machinery for the OpenEvolve campaign: the exact-search judge (judge v5, unchanged from evolve_proposer.py),
CPU-slot allocation across OpenEvolve's worker processes, proposal features for the MAP-Elites grid, and the event log
the dashboard reads.

Environment (set by oe_run.py; inherited by OpenEvolve's worker processes):
  CUBOID_OE_RUN      run directory (slots/, evaluations.jsonl, best_confirmed.json)
  CUBOID_OE_LAB      directory holding hunt_loop.py, evolve_proposer.py, sandbox.py, perfect_rules.py
  CUBOID_OE_GROUPS   JSON list of CPU lists; one exact-search run holds one group
  CUBOID_OE_BINARY   hunt256 kernel
  CUBOID_OE_RATHBUN  rathbun_keys.json
  CUBOID_OE_CORE_SECONDS  judge budget per run (default 480, the judge v5 value)
"""
import fcntl,hashlib,json,math,os,random,subprocess,sys,time
from contextlib import contextmanager
from datetime import datetime,timezone
from pathlib import Path

LAB=Path(os.environ.get('CUBOID_OE_LAB',Path(__file__).resolve().parent.parent))
if str(LAB) not in sys.path:sys.path.insert(0,str(LAB))
from evolve_proposer import Evaluator,JUDGE_VERSION,_gen   # noqa: E402  (judge v5, shared with the old loop)
from hunt_loop import SMALLP,realize,canonical              # noqa: E402
import sandbox                                              # noqa: E402



def _llm_log(rec):
    rec={'utc':datetime.now(timezone.utc).isoformat(),'pid':os.getpid(),**rec}
    run=Path(os.environ.get('CUBOID_OE_RUN','.'))
    try:
        fd=os.open(run/'llm_calls.jsonl',os.O_WRONLY|os.O_APPEND|os.O_CREAT,0o644)
        try:os.write(fd,(json.dumps(rec)+'\n').encode())
        finally:os.close(fd)
    except Exception:pass


def _install_llm_mix():
    """Model mix for OpenEvolve, all logged to llm_calls.jsonl with the sha of the code each reply produced (the evaluator
    logs the same sha, so the dashboard can score every model):
      qwen        Qwen3.8-27B Q8, thinking off (fast)
      qwen-think  the same model with thinking on (slower; measures whether thinking helps)
      opus        Claude Opus through the laptop relay (file queue <run>/opus_queue); when the queue already holds
                  CUBOID_OE_OPUS_BACKLOG requests, or no answer arrives within an hour, the request goes to fast Qwen
    """
    try:
        from openevolve.llm import openai as oa
        from openevolve.llm import ensemble as ens
        from openevolve.llm.base import LLMInterface
        from openevolve.config import LLMModelConfig
        from openevolve.utils.code_utils import parse_full_rewrite
    except Exception:
        return
    if getattr(oa.OpenAILLM,'cuboid_mix',False):return
    orig=oa.OpenAILLM._call_api

    def code_of(txt):
        c=parse_full_rewrite(txt or '','python')
        return c if c and 'def propose' in c else None

    async def call_api(self,params):
        params=dict(params);name=str(self.model);think=name.endswith('-think');base=str(getattr(self,'api_base',''))
        eb=dict(params.get('extra_body') or {})
        if '127.0.0.1' in base or 'localhost' in base:
            eb.setdefault('chat_template_kwargs',{'enable_thinking':think})      # llama-server (Qwen)
        elif 'deepseek' in base:
            eb.setdefault('thinking',{'type':'enabled' if think else 'disabled'})  # DeepSeek switch
            if think:eb.setdefault('reasoning_effort','low')
        params['extra_body']=eb
        if think:params['model']=name[:-len('-think')]
        t0=time.time();label=getattr(self,'cuboid_label',None) or name
        try:txt=await orig(self,params)
        except Exception as e:
            _llm_log({'model':label,'server':str(getattr(self,'api_base','')),'ok':False,'error':str(e)[:200],'seconds':round(time.time()-t0,1)});raise
        c=code_of(txt)
        _llm_log({'model':label,'server':str(getattr(self,'api_base','')),'ok':bool(c),'sha':code_sha(c) if c else None,'seconds':round(time.time()-t0,1),'chars':len(txt or '')})
        return txt
    oa.OpenAILLM._call_api=call_api;oa.OpenAILLM.cuboid_mix=True

    class RelayLLM(LLMInterface):
        """A model answered by a wrapper on the laptop (Claude Opus, Codex/Spark, ...) through a file queue on this host.
        Requests fall back to fast Qwen when no relay worker is healthy, when the queue already holds CUBOID_OE_RELAY_BACKLOG
        requests, when no answer arrives within an hour, or when the answer contains no program."""
        def __init__(s,cfg):
            s.model=cfg.name or 'relay';s.weight=cfg.weight
            lane=str(s.model).upper().replace('-','_')
            s.backlog=int(os.environ.get(f'CUBOID_OE_BACKLOG_{lane}',os.environ.get('CUBOID_OE_RELAY_BACKLOG','2')))
            # lanes listed in CUBOID_OE_WAIT_LANES queue and wait for their own model instead of handing the request to Qwen
            s.wait=str(s.model) in os.environ.get('CUBOID_OE_WAIT_LANES','').split(',')
            s.max_wait=float(os.environ.get('CUBOID_OE_WAIT_SECONDS','2700'))
            fb=LLMModelConfig(name='qwen',api_base=os.environ.get('CUBOID_OE_FALLBACK_LLM','http://127.0.0.1:8081')+'/v1',api_key=cfg.api_key or 'none',
                              temperature=0.8,top_p=0.95,max_tokens=2000,timeout=900,retries=2,retry_delay=10)
            s.fallback=oa.OpenAILLM(fb);s.fallback.cuboid_label=f'qwen ({s.model} fallback)'

        def queue(s):
            q=Path(os.environ.get('CUBOID_OE_RUN','.'))/f'{s.model}_queue';q.mkdir(parents=True,exist_ok=True);return q

        def worker_ready(s):
            hb=s.queue()/'worker_alive.json'
            return hb.exists() and time.time()-hb.stat().st_mtime<300

        async def generate(s,prompt,**kw):
            return await s.generate_with_context('',[{'role':'user','content':prompt}],**kw)

        async def generate_with_context(s,system_message,messages,_deadline=None,_asks=0,**kw):
            import asyncio,uuid
            q=s.queue()
            deadline=_deadline if _deadline is not None else time.time()+(s.max_wait if s.wait else 0)
            if not s.worker_ready():
                _llm_log({'model':s.model,'ok':False,'fallback':'no healthy worker'})
                return await s.fallback.generate_with_context(system_message,messages,**kw)
            pending=len(list(q.glob('req_*.json')))+len(list(q.glob('claimed_*.json')))
            if pending>=s.backlog:
                if not s.wait:
                    _llm_log({'model':s.model,'ok':False,'fallback':'queue full','pending':pending})
                    return await s.fallback.generate_with_context(system_message,messages,**kw)
                waited=time.time()
                while pending>=s.backlog and time.time()-waited<s.max_wait and s.worker_ready():
                    await asyncio.sleep(15)
                    pending=len(list(q.glob('req_*.json')))+len(list(q.glob('claimed_*.json')))
                if pending>=s.backlog:
                    _llm_log({'model':s.model,'ok':False,'fallback':'queue still full after %d s'%(time.time()-waited),'pending':pending})
                    return await s.fallback.generate_with_context(system_message,messages,**kw)
                _llm_log({'model':s.model,'event':'waited for a free slot','seconds':round(time.time()-waited,1)})
            rid=f"{int(time.time()*1000)}_{uuid.uuid4().hex[:8]}";t0=time.time()
            prompt=(system_message+'\n\n' if system_message else '')+'\n\n'.join(m['content'] for m in messages)
            tmp=q/f'.req_{rid}.tmp';tmp.write_text(json.dumps({'id':rid,'prompt':prompt,'utc':datetime.now(timezone.utc).isoformat()}));tmp.replace(q/f'req_{rid}.json')
            _llm_log({'model':s.model,'event':'queued','id':rid,'pending':pending})
            while time.time()-t0<3600:
                r=q/f'resp_{rid}.json'
                if r.exists():
                    try:d=json.loads(r.read_text())
                    except Exception:
                        await asyncio.sleep(5);continue
                    r.unlink();txt=d.get('text') or '';c=code_of(txt)
                    _llm_log({'model':s.model,'ok':bool(c),'sha':code_sha(c) if c else None,'seconds':round(time.time()-t0,1),'id':rid,'error':d.get('error'),
                              'answered_by':d.get('answered_by')})
                    if not c:
                        if s.wait and time.time()<deadline and _asks<2 and s.worker_ready():
                            _llm_log({'model':s.model,'event':'reply had no program, asking again','asks':_asks+1})
                            await asyncio.sleep(20)
                            return await s.generate_with_context(system_message,messages,_deadline=deadline,_asks=_asks+1,**kw)
                        _llm_log({'model':s.model,'ok':False,'fallback':'no program after %d asks'%(_asks+1)})
                        return await s.fallback.generate_with_context(system_message,messages,**kw)
                    return txt
                await asyncio.sleep(10)
            try:(q/f'req_{rid}.json').unlink()
            except FileNotFoundError:pass
            _llm_log({'model':s.model,'ok':False,'fallback':'no answer within 1 h','id':rid})
            return await s.fallback.generate_with_context(system_message,messages,**kw)

    class GatedLLM(LLMInterface):
        """A paid API model that can be switched off without restarting: when <run>/<lane>_stop exists (low balance, or a
        manual stop) its requests go to fast Qwen instead, labelled 'qwen (<lane> fallback)'."""
        def __init__(s,cfg):
            s.model=cfg.name;s.weight=cfg.weight;s.lane=str(cfg.name).split('-')[0]
            s.inner=oa.OpenAILLM(cfg);s.inner.cuboid_label=str(cfg.name)
            fb=LLMModelConfig(name='qwen',api_base=os.environ.get('CUBOID_OE_FALLBACK_LLM','http://127.0.0.1:8081')+'/v1',api_key='none',
                              temperature=0.8,top_p=0.95,max_tokens=2000,timeout=900,retries=2,retry_delay=10)
            s.fallback=oa.OpenAILLM(fb);s.fallback.cuboid_label=f'qwen ({cfg.name} fallback)'

        def stopped(s):return (Path(os.environ.get('CUBOID_OE_RUN','.'))/f'{s.lane}_stop').exists()

        async def generate(s,prompt,**kw):
            if s.stopped():
                _llm_log({'model':str(s.model),'ok':False,'fallback':'lane stopped'});return await s.fallback.generate(prompt,**kw)
            return await s.inner.generate(prompt,**kw)

        async def generate_with_context(s,system_message,messages,**kw):
            if s.stopped():
                _llm_log({'model':str(s.model),'ok':False,'fallback':'lane stopped'})
                return await s.fallback.generate_with_context(system_message,messages,**kw)
            return await s.inner.generate_with_context(system_message,messages,**kw)

    ens._PROVIDER_REGISTRY['gated']=lambda cfg:GatedLLM(cfg)
    ens._PROVIDER_REGISTRY['relay']=lambda cfg:RelayLLM(cfg)
    ens._PROVIDER_REGISTRY['opus_relay']=lambda cfg:RelayLLM(cfg)   # name kept for older configs


_install_llm_mix()
RUN=Path(os.environ.get('CUBOID_OE_RUN','.'))
CORE_SECONDS=float(os.environ.get('CUBOID_OE_CORE_SECONDS','480'))
QUICK_SECONDS=float(os.environ.get('CUBOID_OE_QUICK_SECONDS','60'))
BAND=(10**7,10**10)
GATE_BAND=(10**9,10**11)
_RATHBUN=None


def now():return datetime.now(timezone.utc).isoformat()


def code_sha(code):return hashlib.sha256(code.encode()).hexdigest()[:16]


def rathbun():
    global _RATHBUN
    if _RATHBUN is None:
        _RATHBUN=set((k[0],tuple(int(v) for v in k[1])) for k in json.load(open(os.environ['CUBOID_OE_RATHBUN'])))
    return _RATHBUN


def groups():return json.loads(os.environ['CUBOID_OE_GROUPS'])


def check_program(code):return sandbox.check_program(code,'propose')


REMOTE=json.loads(os.environ.get('CUBOID_OE_REMOTE','[]'))   # [{"name": "dgame", "ratio": speed vs one Z840 thread, "cpus": n}]


def remote_alive(name):
    hb=RUN/'remote'/f'worker_{name}.json'
    return hb.exists() and time.time()-hb.stat().st_mtime<180


@contextmanager
def cpu_slot(allow_remote=True):
    """Hold one exact-search slot for a run: a local CPU group (file locks work across OpenEvolve's processes), or a remote
    machine whose worker is alive (pull-based job hub, oe_remote_hub.py)."""
    d=RUN/'slots';d.mkdir(parents=True,exist_ok=True);g=groups()
    while True:
        cands=[(i,cpus,f'slot{i}.lock') for i,cpus in enumerate(g)]
        if allow_remote:cands=[('remote:'+r['name'],r,f"remote_{r['name']}.lock") for r in REMOTE if remote_alive(r['name'])]+cands   # faster machine first
        for i,cpus,lockname in cands:
            fh=open(d/lockname,'a+')
            try:fcntl.flock(fh,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:fh.close();continue
            try:
                fh.seek(0);fh.truncate();fh.write(json.dumps({'pid':os.getpid(),'since':now()}));fh.flush()
                yield i,cpus
            finally:
                fcntl.flock(fh,fcntl.LOCK_UN);fh.close()
            return
        time.sleep(0.5)


def slot_status():
    out=[];d=RUN/'slots'
    cands=[(i,len(cpus),f'slot{i}.lock',None) for i,cpus in enumerate(groups())]+[('remote:'+r['name'],r.get('cpus'),f"remote_{r['name']}.lock",r) for r in REMOTE]
    for i,n,lockname,r in cands:
        p=d/lockname;busy=False;info={}
        if p.exists():
            fh=open(p,'a+')
            try:fcntl.flock(fh,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(fh,fcntl.LOCK_UN)
            except BlockingIOError:
                busy=True
                try:fh.seek(0);info=json.loads(fh.read() or '{}')
                except Exception:pass
            fh.close()
        row={'slot':i,'cpus':n,'busy':busy,**info}
        if r:row.update(remote=True,alive=remote_alive(r['name']),ratio=r.get('ratio'))
        out.append(row)
    return out


def remote_judge(r,code,seed,band,budget,job_type='judge'):
    """Run one judge on a remote worker. The worker gets budget/ratio core-seconds (its cores are faster), and the result is
    converted back to Z840-equivalent core-seconds, so scores are comparable across machines. Returns None if the remote
    machine does not take or finish the job (the caller then runs it locally)."""
    q=RUN/'remote';q.mkdir(parents=True,exist_ok=True)
    jid=f"{int(time.time()*1000)}_{os.getpid()}_{random.randrange(10**6)}";ratio=float(r['ratio'])
    job={'id':jid,'type':job_type,'code':code,'seed':seed,'band':list(band),'core_seconds':budget/ratio,'utc':now()}
    tmp=q/f'.job_{jid}.tmp';tmp.write_text(json.dumps(job));tmp.replace(q/f'job_{jid}.json')
    t0=time.time();jp=q/f'job_{jid}.json';res=q/f'result_{jid}.json'
    while True:
        if res.exists():
            try:d=json.loads(res.read_text())
            except Exception:
                time.sleep(0.5);continue
            res.unlink()
            if d.get('fit') is None:return None,d.get('error') or 'remote evaluation failed'
            info=d.get('info') or {};info['core_seconds']=round(info.get('core_seconds',0)*ratio,2);info['remote']=r['name'];info['speed_ratio']=ratio
            return d['fit']/ratio,info
        if jp.exists():
            if time.time()-t0>90:
                try:jp.unlink();return None
                except FileNotFoundError:pass
        elif time.time()-t0>budget/ratio*6+900:
            return None
        time.sleep(0.5)


def run_judge(code,seed,band=BAND,core_seconds=None):
    """One judge-v5 run of the exact search on a held slot. Returns (fitness or None, info or error, slot, seconds)."""
    t0=time.time();budget=core_seconds or CORE_SECONDS;allow_remote=True
    while True:
        with cpu_slot(allow_remote) as (slot,cpus):
            if isinstance(cpus,dict):
                out=remote_judge(cpus,code,seed,band,budget)
                if out is None:
                    allow_remote=False;continue
                fit,info=out
            else:
                ev=Evaluator(os.environ['CUBOID_OE_BINARY'],cpus,rathbun(),band[0],band[1],budget,30_000_000)
                try:fit,info=ev.evaluate(code,seed=seed)
                finally:
                    for k in ev.kernels:
                        try:k.stdin.close();k.kill();k.wait(5)
                        except Exception:pass
        return fit,info,slot,time.time()-t0


HUNT_BAND=(2*10**11,10**13)      # where the deployed program actually searches (frontier band)
_MODEL={'path':None,'model':None,'mtime':0}


def yield_model():
    """The judge-v6 yield model (refit periodically from the hunts' records); reloaded when the file changes."""
    import yield_model as ym
    path=os.environ.get('CUBOID_OE_YIELD_MODEL',str(RUN/'yield_model'/'model.json'))
    try:mt=os.path.getmtime(path)
    except FileNotFoundError:return None
    if _MODEL['model'] is None or mt!=_MODEL['mtime']:_MODEL.update(path=path,model=ym.load(path),mtime=mt)
    return _MODEL['model']


def predicted_yield(code,n=3000,seed=4242,band=HUNT_BAND):
    """Model-only score (no search): expected rule-compatible objects per core-hour for the program's proposals realized in the
    hunt band. Cheap enough to run on every candidate before spending exact compute."""
    import multiprocessing as mp,yield_model as ym
    model=yield_model()
    if model is None:raise RuntimeError('yield model missing')
    ctx=mp.get_context('fork');q=ctx.Queue();pr=ctx.Process(target=_gen,args=(code,seed,n,q));pr.start()
    try:status,props=q.get(timeout=30)
    except Exception:
        pr.kill();pr.join();raise RuntimeError('propose(rng) did not return proposals within 30 s')
    pr.join(5)
    if status!='ok':raise RuntimeError(props)
    rng=random.Random(seed+7);obj=0.0;sec=0.0;pairs=0.0;valid=0;skipped=0;capped=0
    for pat,rough in props:
        x=realize(pat,band[0],band[1],rng,max(1,rough),require_rough=True)
        if not x:sec+=0.001;continue      # an unrealizable proposal still costs the hunt a little time
        valid+=1
        # factors: the smooth part is the pattern itself; the rough cofactor (1-3 primes > 97 chosen by realize) is factored exactly
        import perfect_rules
        fac=[(p,e) for p,e in zip(SMALLP,pat) if e>0];rest=x
        for p,e in fac:rest//=p**e
        fac=sorted(fac+list(perfect_rules.factorize(rest).items())) if rest>1 else fac
        o,pp,s=ym.predict_edge(model,fac,x)      # already scaled by the estimated live (beyond-all-bounds) share of the edge's pairs
        if pp==0.0 and s<0.01:skipped+=1
        obj+=o;pairs+=pp;sec+=s
        cap=model.get('density_cap_per_1e9')
        if cap and 1e9*ym._glm_density(model,ym.edge_features(fac,x))*ym.bucket_factor(model,ym.edge_features(fac,x))>cap:capped+=1
    return {'expected_compatible_per_core_hour':obj/max(sec,1e-9)*3600,'expected_pairs_per_second':pairs/max(sec,1e-9),'valid_fraction':valid/len(props),
            'skipped_fraction':skipped/max(1,len(props)),'capped_fraction':capped/max(1,valid),'model_train_objects':model['train']['compatible_objects']}


def deployment_run(code,seed,band=HUNT_BAND,core_seconds=240.0):
    """Exact run in the hunt band on a held slot: hunt256 mode 4 - the production policy - which tests only pairs where a
    perfect cuboid would be beyond every published bound, in every congruence class. Score = sum over edges of (live pairs
    examined x model density) / measured core-seconds -> expected rule-compatible new objects per core-hour in live
    territory, with the program's REAL cost profile at hunt scale. Real finds are logged too (they are new objects)."""
    import multiprocessing as mp,threading,yield_model as ym
    model=yield_model()
    if model is None:return None,'yield model missing',None,0.0
    t0=time.time()
    allow_remote=True
    while True:
      with cpu_slot(allow_remote) as (slot,cpus):
        if isinstance(cpus,dict):            # remote slot (workstation): the worker runs this same function with a speed-scaled budget
            out=remote_judge(cpus,code,seed,band,core_seconds,job_type='deployment')
            if out is None:allow_remote=False;continue
            fit,info=out
            if fit is None:return None,info,slot,time.time()-t0
            return fit,info,slot,time.time()-t0
        return _deployment_local(code,seed,band,core_seconds,slot,cpus,t0)


def _deployment_local(code,seed,band,core_seconds,slot,cpus,t0):
    import multiprocessing as mp,threading,yield_model as ym
    model=yield_model()
    ctx=mp.get_context('fork');q=ctx.Queue();pr=ctx.Process(target=_gen,args=(code,seed,20000,q));pr.start()
    try:status,props=q.get(timeout=30)
    except Exception:
        pr.kill();pr.join();return None,'propose(rng) timed out',slot,time.time()-t0
    pr.join(5)
    if status!='ok':return None,props,slot,time.time()-t0
    rng=random.Random(seed+1);edges=[]
    for pat,rough in props:
        x=realize(pat,band[0],band[1],rng,max(1,rough),require_rough=True)
        if x:edges.append(x)
    if not edges:return None,'no realizable edges in the hunt band',slot,time.time()-t0
    kernels=[subprocess.Popen(['taskset','-c',str(c),os.environ['CUBOID_OE_BINARY']],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1) for c in cpus]
    lock=threading.Lock();st={'used':0.0,'i':0,'obj':0.0,'pairs':0,'novel':0,'edges':0,'skipped':0,'excluded':0,'incomplete':0,'finds':[],'compat_finds':0,'novel_finds':0}
    def work(k):
        while True:
            with lock:
                if st['used']>=core_seconds or st['i']>=len(edges):return
                x=edges[st['i']];st['i']+=1
            k.stdin.write(f'{x} 4 3.0 300000000\n');k.stdin.flush();line=k.stdout.readline()   # mode 4 = live territory only
            if not line:return
            d=json.loads(line)
            if 'error' in d:continue
            fac=[(int(p),int(e)) for p,e in d.get('factors',[])]
            with lock:
                st['used']+=d.get('seconds',0.0)+2e-4;st['edges']+=1
                if d.get('skipped'):st['skipped']+=1;continue
                if d.get('edge_excluded'):st['excluded']+=1   # a proven rule forbids x as an edge; mode 4 tests nothing there
                if not d.get('complete',True):st['incomplete']+=1
                ex=d.get('examined',0);st['pairs']+=ex
                nov=d.get('novel_pairs') or 0;st['novel']+=nov      # pair tests where a perfect cuboid would be beyond all published bounds
                st['obj']+=nov*ym.predict_density(model,ym.edge_features(fac,x))
                for h in d.get('hits',[]):
                    kind=h[0];y=int(h[1]);z=int(h[2])
                    if kind=='P':st['finds'].append({'kind':'P','x':x,'y':y,'z':z});continue
                    key=canonical(kind,x,y,z)
                    try:
                        import perfect_rules
                        comp=kind!='I' and perfect_rules.excluded(kind,key[1]) is None
                    except Exception:comp=False
                    st['compat_finds']+=1 if comp else 0
                    try:
                        from hunt_loop import novelty_flags
                        beyond=bool(novelty_flags(key).get('beyond_all'))
                    except Exception:beyond=False
                    st['novel_finds']+=1 if (comp and beyond) else 0
                    st['finds'].append({'kind':kind,'x':x,'y':y,'z':z,'compatible':comp,'beyond_all':beyond})
    ts=[threading.Thread(target=work,args=(k,)) for k in kernels]
    for t in ts:t.start()
    for t in ts:t.join()
    for k in kernels:
        try:k.stdin.close();k.kill();k.wait(5)
        except Exception:pass
    used=max(st['used'],core_seconds)
    fit=st['obj']/used*3600
    info={'expected_compatible_per_core_hour':fit,'pairs_per_second':st['pairs']/max(st['used'],1e-9),'novel_share':st['novel']/max(1,st['pairs']),'edges':st['edges'],'skipped':st['skipped'],'excluded':st['excluded'],'incomplete':st['incomplete'],
      'core_seconds':round(st['used'],2),'actual_new':len(st['finds']),'actual_compatible':st['compat_finds'],'actual_compatible_beyond_all':st['novel_finds'],'finds':st['finds'][:50],'band':list(band)}
    if st['finds']:
        with open(RUN/'judge_finds.jsonl','a') as fh:
            for f_ in st['finds']:fh.write(json.dumps({'utc':now(),'sha':code_sha(code),**{k:str(v) if isinstance(v,int) else v for k,v in f_.items()}})+'\n')
    return fit,info,slot,time.time()-t0


def proposal_features(code,n=3000,seed=4242):
    """Behaviour of a program's proposals (no search): mean bits of the smooth part, mean requested rough count, share of
    distinct patterns, share realizable in the scoring band. Raises on a broken program."""
    import multiprocessing as mp
    ctx=mp.get_context('fork');q=ctx.Queue();pr=ctx.Process(target=_gen,args=(code,seed,n,q));pr.start()
    try:status,props=q.get(timeout=30)
    except Exception:
        pr.kill();pr.join();raise RuntimeError('propose(rng) did not return 3000 proposals within 30 s')
    pr.join(5)
    if status!='ok':raise RuntimeError(props)
    lg=[math.log2(p) for p in SMALLP];rng=random.Random(seed+1)
    bits=[sum(e*l for e,l in zip(pat,lg)) for pat,_ in props]
    valid=sum(1 for pat,r in props[:600] if realize(pat,*BAND,rng,max(1,r),require_rough=True))/min(600,len(props))
    return {'smooth_bits':sum(bits)/len(bits),'rough_mean':sum(r for _,r in props)/len(props),
            'pattern_diversity':len(set(tuple(p) for p,_ in props))/len(props),'valid_fraction':valid}


def log_event(rec):
    rec={'utc':now(),'pid':os.getpid(),**rec}
    line=(json.dumps(rec)+'\n').encode()
    fd=os.open(RUN/'evaluations.jsonl',os.O_WRONLY|os.O_APPEND|os.O_CREAT,0o644)
    try:os.write(fd,line)
    finally:os.close(fd)


def best_confirmed():
    try:
        d=json.load(open(RUN/'best_confirmed.json'))
        return d if d.get('model')==model_fingerprint() else {'score':0.0,'superseded_by_model_change':d.get('score')}
    except Exception:return {'score':0.0}


def model_fingerprint():
    """Short hash of the yield model in force. A score is only comparable to others from the same model: when the model
    is refitted the whole scale moves, so both ledgers below ignore entries stamped with a different model."""
    global _MODEL_FP
    try:return _MODEL_FP
    except NameError:pass
    path=os.environ.get('CUBOID_OE_YIELD_MODEL',str(RUN/'yield_model'/'model.json'))
    try:_MODEL_FP=hashlib.sha256(open(path,'rb').read()).hexdigest()[:12]
    except Exception:_MODEL_FP='none'
    return _MODEL_FP


def best_predicted():
    """High-water mark of stage-1 model predictions. Stage 1 must screen against this, never against the measured best:
    a prediction and an exact mode-4 run are on different scales (the run's cost is measured with the live-pair filter)."""
    try:
        d=json.load(open(RUN/'best_predicted.json'))
        return float(d.get('score',0.0)) if d.get('model')==model_fingerprint() else 0.0
    except Exception:return 0.0


def offer_predicted(sha,score):
    p=RUN/'best_predicted.json';lk=open(RUN/'best_confirmed.lock','a+')
    fcntl.flock(lk,fcntl.LOCK_EX)
    try:
        if score>best_predicted():
            tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps({'score':score,'sha':sha,'utc':now(),'model':model_fingerprint()}));tmp.replace(p)
            return True
        return False
    finally:
        fcntl.flock(lk,fcntl.LOCK_UN);lk.close()


def offer_confirmed(sha,score,runs):
    p=RUN/'best_confirmed.json';lk=open(RUN/'best_confirmed.lock','a+')
    fcntl.flock(lk,fcntl.LOCK_EX)
    try:
        cur=best_confirmed()
        if score>cur.get('score',0.0):
            tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps({'score':score,'sha':sha,'runs':runs,'utc':now(),'model':model_fingerprint()}));tmp.replace(p)
            return True
        return False
    finally:
        fcntl.flock(lk,fcntl.LOCK_UN);lk.close()


def summarize(info,feats=None,runs=None):
    """Feedback for the LLM: what the exact search actually found with this program."""
    lines=[]
    if runs:lines.append('judge runs (objects per core-minute, size-weighted, proven-rule filtered): '+', '.join(f'{v:.2f}' for v in runs))
    if isinstance(info,dict):
        c=info.get('counts',{})
        lines.append(f"distinct finds in {info.get('edges',0)} searched edges: Euler bricks {c.get('B',0)}, face cuboids {c.get('F',0)}, "
                     f"edge cuboids {c.get('E',0)}, imaginary-edge {c.get('I',0)}")
        w=info.get('weighted',{})
        lines.append(f"size-weighted scoring counts after proven-rule filtering: bricks {w.get('B',0)}, faces {w.get('F',0)}, edge cuboids {w.get('E',0)}")
        ex=info.get('excluded') or {}
        if ex:lines.append('finds scored 0 because a proven perfect-cuboid rule excludes them: '+', '.join(f'{k} x{v}' for k,v in sorted(ex.items(),key=lambda t:-t[1])))
        lines.append(f"proposal batches used: {info.get('batches',1)}")
    if feats:
        lines.append(f"proposals: smooth part ~2^{feats['smooth_bits']:.1f} on average, rough primes requested {feats['rough_mean']:.2f}, "
                     f"distinct patterns {feats['pattern_diversity']:.0%}, realizable in the scoring band {feats['valid_fraction']:.0%}")
    return '\n'.join(lines)


def summarize_v6(info,feats=None,runs=None):
    """Feedback for the LLM under judge v6: what the exact run at hunt scale measured."""
    lines=[]
    if runs:lines.append('judge v6 runs (expected rule-compatible objects per core-hour at hunt scale, measured cost): '+', '.join(f'{v:.3f}' for v in runs))
    if isinstance(info,dict):
        lines.append(f"exact run at edges {info.get('band',[0,0])[0]:.0e}-{info.get('band',[0,0])[1]:.0e}, live territory only (kernel mode 4): {info.get('edges',0)} edges searched in {info.get('core_seconds',0)} core-seconds, "
                     f"{info.get('pairs_per_second',0):.2e} live pair tests per second, {info.get('skipped',0)} edges skipped for having more than 4,000,000 partners, "
                     f"{info.get('excluded',0)} edges tested nothing because a proven rule forbids x as an edge, {info.get('incomplete',0)} hit the pair budget")
        lines.append(f"real new objects found in this run: {info.get('actual_new',0)} (rule-compatible {info.get('actual_compatible',0)}, compatible AND beyond all bounds {info.get('actual_compatible_beyond_all',0)}); these are recorded")
        lines.append('what raises the score: cheap pair tests that land in live territory (the kernel only tests pairs where a perfect cuboid would be beyond every published bound, '
                     'so structures whose partners are large convert more of the search into scoring work), on edges whose prime structure has historically produced rule-compatible '
                     'objects; partner lists that are tiny or enormous both lose, and over 4,000,000 partners scores nothing at all')
    if feats:
        lines.append(f"proposals: smooth part ~2^{feats['smooth_bits']:.1f} on average, rough primes requested {feats['rough_mean']:.2f}, distinct patterns {feats['pattern_diversity']:.0%}, realizable {feats['valid_fraction']:.0%}")
    return '\n'.join(lines)


def wrap(code):
    code=code.strip('\n')
    if '# EVOLVE-BLOCK-START' in code:return code+'\n'
    return '# EVOLVE-BLOCK-START\n'+code+'\n# EVOLVE-BLOCK-END\n'
