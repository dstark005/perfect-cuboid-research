#!/usr/bin/env python3
"""Small live dashboard for the GPU hunt on workstation (port 8806): what the RTX 5070 Ti is finding.

Reads the hunt directory written by hunt_loop.py (HUNT_STATUS.json, objects.jsonl, timeline.jsonl, hunt_results.jsonl)
plus nvidia-smi, and shows: perfect-cuboid alerts, throughput, the arms, a finds timeline, and every candidate with the
bounds it clears and its proven-rule verdict. Standard library only."""
import argparse,json,os,subprocess,time
from datetime import datetime,timezone
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path

A=None
_C={'t':0,'v':None}
BOUND_LABELS=[('beyond_rathbun','> Rathbun table'),('beyond_matson_smallest_edge','> Matson smallest edge 5·10¹¹'),('odd_edge_beyond_project','odd edge > 6.49·10¹³'),
              ('body_beyond_yoyo_perfect','body > 2⁵³'),('beyond_all','BEYOND ALL BOUNDS')]
KIND={'B':'Euler brick (body diagonal irrational)','F':'face cuboid (one face diagonal irrational)','E':'edge cuboid (one edge irrational)','I':'imaginary-edge cuboid','P':'PERFECT CUBOID?'}


def jload(p,d=None):
    try:return json.load(open(p))
    except Exception:return d


def tail_jsonl(p,max_bytes):
    out=[]
    try:
        with open(p,'rb') as f:
            f.seek(0,2);n=f.tell();f.seek(max(0,n-max_bytes));data=f.read().decode(errors='replace')
        for line in data.splitlines()[1 if n>max_bytes else 0:]:
            try:out.append(json.loads(line))
            except Exception:pass
    except Exception:pass
    return out


