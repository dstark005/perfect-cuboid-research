#!/usr/bin/env python3
"""Read-only dashboard for paired expansion of selected cuboid partner pools."""
import argparse
from datetime import datetime, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import re
import threading
import time
from urllib.parse import quote, unquote, urlsplit

BASE=Path(__file__).resolve().parents[1]
THRESHOLDS=(30,40,50,60,80)


def label(value,limit=300):
    if value is None:return ''
    if isinstance(value,(dict,list)):value=json.dumps(value,separators=(',',':'))
    return str(value)[:limit]

def number(value):
    return value if type(value) in (int,float) and math.isfinite(value) else None

def count(value,default=None):
    if value is None:return default
    if type(value) is not int or value<0:raise ValueError('Invalid nonnegative count')
    return value

def first(row,*keys):
    return next((row[k] for k in keys if k in row),None)

def timestamp(value):
    if number(value) is not None:return value
    if isinstance(value,str):
        try:return datetime.fromisoformat(value.replace('Z','+00:00')).timestamp()
        except ValueError:pass
    return None


class State:
    def __init__(self,base=BASE):
        self.base=Path(base).resolve();self.downloads={};self.lock=threading.Lock()
    def read(self):
        path=self.base/'work/status.json'
        if not path.exists():return dict(status='NOT_STARTED',levels=[])
        with path.open('rb') as f:raw=f.read((4<<20)+1)
        if len(raw)>4<<20:raise ValueError('Status exceeds4MiB; exact records belong in separate downloads')
        v=json.loads(raw)
        if not isinstance(v,dict):raise ValueError('Status root must be an object')
        return v
    def record(self,path):
        if not isinstance(path,str) or not path:return None
        p=Path(path);p=(self.base/p).resolve() if not p.is_absolute() else p.resolve()
        if not p.is_relative_to(self.base) or not p.is_file() or not (p.name.endswith('.json') or p.name.endswith('.json.gz')):return None
        if p==self.base/'work/status.json':return None
        return p
    def paired_case(self,v):
        if not isinstance(v,dict):return None
        case=label(first(v,'case_id','id'),120);p=self.record(first(v,'record_path','path'))
        if not case:case=hashlib.sha256(str(p).encode()).hexdigest()[:24]
        if p is not None:
            with self.lock:
                self.downloads[case]=p
                while len(self.downloads)>4096:self.downloads.pop(next(iter(self.downloads)))
        before=number(first(v,'baseline_bits','baseline_closeness_bits'));after=number(first(v,'refined_bits','refined_closeness_bits'))
        return dict(case_id=case,baseline_bits=before,refined_bits=after,improvement_bits=after-before if before is not None and after is not None else None,
            baseline_partners=count(v.get('baseline_partners')),refined_partners=count(first(v,'refined_partners','selected_partners')),
            baseline_cpu_seconds=number(v.get('baseline_cpu_seconds')),refined_cpu_seconds=number(first(v,'refined_cpu_seconds','cpu_seconds')),
            status=label(v.get('status')),full_partner_set=v.get('full_partner_set'),
            winner_primitive=v.get('winner_primitive'),download_url='/download/record/'+quote(case,safe='') if p else None)
    def snapshot(self):
        now=time.time();error=None
        try:raw=self.read();levels=[]
        except (OSError,ValueError,TypeError) as exc:raw=dict(status='INVALID_STATUS',levels=[]);levels=[];error=str(exc)
        try:
            for row in raw.get('levels',[]):
                done=count(first(row,'completed','completed_inputs'),0);target=count(first(row,'target_inputs','planned_inputs'),0)
                baseline=row.get('baseline_threshold_input_counts') or {};refined=first(row,'refined_threshold_input_counts','threshold_input_counts') or {}
                thresholds={}
                for k in THRESHOLDS:
                    before=count(baseline.get(str(k)));after=count(refined.get(str(k)))
                    if any(v is not None and v>done for v in (before,after)):raise ValueError('Threshold hits exceed matched completed inputs')
                    if before is not None and after is not None and after<before:raise ValueError('Refinement lost a baseline threshold hit')
                    thresholds[str(k)]=dict(baseline=before,refined=after,per_million=after*1e6/done if after is not None and done else None)
                for key in ('baseline','refined'):
                    vals=[thresholds[str(k)][key] for k in THRESHOLDS if thresholds[str(k)][key] is not None]
                    if vals!=sorted(vals,reverse=True):raise ValueError('Cumulative threshold hits are not nested')
                stats=first(row,'selected_partners_stats','partner_count_stats') or {}
                levels.append(dict(height_exponent=first(row,'height_exponent','height'),status=label(row.get('status',raw.get('status'))),
                    completed=done,target_inputs=target,progress_percent=100*done/target if target else None,
                    running=count(row.get('running'),0),pending=count(row.get('pending'),0),held=count(first(row,'held','holds'),0),
                    errors=count(row.get('errors'),0),timeouts=count(row.get('timeouts'),0),skipped=count(row.get('skipped'),0),
                    baseline_partners=count(row.get('baseline_partners'),40),partner_min=number(first(row,'selected_partners_min')) if not stats else number(first(stats,'min','minimum')),
                    partner_max=number(first(row,'selected_partners_max')) if not stats else number(first(stats,'max','maximum')),partner_mean=number(row.get('selected_partners_mean')) if not stats else number(stats.get('mean')),
                    logical_pair_opportunities=count(first(row,'logical_pair_opportunities','selected_pairs_total','pair_opportunities')),
                    target_walk_steps=count(first(row,'target_walk_steps','visited_pair_sums')),
                    targets_processed=count(row.get('targets_processed')),targets_total=count(row.get('targets_total')),
                    improved_inputs=count(first(row,'improved_inputs','records_improved')),
                    unchanged_inputs=count(row.get('unchanged_inputs')),mean_improvement_bits=number(first(row,'mean_improvement_bits','mean_bit_gain')),
                    median_improvement_bits=number(first(row,'median_improvement_bits','median_bit_gain')),
                    cpu_seconds=number(first(row,'cpu_seconds','refined_cpu_seconds')),wall_seconds=number(row.get('wall_seconds')),
                    preparation_cpu_seconds=number(row.get('preparation_cpu_seconds')),thresholds=thresholds,
                    estimated_seconds_remaining=number(row.get('estimated_seconds_remaining')),eta_assumption=label(row.get('eta_assumption')),
                    selection_scope=label(first(row,'selection_scope','comparison_scope','complete_scope')),
                    full_partner_set=row.get('full_partner_set'),component_counts=row.get('component_counts') or {},best_case=self.paired_case(first(row,'best_case','paired_best'))))
        except (TypeError,ValueError,OverflowError) as exc:levels=[];error=str(exc)
        updated=timestamp(raw.get('updated_at'));age=max(0,now-updated) if updated is not None else None
        cpu=raw.get('host_cpu_percent') or {};cpu_at=raw.get('host_cpu_observed_at');hosts=[]
        if number(cpu) is not None:cpu={raw.get('host','host'):cpu}
        if isinstance(cpu,dict):
            for host,value in cpu.items():
                if isinstance(value,dict):pct=number(first(value,'percent','utilization'));at=timestamp(value.get('observed_at'))
                else:pct=number(value);at=timestamp(cpu_at.get(host) if isinstance(cpu_at,dict) else cpu_at)
                hosts.append(dict(host=label(host,80),percent=pct,age_seconds=max(0,now-at) if at is not None else None))
        workers=[]
        for row in raw.get('workers',[]):
            done=number(row.get('targets_processed'));total=number(row.get('targets_total'))
            at=timestamp(row.get('updated_at'))
            workers.append(dict(case_id=label(first(row,'case_id','id'),120),height=number(first(row,'height','height_exponent')),
                cpu=number(row.get('cpu')),component_count=number(row.get('component_count')),selected_partners=number(row.get('selected_partners')),
                targets_processed=done,targets_total=total,target_progress_percent=100*done/total if done is not None and total else None,
                elapsed_seconds=number(row.get('elapsed_seconds')),phase=label(first(row,'phase','status') or 'STARTING'),
                progress_age_seconds=max(0,now-at) if at is not None else None))
        alerts=raw.get('alerts') or {};completed=sum(v['completed'] for v in levels);target=sum(v['target_inputs'] for v in levels)
        return dict(status='INVALID_STATUS' if error else label(first(raw,'status','job_status') or 'PENDING'),error=error or label(first(raw,'error','last_error')) or None,
            experiment_id=label(raw.get('experiment_id',self.base.name)),updated_at=raw.get('updated_at'),age_seconds=age,stale=age is not None and age>180,
            completed=completed,target_inputs=target,progress_percent=100*completed/target if target else None,levels=levels,
            improved_inputs=sum(v['improved_inputs'] for v in levels) if levels and all(v['improved_inputs'] is not None for v in levels) else None,
            logical_pair_opportunities=sum(v['logical_pair_opportunities'] for v in levels) if levels and all(v['logical_pair_opportunities'] is not None for v in levels) else None,
            target_walk_steps=sum(v['target_walk_steps'] for v in levels) if levels and all(v['target_walk_steps'] is not None for v in levels) else None,
            cpu_seconds=sum(v['cpu_seconds'] for v in levels) if levels and all(v['cpu_seconds'] is not None for v in levels) else None,
            allocated_physical_cores=count(first(raw,'allocated_physical_cores','assigned_physical_cores')),host_logical_cpus=count(raw.get('host_logical_cpus')),hosts=hosts,workers=workers,
            alerts=dict(candidate_count=count(alerts.get('candidate_count'),0),verified_count=count(alerts.get('verified_count'),0)),
            best_case=self.paired_case(raw.get('best_case')),coverage_credit=False,scope='The same odd-edge inputs, with additional selected divisors. Previous partners are retained. Complete means exact minima over the declared selected set; hidden divisors may remain.')


