#!/usr/bin/env python3
"""Live dashboard for the OpenEvolve cuboid campaign (read-only; port 8804)."""
import argparse,glob,json,os,re,time,urllib.request
from datetime import datetime,timezone
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path

A=None
_CK={'name':None,'programs':{},'meta':{}}
_CACHE={'t':0,'v':None}


def jload(p,default=None):
    try:return json.load(open(p))
    except Exception:return default


def jsonl(p,max_bytes=4_000_000):
    out=[]
    try:
        with open(p,'rb') as f:
            f.seek(0,2);n=f.tell();f.seek(max(0,n-max_bytes))
            data=f.read().decode(errors='replace')
        for line in data.splitlines()[1 if n>max_bytes else 0:]:
            try:out.append(json.loads(line))
            except Exception:pass
    except Exception:pass
    return out


def ts(s):
    try:return datetime.fromisoformat(str(s).replace('Z','+00:00')).timestamp()
    except Exception:return None


def checkpoint():
    d=Path(A.run)/'openevolve'/'checkpoints'
    cks=sorted(d.glob('checkpoint_*'),key=lambda p:(p/'metadata.json').stat().st_mtime if (p/'metadata.json').exists() else 0) if d.exists() else []
    cks=[c for c in cks if (c/'metadata.json').exists()]
    if not cks:return _CK
    c=cks[-1]
    if c.name!=_CK['name']:
        progs={}
        for f in (c/'programs').glob('*.json'):
            p=jload(f)
            if p:progs[p['id']]=p
        _CK.update(name=c.name,programs=progs,meta=jload(c/'metadata.json',{}),iteration=int(c.name.split('_')[1]),mtime=os.path.getmtime(c/'metadata.json'))
    return _CK


def score(p):return (p.get('metrics') or {}).get('combined_score',0.0) or 0.0


def llm_status():
    out=[]
    for u in A.llm.split(','):
        try:
            s=json.loads(urllib.request.urlopen(urllib.request.Request(u.rstrip('/')+'/slots',headers={'Authorization':'Bearer '+A.key}),timeout=3).read())
            out.append({'url':u,'busy':sum(1 for x in s if x.get('is_processing')),'total':len(s),'ok':True})
        except Exception as e:out.append({'url':u,'ok':False,'error':str(e)[:80]})
    return out


def log_errors():
    logs=sorted(glob.glob(str(Path(A.run)/'openevolve'/'logs'/'openevolve_*.log')),key=os.path.getmtime)
    errs=[];llm_fail=0;iters=0
    for lg in logs[-2:]:
        try:
            with open(lg,'rb') as f:
                f.seek(0,2);n=f.tell();f.seek(max(0,n-600_000));txt=f.read().decode(errors='replace')
        except Exception:continue
        for line in txt.splitlines():
            m=re.match(r'(\S+ \S+) - .* - WARNING - Iteration (\d+) error: (.*)',line)
            if m:
                errs.append({'time':m.group(1)[:19],'iteration':int(m.group(2)),'error':m.group(3)[:160]})
                if 'LLM' in m.group(3):llm_fail+=1
            if ' completed in ' in line and 'Iteration' in line:iters+=1
    return errs[-10:],llm_fail


def hunts(oe_start):
    rows=[]
    for name,d in (('frontier (2·10¹¹–10¹³)','hunt_near'),('frontier filler on idle scoring cores','hunt_filler'),('YoYo band (2⁵⁰–2⁵³)','hunt_mid'),
                   ('workstation far band (2⁵³–10¹⁸)','hunt_dgame'),('workstation filler on idle scoring cores','hunt_dgame_filler'),('workstation GPU hunt, RTX 5070 Ti (2·10¹¹–10¹⁴)','hunt_gpu')):
        st=jload(Path(A.campaign)/d/'HUNT_STATUS.json',{})
        if not st:continue
        tl=jsonl(Path(A.campaign)/d/'timeline.jsonl',2_000_000)
        rate={}
        if tl:
            last=tl[-1]['arms'];base=None
            for s in tl:
                if oe_start and (ts(s['utc']) or 0)<=oe_start:base=s['arms']
            for arm in ('evolved','smooth','mutate','seedpattern','random'):
                if arm in last:
                    n1,h1=last[arm]['new'],last[arm]['core_hours']
                    n0,h0=(base or {}).get(arm,{}).get('new',0),(base or {}).get(arm,{}).get('core_hours',0)
                    rate[arm]={'all_new':n1,'all_hours':round(h1,1),'since_new':n1-n0,'since_hours':round(h1-h0,2)}
        nb=st.get('new_beyond') or {}
        rows.append({'name':name,'state':st.get('state'),'new_objects':st.get('new_objects'),'beyond_all':nb.get('beyond_all',0),
                     'compatible':nb.get('perfect_compatible',0),'alerts':len(st.get('perfect_alerts') or []),'arms':rate,
                     'compatible_tests':(st.get('compatible_tests') or {}).get('compatible')})
    return rows


