#!/usr/bin/env python3
"""Local read-only progress for the frozen magnitude ladder."""
import argparse,json,time
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
BASE=Path(__file__).resolve().parents[1]
def read(path,default):
 try:return json.loads(Path(path).read_text())
 except FileNotFoundError:return default

def snapshot():
 cfg=read(BASE/'deploy/runtime.json',{});state=read(BASE/'work/supervisor_state.json',{});plan=read(BASE/'data/plan.json',{})
 analysis=read(BASE/'work/analysis/summary.json',{});target=plan.get('planned_inputs',20000768);counts={k:0 for k in (25,30,35,40)}
 for row in state.get('complete',{}).values():counts[(25,30,35,40)[row['cohort_index']%4]]+=row['inputs']
 total=sum(counts.values());elapsed=max(0,time.time()-cfg.get('collection_start_epoch',time.time()))
 workers=[]
 for spec in cfg.get('workers',[]):
  packet=state.get('packets',{}).get(spec['host'],{});value=packet.get('workers',{}).get(spec['id'],{})
  gpu=next((s.split(',') for s in packet.get('gpus',[]) if spec['gpu_uuid'] in s),None)
  accepted=sum(r['inputs'] for r in state.get('complete',{}).values() if r['worker_id']==spec['id'])
  workers.append(dict(id=spec['id'],state=value.get('phase',value.get('status','STARTING')),unit=value.get('unit',{}).get('ActiveState'),inputs=accepted,
   share_percent=100*accepted/total if total else 0,utilization=gpu[3].strip() if gpu else None,memory_mib=gpu[4].strip() if gpu else None,
   next_cohort_index=value.get('next_cohort_index'),queued=max(0,len(state.get('assignments',{}).get(spec['id'],[]))-value.get('completed_cohorts',0)),error=value.get('hold_report',{}).get('error')))
 levels=[]
 for k,count in counts.items():
  a=next((r for r in analysis.get('levels',[]) if r.get('height_exponent')==k),{})
  levels.append(dict(height_exponent=k,complete_inputs=count,planned_inputs=5000192,progress_percent=count/5000192*100,analysis=a))
 return dict(phase=state.get('phase','PREPARING'),at_epoch=state.get('at_epoch'),now_epoch=time.time(),complete_inputs=total,planned_inputs=target,
  progress_percent=100*total/target,elapsed_seconds=elapsed,inputs_per_second=total/elapsed if elapsed else 0,
  levels=levels,workers=workers,errors=dict(state.get('errors',{}),**{h+':workers':e for h,e in state.get('worker_errors',{}).items() if e}),last_error=state.get('last_error'),analysis=analysis,
  candidate_halt=(BASE/'CANDIDATE_HALT.json').exists(),anchor_inputs=5051392,coverage_credit=False)

