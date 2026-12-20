#!/usr/bin/env python3
"""Runs the sieve evolution campaign: resume from the newest checkpoint, heartbeat, live end time."""
import argparse,asyncio,json,os,shutil,sys,threading,time
from datetime import datetime,timezone
from pathlib import Path
HERE=Path(__file__).resolve().parent

def guard_scoring(run,out,evaluator):
    """A score only means something under one scoring rule. When the rule changes, a resumed population carries old
    numbers that silently outrank every new one - which is how a 1.3e7 absolute score came to sit in a population
    scored as ratios and read out as "13 million times the reference". If the rule has changed, the old population is
    archived rather than mixed."""
    import re,shutil
    try:txt=Path(evaluator).read_text()
    except Exception:return
    m=re.search(r"^SCORING='([^']+)'",txt,re.M)
    now=m.group(1) if m else 'unset'
    stamp=run/'SCORING.json'
    was=None
    try:was=json.loads(stamp.read_text()).get('scoring')
    except Exception:pass
    if was and was!=now and out.exists():
        ts=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        dest=str(out)+'_scored_as_%s_%s'%(re.sub(r'[^a-zA-Z0-9]+','_',was)[:40],ts)
        shutil.move(str(out),dest)
        print('scoring rule changed (%s -> %s); previous population archived to %s'%(was,now,dest),flush=True)
    stamp.write_text(json.dumps({'scoring':now,'utc':datetime.now(timezone.utc).isoformat()}))


def install_llm_patch(run):
    """Qwen through llama-server reasons by default and will spend an entire token budget thinking without ever
    emitting a code block - which OpenEvolve reports as "No valid code found in response". Turn it off explicitly at
    the API level (the server flag alone did not do it), and log every call so a silent lane shows up as data."""
    try:
        from openevolve.llm import openai as oa
    except Exception:
        return
    if getattr(oa.OpenAILLM,'sieve_patched',False):return
    orig=oa.OpenAILLM._call_api
    logf=Path(run)/'llm_calls.jsonl'

    stop_file=Path(run)/'deepseek_stop'
    local=os.environ.get('SIEVE_LOCAL_LLM','http://127.0.0.1:8081')

    async def call_api(self,params):
        """Each provider needs its own way of being told not to think, and they are not interchangeable: sending
        llama-server's chat_template_kwargs to DeepSeek does nothing, and sending DeepSeek's thinking switch to
        llama-server does nothing. A '-think' suffix on the model name turns reasoning ON for that lane."""
        params=dict(params)
        name=str(params.get('model') or getattr(self,'model',''))
        think=name.endswith('-think')
        base=str(getattr(self,'api_base','') or '')
        eb=dict(params.get('extra_body') or {})
        if 'deepseek' in base:
            if stop_file.exists():                      # out of credit: fall back to the local model rather than fail
                self.api_base=local+'/v1';params['model']='qwen'
                eb.setdefault('chat_template_kwargs',{'enable_thinking':False})
            else:
                eb.setdefault('thinking',{'type':'enabled' if think else 'disabled'})
                if think:eb.setdefault('reasoning_effort','low')
                if think:params['model']=name[:-len('-think')]
        else:
            eb.setdefault('chat_template_kwargs',{'enable_thinking':think})
        params['extra_body']=eb
        t0=time.time()
        try:
            txt=await orig(self,params)
        except Exception as e:
            _log(logf,{'ok':False,'error':str(e)[:200],'seconds':round(time.time()-t0,1)});raise
        had='```' in (txt or '')
        txt,repaired=_repair_fence(txt)
        has='```' in (txt or '')
        _log(logf,{'ok':True,'model':name,'seconds':round(time.time()-t0,1),'chars':len(txt or ''),'code_block':has,
                   'repaired':repaired,'moduli':_moduli_of(txt),'tail':(txt or '')[-160:] if not has else ''})
        return txt
    oa.OpenAILLM._call_api=call_api
    oa.OpenAILLM.sieve_patched=True
    print('llm patch installed: thinking disabled, calls logged',flush=True)