def state():
    if time.time()-_CACHE['t']<5 and _CACHE['v']:return _CACHE['v']
    run=Path(A.run);ck=checkpoint();progs=ck['programs'];meta=ck.get('meta') or {}
    hb=jload(run/'OE_STATUS.json',{});ev=jsonl(run/'evaluations.jsonl',80_000_000)
    started=ts(hb.get('started')) if hb else None
    first=next((e for e in ev if e.get('stage')=='warm'),None)
    oe_start=ts(first['utc']) if first else started
    now=time.time()
    s2=[e for e in ev if e.get('stage')==2 and e.get('ok')];s3=[e for e in ev if e.get('stage')==3 and e.get('confirm')]
    s1=[e for e in ev if e.get('stage')==1]
    hour=[e for e in s2 if (ts(e['utc']) or 0)>now-3600]
    timeline=[{'t':ts(e['utc']),'s':round(e['score'],3),'k':'run'} for e in s2]+[{'t':ts(e['utc']),'s':round(e['mean'],3),'k':'confirmed'} for e in s3 if len(e.get('runs',[]))==3]
    best_steps=[];b=None
    old=jload(Path(A.old_champion),{}) if A.old_champion else {}
    judge6=bool(hb.get('judge')==6) or os.environ.get('CUBOID_OE_JUDGE')=='6'
    refj=jload(run/'reference.json',{})
    ref=((refj.get('control_score') or 0.0) if judge6 else (old.get('fitness') or 4.19))     # v6 reference: the frozen control program scored under this judge
    for e in sorted([x for x in timeline if x['k']=='confirmed'],key=lambda x:x['t']):
        if b is None or e['s']>b:b=e['s'];best_steps.append(e)
    # programs
    sha_by_id={}
    import hashlib
    for pid,p in progs.items():sha_by_id[pid]=hashlib.sha256(p['code'].encode()).hexdigest()[:16]
    ranked=sorted(progs.values(),key=score,reverse=True)
    confirmed=[p for p in ranked if (p.get('metrics') or {}).get('n_runs',0)>=3]
    new_conf=[p for p in confirmed if not p['metrics'].get('warm_start')]
    def row(p):
        m=p.get('metrics') or {}
        return {'id':p['id'],'short':p['id'][:8],'score':round(score(p),3),'runs':int(m.get('n_runs',0) or 0),'sd':round(m.get('score_sd',0) or 0,2),
                'island':(p.get('metadata') or {}).get('island'),'gen':p.get('generation'),'iter':p.get('iteration_found'),
                'parent':(p.get('parent_id') or '')[:8],'smooth':round(m.get('smooth_bits',0),1),'div':round(m.get('pattern_diversity',0),2),
                'B':int(m.get('bricks',0)),'F':int(m.get('faces',0)),'E':int(m.get('edge_cuboids',0)),
                'origin':(p.get('metadata') or {}).get('origin') or ('warm start' if m.get('warm_start') else 'openevolve'),
                'age_min':round((now-p.get('timestamp',now))/60,1),'sha':sha_by_id.get(p['id']),'model':None}
    best=confirmed[0] if confirmed else (ranked[0] if ranked else None)
    lineage=[];cur=best;seen=set()
    while cur and cur['id'] not in seen and len(lineage)<40:
        seen.add(cur['id']);lineage.append({'short':cur['id'][:8],'id':cur['id'],'score':round(score(cur),2),'runs':int((cur.get('metrics') or {}).get('n_runs',0)),'gen':cur.get('generation'),
                                           'origin':(cur.get('metadata') or {}).get('origin') or 'openevolve'})
        cur=progs.get(cur.get('parent_id'))
    grids=[]
    for i,fm in enumerate(meta.get('island_feature_maps') or []):
        cells=[]
        for key,pid in fm.items():
            p=progs.get(pid)
            if not p:continue
            try:x,y=[int(v) for v in re.split(r'[-,_ ]',key.strip('[]()'))[:2]]
            except Exception:continue
            cells.append({'x':x,'y':y,'score':round(score(p),2),'id':pid,'runs':int((p.get('metrics') or {}).get('n_runs',0))})
        isl=[progs[pid] for pid in (meta.get('islands') or [[]]*(i+1))[i] if pid in progs] if meta.get('islands') else []
        grids.append({'island':i,'cells':cells,'size':len(isl),'best':round(max([score(p) for p in isl] or [0]),2)})
    # models: every LLM call is logged with the sha of the code it produced; the evaluator logs the same sha
    calls=jsonl(run/'llm_calls.jsonl',80_000_000);model_of={}
    for cl in calls:
        if cl.get('sha'):model_of[cl['sha']]=cl['model']
    s2_by={e['sha']:e['score'] for e in s2};s3_by={e['sha']:e['mean'] for e in s3 if len(e.get('runs',[]))==3}
    models={}
    for cl in calls:
        if cl.get('event'):continue      # bookkeeping events (queued, waited, asking again) are not requests
        m=models.setdefault(cl['model'],{'model':cl['model'],'requests':0,'valid':0,'fallbacks':0,'seconds':[],'scores':[],'confirmed':[]})
        m['requests']+=1
        if cl.get('fallback'):m['fallbacks']+=1
        if cl.get('ok'):
            m['valid']+=1;m['seconds'].append(cl.get('seconds') or 0)
            if cl['sha'] in s2_by:m['scores'].append(s2_by[cl['sha']])
            if cl['sha'] in s3_by:m['confirmed'].append(s3_by[cl['sha']])
    import statistics
    model_rows=[]
    for m in sorted(models.values(),key=lambda m:m['model']):
        sc=sorted(m['scores'])
        model_rows.append({'model':m['model'],'requests':m['requests'],'valid':m['valid'],'fallbacks':m['fallbacks'],
                           'sec':round(statistics.median(m['seconds']),0) if m['seconds'] else None,'judged':len(sc),
                           'median':round(statistics.median(sc),2) if sc else None,'p90':round(sc[min(len(sc)-1,int(round(0.9*(len(sc)-1))))],2) if sc else None,
                           'best':round(sc[-1],2) if sc else None,'confirmed':len(m['confirmed']),'best_confirmed':round(max(m['confirmed']),2) if m['confirmed'] else None})
    queues={}
    for qd in sorted(run.glob('*_queue')):
        name=qd.name[:-6]
        alive_file=qd/'worker_alive.json'
        queues[name]={k:len(list(qd.glob(k+'_*.json'))) for k in ('req','claimed','resp')}
        queues[name]['worker_ready']=alive_file.exists() and time.time()-alive_file.stat().st_mtime<300
    opus_queue=queues.get('opus',{})
    money=jload(run/'deepseek_balance.json',{})
    gates=jsonl(run/'gate.jsonl')[-12:]
    champ=jload(Path(A.champion),{})
    errs,llm_fail=log_errors()
    fails=[e for e in s1 if not e.get('ok')]
    until=jload(Path(A.until_file),{}).get('until_utc')
    v={'now':now,'until':ts(until),'started':oe_start,'heartbeat':hb,'checkpoint':ck.get('name'),'checkpoint_age_s':round(now-ck.get('mtime',now)) if ck.get('mtime') else None,
       'counters':{'iteration':hb.get('last_iteration'),'programs':hb.get('programs') or len(progs),'stage1':len(s1),'stage1_rejected':len(fails),'stage2':len(s2),
                   'stage2_last_hour':len(hour),'confirmations':len(s3),'new_confirmed':len(new_conf),'llm_failures':llm_fail},
       'reference':ref,'judge':6 if judge6 else 5,'best':row(best) if best else None,'best_new':row(new_conf[0]) if new_conf else None,
       'best_confirmed_file':jload(run/'best_confirmed.json',{}),
       'timeline':timeline[-3000:],'best_steps':best_steps,'top':[row(p) for p in ranked[:30]],'lineage':lineage,'grids':grids,'bins':8,
       'gates':gates,'models':model_rows,'opus_queue':opus_queue,'queues':queues,'money':money,'deployed':{k:champ.get(k) for k in ('sha','fitness','large_scale','origin','utc','generation','program_id')},
       'activity':ev[-30:],'slots':hb.get('slots') or [],'llm':llm_status(),'errors':errs,'hunts':hunts(oe_start),
       'rejections':[{'time':e['utc'][11:19],'error':e.get('error','')[:140]} for e in fails[-6:]]}
    for r in v['top']+[x for x in (v['best'],v['best_new']) if x]:
        r['model']=model_of.get(r.get('sha')) or ('old loop' if (r.get('origin') or '').startswith('old') else None)
    _CACHE.update(t=time.time(),v=v)
    return v


