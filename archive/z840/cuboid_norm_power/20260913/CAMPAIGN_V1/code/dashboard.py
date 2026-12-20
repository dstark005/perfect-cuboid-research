#!/usr/bin/env python3
"""Read-only, self-contained status dashboard for a norm-power campaign.

Only /, /api/status and /api/config are exposed. No control endpoints,
directory listing, arbitrary files, uploads, or external browser assets.
Status/config filenames must be basenames in the explicitly chosen
directory. File opens reject symlinks and nonregular files.
"""

import argparse
import json
import os
from pathlib import Path
import stat
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Perfect cuboid · exact family search</title>
<style>
:root{color-scheme:dark;--bg:#0c1220;--panel:#141e30;--line:#283650;--text:#e7edf7;--muted:#a8b6cb;--accent:#7acbff;--green:#79d9a8;--amber:#ffd080;--red:#ff9999;--purple:#dfa6ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 system-ui,sans-serif}main{max-width:1300px;margin:auto;padding:30px 24px}h1{font-size:clamp(1.5rem,3vw,2.3rem);line-height:1.2;margin:8px 0 12px}h2{font-size:1.12rem;margin:0 0 14px}.eyebrow{color:var(--accent);font-weight:650;font-size:.8rem;letter-spacing:.13em;text-transform:uppercase}.muted{color:var(--muted)}.warning{border-left:4px solid var(--amber);padding:12px 16px;background:#262332;border-radius:5px;margin:20px 0}.warning strong{color:var(--amber)}.bar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}.badge{display:inline-block;background:#223956;color:var(--accent);border:1px solid #375a83;border-radius:30px;font-size:.83rem;font-weight:700;padding:6px 12px}.badge.complete{background:#173b30;color:var(--green);border-color:#2b7057}.badge.warn{background:#463526;color:var(--amber);border-color:#7e5c30}.badge.fail{background:#442c32;color:var(--red);border-color:#82454c}.badge.candidate{background:#382a4c;color:var(--purple);border:2px solid var(--purple)}.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:22px 0}.card,.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}.label{color:var(--muted);font-size:.83rem}.number{font-size:clamp(1.25rem,2.3vw,2rem);font-weight:700;letter-spacing:-.02em;overflow-wrap:anywhere;margin:6px 0}.denominator{font-size:.85rem;color:var(--muted);overflow-wrap:anywhere}.progress{height:7px;background:#27344c;border-radius:10px;overflow:hidden;margin:14px 0 4px}.progress>div{height:100%;background:var(--accent);width:0}.panel{margin:18px 0}.tablewrap{overflow:auto}table{border-collapse:collapse;width:100%;font-size:.87rem}th,td{padding:11px 10px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--muted);font-weight:550}td.count{font-variant-numeric:tabular-nums;white-space:nowrap}code,pre{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.8rem}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#0d1626;border-radius:8px;padding:14px;max-height:500px;overflow:auto}a{color:var(--accent)}details{margin:14px 0}summary{cursor:pointer;color:var(--accent)}button{background:#223956;color:var(--text);border:1px solid #426088;border-radius:7px;padding:8px 12px;cursor:pointer}.notice{font-size:.9rem;margin-top:10px}.metrics{display:flex;gap:24px;flex-wrap:wrap;font-size:.9rem}.alert{display:none;border-radius:10px;padding:16px;margin:18px 0;border:1px solid var(--amber);background:#30291c}.alert.candidate{border:2px solid var(--purple);background:#30203c}.alert.fail{border-color:var(--red);background:#34212a}.stale{color:var(--amber)}footer{font-size:.78rem;color:var(--muted);padding:20px 0}.empty{color:var(--muted);padding:12px 0}@media(max-width:720px){main{padding:22px 14px}.cards{grid-template-columns:1fr}.number{font-size:1.8rem}.metrics{gap:12px}}
</style></head><body><main>
<div class="eyebrow">Theorem-guided · exact arithmetic · Z840 CPU</div>
<div class="bar"><h1>Perfect-cuboid family search</h1><span id="state" class="badge">CONNECTING</span></div>
<p class="muted">Searching for complete polynomial identities with a pure quadratic-norm or linear-power defect.</p>
<div class="warning"><strong>This is an identity-search domain, not an odd-edge frontier.</strong>
Pair checks and templates are not numbers of odd edges resolved. A nonzero family discovery is not a perfect cuboid. No odd-edge speedup or unrestricted coverage is claimed here.</div>
<div class="bar"><span id="heartbeat" class="muted">Waiting for the first status receipt…</span><button id="sound" type="button">Enable audible discovery alerts</button></div>
<div id="connection" class="notice muted"></div><div id="alert" class="alert" role="alert"></div>
<div class="cards">
<section class="card"><div class="label">Completed exact pair checks</div><div id="pairs" class="number">—</div><div id="pairsTotal" class="denominator">of — in this declared domain</div><div class="progress"><div id="pairProgress"></div></div></section>
<section class="card"><div class="label">Completed target/degree templates</div><div id="templates" class="number">—</div><div id="templatesTotal" class="denominator">of —</div><div class="progress"><div id="templateProgress"></div></div></section>
<section class="card"><div class="label">Completed anchor groups</div><div id="anchors" class="number">—</div><div id="anchorsTotal" class="denominator">of —</div><div class="progress"><div id="anchorProgress"></div></div></section>
</div>
<section class="panel"><h2>Campaign receipt</h2><div class="metrics">
<span>Elapsed: <strong id="elapsed">—</strong></span><span>Wall limit: <strong id="wall">—</strong></span>
<span>Workers: <strong id="workersCount">—</strong></span><span>Modular collisions: <strong id="collisions">—</strong></span>
<span>Collisions exactly verified: <strong id="verified">—</strong></span></div>
<p id="message" class="muted"></p><div id="start" class="label"></div></section>
<section class="panel"><h2>CPU worker progress</h2><div class="tablewrap"><table>
<thead><tr><th>Anchor</th><th>E</th><th>CPU assignment</th><th>Templates completed</th><th>Pair checks completed</th><th>State</th></tr></thead>
<tbody id="workerRows"></tbody></table></div><p class="muted label">Completed counts come from controller receipts. A running or interrupted batch is not credited as a completed template.</p></section>
<section class="panel"><h2>Findings and exactness</h2><div id="findings" class="empty">No findings received.</div>
<p class="muted label">A family discovery requires full polynomial equality at the same three partner labels. A cuboid candidate must additionally provide primitive positive integer edges and all four original square identities. A negative completed campaign excludes only its listed identity templates; isolated zeros of other families remain outside its coverage.</p></section>
<section class="panel"><h2>Declared domain and reproducibility</h2>
<p class="muted">The public configuration below is the coverage specification. It is not a bound on every smaller cuboid or on an odd-edge interval.</p>
<details><summary>Show public campaign configuration</summary><pre id="config">Loading configuration…</pre></details>
<details><summary>Show pinned source hashes</summary><pre id="hashes">Waiting for source hashes…</pre></details>
<div class="label"><a href="/api/status">Exact status JSON</a> · <a href="/api/config">Public configuration JSON</a></div></section>
<footer>Read-only dashboard · no workload controls · refreshes every 3 seconds · large integer counters are displayed exactly, without floating-point conversion.</footer>
</main><script>
'use strict';
const el=id=>document.getElementById(id);
let lastStatus=null, lastState=null, audioContext=null, soundEnabled=false, networkError='';
function asBig(value){if(typeof value==='number'&&!Number.isSafeInteger(value))return null;const text=String(value??'');return /^\d+$/.test(text)?BigInt(text):null;}
function exact(value){const n=asBig(value);return n===null?'—':n.toLocaleString('en-US');}
function percent(done,total){const d=asBig(done),t=asBig(total);if(d===null||t===null||t===0n)return 0;return Number((d>t?t:d)*10000n/t)/100;}
function duration(value){const n=Number(value);if(!Number.isFinite(n)||n<0)return '—';const s=Math.floor(n);return `${Math.floor(s/3600)}h ${String(Math.floor(s/60)%60).padStart(2,'0')}m ${String(s%60).padStart(2,'0')}s`;}
function utc(value){if(typeof value!=='string')return NaN;return Date.parse(value.includes(' UTC')?value.replace(' UTC','Z').replace(' ','T'):value);}
function heartbeat(){if(!lastStatus)return;const stamp=utc(lastStatus.last_update_utc);const age=Number.isFinite(stamp)?Math.max(0,(Date.now()-stamp)/1000):NaN;const running=lastStatus.state==='RUNNING';el('heartbeat').className=running&&age>60?'stale':'muted';el('heartbeat').textContent=Number.isFinite(age)?`${running?'Heartbeat':'Latest receipt'}: ${duration(age)} ago${running&&age>60?' · STALE: check the controller before assuming progress':''}`:'Heartbeat timestamp unavailable';el('connection').textContent=networkError;}
function cell(row,text,kind=''){const td=document.createElement('td');td.textContent=text;td.className=kind;row.appendChild(td);}
function tone(state){if(!soundEnabled||!audioContext)return;const oscillator=audioContext.createOscillator(),gain=audioContext.createGain();oscillator.connect(gain);gain.connect(audioContext.destination);oscillator.frequency.value=state==='CANDIDATE'?1046:659;gain.gain.setValueAtTime(.08,audioContext.currentTime);gain.gain.exponentialRampToValueAtTime(.001,audioContext.currentTime+.8);oscillator.start();oscillator.stop(audioContext.currentTime+.8);}
el('sound').addEventListener('click',async()=>{try{audioContext=audioContext||new(window.AudioContext||window.webkitAudioContext)();await audioContext.resume();soundEnabled=!soundEnabled;el('sound').textContent=soundEnabled?'Discovery sound enabled':'Enable audible discovery alerts';if(soundEnabled)tone('FAMILY_DISCOVERY');}catch(_){el('sound').textContent='Audio unavailable in this browser';}});
function render(status){lastStatus=status;const state=String(status.state??'UNKNOWN');el('state').textContent=state;el('state').className='badge'+(state==='COMPLETE_SPECIFIED_DOMAIN'?' complete':state==='FAILED'?' fail':state==='CANDIDATE'?' candidate':['FAMILY_DISCOVERY','INCOMPLETE_WALL_LIMIT'].includes(state)?' warn':'');
const alert=el('alert');alert.style.display='none';alert.className='alert';if(state==='CANDIDATE'){alert.textContent='PERFECT-CUBOID CANDIDATE REPORTED. Inspect the independent integer certificate. This alert is distinct from a nonzero family discovery.';alert.className='alert candidate';alert.style.display='block';}else if(state==='FAMILY_DISCOVERY'){alert.textContent='A PURE NORM-POWER FAMILY IDENTITY WAS FOUND. This is an intermediate mathematical discovery, not a perfect cuboid. The campaign is paused for exact independent audit.';alert.style.display='block';}else if(state==='FAILED'){alert.textContent='The campaign reports a failure. Unfinished batches do not establish coverage. Read the controller message below.';alert.className='alert fail';alert.style.display='block';}else if(state==='INCOMPLETE_WALL_LIMIT'){alert.textContent='The wall limit was reached before the entire declared domain completed. Only accepted completed receipts count toward coverage.';alert.style.display='block';}
if(state!==lastState&&['FAMILY_DISCOVERY','CANDIDATE'].includes(state))tone(state);lastState=state;
for(const [name,done,total] of [['pairs',status.pairs_completed,status.pairs_total],['templates',status.templates_completed,status.templates_total],['anchors',status.anchors_completed,status.anchors_total]]){el(name).textContent=exact(done);el(name+'Total').textContent='of '+exact(total)+(name==='pairs'?' in this declared domain':'');el(({pairs:'pairProgress',templates:'templateProgress',anchors:'anchorProgress'})[name]).style.width=percent(done,total)+'%';}
el('elapsed').textContent=duration(status.elapsed_seconds);el('wall').textContent=duration(status.wall_limit_seconds);el('workersCount').textContent=exact(status.worker_count);el('collisions').textContent=exact(status.collision_count);el('verified').textContent=exact(status.verified_count);el('message').textContent=String(status.message??'');el('start').textContent='Started: '+String(status.start_utc??'—');el('hashes').textContent=JSON.stringify(status.source_hashes??{},null,2);
const body=el('workerRows');body.replaceChildren();for(const worker of Array.isArray(status.workers)?status.workers:[]){const row=document.createElement('tr');cell(row,String(worker.anchor_id??'—'));cell(row,exact(worker.E));cell(row,Array.isArray(worker.cpu)?worker.cpu.join(', '):String(worker.cpu??'—'));cell(row,exact(worker.templates_completed)+' / '+exact(worker.template_count),'count');cell(row,exact(worker.pairs_completed),'count');cell(row,String(worker.state??'—'));body.appendChild(row);}if(!body.children.length){const row=document.createElement('tr');const td=document.createElement('td');td.colSpan=6;td.textContent='No active worker receipts.';td.className='muted';row.appendChild(td);body.appendChild(row);}
const box=el('findings');box.replaceChildren();const findings=Array.isArray(status.findings)?status.findings:[];if(!findings.length){box.textContent='No findings reported in the current receipt.';box.className='empty';}else{box.className='';for(const finding of findings){const pre=document.createElement('pre');pre.textContent=typeof finding==='string'?finding:JSON.stringify(finding,null,2);box.appendChild(pre);}}heartbeat();}
async function fetchStatus(){try{const response=await fetch('/api/status',{cache:'no-store'});if(!response.ok)throw new Error('status HTTP '+response.status);const data=await response.json();if(!data||typeof data!=='object'||Array.isArray(data))throw new Error('invalid status object');networkError='';render(data);}catch(error){networkError='Status connection unavailable ('+String(error.message)+'). Showing the last receipt, not inferred progress.';heartbeat();if(!lastStatus)el('connection').textContent=networkError;}}
async function fetchConfig(){try{const response=await fetch('/api/config',{cache:'no-store'});if(!response.ok)throw new Error('configuration HTTP '+response.status);el('config').textContent=JSON.stringify(await response.json(),null,2);}catch(error){el('config').textContent='Public configuration unavailable: '+String(error.message);}}
fetchStatus();fetchConfig();setInterval(fetchStatus,3000);setInterval(heartbeat,1000);setInterval(fetchConfig,60000);
</script></body></html>'''


def safe_basename(name):
    if not isinstance(name, str) or not name or name in (".", "..") or Path(name).name != name or "\\" in name:
        raise ValueError("Public JSON paths must be single filenames in the configured directory")
    return name


class PublicFiles:
    def __init__(self, directory, status_file="STATUS.json", config_file="CONFIG.json", max_bytes=8 << 20):
        self.directory = Path(directory).resolve(strict=True)
        if not self.directory.is_dir():
            raise ValueError("The explicitly configured path is not a directory")
        self.names = {"/api/status": safe_basename(status_file), "/api/config": safe_basename(config_file)}
        if type(max_bytes) is not int or not 1 <= max_bytes <= 64 << 20:
            raise ValueError("JSON byte limit must lie in 1..64MiB")
        self.max_bytes = max_bytes
        self.fd = os.open(self.directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)

    def read(self, endpoint):
        descriptor = os.open(self.names[endpoint], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.fd)
        with os.fdopen(descriptor, "rb") as inp:
            metadata = os.fstat(inp.fileno())
            if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > self.max_bytes:
                raise ValueError("Public receipt is not a bounded regular file")
            raw = inp.read(self.max_bytes+1)
        if len(raw) > self.max_bytes:
            raise ValueError("Public receipt exceeds its byte limit")
        value = json.loads(raw)
        if not isinstance(value, dict):
            raise ValueError("Public receipt must be a JSON object")
        return json.dumps(value, ensure_ascii=False, allow_nan=False).encode("utf-8")

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None


class ReadOnlyServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, public_files):
        self.public_files = public_files
        super().__init__(address, Handler)

    def server_close(self):
        try:
            super().server_close()
        finally:
            self.public_files.close()


class Handler(BaseHTTPRequestHandler):
    server_version = "CuboidReadOnlyDashboard/1"

    def _send(self, status, body, content_type="application/json; charset=utf-8", head=False):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        if status == 405:
            self.send_header("Allow", "GET, HEAD")
        self.end_headers()
        if not head:
            self.wfile.write(body)

    def _get(self, head=False):
        path = urlsplit(self.path).path
        if path == "/":
            self._send(200, PAGE.encode("utf-8"), "text/html; charset=utf-8", head)
        elif path in self.server.public_files.names:
            try:
                body = self.server.public_files.read(path)
            except (OSError, ValueError, UnicodeError):
                self._send(503, b'{"error":"PUBLIC_RECEIPT_UNAVAILABLE"}', head=head)
            else:
                self._send(200, body, head=head)
        else:
            self._send(404, b'{"error":"NOT_FOUND"}', head=head)

    def do_GET(self):
        self._get()

    def do_HEAD(self):
        self._get(head=True)

    def _readonly(self):
        self._send(405, b'{"error":"READ_ONLY_NO_CONTROL_ENDPOINTS"}')

    do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = _readonly


def make_server(directory, host="127.0.0.1", port=8799, status_file="STATUS.json", config_file="CONFIG.json", max_bytes=8 << 20):
    public = PublicFiles(directory, status_file, config_file, max_bytes)
    try:
        return ReadOnlyServer((host, port), public)
    except BaseException:
        public.close()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8799)
    parser.add_argument("--status-file", default="STATUS.json")
    parser.add_argument("--config-file", default="CONFIG.json")
    parser.add_argument("--max-json-bytes", type=int, default=8 << 20)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("port must lie in 1..65535")
    with make_server(args.directory, args.host, args.port, args.status_file, args.config_file, args.max_json_bytes) as server:
        print(f"Read-only exact-family dashboard on {args.host}:{args.port}", flush=True)
        try:
            server.serve_forever(poll_interval=0.5)
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
