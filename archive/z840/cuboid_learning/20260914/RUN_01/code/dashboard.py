#!/usr/bin/env python3
"""Read-only exact-search dashboard; no campaign control or arbitrary files.

Run with --directory PATH. Only the selected STATUS.json and CONFIG.json
basenames are exposed, through /api/status and /api/config. All old search
directories, services, counters and dashboards are left untouched.
"""

import argparse
import json
import os
from pathlib import Path
import stat
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Perfect cuboid · exact lift data</title>
<style>
:root{color-scheme:light;--bg:#f5f6f7;--panel:#fff;--text:#202124;--muted:#60656d;--line:#dce0e4;--blue:#245b89;--red:#9e2222;--green:#176538;--amber:#855700}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 system-ui,-apple-system,sans-serif}main{max-width:1200px;margin:auto;padding:28px 24px}h1{font-size:clamp(1.6rem,3vw,2.2rem);line-height:1.2;margin:0}h2{font-size:1.08rem;margin:0 0 14px}.bar{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap}.muted{color:var(--muted)}.small{font-size:.83rem}.tag{display:inline-block;border:1px solid #bfc8d0;border-radius:5px;padding:5px 9px;font-size:.79rem;font-weight:650;background:#f0f3f5}.tag.good{color:var(--green);border-color:#a6c4b2;background:#f0f7f2}.tag.bad{color:var(--red);border-color:#dba9a9;background:#fff4f4}.tag.warn{color:var(--amber);border-color:#d8c49b;background:#fffbf2}.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:19px;margin:18px 0}.scope{border-left:4px solid #778391}.scope p{margin:8px 0}.countergrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(235px,1fr));gap:14px;margin:18px 0}.counter{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:16px}.counterlabel{font-size:.85rem;color:var(--muted)}.countervalue{font-size:clamp(1.3rem,2.2vw,1.8rem);font-weight:650;line-height:1.3;margin:7px 0;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}.timing{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:15px}.timing strong{display:block;margin-top:4px;font-variant-numeric:tabular-nums}.hitline{font-size:1.2rem;font-weight:650;margin:4px 0 12px}.hitline.verified{color:var(--green)}.hitline.pending{color:var(--amber)}.notice{display:none;border:1px solid #d8c49b;border-radius:6px;padding:12px 15px;margin:16px 0;background:#fffbf2}.notice.error{display:block;border-color:#dba9a9;background:#fff4f4;color:var(--red)}.notice.verified{display:block;border-color:#87b497;background:#eff8f1;color:var(--green)}.stale{color:var(--amber);font-weight:600}.tablewrap{overflow:auto}table{border-collapse:collapse;width:100%;font-size:.86rem}th,td{padding:10px 9px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}th{font-weight:550;color:var(--muted)}.count{white-space:nowrap;font-variant-numeric:tabular-nums}button{border:1px solid #b4bcc5;border-radius:5px;background:#fff;color:var(--text);padding:8px 11px;cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f6f7f8;border:1px solid #e3e6e9;border-radius:5px;padding:12px;font: .79rem/1.5 ui-monospace,SFMono-Regular,Consolas,monospace;max-height:450px;overflow:auto}details{margin:12px 0}summary{cursor:pointer;color:var(--blue)}a{color:var(--blue)}ul{padding-left:23px}footer{padding:15px 0;color:var(--muted);font-size:.78rem}@media(max-width:640px){main{padding:20px 13px}.timing{grid-template-columns:1fr}.panel{padding:15px}}
</style></head><body><main>
<div class="bar"><h1>Exact-lift learning data</h1><span id="state" class="tag">CONNECTING</span></div>
<p class="muted">A bounded, checkpointed dataset collection. Data blocks and intermediate lifts are not perfect cuboids or newly excluded odd-edge intervals.</p>
<div class="bar"><span id="heartbeat" class="small muted">Waiting for a status receipt…</span><button id="sound" type="button">Enable verified-hit sound</button></div>
<div id="connection" class="notice" role="status"></div><div id="stateNotice" class="notice" role="alert"></div>
<section class="panel scope"><h2>What is being collected</h2><p id="scopeType" class="small muted">Coverage type not yet supplied.</p><p id="scopeDefinition">Waiting for the authoritative scope.</p><p id="novelty" class="small muted"></p><p class="small"><strong>Do not interpret candidate or task counts as an odd-edge interval or a speedup.</strong> Such comparisons are displayed only with explicit supporting proof data. The hard deadline is not a promise that the declared domain will finish.</p><details><summary>What remains outside this run</summary><div id="omitted" class="small muted">Not yet supplied.</div></details></section>
<section class="panel"><div id="hitline" class="hitline">No hit yet</div><div id="findings" class="small muted">No findings received.</div><p class="small muted">Dataset records, Euler bricks, and nonclassical first lifts are NOT cuboid discoveries. VERIFIED_CUBOID means the controller supplies an exact integer certificate for all four original square identities. AUDIT_REQUIRED is not a verified perfect cuboid. Inspect the retained certificate before accepting any discovery.</p></section>
<div id="counters" class="countergrid"></div>
<section class="panel"><h2>Time and checkpoint status</h2><div class="timing">
<div><span class="small muted">Started (UTC)</span><strong id="started">—</strong></div><div><span class="small muted">Hard stop (UTC)</span><strong id="deadline">—</strong></div>
<div><span class="small muted">Elapsed</span><strong id="elapsed">—</strong></div><div><span class="small muted">Time until hard stop</span><strong id="remaining">—</strong></div></div>
<p id="message" class="small muted"></p><p class="small muted">Completion ETA is not inferred from throughput when task costs vary. Only completed checkpoint receipts count; running work is not silently credited.</p></section>
<section class="panel"><h2>Workers</h2><div class="tablewrap"><table><thead><tr><th>Worker</th><th>CPU</th><th>State</th><th>Current task</th><th>Completed</th><th>Receipt age</th></tr></thead><tbody id="workers"></tbody></table></div></section>
<section class="panel"><h2>Completed task IDs</h2><div id="completedTasks" class="small muted">No completed task IDs supplied.</div><p class="small muted">IDs are read from explicit controller receipts, not inferred from a progress count.</p></section>
<section class="panel"><h2>Errors</h2><div id="errors" class="small muted">No error receipt received.</div></section>
<section class="panel"><h2>Configuration and reproducibility</h2><details><summary>Public campaign configuration</summary><pre id="config">Loading…</pre></details><details><summary>Pinned source hashes</summary><pre id="hashes">Waiting…</pre></details><div class="small"><a href="/api/status">Authoritative status JSON</a> · <a href="/api/config">Public configuration JSON</a></div></section>
<footer>Read-only dashboard · no job controls · no external browser assets · refreshes every 3 seconds · integer counters use exact BigInt formatting.</footer>
</main><script>
'use strict';
const el=id=>document.getElementById(id);
let lastStatus=null, networkError='', audio=null, soundEnabled=false;
const sounded=new Set();
function asBig(value){if(typeof value==='number'&&!Number.isSafeInteger(value))return null;const text=String(value??'');return /^\d+$/.test(text)?BigInt(text):null;}
function exact(value){const n=asBig(value);return n===null?'Invalid exact counter':n.toLocaleString('en-US');}
function duration(value){const n=Number(value);if(!Number.isFinite(n)||n<0)return '—';const s=Math.floor(n);return `${Math.floor(s/3600)}h ${String(Math.floor(s/60)%60).padStart(2,'0')}m ${String(s%60).padStart(2,'0')}s`;}
function utc(value){if(typeof value!=='string')return NaN;return Date.parse(value.includes(' UTC')?value.replace(' UTC','Z').replace(' ','T'):value);}
function stamp(value){const n=utc(value);return Number.isFinite(n)?new Date(n).toISOString().replace('T',' ').replace(/\.\d{3}Z$/,' UTC'):String(value??'Not supplied');}
function age(value){const n=utc(value);return Number.isFinite(n)?duration(Math.max(0,(Date.now()-n)/1000)):'Unknown';}
function certifiedCounter(counter){const text=[counter.key,counter.label,counter.unit].join(' ');if(!/odd[\s_-]*edge|speedup|faster|speed[\s_-]*ratio/i.test(text))return true;return Boolean(counter.proof&&counter.proof.reference&&counter.proof.domain);}
function showJson(parent,value){const pre=document.createElement('pre');pre.textContent=typeof value==='string'?value:JSON.stringify(value,null,2);parent.appendChild(pre);}
function cell(row,text,kind=''){const td=document.createElement('td');td.textContent=text;td.className=kind;row.appendChild(td);}
function verifiedFindings(status){return (Array.isArray(status?.findings)?status.findings:[]).filter(f=>f&&f.type==='VERIFIED_CUBOID');}
function verifiedSound(){if(!soundEnabled||!audio||!lastStatus)return;for(const finding of verifiedFindings(lastStatus)){const key=String(finding.id??JSON.stringify(finding));if(sounded.has(key))continue;sounded.add(key);const tone=audio.createOscillator(),gain=audio.createGain();tone.connect(gain);gain.connect(audio.destination);tone.frequency.value=880;gain.gain.setValueAtTime(.075,audio.currentTime);gain.gain.exponentialRampToValueAtTime(.001,audio.currentTime+1.2);tone.start();tone.stop(audio.currentTime+1.2);}}
el('sound').addEventListener('click',async()=>{try{audio=audio||new(window.AudioContext||window.webkitAudioContext)();await audio.resume();soundEnabled=!soundEnabled;el('sound').textContent=soundEnabled?'Verified-hit sound enabled':'Enable verified-hit sound';verifiedSound();}catch(_){el('sound').textContent='Audio unavailable';}});
function tick(){const c=el('connection');c.className=networkError?'notice error':'notice';c.style.display=networkError?'block':'none';c.textContent=networkError;if(!lastStatus)return;const value=utc(lastStatus.last_update_utc);const seconds=Number.isFinite(value)?Math.max(0,(Date.now()-value)/1000):NaN;const running=lastStatus.state==='RUNNING';const active=running||lastStatus.state==='QUEUED';el('heartbeat').className=active&&seconds>60?'small stale':'small muted';el('heartbeat').textContent=(active?'Heartbeat':'Latest receipt')+': '+age(lastStatus.last_update_utc)+' ago'+(active&&seconds>60?' · STALE — progress is not confirmed':'');let elapsed=Number(lastStatus.elapsed_seconds);if(running&&Number.isFinite(seconds))elapsed+=seconds;el('elapsed').textContent=duration(elapsed);const deadline=utc(lastStatus.deadline_utc);el('remaining').textContent=Number.isFinite(deadline)?(deadline>Date.now()?duration((deadline-Date.now())/1000):'Deadline reached'):'No authoritative deadline supplied';}
function render(status){lastStatus=status;const state=String(status.state??'UNKNOWN');el('state').textContent=state;el('state').className='tag'+((state==='COMPLETE_SPECIFIED_DOMAIN'||state==='COMPLETE_DATASET')?' good':state==='FAILED'?' bad':/INCOMPLETE|AUDIT|PAUSED|CANDIDATE|QUEUED/.test(state)?' warn':'');el('started').textContent=stamp(status.start_utc);el('deadline').textContent=stamp(status.deadline_utc);el('message').textContent=String(status.message??'');el('hashes').textContent=JSON.stringify(status.source_hashes??{},null,2);
const scope=status.scope&&typeof status.scope==='object'?status.scope:{};el('scopeType').textContent='Coverage type: '+String(scope.coverage_type??'Not supplied');el('scopeDefinition').textContent=String(scope.definition??'No coverage definition supplied — do not infer one from the counters.');el('novelty').textContent=String(scope.novelty_note??'No novelty claim supplied.');const omitted=el('omitted');omitted.replaceChildren();if(Array.isArray(scope.omitted)){const list=document.createElement('ul');for(const item of scope.omitted){const li=document.createElement('li');li.textContent=String(item);list.appendChild(li);}omitted.appendChild(list);}else omitted.textContent=String(scope.omitted??'Omissions not supplied.');
const findings=Array.isArray(status.findings)?status.findings:[];const verified=verifiedFindings(status),pending=findings.filter(f=>f&&f.type==='AUDIT_REQUIRED');const hit=el('hitline');hit.textContent=verified.length?'Verified perfect cuboid reported':pending.length?'No verified hit yet — exact audit required':'No hit yet';hit.className='hitline'+(verified.length?' verified':pending.length?' pending':'');const fs=el('findings');fs.replaceChildren();if(!findings.length)fs.textContent='No findings reported in this receipt.';else for(const f of findings)showJson(fs,f);
const notice=el('stateNotice');notice.style.display='none';notice.className='notice';if(state==='FAILED'){notice.textContent='FAILED: this run reports a failure. Completed receipts are retained, but unfinished tasks do not establish coverage. See errors below.';notice.className='notice error';notice.style.display='block';}else if(verified.length){notice.textContent='The controller reports an exactly verified cuboid. Inspect and independently reproduce its retained integer certificate.';notice.className='notice verified';notice.style.display='block';}else if(pending.length||/AUDIT_REQUIRED|CANDIDATE/.test(state)){notice.textContent='A candidate needs exact independent audit. This is NOT a verified perfect cuboid.';notice.style.display='block';}else if(state==='QUEUED'){notice.textContent='QUEUED: no data workers are running. Waiting for the original search deadline and for its service to be inactive.';notice.style.display='block';}else if(/INCOMPLETE|PAUSED/.test(state)){notice.textContent='This domain is not fully complete. Only accepted completed checkpoints count.';notice.style.display='block';}
const counters=el('counters');counters.replaceChildren();for(const counter of Array.isArray(status.counters)?status.counters:[]){const card=document.createElement('section');card.className='counter';const label=document.createElement('div');label.className='counterlabel';label.textContent=String(counter.label??counter.key??'Counter');card.appendChild(label);const value=document.createElement('div');value.className='countervalue';value.textContent=certifiedCounter(counter)?exact(counter.completed):'Claim withheld';card.appendChild(value);const sub=document.createElement('div');sub.className='small muted';sub.textContent=certifiedCounter(counter)?(counter.total===null||counter.total===undefined?'No preset total':'of '+exact(counter.total))+' · '+String(counter.unit??''):'Odd-edge or speed comparison needs explicit proof reference and domain.';card.appendChild(sub);if(counter.proof&&certifiedCounter(counter)){const proof=document.createElement('div');proof.className='small muted';proof.textContent='Proof: '+String(counter.proof.reference);card.appendChild(proof);}counters.appendChild(card);}
const workers=el('workers');workers.replaceChildren();for(const worker of Array.isArray(status.workers)?status.workers:[]){const row=document.createElement('tr');cell(row,String(worker.id??'—'));cell(row,Array.isArray(worker.cpu)?worker.cpu.join(', '):String(worker.cpu??'—'));cell(row,String(worker.state??'—'));let taskText=String(worker.task??'—');if(worker.phase)taskText+=' · '+String(worker.phase);if(worker.partial_counters?.quadratics_evaluated!==undefined)taskText+=' · '+exact(worker.partial_counters.quadratics_evaluated)+' partial quadratics (not credited)';cell(row,taskText);cell(row,exact(worker.completed),'count');cell(row,age(worker.last_update_utc));workers.appendChild(row);}if(!workers.children.length){const row=document.createElement('tr');const td=document.createElement('td');td.colSpan=6;td.textContent='No worker receipts supplied.';row.appendChild(td);workers.appendChild(row);}
const completed=el('completedTasks');completed.replaceChildren();const taskData=Array.isArray(status.completed_tasks)?status.completed_tasks:Array.isArray(status.completed_task_ids)?status.completed_task_ids:[];if(!taskData.length)completed.textContent='No completed task IDs supplied.';else{const pre=document.createElement('pre');pre.textContent=taskData.map(task=>typeof task==='string'?task:[task.id,task.state,task.completed_utc].filter(v=>v!==undefined).join(' · ')).join('\n');completed.appendChild(pre);}
const errors=el('errors');errors.replaceChildren();const list=Array.isArray(status.errors)?status.errors:[];if(!list.length)errors.textContent=state==='FAILED'?'FAILED state received, but no error details supplied.':'No errors reported in this receipt.';else for(const error of list)showJson(errors,error);tick();verifiedSound();}
async function fetchStatus(){try{const response=await fetch('/api/status',{cache:'no-store'});if(!response.ok)throw Error('status HTTP '+response.status);const value=await response.json();if(!value||typeof value!=='object'||Array.isArray(value))throw Error('invalid status object');networkError='';render(value);}catch(error){networkError='Status unavailable ('+String(error.message)+'). Last receipt retained; no progress is inferred.';tick();}}
async function fetchConfig(){try{const response=await fetch('/api/config',{cache:'no-store'});if(!response.ok)throw Error('configuration HTTP '+response.status);el('config').textContent=JSON.stringify(await response.json(),null,2);}catch(error){el('config').textContent='Public configuration unavailable: '+String(error.message);}}
fetchStatus();fetchConfig();setInterval(fetchStatus,3000);setInterval(tick,1000);setInterval(fetchConfig,60000);
</script></body></html>'''


def safe_basename(name):
    if not isinstance(name,str) or not name or name in (".","..") or Path(name).name!=name or "\\" in name:
        raise ValueError("Public files must be single basenames in the configured directory")
    return name


class PublicFiles:
    def __init__(self,directory,status_file="STATUS.json",config_file="CONFIG.json",max_bytes=8<<20):
        self.directory=Path(directory).resolve(strict=True)
        if not self.directory.is_dir():raise ValueError("Configured path is not a directory")
        self.names={"/api/status":safe_basename(status_file),"/api/config":safe_basename(config_file)}
        if type(max_bytes) is not int or not 1<=max_bytes<=64<<20:raise ValueError("JSON size limit must be 1..64MiB")
        self.max_bytes=max_bytes
        self.fd=os.open(self.directory,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)

    def read(self,endpoint):
        fd=os.open(self.names[endpoint],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=self.fd)
        with os.fdopen(fd,"rb") as inp:
            metadata=os.fstat(inp.fileno())
            if not stat.S_ISREG(metadata.st_mode) or metadata.st_size>self.max_bytes:
                raise ValueError("Public receipt is not a bounded regular file")
            raw=inp.read(self.max_bytes+1)
        if len(raw)>self.max_bytes:raise ValueError("Public receipt too large")
        value=json.loads(raw)
        if not isinstance(value,dict):raise ValueError("Public receipt must be an object")
        return json.dumps(value,ensure_ascii=False,allow_nan=False).encode("utf-8")

    def close(self):
        if self.fd is not None:os.close(self.fd);self.fd=None


class ReadOnlyServer(ThreadingHTTPServer):
    daemon_threads=True

    def __init__(self,address,public_files):
        self.public_files=public_files
        super().__init__(address,Handler)

    def server_close(self):
        try:super().server_close()
        finally:self.public_files.close()


class Handler(BaseHTTPRequestHandler):
    server_version="CuboidExactReadOnlyDashboard/1"

    def _send(self,status,body,content_type="application/json; charset=utf-8",head=False):
        self.send_response(status)
        for key,value in {"Content-Type":content_type,"Content-Length":str(len(body)),
                "Cache-Control":"no-store","X-Content-Type-Options":"nosniff",
                "Referrer-Policy":"no-referrer",
                "Content-Security-Policy":"default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'"}.items():
            self.send_header(key,value)
        if status==405:self.send_header("Allow","GET, HEAD")
        self.end_headers()
        if not head:self.wfile.write(body)

    def _get(self,head=False):
        path=urlsplit(self.path).path
        if path=="/":self._send(200,PAGE.encode("utf-8"),"text/html; charset=utf-8",head)
        elif path in self.server.public_files.names:
            try:body=self.server.public_files.read(path)
            except (OSError,ValueError,UnicodeError):self._send(503,b'{"error":"PUBLIC_RECEIPT_UNAVAILABLE"}',head=head)
            else:self._send(200,body,head=head)
        else:self._send(404,b'{"error":"NOT_FOUND"}',head=head)

    def do_GET(self):self._get()
    def do_HEAD(self):self._get(head=True)
    def _readonly(self):self._send(405,b'{"error":"READ_ONLY_NO_CONTROL_ENDPOINTS"}')
    do_POST=do_PUT=do_PATCH=do_DELETE=do_OPTIONS=_readonly


def make_server(directory,host="0.0.0.0",port=8801,status_file="STATUS.json",config_file="CONFIG.json",max_bytes=8<<20):
    public=PublicFiles(directory,status_file,config_file,max_bytes)
    try:return ReadOnlyServer((host,port),public)
    except BaseException:public.close();raise


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory",type=Path,required=True)
    parser.add_argument("--host",default="0.0.0.0")
    parser.add_argument("--port",type=int,default=8801)
    parser.add_argument("--status-file",default="STATUS.json")
    parser.add_argument("--config-file",default="CONFIG.json")
    parser.add_argument("--max-json-bytes",type=int,default=8<<20)
    args=parser.parse_args()
    if not 1<=args.port<=65535:parser.error("port must lie in 1..65535")
    with make_server(args.directory,args.host,args.port,args.status_file,args.config_file,args.max_json_bytes) as server:
        print(f"Read-only exact-search dashboard on {args.host}:{args.port}",flush=True)
        try:server.serve_forever(poll_interval=.5)
        except KeyboardInterrupt:pass


if __name__=="__main__":main()