def _repair_fence(txt):
    """DeepSeek writes a correct program but often omits the ``` fence, and OpenEvolve discards anything unfenced -
    41% of that lane's replies were being thrown away. This re-fences a reply that already contains a valid
    moduli() definition. It changes only formatting: the code handed on is the model's own text, unmodified."""
    if not txt or '```' in txt:return txt,False
    lines=txt.splitlines()
    for i,l in enumerate(lines):
        if l.lstrip().startswith('def moduli'):
            s=i
            while s>0 and lines[s-1].lstrip().startswith('#'):s-=1
            body=[lines[s]] if s==i else lines[s:i+1]
            for l2 in lines[i+1:]:                    # keep the function body, stop at prose
                if not l2.strip() or l2.startswith((' ','\t')) or l2.lstrip().startswith('#'):body.append(l2)
                else:break
            code='\n'.join(body).rstrip()
            if 'def moduli' in code and 'return' in code:return '```python\n'+code+'\n```',True
            return txt,False
    return txt,False


def _moduli_of(txt):
    """the moduli this reply proposes, normalised the same way the evaluator normalises them, so a program can be
    attributed back to the model that wrote it - OpenEvolve does not record authorship anywhere itself."""
    import re
    if not txt:return None
    m=re.search(r'return\s*\[([^\]]*)\]',txt,re.S)
    if not m:return None
    try:vals=[int(x) for x in re.findall(r'-?\d+',m.group(1))]
    except Exception:return None
    vals=[v for v in vals if 2<=v<=4096]
    return sorted(vals)[:48] or None


def _log(path,rec):
    try:
        rec={'utc':datetime.now(timezone.utc).isoformat(),**rec}
        with open(path,'a') as fh:fh.write(json.dumps(rec)+'\n')
    except Exception:pass


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--config',required=True);ap.add_argument('--run',required=True)
    ap.add_argument('--until-file',default='');ap.add_argument('--hours',type=float,default=0)
    ap.add_argument('--evaluator',default='sieve_evaluator.py');ap.add_argument('--seed-program',default='initial_program.py')
    a=ap.parse_args()
    run=Path(a.run);run.mkdir(parents=True,exist_ok=True);out=run/'openevolve'
    sec=run/'secrets.env'
    if sec.exists():
        for line in sec.read_text().splitlines():
            if '=' in line and not line.strip().startswith('#'):
                k,v=line.split('=',1);os.environ[k.strip()]=v.strip()
    sys.path.insert(0,str(HERE))
    from openevolve.config import load_config
    from openevolve.controller import OpenEvolve
    install_llm_patch(run)
    cfg=load_config(a.config)
    guard_scoring(run,out,HERE/a.evaluator)
    ckdir=out/'checkpoints'
    cks=sorted(ckdir.glob('checkpoint_*'),key=lambda p:(p/'metadata.json').stat().st_mtime if (p/'metadata.json').exists() else 0) if ckdir.exists() else []
    latest=str(cks[-1]) if cks else None
    initial=run/'initial_program.py'
    if not initial.exists():shutil.copy(HERE/a.seed_program,initial)
    oe=OpenEvolve(str(initial),str(HERE/a.evaluator),cfg,output_dir=str(out))
    deadline=time.time()+a.hours*3600 if a.hours else float('inf')
    def until():
        if a.until_file and Path(a.until_file).exists():
            try:return datetime.fromisoformat(json.load(open(a.until_file))['until_utc'].replace('Z','+00:00')).timestamp()
            except Exception:pass
        return deadline
    stop={'flag':False,'pc':None}
    def heartbeat():
        while True:
            try:
                best=None
                try:
                    b=oe.database.get_best_program()
                    if b:best={'id':b.id,'score':b.metrics.get('combined_score'),'keep':b.metrics.get('keep_fraction'),
                               'n_moduli':b.metrics.get('n_moduli'),'speedup':b.metrics.get('speedup_vs_reference')}
                except Exception:pass
                st={'utc':datetime.now(timezone.utc).isoformat(),'iteration':getattr(oe.database,'last_iteration',0),
                    'programs':len(getattr(oe.database,'programs',{}) or {}),'best':best,'resumed_from':latest,
                    'until_utc':datetime.fromtimestamp(until(),timezone.utc).isoformat() if until()!=float('inf') else None}
                tmp=run/'SIEVE_STATUS.json.tmp';tmp.write_text(json.dumps(st));tmp.replace(run/'SIEVE_STATUS.json')
                if oe.parallel_controller:stop['pc']=oe.parallel_controller
                if time.time()>=until() and not stop['flag'] and oe.parallel_controller:
                    stop['flag']=True;oe.parallel_controller.request_shutdown()
            except Exception as e:print('heartbeat error',repr(e)[:200],flush=True)
            time.sleep(15)
    threading.Thread(target=heartbeat,daemon=True).start()
    asyncio.run(oe.run(iterations=1_000_000,checkpoint_path=latest))
    print('run returned',flush=True)
main()