HTML=r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cuboid magnitude ladder</title>
<style>:root{color-scheme:dark;--bg:#0b111b;--card:#131e2d;--ink:#e9f1fc;--muted:#95aac1;--teal:#4ce0bd;--amber:#ffc875}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px system-ui,sans-serif}main{max-width:1250px;margin:auto;padding:32px}header{display:flex;align-items:center;justify-content:space-between;gap:12px}h1{font-size:30px;margin:8px 0}h2{font-size:18px}p{color:var(--muted);line-height:1.5}.eyebrow{color:var(--teal);font-size:12px;letter-spacing:2px}.pill{border:1px solid #426253;border-radius:30px;color:var(--teal);padding:9px 15px}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:25px 0}.card,.panel{background:var(--card);border:1px solid #243249;border-radius:16px;padding:20px}.label{color:var(--muted);font-size:13px}.big{font-size:30px;margin:7px 0}.bar{background:#293449;border-radius:10px;overflow:hidden;height:10px;margin:12px 0}.fill{background:linear-gradient(90deg,#299fab,var(--teal));height:100%;transition:width .6s}.small{font-size:12px;color:var(--muted)}.grid{display:grid;grid-template-columns:1.15fr 1fr;gap:18px}.level{padding:15px 0;border-bottom:1px solid #28374d}.line{display:flex;justify-content:space-between;gap:12px}.level:last-child{border:0}table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:right;padding:12px 7px;border-bottom:1px solid #28374d}th:first-child,td:first-child{text-align:left}th{color:var(--muted);font-weight:500}.note{color:var(--amber)}#error{white-space:pre-wrap;color:#ffacac}svg{width:100%;height:220px;margin-top:12px}.legend span{margin-right:14px;font-size:12px}a{color:var(--teal)}@media(max-width:800px){.cards{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}main{padding:16px}h1{font-size:24px}}</style>
<main><header><div><div class="eyebrow">PERFECT CUBOID · NEAR-MISS RESEARCH</div><h1>Magnitude ladder</h1><p>Four equal samples across 15 orders of magnitude · exact arithmetic</p></div><div class="pill" id="phase">Connecting</div></header>
<div class="cards"><div class="card"><div class="label">Verified sample inputs</div><div class="big" id="total">—</div><div class="small">of 20,000,768 planned</div></div><div class="card"><div class="label">Overall progress</div><div class="big" id="pct">—</div><div class="bar"><div class="fill" id="overall"></div></div></div><div class="card"><div class="label">Elapsed / average rate</div><div class="big" id="elapsed">—</div><div class="small" id="rate"></div></div><div class="card"><div class="label">Exact candidate alert</div><div class="big" id="candidate">—</div><div class="small">Stops work for independent verification</div></div></div>
<div class="grid"><section class="panel"><h2>Equal samples at each height</h2><div id="levels"></div><p class="small">The existing 10²¹ anchor contains 5,051,392 completed inputs. Each new height uses the same four relative bands between 1× and 7× its scale.</p></section><section class="panel"><h2>Closeness frequency · per million inputs</h2><div class="legend"><span style="color:#4ce0bd">● ≥30 bits</span><span style="color:#ffc875">● ≥40 bits</span><span style="color:#ac9df5">● ≥50 bits</span></div><svg id="chart" viewBox="0 0 500 220" role="img" aria-label="Log frequency of close near misses by input magnitude"></svg><div id="analyzed" class="small"></div><p class="small">A higher rate can reflect more comparisons per input. Automatic analysis also compares matched factor complexity. Near misses do not establish that a perfect cuboid exists nearby.</p></section></div>
<section class="panel" style="margin-top:18px"><h2>Fleet · 6 GPUs and 60 physical CPU cores</h2><table><thead><tr><th>Worker</th><th>GPU load</th><th>VRAM MiB</th><th>Inputs</th><th>Share</th><th>Queue</th><th>State</th></tr></thead><tbody id="workers"></tbody></table><p class="small">CPU cores factor inputs and prepare GPU work. Shares count completed inputs; different inputs can require very different amounts of computation.</p></section><p class="note">This is sampled near-miss collection. The conventional 50–75T campaign remains paused at 65.309939486392T.</p><p id="fresh" class="small"></p><pre id="error"></pre></main>
<script>
const $=id=>document.getElementById(id),num=n=>Number(n||0).toLocaleString('en-US'),esc=s=>String(s??'—').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function count(a,b){return a.tail_counts?.[b]??a.tail_counts?.['ge_'+b]??0}
function draw(d){let anchor=d.analysis.comparison?.anchor_aggregate||{};let points=[{height_exponent:21,analysis:{...anchor,analyzed_inputs:anchor.inputs}},...d.levels];let a=points.map(l=>l.analysis),colors=['#4ce0bd','#ffc875','#ac9df5'],svg='';for(let j=0;j<=4;j++){let y=180-j*38;svg+=`<line x1="45" y1="${y}" x2="475" y2="${y}" stroke="#293b50"/><text x="3" y="${y+4}" fill="#95aac1" font-size="11">${10**j}</text>`}points.forEach((l,i)=>{svg+=`<text x="${47+i*100}" y="208" fill="#95aac1" font-size="12">10^${l.height_exponent}</text>`});[30,40,50].forEach((b,j)=>{let pts=[];a.forEach((v,i)=>{let r=count(v,b)*1e6/(v.analyzed_inputs||1);if(r>0){let x=62+i*100,y=180-38*Math.log10(r);pts.push([x,y]);svg+=`<circle cx="${x}" cy="${y}" r="4" fill="${colors[j]}"><title>≥${b} bits: ${r.toFixed(2)} per million</title></circle>`}});if(pts.length>1)svg+=`<polyline points="${pts.map(p=>p.join(',')).join(' ')}" fill="none" stroke="${colors[j]}" stroke-width="2"/>`});$('chart').innerHTML=svg}
async function tick(){try{let r=await fetch('/api/status',{cache:'no-store'});if(!r.ok)throw Error(r.status);let d=await r.json();$('phase').textContent=d.phase;$('total').textContent=num(d.complete_inputs);$('pct').textContent=d.progress_percent.toFixed(2)+'%';$('overall').style.width=d.progress_percent+'%';$('elapsed').textContent=(d.elapsed_seconds/3600).toFixed(2)+' h';$('rate').textContent=num(Math.round(d.inputs_per_second))+' inputs/s · rate still sensitive to heavy cases';$('candidate').textContent=d.candidate_halt?'HALTED · inspect':'None';$('levels').innerHTML=d.levels.map(l=>`<div class="level"><div class="line"><strong>10<sup>${l.height_exponent}</sup></strong><span>${l.progress_percent.toFixed(2)}%</span></div><div class="bar"><div class="fill" style="width:${l.progress_percent}%"></div></div><div class="line small"><span>${num(l.complete_inputs)} / ${num(l.planned_inputs)}</span><span>≥40 bits: ${num(count(l.analysis,40))} analyzed</span></div></div>`).join('');$('workers').innerHTML=d.workers.map(w=>`<tr><td>${esc(w.id)}</td><td>${esc(w.utilization)}%</td><td>${esc(w.memory_mib)}</td><td>${num(w.inputs)}</td><td>${w.share_percent.toFixed(1)}%</td><td>${w.queued}</td><td>${esc(w.state)}</td></tr>`).join('');$('analyzed').textContent=num(d.analysis.analyzed_inputs)+' inputs in the latest analysis; refreshed automatically about every five minutes.';$('fresh').textContent='Telemetry age: '+(d.at_epoch?Math.round(d.now_epoch-d.at_epoch)+' s':'waiting')+' · this page refreshes every 5 s';$('error').textContent=[d.last_error,...Object.entries(d.errors).map(([k,v])=>k+': '+JSON.stringify(v)),...d.workers.filter(w=>w.error).map(w=>w.id+': '+w.error)].filter(Boolean).join('\n');draw(d)}catch(e){$('error').textContent='Dashboard update failed: '+e.message}}tick();setInterval(tick,5000);
</script></html>'''
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  try:
   if self.path=='/api/status':body=json.dumps(snapshot(),allow_nan=False).encode();kind='application/json'
   elif self.path=='/':body=HTML.encode();kind='text/html; charset=utf-8'
   else:self.send_error(404);return
   self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(body)
  except (BrokenPipeError,ConnectionResetError):pass
 def log_message(self,*args):pass

def main():
 p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8792);p.add_argument('--once',action='store_true');a=p.parse_args()
 if a.once:
  d=snapshot();print(f"Magnitude ladder | {d['phase']} | {d['progress_percent']:.3f}% | {d['complete_inputs']:,}/{d['planned_inputs']:,} inputs")
  for l in d['levels']:print(f"10^{l['height_exponent']}: {l['complete_inputs']:>10,}/{l['planned_inputs']:,} ({l['progress_percent']:.3f}%)")
  for w in d['workers']:print(f"{w['id']:10} GPU {str(w['utilization']):>3}% | {w['inputs']:>10,} inputs | {w['share_percent']:5.1f}% share | {w['state']}")
  if d['last_error'] or d['errors']:print('ERROR',d['last_error'],d['errors'])
 else:ThreadingHTTPServer(('127.0.0.1',a.port),Handler).serve_forever()
if __name__=='__main__':main()