def program(pid):
    ck=checkpoint();p=ck['programs'].get(pid)
    if not p:return {'error':'program not in the newest checkpoint yet'}
    parent=ck['programs'].get(p.get('parent_id')) if p.get('parent_id') else None
    arts={}
    if p.get('artifacts_json'):
        try:arts=json.loads(p['artifacts_json'])
        except Exception:arts={'raw':p['artifacts_json'][:4000]}
    resp=None
    for k,v in (p.get('prompts') or {}).items():
        if isinstance(v,dict) and v.get('responses'):resp=v['responses'][0][:6000]
    return {'id':pid,'code':p['code'],'metrics':p.get('metrics'),'artifacts':arts,'parent_code':parent['code'] if parent else None,
            'parent_score':score(parent) if parent else None,'llm_response':resp,'metadata':p.get('metadata'),'generation':p.get('generation')}


class H(BaseHTTPRequestHandler):
    def send(s,code,body,ctype):
        b=body.encode() if isinstance(body,str) else body
        s.send_response(code);s.send_header('Content-Type',ctype);s.send_header('Cache-Control','no-store');s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)

    def do_GET(s):
        path=s.path.split('?')[0]
        try:
            if path in ('/','/index.html'):return s.send(200,PAGE,'text/html; charset=utf-8')
            if path=='/api/state':return s.send(200,json.dumps(state()),'application/json')
            if path=='/api/program':
                q=dict(kv.split('=',1) for kv in s.path.split('?',1)[1].split('&')) if '?' in s.path else {}
                return s.send(200,json.dumps(program(q.get('id',''))),'application/json')
        except Exception as e:
            import traceback;traceback.print_exc()
            return s.send(500,json.dumps({'error':repr(e)}),'application/json')
        s.send(404,'not found','text/plain')

    def log_message(s,*a):pass


