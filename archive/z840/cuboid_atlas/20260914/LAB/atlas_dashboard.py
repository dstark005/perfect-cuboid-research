#!/usr/bin/env python3
"""Read-only LAN dashboard for the constraint-atlas run: serves index.html and STATUS.json."""
import argparse,http.server,json
from pathlib import Path

PAGE=r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cuboid learning lab</title><style>
:root{--bg:#f6f6f3;--panel:#fff;--text:#1c2024;--muted:#5e6770;--line:#e0e3e6;--accent:#2f6f8f;--good:#2d6a45;--warn:#9a6200;--bad:#a33;--bar:#dfe7ec}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1c2024;--text:#e6e8ea;--muted:#9aa4ad;--line:#2f353b;--accent:#7fb6d3;--good:#7cc497;--warn:#e2b25c;--bad:#f08080;--bar:#2a3238}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:1120px;margin:auto;padding:24px 16px}h1{font-size:1.6rem;margin:0}h2{font-size:1rem;margin:0 0 10px}
.muted{color:var(--muted)}.small{font-size:.83rem}.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:16px;margin:14px 0}
.row{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}.tag{border:1px solid var(--line);border-radius:5px;padding:4px 9px;font-weight:650;font-size:.8rem}
.tag.run{color:var(--accent)}.tag.ok{color:var(--good)}.tag.alert{color:var(--bad);border-color:var(--bad)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}.stat{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px}
.v{font-size:1.45rem;font-weight:650;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.l{font-size:.8rem;color:var(--muted)}
.bar{height:12px;background:var(--bar);border-radius:6px;overflow:hidden}.bar>div{height:100%;background:var(--accent)}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.84rem}th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}th{color:var(--muted);font-weight:550}
.num{text-align:right;font-variant-numeric:tabular-nums}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:.78rem ui-monospace,Consolas,monospace;margin:0}
.alertbox{display:none;border:2px solid var(--bad);color:var(--bad);border-radius:8px;padding:14px;margin:14px 0;font-weight:650}
</style></head><body><main>
<div class="row"><div><h1>Cuboid learning lab: data, scoreboard, NN and program evolution</h1><div class="small muted" id="upd">loading…</div></div><span class="tag" id="state">…</span></div>
<div class="alertbox" id="alert"></div>
<section class="panel"><div class="row"><h2>Progress to x &lt; 2<sup>32</sup></h2><span class="small muted" id="eta"></span></div>
<div class="bar"><div id="pbar" style="width:0"></div></div>
<p class="small muted" id="frontier"></p></section>
<div class="grid" id="stats"></div>
<div class="grid" style="margin-top:10px" id="stats2"></div>
<section class="panel"><h2>What this run is</h2><p class="small">For every whole-number edge x, it takes every pair of partners y&lt;z (where x²+y² and x²+z² are both perfect squares) and tests them exactly for all 6-of-7 near-perfect cuboids: <b>Euler bricks</b> (y²+z² square), <b>face cuboids</b> (x²+y²+z² square), <b>edge cuboids</b> (x²+z²−y² square) and <b>imaginary edge cuboids</b>. A pair passing both brick and face tests would be a perfect cuboid and raises an alert. This is training and evaluation data for search-guidance models. Edges below 2³² are far inside published search bounds, so zero perfect cuboids is expected, and this is not new coverage. Validated exactly against brute force and against Rathbun's Integer Cuboid Table (every object to 10⁶ matched).</p></section>
<section class="panel"><h2>Scoreboard: finding objects that are new at scale 10<sup>11</sup>–2·10<sup>11</sup></h2>
<p class="small muted">Every strategy picks the order in which to run exact pair tests. The numbers show the fraction of the <b id="sbn">…</b> objects found after spending a given fraction of all ~4·10<sup>15</sup> pair tests in that band (lift = how many times better than random). Models only saw edges below 4.3·10<sup>9</sup>. The test band is ground truth from Rathbun's complete table, and is never used to choose or tune anything.</p>
<div class="tw"><table id="sb"></table></div></section>
<section class="panel"><h2>Closed-loop hunt in unexplored territory (generate → exact search → retrain)</h2>
<p class="small muted">Proposal arms pick edges. hunt256 tests primitive pairs exactly with 256-bit integers. <b>NEW</b> = every real edge exceeds 2·10¹¹, i.e. beyond Rathbun's complete table. Smaller finds are audited against that table; any mismatch is an alarm. The generator (a transformer on V100 #3) retrains every 20 minutes on seeds plus the loop's own new finds. Random edges are the control arm.</p>
<div id="huntalert" class="alertbox"></div><div id="hunt" class="small">not started</div></section>
<div class="two" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:14px">
<section class="panel" style="margin:0"><h2>AlphaEvolve: evolving the search heuristic (Qwen on 2 V100s)</h2><p class="small muted">Qwen writes <code>propose(rng)</code> programs that pick which edges to search. Each program is scored by running the exact search for 60 core-seconds on edges 10⁷–10¹⁰ (all finds audited against Rathbun). The champion runs live as the <b>evolved</b> arm of the hunt.</p><div id="prop" class="small">not started</div><details><summary>Earlier pair-ranking evolution (retired, overfit)</summary><div id="evo" class="small"></div></details></section>
<section class="panel" style="margin:0"><h2>Neural network (V100)</h2><div id="nn" class="small">not started</div></section></div>
<div class="panel"><h2>Bands (by power of two)</h2><div class="tw"><table id="bands"></table></div></div>
<div class="panel"><h2>Latest found objects</h2><pre id="recent"></pre></div>
<div class="panel"><h2>Errors</h2><pre id="errors" class="small">none</pre></div>
</main><script>
const f=n=>n==null?'—':Number(n).toLocaleString();
const big=s=>{try{return BigInt(s).toLocaleString()}catch(e){return s}};
function stat(v,l){return `<div class="stat"><div class="v">${v}</div><div class="l">${l}</div></div>`}
async function tick(){
 let d;try{d=await (await fetch('STATUS.json?'+Date.now())).json()}catch(e){document.getElementById('upd').textContent='status unavailable';return}
 const t=d.totals;const st=document.getElementById('state');st.textContent=d.state;
 st.className='tag '+(d.state==='RUNNING'?'run':d.state==='COMPLETE'?'ok':d.alerts.length?'alert':'');
 document.getElementById('upd').textContent='updated '+d.updated_utc.replace('T',' ').slice(0,19)+' UTC · started '+d.started_utc.slice(0,16).replace('T',' ')+' · deadline '+d.deadline_utc.slice(0,16).replace('T',' ')+' UTC · '+d.workers+' cores';
 const pct=100*d.x_complete/d.x_target;document.getElementById('pbar').style.width=pct.toFixed(3)+'%';
 document.getElementById('frontier').textContent=`${f(d.x_complete)} of ${f(d.x_target)} edges done (${pct.toFixed(2)}%). Every x below ${f(d.contiguous_frontier)} is complete. ${d.tasks_complete}/${d.tasks_total} tasks, ${d.tasks_running} running.`;
 const eta=d.est_remaining_seconds;document.getElementById('eta').textContent=eta?`model ETA ≈ ${(eta/3600).toFixed(1)} h of wall time`:'';
 document.getElementById('stats').innerHTML=stat(big(t.B),'Euler bricks (primitive)')+stat(big(t.F),'face cuboids')+stat(big(t.E),'edge cuboids')+stat(big(t.I??0),'imaginary edge cuboids')+stat(String(d.alerts.length),'perfect cuboid alerts');
 document.getElementById('stats2').innerHTML=stat(big(t.pairs),'partner pairs tested exactly')+stat(big(t.neg),'uniform negative samples')+stat(big(t.hard),'hard negative rows')+stat(d.x_per_second?f(Math.round(d.x_per_second)):'—','edges / second');
 const al=document.getElementById('alert');if(d.alerts.length){al.style.display='block';al.textContent='PERFECT CUBOID CANDIDATE — audit required: '+JSON.stringify(d.alerts)}else al.style.display='none';
 let rows='<tr><th>band</th><th class="num">x from</th><th class="num">tasks done</th><th>status</th></tr>';
 for(const [k,b] of Object.entries(d.bands)){rows+=`<tr><td>2^${k}</td><td class="num">${f(2**Number(k))}</td><td class="num">${b.done}/${b.tasks}</td><td>${b.done===b.tasks?'complete':b.done?'in progress':'queued'}</td></tr>`}
 document.getElementById('bands').innerHTML=rows;
 document.getElementById('recent').textContent=(d.recent_hits||[]).slice().reverse().map(r=>{const [ty,x,y,z]=r.split(',');return ({B:'Euler brick',F:'face cuboid',E:'edge cuboid',I:'imaginary edge',P:'PERFECT?'}[ty]||ty)+'  x='+x+'  y='+y+'  z='+z}).join('\n')||'none yet';
 document.getElementById('errors').textContent=d.errors.length?JSON.stringify(d.errors,null,1):'none';
}
const pct4=v=>(100*v).toFixed(v<0.01?3:1)+'%';
async function j(u){try{const r=await fetch(u+'?'+Date.now());return r.ok?await r.json():null}catch(e){return null}}
function sbRow(name,res){const bs=Object.keys(res);return `<tr><td>${name}</td>`+bs.map(b=>`<td class="num">${pct4(res[b].recall)} <span class="muted">(×${Number(res[b].lift).toLocaleString()})</span></td>`).join('')+'</tr>'}
async function hunt(){
 const bands=[['frontier band (2·10¹¹–10¹³)',await j('HUNT_NEAR.json')],['far band (10¹⁴–10¹⁷)',await j('HUNT_FAR.json')]];
 let h='';let alerts=[];
 for(const [name,d] of bands){ if(!d){h+=`<p>${name}: not started</p>`;continue}
  alerts=alerts.concat(d.perfect_alerts||[]);
  h+=`<h3 style="margin:10px 0 4px;font-size:.95rem">${name} — ${d.state} · <b>${d.new_objects}</b> new objects · ${d.distinct_objects} distinct · generator ${d.generator_version||'—'} · audit failures ${(d.audit_failures||[]).length}</h3>`;
  h+='<div class="tw"><table><tr><th>arm</th><th class="num">edges</th><th class="num">core-h</th><th class="num">new</th><th class="num">B / F / E / I</th><th class="num">new per core-h</th><th class="num">known (audited)</th></tr>';
  for(const [a,v] of Object.entries(d.arms))h+=`<tr><td>${a}</td><td class="num">${f(v.edges)}</td><td class="num">${v.core_hours}</td><td class="num">${v.new_objects}</td><td class="num">${v.new_by_type.B} / ${v.new_by_type.F} / ${v.new_by_type.E} / ${v.new_by_type.I}</td><td class="num">${v.new_per_core_hour??'—'}</td><td class="num">${v.audited_known}</td></tr>`;
  h+='</table></div>';
  if(d.recent_new&&d.recent_new.length)h+='<pre>'+d.recent_new.slice(-6).reverse().map(o=>`${({B:'Euler brick',F:'face cuboid',E:'edge cuboid',I:'imaginary edge'})[o.kind]} via ${o.arm}: x=${o.x} y=${o.y} z=${o.z} (smallest side ${o.smallest_side})`).join('\n')+'</pre>';
 }
 document.getElementById('hunt').innerHTML=h;
 const al=document.getElementById('huntalert');if(alerts.length){al.style.display='block';al.textContent='PERFECT CUBOID CANDIDATE — independent verification: '+JSON.stringify(alerts)}else al.style.display='none';
}
async function proposer(){const d=await j('PROPOSER_STATUS.json');if(!d)return;const b=d.best;
 document.getElementById('prop').innerHTML=`<p>state <b>${d.state}</b> · programs evaluated <b>${d.evaluated}</b> (rejected ${d.rejected}) · improvements ${d.history.length} · audit failures ${d.audit_failures}</p>`+
 (b?`<p>champion: <b>${b.fitness.toFixed(1)}</b> objects per core-minute (${b.origin}) · counts ${JSON.stringify(b.info.counts)}</p><pre>${b.code.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])).slice(0,2500)}</pre>`:'')}