def gpu():
    try:
        r=subprocess.run([A.nvidia_smi,'--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=5)
        n,u,mu,mt,t,p=[s.strip() for s in r.stdout.strip().split(',')]
        return {'name':n,'util':int(float(u)),'mem_used':int(float(mu)),'mem_total':int(float(mt)),'temp':int(float(t)),'power':float(p)}
    except Exception as e:return {'error':str(e)[:80]}


def throughput_from_log(H):
    res=tail_jsonl(H/'hunt_results.jsonl',3_000_000)
    now=time.time();recent=[r for r in res if ts(r.get('utc')) and ts(r['utc'])>now-600]
    return {'edges_10min':len(recent),'pairs_10min':sum(r.get('examined') or 0 for r in recent),'kernel_seconds_10min':sum(r.get('seconds') or 0 for r in recent),
            'pairs_per_second':(sum(r.get('examined') or 0 for r in recent)/max(1e-9,sum(r.get('seconds') or 0 for r in recent))) if recent else None,
            'median_partners':sorted(r.get('np') or 0 for r in recent)[len(recent)//2] if recent else None,'skipped_10min':sum(1 for r in recent if r.get('skipped')),'utc':now}


def collector():
    """On the GPU host: write gpu.json and throughput.json into the hunt directory so a mirror dashboard elsewhere can show them."""
    H=Path(A.hunt)
    while True:
        try:
            H.mkdir(parents=True,exist_ok=True)
            for name,val in (('gpu.json',{**gpu(),'utc':time.time()}),('throughput.json',throughput_from_log(H))):
                tmp=H/(name+'.tmp');tmp.write_text(json.dumps(val));tmp.replace(H/name)
        except Exception as e:print('collector',repr(e)[:120],flush=True)
        time.sleep(15)


def ts(s):
    try:return datetime.fromisoformat(str(s).replace('Z','+00:00')).timestamp()
    except Exception:return None


def state():
    if time.time()-_C['t']<4 and _C['v']:return _C['v']
    H=Path(A.hunt);st=jload(H/'HUNT_STATUS.json',{})
    objs=[]
    try:
        for line in open(H/'objects.jsonl'):
            try:o=json.loads(line)
            except Exception:continue
            objs.append(o)
    except Exception:pass
    new=[o for o in objs if o.get('status')=='NEW']
    rows=[]
    for o in new:
        fl=o.get('bounds') or {}
        rows.append({'utc':o['utc'],'kind':o['kind'],'kind_label':KIND.get(o['kind'],o['kind']),'x':o['x'],'y':o['y'],'z':o['z'],'smallest':o.get('smallest_side'),'arm':o.get('arm'),
                     'bounds':[lab for k,lab in BOUND_LABELS if fl.get(k)],'compatible':fl.get('perfect_compatible'),'excluded_by':fl.get('excluded_by'),
                     'digits':len(str(o.get('smallest_side') or '')),'factors':o.get('factors')})
    rows.sort(key=lambda r:r['utc'],reverse=True)
    now=time.time()
    # GPU and throughput: from the collector's files when they are fresh (mirror mode), else measured here
    gj=jload(H/'gpu.json',{});g=gj if gj and now-gj.get('utc',0)<180 else gpu()
    tj=jload(H/'throughput.json',{});thr=tj if tj and now-tj.get('utc',0)<180 else throughput_from_log(H)
    tl=tail_jsonl(H/'timeline.jsonl',2_000_000)
    finds_t=[ts(o['utc']) for o in new if ts(o['utc'])]
    arms={}
    for a,v in (st.get('arms') or {}).items():
        arms[a]={'share':v.get('share'),'edges':v.get('edges'),'core_hours':v.get('core_hours'),'new':v.get('new_objects'),'rate':v.get('new_per_core_hour')}
    v={'now':now,'state':st.get('state','not started'),'updated':st.get('updated'),'started':st.get('started'),'deadline':st.get('deadline'),'territory':st.get('territory'),
       'alerts':st.get('perfect_alerts') or [],'new_objects':len(new),'compatible':sum(1 for r in rows if r['compatible']),'beyond_all':sum(1 for r in rows if 'BEYOND ALL BOUNDS' in r['bounds']),
       'compatible_beyond_all':sum(1 for r in rows if r['compatible'] and 'BEYOND ALL BOUNDS' in r['bounds']),'pair_tests':st.get('pair_tests'),'compatible_tests':st.get('compatible_tests'),
       'new_beyond':st.get('new_beyond'),'arms':arms,'throughput':thr,'gpu':g,'finds_t':finds_t,'timeline':[{'t':ts(s['utc']),'new':sum(a['new'] for a in s['arms'].values()),'h':sum(a['core_hours'] for a in s['arms'].values())} for s in tl if ts(s.get('utc'))],
       'candidates':rows[:200],'workers':st.get('workers'),'champion':st.get('champion_sha'),'audit_failures':st.get('audit_failures') or []}
    _C.update(t=time.time(),v=v);return v


PAGE=r"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GPU Cuboid Hunt</title>
<style>
:root{--bg:#0b0f14;--panel:#121820;--line:#22303d;--ink:#e6edf3;--mut:#8b98a5;--acc:#4cc9f0;--good:#3fb950;--warn:#e3b341;--bad:#f85149;--vio:#c084fc}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:13px/1.45 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif}
.wrap{max-width:1400px;margin:0 auto;padding:16px}h1{font-size:20px;margin:0}h2{font-size:12px;margin:0 0 10px;color:var(--mut);text-transform:uppercase;letter-spacing:.06em;font-weight:600}
.top{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:12px}.pill{padding:3px 10px;border-radius:99px;font-size:12px;font-weight:600;border:1px solid var(--line)}.run{color:var(--good)}.stop{color:var(--warn)}
.sub{color:var(--mut);font-size:12px}.grid{display:grid;gap:12px}.g5{grid-template-columns:repeat(auto-fit,minmax(160px,1fr))}.g2{grid-template-columns:1fr 1fr}@media(max-width:900px){.g2{grid-template-columns:1fr}}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px;min-width:0}.kpi .v{font-size:24px;font-weight:650}.kpi .l{color:var(--mut);font-size:12px}
.alert{background:#3a1010;border:1px solid var(--bad);color:#ffb4b4;padding:10px 14px;border-radius:10px;font-weight:600;margin-bottom:12px;display:none}
table{width:100%;border-collapse:collapse;font-size:12px}th,td{padding:5px 7px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{color:var(--mut);font-weight:600}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.tw{overflow-x:auto}.tag{display:inline-block;font-size:11px;padding:1px 6px;border-radius:5px;background:#1c2530;color:var(--mut);margin:1px 2px 1px 0}.tag.ok{background:#12351f;color:#7ee787}.tag.no{background:#3a1a1a;color:#ffa198}.tag.all{background:#3b2a5a;color:#d8b4fe;font-weight:700}
code{font-family:ui-monospace,Menlo,monospace;font-size:11.5px;word-break:break-all}.bar{height:8px;background:var(--line);border-radius:6px;overflow:hidden}.bar>i{display:block;height:100%;background:var(--acc)}
tr.hot td{background:#1a1530}.legend span{margin-right:12px;font-size:12px;color:var(--mut)}
</style></head><body><div class="wrap">
<div class="top"><h1>GPU Cuboid Hunt · workstation RTX 5070 Ti</h1><span id="state" class="pill">…</span><span class="sub" id="upd"></span></div>
<div id="alert" class="alert"></div>
<div class="grid g5" id="kpis"></div>
<div class="grid g2" style="margin-top:12px">
 <div class="panel"><h2>GPU and throughput</h2><div id="gpu"></div></div>
 <div class="panel"><h2>Arms (which proposer picked the edges)</h2><div class="tw"><table id="arms"></table></div></div>
</div>
<div class="panel" style="margin-top:12px"><h2>Finds over time</h2><svg id="chart" width="100%" height="160"></svg></div>
<div class="panel" style="margin-top:12px"><h2>Candidates found (newest first)</h2>
<div class="legend"><span><span class="tag ok">compatible</span> passes every proven perfect-cuboid condition</span><span><span class="tag no">excluded</span> a proven rule rules it out</span><span><span class="tag all">BEYOND ALL BOUNDS</span> a perfect cuboid here would be new</span></div>
<div class="tw"><table id="cands"></table></div></div>
<div class="sub" style="margin-top:12px">Every candidate is a six-of-seven near-miss box found by exact 256-bit arithmetic: three edges, three face diagonals and a body diagonal with exactly one length irrational. A perfect cuboid (all seven integers) would appear at the top as an alert and be audited independently before anything else happens.</div>
</div>
<script>
const $=id=>document.getElementById(id);const esc=s=>String(s??'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));const big=v=>v==null?'—':Number(v).toLocaleString();
function ago(t){if(!t)return'—';const s=Date.now()/1000-t;return s<90?Math.round(s)+'s ago':s<5400?Math.round(s/60)+'m ago':(s/3600).toFixed(1)+'h ago'}
async function load(){let d;try{d=await (await fetch('api/state',{cache:'no-store'})).json()}catch(e){$('upd').textContent='dashboard unreachable';return}
 const sp=$('state');sp.textContent=d.state;sp.className='pill '+(d.state==='RUNNING'?'run':'stop');
 $('upd').textContent=`status ${ago(Date.parse(d.updated||0)/1000)}${d.territory?' · edges '+Number(d.territory[0]).toExponential(0)+'–'+Number(d.territory[1]).toExponential(0):''}${d.deadline?' · runs until '+d.deadline.slice(0,16).replace('T',' ')+' UTC':''}`;
 const al=$('alert');if(d.alerts.length){al.style.display='block';al.textContent='PERFECT CUBOID CANDIDATE — independent audit required: '+JSON.stringify(d.alerts).slice(0,400)}else al.style.display='none';
 const pt=d.pair_tests||{},ct=d.compatible_tests||{};
 $('kpis').innerHTML=[[big(d.new_objects),'new candidates found'],[big(d.compatible),'pass every proven rule'],[big(d.beyond_all),'beyond all published bounds'],[`<span style="color:${d.compatible_beyond_all?'#d8b4fe':'inherit'}">${big(d.compatible_beyond_all)}</span>`,'compatible AND beyond all bounds'],
  [pt.total?(pt.total/1e12).toFixed(2)+' T':'—','pair tests (exact)'],[pt.novel_territory?(100*pt.novel_territory/Math.max(1,pt.total)).toFixed(0)+'%':'—','of tests beyond all bounds'],[String(d.alerts.length),'perfect-cuboid alerts']].map(k=>`<div class="panel kpi"><div class="v">${k[0]}</div><div class="l">${k[1]}</div></div>`).join('');
 const g=d.gpu||{},t=d.throughput||{};
 $('gpu').innerHTML=g.error?`<p class="sub">nvidia-smi unavailable: ${esc(g.error)}</p>`:`<p><b>${esc(g.name)}</b> · ${g.util}% busy · ${(g.mem_used/1024).toFixed(1)}/${(g.mem_total/1024).toFixed(1)} GB · ${g.temp}°C · ${g.power.toFixed(0)} W</p><div class="bar"><i style="width:${g.util}%"></i></div>`+
  `<p class="sub" style="margin-top:10px">last 10 min: <b>${big(t.edges_10min)}</b> edges · <b>${t.pairs_10min?(t.pairs_10min/1e9).toFixed(2)+' G':'—'}</b> pair tests · <b>${t.pairs_per_second?(t.pairs_per_second/1e6).toFixed(0)+' M/s':'—'}</b> per kernel-second · median partners ${big(t.median_partners)} · skipped ${t.skipped_10min}</p>`;
 $('arms').innerHTML='<tr><th>arm</th><th class="n">share</th><th class="n">edges</th><th class="n">GPU-hours</th><th class="n">new</th><th class="n">new / hour</th></tr>'+Object.entries(d.arms).map(([a,v])=>`<tr><td>${esc(a)}</td><td class="n">${v.share!=null?(100*v.share).toFixed(0)+'%':''}</td><td class="n">${big(v.edges)}</td><td class="n">${v.core_hours!=null?v.core_hours.toFixed(2):''}</td><td class="n">${big(v.new)}</td><td class="n">${v.rate!=null?v.rate.toFixed(2):''}</td></tr>`).join('');
 chart(d);
 $('cands').innerHTML='<tr><th>when</th><th>kind</th><th>edges x, y, z (integer sides)</th><th class="n">smallest side</th><th>bounds cleared</th><th>proven rules</th><th>arm</th></tr>'+(d.candidates.length?d.candidates.map(c=>{
  const hot=c.compatible&&c.bounds.includes('BEYOND ALL BOUNDS');
  return`<tr class="${hot?'hot':''}"><td>${(c.utc||'').slice(5,16).replace('T',' ')}</td><td>${esc(c.kind_label)}</td><td><code>${esc(c.x)}<br>${esc(c.y)}<br>${esc(c.z)}</code></td><td class="n">${esc(Number(c.smallest).toExponential(3))}<br><span class="sub">${c.digits} digits</span></td><td>${c.bounds.map(b=>`<span class="tag ${b==='BEYOND ALL BOUNDS'?'all':''}">${esc(b)}</span>`).join('')||'<span class="sub">inside known territory</span>'}</td><td>${c.compatible?'<span class="tag ok">compatible</span>':`<span class="tag no">${esc(c.excluded_by||'excluded')}</span>`}</td><td>${esc(c.arm)}</td></tr>`}).join(''):'<tr><td class="sub" colspan="7">none yet</td></tr>')}
function chart(d){const svg=$('chart'),W=svg.clientWidth||800,H=160,P={l:36,r:10,t:8,b:22};const tl=d.timeline||[];if(!tl.length){svg.innerHTML='<text x="40" y="80" fill="#8b98a5" font-size="12">no timeline yet</text>';return}
 const t0=tl[0].t,t1=Math.max(d.now,tl[tl.length-1].t);const nmax=Math.max(1,...tl.map(p=>p.new));const X=t=>P.l+(W-P.l-P.r)*(t-t0)/Math.max(1,t1-t0),Y=v=>H-P.b-(H-P.t-P.b)*v/nmax;
 let g=`<line x1="${P.l}" x2="${W-P.r}" y1="${Y(0)}" y2="${Y(0)}" stroke="#22303d"/><text x="${P.l-6}" y="${Y(nmax)+4}" fill="#8b98a5" font-size="11" text-anchor="end">${nmax}</text>`;
 g+=`<path d="M${tl.map(p=>X(p.t)+','+Y(p.new)).join(' L')}" fill="none" stroke="#4cc9f0" stroke-width="2"/>`;
 for(const t of d.finds_t)g+=`<line x1="${X(t)}" x2="${X(t)}" y1="${H-P.b}" y2="${H-P.b-6}" stroke="#3fb950"/>`;
 g+=`<text x="${P.l}" y="${H-6}" fill="#8b98a5" font-size="11">${new Date(t0*1000).toISOString().slice(5,16).replace('T',' ')}</text><text x="${W-P.r}" y="${H-6}" fill="#8b98a5" font-size="11" text-anchor="end">now</text>`;
 svg.innerHTML=g}
load();setInterval(load,8000);window.onresize=load;
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def send(s,code,body,ctype):
        b=body.encode() if isinstance(body,str) else body
        s.send_response(code);s.send_header('Content-Type',ctype);s.send_header('Cache-Control','no-store');s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)

    def do_GET(s):
        p=s.path.split('?')[0]
        try:
            if p in ('/','/index.html'):return s.send(200,PAGE,'text/html; charset=utf-8')
            if p=='/api/state':return s.send(200,json.dumps(state()),'application/json')
        except Exception as e:
            import traceback;traceback.print_exc();return s.send(500,json.dumps({'error':repr(e)}),'application/json')
        s.send(404,'not found','text/plain')

    def log_message(s,*a):pass


def main():
    global A
    ap=argparse.ArgumentParser();ap.add_argument('--hunt',required=True);ap.add_argument('--port',type=int,default=8806);ap.add_argument('--nvidia-smi',default='/usr/lib/wsl/lib/nvidia-smi')
    ap.add_argument('--collect',action='store_true',help='this host has the GPU: also write gpu.json and throughput.json for a mirror dashboard')
    A=ap.parse_args()
    if A.collect:
        import threading;threading.Thread(target=collector,daemon=True).start()
    ThreadingHTTPServer(('0.0.0.0',A.port),H).serve_forever()


if __name__=='__main__':main()