PAGE=r"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cuboid OpenEvolve</title>
<style>
:root{--bg:#0e1117;--panel:#161b22;--line:#262d38;--ink:#e6edf3;--mut:#8b949e;--acc:#58a6ff;--good:#3fb950;--warn:#d29922;--bad:#f85149;--vio:#bc8cff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:13px/1.45 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif}
.wrap{max-width:1500px;margin:0 auto;padding:16px}
h1{font-size:20px;margin:0}h2{font-size:13px;margin:0 0 10px;color:var(--mut);text-transform:uppercase;letter-spacing:.06em;font-weight:600}
.top{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:12px}
.pill{padding:3px 10px;border-radius:99px;font-size:12px;font-weight:600;border:1px solid var(--line)}
.run{color:var(--good);border-color:#2ea04366}.stop{color:var(--warn)}.done{color:var(--mut)}
.sub{color:var(--mut);font-size:12px}
.bar{height:6px;background:var(--line);border-radius:9px;overflow:hidden;width:220px}.bar>i{display:block;height:100%;background:var(--acc)}
.grid{display:grid;gap:12px}.g4{grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}.g2{grid-template-columns:2fr 1fr}.g2b{grid-template-columns:1fr 1fr}
@media(max-width:1000px){.g2,.g2b{grid-template-columns:1fr}}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px;min-width:0}
.kpi .v{font-size:24px;font-weight:650;letter-spacing:-.02em}.kpi .l{color:var(--mut);font-size:12px}.kpi .d{font-size:12px;margin-top:2px}
.up{color:var(--good)}.down{color:var(--bad)}
table{width:100%;border-collapse:collapse;font-size:12px}th,td{padding:5px 7px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
th{color:var(--mut);font-weight:600}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}tr.click{cursor:pointer}tr.click:hover{background:#1f2630}
.tw{overflow-x:auto}.tag{font-size:11px;padding:1px 6px;border-radius:5px;background:#21262d;color:var(--mut)}
.tag.oe{background:#1f3a5f;color:#9ecbff}.tag.old{background:#2d2a1f;color:#e3b341}
.slot{display:flex;align-items:center;gap:8px;margin:5px 0}.slot .b{flex:1;height:18px;border-radius:5px;background:#21262d;position:relative;overflow:hidden}
.slot .b i{position:absolute;inset:0;background:linear-gradient(90deg,#1f6feb,#58a6ff);opacity:.85}.slot .t{position:absolute;left:8px;top:1px;font-size:11px}
.feed{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;max-height:260px;overflow:auto}
.feed div{padding:2px 0;border-bottom:1px dashed #21262d;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.islands{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.cell:hover{stroke:#fff;stroke-width:1.5;cursor:pointer}
.chain{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.chip{padding:3px 8px;border-radius:6px;background:#21262d;cursor:pointer;font-size:12px}.chip b{color:var(--acc)}
#modal{position:fixed;inset:0;background:#000a;display:none;align-items:flex-start;justify-content:center;padding:30px 12px;overflow:auto;z-index:9}
#modal .box{background:var(--panel);border:1px solid var(--line);border-radius:12px;max-width:1100px;width:100%;padding:16px}
pre{background:#0d1117;border:1px solid var(--line);border-radius:8px;padding:10px;overflow:auto;font-size:12px;margin:6px 0 12px;white-space:pre}
pre.wrap{white-space:pre-wrap}.x{float:right;cursor:pointer;color:var(--mut);font-size:20px}
.legend span{margin-right:12px;font-size:12px;color:var(--mut)}.legend i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:4px;vertical-align:-1px}
.tip{position:fixed;pointer-events:none;background:#000d;border:1px solid var(--line);padding:5px 8px;border-radius:6px;font-size:12px;display:none;z-index:10}
.note{color:var(--mut);font-size:12px;margin-top:8px}
</style></head><body><div class="wrap">
<div class="top"><h1>Cuboid OpenEvolve</h1><a class="pill" style="text-decoration:none;color:var(--acc)" href="http://192.0.2.1:8806/">GPU hunt dashboard →</a><span id="state" class="pill">…</span><div><div class="bar"><i id="tbar"></i></div><div class="sub" id="tleft"></div></div><span class="sub" id="upd"></span></div>
<div class="grid g4" id="kpis"></div>
<div class="grid g2" style="margin-top:12px">
 <div class="panel"><h2>Score over time</h2><div class="legend"><span><i style="background:#8b949e"></i>single judge run</span><span><i style="background:#58a6ff"></i>confirmed mean of 3</span><span><i style="background:#3fb950"></i>best confirmed</span><span><i style="background:#e3b341"></i><span id="reflab">old loop best</span></span></div><svg id="chart" width="100%" height="300"></svg></div>
 <div class="panel"><h2>Live</h2><div id="slots"></div><div id="llm" style="margin:10px 0"></div><h2 style="margin-top:12px">Activity</h2><div class="feed" id="feed"></div></div>
</div>
<div class="panel" style="margin-top:12px"><h2>MAP-Elites grid per island — best score in each behaviour cell</h2><div class="sub" style="margin-bottom:8px">x: how smooth the proposed edges are (bits of small-prime part) · y: share of distinct prime patterns · click a cell to open its program</div><div class="islands" id="grids"></div></div>
<div class="grid g2" style="margin-top:12px">
 <div class="panel"><h2>Top programs</h2><div class="tw"><table id="top"></table></div></div>
 <div class="panel"><h2>Lineage of the best program</h2><div class="chain" id="lineage"></div><h2 style="margin-top:16px">Deployment gate (edges 10⁹–10¹¹, 3 paired runs)</h2><div class="tw"><table id="gates"></table></div><div class="note" id="deployed"></div></div>
</div>
<div class="panel" style="margin-top:12px"><h2>Models — do thinking and Opus help?</h2><div class="tw"><table id="models"></table></div><div class="note" id="opusq"></div><div class="note">Each row scores the programs that model wrote, with the same judge. “median/p90/best” are single judge runs; “confirmed” counts programs that reached a 3-run confirmation. Qwen thinking and Opus replies take longer, so compare quality per program, not volume.</div></div>
<div class="grid g2b" style="margin-top:12px">
 <div class="panel"><h2>Hunts using the deployed champion</h2><div class="tw"><table id="hunts"></table></div><div class="note">“evolved” runs the deployed champion; “smooth” is the frozen best starting program (the control). Rates are new objects per core-hour since OpenEvolve started, all-time in brackets.</div></div>
 <div class="panel"><h2>Problems</h2><div class="feed" id="errors"></div></div>
</div>
<div class="note" id="judgenote">Scores are judge v5, identical to the old evolution loop: size-weighted objects per core-minute of exact search on edges 10⁷–10¹⁰, counting only finds compatible with every proven perfect-cuboid condition. One run has a standard deviation of about 0.6, so only confirmed means (3 runs) can become best or be deployed.</div>
</div>
<div id="modal"><div class="box"><span class="x" onclick="modal.style.display='none'">×</span><div id="mbody"></div></div></div><div class="tip" id="tip"></div>
<script>
const $=id=>document.getElementById(id);const modal=$('modal');
const f2=v=>v==null?'—':Number(v).toFixed(2);const esc=s=>String(s??'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
function ago(t){if(!t)return'—';const s=Date.now()/1000-t;return s<90?Math.round(s)+'s ago':s<5400?Math.round(s/60)+'m ago':(s/3600).toFixed(1)+'h ago'}
function color(v,lo,hi){const x=Math.max(0,Math.min(1,(v-lo)/Math.max(1e-9,hi-lo)));const a=[33,38,45],b=[31,111,235],c=[63,185,80];
 const m=x<.6?x/.6:1,n=x<.6?0:(x-.6)/.4;const p=x<.6?a.map((u,i)=>u+(b[i]-u)*m):b.map((u,i)=>u+(c[i]-u)*n);return`rgb(${p.map(Math.round)})`}
async function load(){let d;try{d=await (await fetch('api/state',{cache:'no-store'})).json()}catch(e){$('upd').textContent='dashboard unreachable';return}
 const hb=d.heartbeat||{};const st=hb.state||'STARTING';const sp=$('state');sp.textContent=st;sp.className='pill '+(st==='RUNNING'?'run':st==='DONE'?'done':'stop');
 if(d.until&&d.started){const tot=d.until-d.started,left=d.until-d.now;$('tbar').style.width=Math.max(0,Math.min(100,100*(1-left/tot)))+'%';$('tleft').textContent=left>0?`${(left/3600).toFixed(1)} h left · ends ${new Date(d.until*1000).toISOString().slice(11,16)} UTC`:'campaign ended'}
 $('upd').textContent=`heartbeat ${ago(Date.parse(hb.updated||0)/1000)} · checkpoint ${d.checkpoint||'none yet'}`;
 const c=d.counters,b=d.best,bn=d.best_new,ref=d.reference;
 const delta=b?b.score-ref:0;
 const refLabel=d.judge===6?'vs control program '+ref.toFixed(2):'vs old loop '+ref.toFixed(2);
 const k=[[b?f2(b.score):'—',d.judge===6?'best confirmed (judge v6: expected compatible objects / core-hour at hunt scale)':'best confirmed score',b?`<span class="${delta>=0?'up':'down'}">${delta>=0?'+':''}${delta.toFixed(2)}</span> ${refLabel}`:''],
  [bn?f2(bn.score):'—','best NEW OpenEvolve program',bn?`${bn.runs} runs · gen ${bn.gen} · island ${bn.island}`:'none confirmed yet'],
  [c.iteration??'—','iterations',`${c.programs} programs in population`],
  [c.stage2_last_hour,'programs judged in the last hour',`${c.stage2} judged · ${c.stage1_rejected} rejected early`],
  [c.confirmations,'confirmations (3-run)',`${c.new_confirmed} new confirmed programs`],
  [d.deployed&&d.deployed.fitness?f2(d.deployed.fitness):'—','deployed champion',d.deployed?`${esc(d.deployed.origin||'')} · ${d.deployed.sha?d.deployed.sha.slice(0,8):''}`:'']];
 $('kpis').innerHTML=k.map(x=>`<div class="panel kpi"><div class="v">${x[0]}</div><div class="l">${x[1]}</div><div class="d sub">${x[2]}</div></div>`).join('');
 if(d.judge===6)$('judgenote').textContent='Scores are judge v6: expected rule-compatible new objects per core-hour in LIVE territory (pair tests where a perfect cuboid would be beyond every published bound), from an exact 240-core-second run at hunt scale (edges 2·10¹¹–10¹³) with the hunt\'s own search policy; costs and the live-pair counts are measured, object density comes from a model fitted to the hunts\' own records. The dashed line is the frozen control program scored the same way.';$('reflab').textContent=d.judge===6?'control program ('+ref.toFixed(3)+')':'old loop best';render_chart(d);render_live(d);render_grids(d);render_top(d);render_lineage(d);render_gates(d);render_models(d);render_hunts(d);render_problems(d)}
function render_chart(d){const svg=$('chart'),W=svg.clientWidth||800,H=300,P={l:40,r:10,t:10,b:26};const pts=d.timeline.filter(p=>p.t);
 const t0=Math.min(d.started||Infinity,...pts.map(p=>p.t)),t1=Math.max(d.now,...pts.map(p=>p.t));const smax=Math.max(6,...pts.map(p=>p.s),d.reference+1);
 const X=t=>P.l+(W-P.l-P.r)*(t-t0)/Math.max(1,t1-t0),Y=s=>H-P.b-(H-P.t-P.b)*s/smax;let g='';
 for(let s=0;s<=smax;s+=1)g+=`<line x1="${P.l}" x2="${W-P.r}" y1="${Y(s)}" y2="${Y(s)}" stroke="#262d38"/><text x="${P.l-6}" y="${Y(s)+4}" fill="#8b949e" font-size="11" text-anchor="end">${s}</text>`;
 const hrs=(t1-t0)/3600;const step=hrs>8?2:hrs>3?1:.5;for(let h=0;h<=hrs;h+=step){const x=X(t0+h*3600);g+=`<text x="${x}" y="${H-8}" fill="#8b949e" font-size="11" text-anchor="middle">${new Date((t0+h*3600)*1000).toISOString().slice(11,16)}</text>`}
 g+=`<line x1="${P.l}" x2="${W-P.r}" y1="${Y(d.reference)}" y2="${Y(d.reference)}" stroke="#e3b341" stroke-dasharray="5 4"/>`;
 for(const p of pts)if(p.k==='run')g+=`<circle cx="${X(p.t)}" cy="${Y(p.s)}" r="2.2" fill="#8b949e" opacity=".55"/>`;
 for(const p of pts)if(p.k==='confirmed')g+=`<circle cx="${X(p.t)}" cy="${Y(p.s)}" r="4" fill="#58a6ff"/>`;
 if(d.best_steps.length){let path=`M${X(d.best_steps[0].t)},${Y(d.best_steps[0].s)}`;let last=d.best_steps[0];for(const s of d.best_steps.slice(1)){path+=` H${X(s.t)} V${Y(s.s)}`;last=s}path+=` H${X(d.now)}`;g+=`<path d="${path}" fill="none" stroke="#3fb950" stroke-width="2.5"/>`}
 svg.innerHTML=g}
function render_live(d){$('slots').innerHTML='<h2>Exact-search slots (Z840 + workstation)</h2>'+d.slots.map(s=>`<div class="slot"><span class="sub" style="width:64px">${s.remote?'workstation':'Z840 '+s.slot}</span><div class="b">${s.busy?'<i></i>':''}<span class="t">${s.remote&&!s.alive?'<span style="color:#f85149">worker offline</span>':s.busy?'judging · since '+(s.since||'').slice(11,19):'idle'} · ${s.cpus} threads${s.remote?' · Zen 5, '+s.ratio+'× per core':''}</span></div></div>`).join('');
 $('llm').innerHTML='<h2>Qwen servers</h2>'+d.llm.map(l=>`<div class="slot"><span class="sub" style="width:64px">${esc(l.url.split(':').pop())}</span><div class="b">${l.ok?`<i style="width:${100*l.busy/l.total}%;right:auto"></i><span class="t">${l.busy}/${l.total} generating</span>`:'<span class="t" style="color:#f85149">unreachable</span>'}</div></div>`).join('');
 $('feed').innerHTML=d.activity.slice().reverse().map(e=>{const t=(e.utc||'').slice(11,19),s=(e.sha||'').slice(0,8);
  if(e.stage===1)return`<div>${t} <span class="tag">quick</span> ${s} ${e.ok?'score '+f2(e.score)+' · smooth 2^'+f2(e.smooth_bits)+' · '+Math.round(100*(e.pattern_diversity||0))+'% distinct':'<span style="color:#f85149">rejected: '+esc(e.error)+'</span>'}</div>`;
  if(e.stage===2)return`<div>${t} <span class="tag oe">judge</span> ${s} ${e.ok?'<b>'+f2(e.score)+'</b> · B'+(e.counts||{}).B+' F'+(e.counts||{}).F+' E'+(e.counts||{}).E+' · '+e.seconds+'s':'failed'}</div>`;
  if(e.stage===3)return`<div>${t} <span class="tag" style="color:#58a6ff">confirm</span> ${s} ${e.confirm?'runs '+(e.runs||[]).map(f2).join(', ')+' → mean <b>'+f2(e.mean)+'</b>'+(e.new_best?' <span class="up">★ new best</span>':''):'skipped (run '+f2(e.run1)+' < 80% of best)'}</div>`;
  if(e.stage==='gate')return`<div>${t} <span class="tag old">gate</span> ${s} ${e.passed?'<span class="up">deployed</span>':'<span class="down">not deployed</span>'} · large-scale ${f2(e.large)} vs ${f2(e.champion_large)}</div>`;
  if(e.stage==='gate_start')return`<div>${t} <span class="tag old">gate</span> ${s} testing at 10⁹–10¹¹ (small-scale ${f2(e.score)})</div>`;
  if(e.stage==='warm')return`<div>${t} <span class="tag">warm start</span> ${s} ${f2(e.score)} (${esc(e.author)})</div>`;return''}).join('')}
function render_grids(d){const n=d.bins,S=22;const all=d.grids.flatMap(g=>g.cells.map(c=>c.score));const lo=Math.min(...all,0),hi=Math.max(...all,1);
 $('grids').innerHTML=d.grids.map(g=>{let s=`<svg width="${n*S+2}" height="${n*S+2}">`;for(let x=0;x<n;x++)for(let y=0;y<n;y++)s+=`<rect x="${x*S+1}" y="${(n-1-y)*S+1}" width="${S-2}" height="${S-2}" rx="3" fill="#1b2029"/>`;
  for(const c of g.cells)s+=`<rect class="cell" data-id="${c.id}" data-tip="island ${g.island} · cell (${c.x},${c.y}) · score ${c.score} · ${c.runs} run(s)" x="${c.x*S+1}" y="${(n-1-c.y)*S+1}" width="${S-2}" height="${S-2}" rx="3" fill="${color(c.score,lo,hi)}" ${c.runs>=3?'stroke="#e6edf3" stroke-width="1"':''}/>`;
  return`<div><div style="display:flex;justify-content:space-between"><b>Island ${g.island}</b><span class="sub">${g.cells.length} cells · ${g.size} programs · best ${g.best}</span></div>${s}</svg></div>`}).join('')+'<div class="note" style="grid-column:1/-1">white outline = confirmed (3 runs) · colour from dark (low) through blue to green (high)</div>';
 document.querySelectorAll('.cell').forEach(r=>{r.onclick=()=>openProg(r.dataset.id);r.onmousemove=e=>{tip.style.display='block';tip.style.left=e.clientX+12+'px';tip.style.top=e.clientY+12+'px';tip.textContent=r.dataset.tip};r.onmouseleave=()=>tip.style.display='none'})}
function render_top(d){$('top').innerHTML='<tr><th>program</th><th class="n">score</th><th class="n">runs</th><th class="n">island</th><th class="n">gen</th><th class="n">smooth</th><th class="n">distinct</th><th class="n">B/F/E</th><th>written by</th><th class="n">age</th></tr>'+
 d.top.map(r=>`<tr class="click" onclick="openProg('${r.id}')"><td><code>${r.short}</code></td><td class="n"><b>${f2(r.score)}</b></td><td class="n">${r.runs}${r.runs>=3?' ✓':''}</td><td class="n">${r.island??''}</td><td class="n">${r.gen}</td><td class="n">2^${r.smooth}</td><td class="n">${Math.round(100*r.div)}%</td><td class="n">${r.B}/${r.F}/${r.E}</td><td><span class="tag ${r.origin.startsWith('old')?'old':'oe'}">${esc(r.model||r.origin)}</span></td><td class="n">${r.age_min<120?r.age_min+'m':(r.age_min/60).toFixed(1)+'h'}</td></tr>`).join('')}
function render_lineage(d){$('lineage').innerHTML=d.lineage.length?d.lineage.map((p,i)=>`${i?'<span class="sub">←</span>':''}<span class="chip" onclick="openProg('${p.id}')"><b>${f2(p.score)}</b> ${p.short}${p.runs>=3?' ✓':''} <span class="sub">g${p.gen}</span></span>`).join(''):'<span class="sub">no programs yet</span>'}
function render_gates(d){$('gates').innerHTML=d.gates.length?'<tr><th>time</th><th>challenger</th><th class="n">small</th><th class="n">large</th><th class="n">champion large</th><th>result</th></tr>'+d.gates.slice().reverse().map(g=>`<tr><td>${(g.utc||'').slice(11,16)}</td><td><code>${(g.challenger_sha||'').slice(0,8)}</code></td><td class="n">${f2(g.challenger_small_scale)}</td><td class="n">${f2(g.challenger_large_scale)}</td><td class="n">${f2(g.champion_large_scale)}</td><td>${g.passed?'<span class="up">deployed</span>':'<span class="down">kept champion</span>'}</td></tr>`).join(''):'<tr><td class="sub">no gate runs yet — the first confirmed OpenEvolve program that beats the deployed champion gets tested</td></tr>';
 const dp=d.deployed||{};$('deployed').innerHTML=dp.sha?`hunts are running <code>${dp.sha.slice(0,8)}</code> (${esc(dp.origin||'old loop')}), small-scale ${f2(dp.fitness)}${dp.large_scale?', large-scale '+f2(dp.large_scale):''}`:''}
function render_models(d){$('models').innerHTML='<tr><th>model</th><th class="n">requests</th><th class="n">valid code</th><th class="n">fell back</th><th class="n">median reply</th><th class="n">judged</th><th class="n">median</th><th class="n">p90</th><th class="n">best run</th><th class="n">confirmed</th><th class="n">best confirmed</th></tr>'+
 (d.models||[]).map(m=>`<tr><td><span class="tag ${m.model==='opus'?'old':m.model.includes('think')?'':'oe'}">${esc(m.model)}</span></td><td class="n">${m.requests}</td><td class="n">${m.valid}</td><td class="n">${m.fallbacks}</td><td class="n">${m.sec!=null?m.sec+' s':'—'}</td><td class="n">${m.judged}</td><td class="n"><b>${f2(m.median)}</b></td><td class="n">${f2(m.p90)}</td><td class="n">${f2(m.best)}</td><td class="n">${m.confirmed}</td><td class="n">${f2(m.best_confirmed)}</td></tr>`).join('');
 const mo=d.money||{};const bal=mo.balance!=null?`<br><b>DeepSeek credit</b>: $${mo.balance.toFixed(2)} left${mo.stopped?' · <span class="down">lanes paused (low balance)</span>':' · lanes active'}`:'';
 $('opusq').innerHTML=bal+'<br>'+Object.entries(d.queues||{}).map(([n,q])=>`<b>${esc(n)}</b>: ${q.worker_ready?'<span class="up">worker ready</span>':'<span class="down">no worker — requests go to Qwen</span>'} · ${q.req||0} waiting · ${q.claimed||0} being answered on the laptop · ${q.resp||0} answers not collected`).join('<br>')}
function render_hunts(d){$('hunts').innerHTML='<tr><th>band</th><th class="n">evolved</th><th class="n">smooth (control)</th><th class="n">mutate</th><th class="n">new objects</th><th class="n">beyond all bounds</th><th class="n">alerts</th></tr>'+
 d.hunts.map(h=>{const r=a=>{const x=h.arms[a];if(!x)return'—';const s=x.since_hours>0?(x.since_new/x.since_hours).toFixed(2):'—';const all=x.all_hours>0?(x.all_new/x.all_hours).toFixed(2):'—';return`${s} <span class="sub">(${all})</span>`};
  return`<tr><td>${esc(h.name)}</td><td class="n">${r('evolved')}</td><td class="n">${r('smooth')}</td><td class="n">${r('mutate')}</td><td class="n">${h.new_objects??0}</td><td class="n">${h.beyond_all}</td><td class="n" style="color:${h.alerts?'#f85149':'inherit'}">${h.alerts}</td></tr>`}).join('')}
function render_problems(d){const rows=[...d.errors.map(e=>`<div>${esc(e.time.slice(11))} iteration ${e.iteration}: ${esc(e.error)}</div>`),...d.rejections.map(e=>`<div>${e.time} rejected: ${esc(e.error)}</div>`)];$('errors').innerHTML=rows.length?rows.join(''):'<span class="sub">none</span>'}
async function openProg(id){const p=await (await fetch('api/program?id='+id)).json();modal.style.display='flex';
 if(p.error){$('mbody').innerHTML=`<p>${esc(p.error)}</p>`;return}const m=p.metrics||{};
 const arts=Object.entries(p.artifacts||{}).map(([k,v])=>`<b>${esc(k)}</b><pre class="wrap">${esc(v)}</pre>`).join('');
 $('mbody').innerHTML=`<h1 style="font-size:17px">Program <code>${id.slice(0,8)}</code> · score ${f2(m.combined_score)} ${m.n_runs>=3?'(mean of '+m.n_runs+' runs)':'(single run)'} · generation ${p.generation}</h1>
 <div class="sub">island ${(p.metadata||{}).island} · smooth part 2^${f2(m.smooth_bits)} · ${Math.round(100*(m.pattern_diversity||0))}% distinct patterns · bricks ${m.bricks??'—'} · faces ${m.faces??'—'} · edge cuboids ${m.edge_cuboids??'—'}${p.parent_score!=null?' · parent scored '+f2(p.parent_score):''}</div>
 <div class="grid g2b" style="margin-top:10px"><div><h2>Code</h2><pre>${esc(p.code)}</pre></div><div><h2>Parent</h2><pre>${esc(p.parent_code||'(none — starting population)')}</pre></div></div>
 <h2>What the exact search found</h2>${arts||'<p class="sub">no feedback stored</p>'}${p.llm_response?`<h2>Qwen's reply</h2><pre class="wrap">${esc(p.llm_response)}</pre>`:''}`}
const tip=$('tip');load();setInterval(load,10000);window.onresize=load;
</script></body></html>"""


def main():
    global A
    ap=argparse.ArgumentParser()
    ap.add_argument('--run',required=True);ap.add_argument('--campaign',required=True);ap.add_argument('--champion',required=True)
    ap.add_argument('--old-champion',default='');ap.add_argument('--until-file',required=True)
    ap.add_argument('--llm',default='http://127.0.0.1:8081,http://127.0.0.1:8082');ap.add_argument('--key',default='local-qwen-evolve')
    ap.add_argument('--port',type=int,default=8804);ap.add_argument('--groups',default='')
    A=ap.parse_args()
    if A.groups:os.environ['CUBOID_OE_GROUPS']=json.dumps([[int(c) for c in g.split(',')] for g in A.groups.split(';') if g])
    ThreadingHTTPServer(('0.0.0.0',A.port),H).serve_forever()


if __name__=='__main__':main()