async function extra(){
 const sb=await j('SCOREBOARD.json');const nn=await j('NN_STATUS.json');const ev=await j('EVOLVE_STATUS.json');
 if(sb){document.getElementById('sbn').textContent=Number(sb.distinct_test_objects).toLocaleString();
  const bs=Object.keys(sb.rows[Object.keys(sb.rows)[0]]);let h='<tr><th>strategy</th>'+bs.map(b=>`<th class="num">${Number(b)*100}% of tests</th>`).join('')+'</tr>';
  for(const [k,v] of Object.entries(sb.rows))h+=sbRow(k,v);
  if(nn&&nn.test_results)for(const [k,v] of Object.entries(nn.test_results))h+=sbRow('neural net (V100) — '+k,v);
  if(ev&&ev.latest_test_report&&ev.latest_test_report.test){const t=ev.latest_test_report.test;h+=sbRow('evolved program (champion) — all types',t.all);h+=sbRow('evolved program — Euler brick',t.B);h+=sbRow('evolved program — face cuboid',t.F)}
  document.getElementById('sb').innerHTML=h}
 if(nn){const hist=nn.history||[];const last=hist[hist.length-1];
  document.getElementById('nn').innerHTML=`<p>state <b>${nn.state}</b> · epochs ${hist.length} · best validation fitness <b>${nn.best_val_fitness!=null?Number(nn.best_val_fitness).toFixed(5):'—'}</b> (epoch ${nn.best_epoch})</p>`+
   (last?`<p class="muted">last epoch loss ${last.loss.toFixed(4)}, ${last.seconds.toFixed(0)} s</p>`:'')+`<p class="muted">Fitness = mean over 0.01%, 0.1%, 1% budgets of √(recall bricks × recall faces) on the [2³¹,2³²) validation band.</p>`}
 if(ev){const b=ev.best;const tr=ev.latest_test_report;
  document.getElementById('evo').innerHTML=`<p>state <b>${ev.state}</b> · programs evaluated <b>${Number(ev.evaluated).toLocaleString()}</b> (rejected ${ev.rejected}) · LLM tokens ${Number(ev.llm_tokens).toLocaleString()}</p>`+
   (b?`<p>champion validation fitness <b>${b.fitness.toFixed(5)}</b> (${b.origin}, improvements: ${ev.history.length})`+(tr&&tr.test_fitness!=null?` · held-out test fitness <b>${tr.test_fitness.toFixed(5)}</b>`:'')+`</p><pre>${b.code.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}</pre>`:'')}
}
tick();extra();hunt();setInterval(tick,5000);setInterval(extra,15000);setInterval(hunt,10000);proposer();setInterval(proposer,15000);
</script></body></html>'''


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,directory=None,**k):super().__init__(*a,directory=directory,**k)
    def do_GET(self):
        p=self.path.split('?')[0]
        if p in ('/','/index.html'):
            b=PAGE.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        if p in ('/STATUS.json','/SCOREBOARD.json','/NN_STATUS.json','/EVOLVE_STATUS.json','/HUNT_NEAR.json','/HUNT_FAR.json','/PROPOSER_STATUS.json'):
            f=Path(self.directory)/p.lstrip('/')
            if p=='/EVOLVE_STATUS.json':f=Path(self.directory)/'evolve'/'EVOLVE_STATUS.json'
            if p=='/HUNT_NEAR.json':f=Path(self.directory)/'hunt_near'/'HUNT_STATUS.json'
            if p=='/HUNT_FAR.json':f=Path(self.directory)/'hunt_far'/'HUNT_STATUS.json'
            if p=='/PROPOSER_STATUS.json':f=Path(self.directory)/'evolve_proposer'/'PROPOSER_STATUS.json'
            if not f.exists():self.send_error(404);return
            b=f.read_bytes() if f.exists() else b'{}'
            self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store')
            self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        self.send_error(404)
    def do_POST(self):self.send_error(405)
    def log_message(self,*a):pass


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--directory',required=True);ap.add_argument('--port',type=int,default=8803)
    a=ap.parse_args()
    srv=http.server.ThreadingHTTPServer(('0.0.0.0',a.port),lambda *x,**k:H(*x,directory=a.directory,**k))
    srv.serve_forever()


if __name__=='__main__':main()