HTML=r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Partner expansion</title><style>
:root{color-scheme:dark;--bg:#09121e;--panel:#122031;--line:#2b4055;--text:#ecf5ff;--muted:#a0b5cc;--accent:#5ee3c0}*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at top right,#153c44,transparent 50%),var(--bg);color:var(--text);font:15px/1.5 system-ui,sans-serif}main{max-width:1440px;margin:auto;padding:28px 22px 60px}h1{font-size:30px;margin:5px 0}h2{font-size:19px;margin:0 0 12px}a{color:#98dbff}.muted,.small{color:var(--muted)}.small{font-size:12px}.eyebrow{text-transform:uppercase;letter-spacing:2px;font-size:11px;color:var(--accent)}header,.row{display:flex;justify-content:space-between;gap:18px;flex-wrap:wrap}.pill{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:5px 11px;font-size:12px}.scope{margin:20px 0;padding:14px 18px;border-left:3px solid var(--accent);background:#0f2b32;border-radius:7px}.alert{background:#3c1e29;border-color:#ff909b;white-space:pre-wrap;overflow-wrap:anywhere}.hidden{display:none!important}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:20px 0}.panel{background:var(--panel);border:1px solid var(--line);padding:20px;border-radius:14px}.stat{font-size:29px;font-weight:650;margin:8px 0;color:var(--accent)}.label{font-size:12px;color:var(--muted)}.bar{height:8px;background:#294057;border-radius:20px;overflow:hidden;margin:12px 0}.fill{height:100%;background:linear-gradient(90deg,#2fa0b1,var(--accent));width:0}.levels{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.height{font-size:24px;font-weight:650}.counts{display:flex;gap:12px;flex-wrap:wrap;font-size:12px}.warn{color:#ffcb89}.best{margin-top:16px;padding:14px;border:1px solid #355067;background:#0c1828;border-radius:9px;overflow-wrap:anywhere}.score{font-size:26px;color:var(--accent)}.tablewrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;margin-top:12px}th,td{text-align:right;padding:9px 5px;border-bottom:1px solid #293e54;white-space:nowrap}th{color:var(--muted);font-size:11px;font-weight:500}td{font-size:12px}td:first-child,th:first-child{text-align:left}.foot{margin-top:18px}.cpu{display:flex;gap:18px;flex-wrap:wrap}.cpuitem{min-width:220px;flex:1}.cpuitem .bar{height:5px}.spacer{margin:24px 0 12px}@media(max-width:1000px){.stats{grid-template-columns:repeat(2,1fr)}}@media(max-width:700px){main{padding:20px 12px}.levels{grid-template-columns:1fr}.panel{padding:15px}.stat{font-size:24px}h1{font-size:26px}}
</style></head><body><main><header><div><div class="eyebrow">Same inputs · more selected partners</div><h1>Partner expansion</h1><div class="muted">Measuring better near misses against their additional computation cost</div></div><div><span id="phase" class="pill">Waiting for status</span><div id="freshness" class="small"></div><a class="small" href="http://localhost:8793/" target="_blank" rel="noopener">Previous height pilot ↗</a></div></header>
<div class="scope" id="scope">Every original partner is retained. Additional exact divisors enlarge the selected set; full prime factorization is not implied.</div><div class="scope alert hidden" id="error"></div><div class="scope alert hidden" id="alerts"></div>
<section class="stats"><div class="panel"><div class="label">Matched inputs completed</div><div class="stat" id="completed">—</div><div class="bar"><div class="fill" id="progress"></div></div><div class="small" id="progresslabel">Waiting for the frozen input plan</div></div><div class="panel"><div class="label">Inputs with better relative closeness</div><div class="stat" id="improved">—</div><div class="small">Compared with the same input's original result.</div></div><div class="panel"><div class="label">Logical selected-pair opportunities</div><div class="stat" id="opportunities">—</div><div class="small">n(n−1)/2 for each expanded partner pool.</div></div><div class="panel"><div class="label">Actual pair-sum visits</div><div class="stat" id="visits">—</div><div class="small">Target-centric walks can revisit a pair. This is a different count.</div></div></section>
<section class="panel"><div class="row"><h2>CPU activity</h2><span class="small" id="totalcpu"></span></div><div class="cpu" id="cpu"></div><div class="small foot" id="cpubasis"></div></section>
<section class="panel foot"><h2>Active workers</h2><div class="small">Progress is for the current component stage; elapsed time covers the whole input.</div><div class="tablewrap"><table><thead><tr><th>Input</th><th>Digits</th><th>CPU core</th><th>Components / partners</th><th>Targets processed</th><th>Stage</th><th>Case elapsed</th></tr></thead><tbody id="workers"><tr><td colspan="7">No active worker progress reported</td></tr></tbody></table></div></section><h2 class="spacer">Paired results by input size</h2><section class="levels" id="levels"><div class="panel muted">The runner has not published an input census yet.</div></section>
<section class="panel foot"><h2>What this experiment establishes</h2><p class="small">Thresholds count completed inputs whose best relative residual is at most 2⁻ᵏ. Baseline and refined counts must use the same completed inputs. No physical-pair frequency is inferred from the target-centric visit count.</p><p class="small">The expanded set includes the old set, so an exact completed minimum cannot get worse. A selected-set negative result does not exclude unenumerated divisors. Primitive status of a winning record is not a separately computed primitive-only minimum.</p><p class="small">Runtime includes only the components explicitly recorded by the runner. Summed case wall time is cumulative across parallel tasks, not elapsed job time. Per-height ETA is displayed only when supplied with its assumptions. Exact candidates are independently verified before being called cuboids.</p></section></main><script>
const $=id=>document.getElementById(id);const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));const num=v=>v===null||v===undefined?'—':Number(v).toLocaleString(undefined,{maximumFractionDigits:0});const val=v=>v===null||v===undefined?'—':Number(v).toLocaleString(undefined,{maximumFractionDigits:3});function duration(v){if(v===null||v===undefined)return'—';if(v<60)return val(v)+'s';if(v<3600)return val(v/60)+'m';return val(v/3600)+'h'}
function render(d){$('phase').textContent=d.status+(d.stale?' · STALE':'');$('freshness').textContent=d.age_seconds===null?'No status timestamp':`Updated ${duration(d.age_seconds)} ago`;$('scope').textContent=d.scope;$('error').classList.toggle('hidden',!d.error);$('error').textContent=d.error||'';$('completed').textContent=num(d.completed)+' / '+num(d.target_inputs);$('progress').style.width=Math.max(0,Math.min(100,d.progress_percent||0))+'%';$('progresslabel').textContent=d.progress_percent===null?'Awaiting targets':val(d.progress_percent)+'% of matched inputs';$('improved').textContent=num(d.improved_inputs);$('opportunities').textContent=num(d.logical_pair_opportunities);$('visits').textContent=num(d.target_walk_steps);$('totalcpu').textContent='Recorded CPU time: '+duration(d.cpu_seconds);let alert=d.alerts.verified_count?'Verified cuboids: '+num(d.alerts.verified_count):d.alerts.candidate_count?'Exact candidates awaiting verification: '+num(d.alerts.candidate_count):'';$('alerts').textContent=alert;$('alerts').classList.toggle('hidden',!alert);
$('cpu').innerHTML=d.hosts.length?d.hosts.map(h=>`<div class="cpuitem"><div class="row"><span>${esc(h.host)}</span><span>${val(h.percent)}%${h.age_seconds===null?' · time unknown':h.age_seconds>180?' · stale':''}</span></div><div class="bar"><div class="fill" style="width:${Math.max(0,Math.min(100,h.percent||0))}%"></div></div></div>`).join(''):'<span class="small">No host utilization reported</span>';$('cpubasis').textContent=[d.allocated_physical_cores!==null?num(d.allocated_physical_cores)+' physical CPU workers allocated':null,d.host_logical_cpus!==null?'OS utilization uses '+num(d.host_logical_cpus)+' logical threads':null].filter(Boolean).join('; ');
$('workers').innerHTML=d.workers.length?d.workers.map(w=>`<tr><td>${esc(w.case_id)}</td><td>${num(w.height)}</td><td>${num(w.cpu)}</td><td>${num(w.component_count)} / ${num(w.selected_partners)}</td><td>${num(w.targets_processed)} / ${num(w.targets_total)}</td><td>${esc(w.phase)}${w.target_progress_percent===null?'':' · '+val(w.target_progress_percent)+'%'}${w.progress_age_seconds!==null&&w.progress_age_seconds>180?' · progress stale':''}</td><td>${duration(w.elapsed_seconds)}</td></tr>`).join(''):'<tr><td colspan="7">No active worker progress reported</td></tr>';
$('levels').innerHTML=d.levels.length?d.levels.map(l=>{const b=l.best_case;const rows=[30,40,50,60,80].map(k=>{const t=l.thresholds[k];return `<tr><td>≥${k} bits</td><td>${num(t.baseline)}</td><td>${num(t.refined)}</td><td>${val(t.per_million)}</td></tr>`}).join('');return `<article class="panel"><div class="row"><div class="height">${num(l.height_exponent)} <span class="small">input digits</span></div><span class="pill">${esc(l.status)}</span></div><div class="small">${esc(l.selection_scope||'Exact minima over the declared expanded selected set')}${l.full_partner_set===false?' · partial partner coverage':''}</div><div class="bar"><div class="fill" style="width:${Math.max(0,Math.min(100,l.progress_percent||0))}%"></div></div><div class="row"><strong>${num(l.completed)} / ${num(l.target_inputs)} complete</strong><span>${val(l.progress_percent)}%</span></div><div class="counts"><span>Running ${num(l.running)}</span><span>Pending ${num(l.pending)}</span><span class="warn">Held ${num(l.held)}</span><span class="warn">Errors ${num(l.errors)}</span><span class="warn">Timeouts ${num(l.timeouts)}</span></div><div class="small foot">Partners: baseline ${num(l.baseline_partners)} → refined ${num(l.partner_min)}${l.partner_max!==l.partner_min?'–'+num(l.partner_max):''} · mean ${val(l.partner_mean)}<br>Completed component counts: ${Object.entries(l.component_counts).length?Object.entries(l.component_counts).map(([r,n])=>'r'+esc(r)+': '+num(n)).join(' · '):'not yet measured'}<br>Improved ${num(l.improved_inputs)} · unchanged ${num(l.unchanged_inputs)} · mean gain ${val(l.mean_improvement_bits)} bits · median ${val(l.median_improvement_bits)}<br>Logical pairs ${num(l.logical_pair_opportunities)} · actual visits ${num(l.target_walk_steps)}<br>Targets ${num(l.targets_processed)} / ${num(l.targets_total)}<br>CPU ${duration(l.cpu_seconds)} · summed case wall ${duration(l.wall_seconds)}<br>Height ETA: ${l.estimated_seconds_remaining===null?'not estimated':duration(l.estimated_seconds_remaining)}${l.eta_assumption?' · '+esc(l.eta_assumption):''}</div><div class="tablewrap"><table><thead><tr><th>Input threshold</th><th>Baseline</th><th>Refined</th><th>Refined / million</th></tr></thead><tbody>${rows}</tbody></table></div><div class="best">${b?`<div class="label">Same-input comparison · ${esc(b.case_id)}</div><div class="score">${val(b.baseline_bits)} → ${val(b.refined_bits)} <span class="small">bits</span></div><div class="small">Gain ${val(b.improvement_bits)} bits · partners ${num(b.baseline_partners)} → ${num(b.refined_partners)}${b.baseline_partners&&b.refined_partners?' ('+val(b.refined_partners/b.baseline_partners)+'×)':''}<br>Recorded case CPU: baseline ${duration(b.baseline_cpu_seconds)} · refined ${duration(b.refined_cpu_seconds)}${b.winner_primitive===true?'<br>Winning physical edges are primitive':b.winner_primitive===false?'<br>Winning physical edges have a common factor':''}</div>${b.download_url?`<a href="${esc(b.download_url)}">Download exact expanded record ↓</a>`:'<span class="small">Exact record awaiting local copy</span>'}`:'<span class="small">A completed paired case will appear here.</span>'}</div></article>`}).join(''):'<div class="panel muted">Waiting for a runner census. Missing measurements are not zeros.</div>'}
async function tick(){try{const r=await fetch('/api/status',{cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);render(await r.json())}catch(e){$('error').classList.remove('hidden');$('error').textContent=e.message;$('phase').textContent='CONNECTION ERROR'}setTimeout(tick,3000)}tick();
</script></body></html>'''


def handler(state):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def send_headers(self,code,kind,size,name=None):
            self.send_response(code);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(size));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
            if name:self.send_header('Content-Disposition','attachment; filename="'+name+'"')
            self.end_headers()
        def do_HEAD(self):self.do_GET()
        def do_GET(self):
            path=urlsplit(self.path).path
            if path=='/favicon.ico':self.send_headers(204,'image/x-icon',0);return
            if path in ('/','/api/status'):
                body=HTML.encode() if path=='/' else json.dumps(state.snapshot(),allow_nan=False,separators=(',',':')).encode()
                self.send_headers(200,'text/html; charset=utf-8' if path=='/' else 'application/json',len(body))
                if self.command!='HEAD':self.wfile.write(body)
                return
            if path.startswith('/download/record/'):
                key=unquote(path[len('/download/record/'):]);state.snapshot()
                with state.lock:p=state.downloads.get(key)
                if p is not None and state.record(str(p)) is not None:
                    name=re.sub(r'[^A-Za-z0-9_.-]','_',key)[:100]+('.json.gz' if p.name.endswith('.gz') else '.json')
                    with p.open('rb') as f:
                        self.send_headers(200,'application/gzip' if p.name.endswith('.gz') else 'application/json',p.stat().st_size,name)
                        if self.command=='HEAD':return
                        try:
                            while chunk:=f.read(65536):self.wfile.write(chunk)
                        except (BrokenPipeError,ConnectionResetError):pass
                    return
            body=b'Not found';self.send_headers(404,'text/plain',len(body))
            if self.command!='HEAD':self.wfile.write(body)
    return Handler


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--base',type=Path,default=BASE);p.add_argument('--port',type=int,default=8794);p.add_argument('--once',action='store_true');args=p.parse_args();state=State(args.base)
    if args.once:
        v=state.snapshot();print(f"Partner expansion | {v['status']} | {v['completed']:,}/{v['target_inputs']:,} matched inputs")
        for l in v['levels']:print(f"{l['height_exponent']} digits | {l['completed']}/{l['target_inputs']} | improved {l['improved_inputs']} | partners {l['partner_min']}–{l['partner_max']} | held {l['held']} errors {l['errors']}")
        return
    server=ThreadingHTTPServer(('127.0.0.1',args.port),handler(state));print(f'Partner expansion dashboard http://localhost:{args.port}/',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()


if __name__=='__main__':main()
