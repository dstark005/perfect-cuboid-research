#!/usr/bin/env python3
"""Read-only sidecar for a bounded symbolic family search; no job controls."""
import argparse,json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path

PAGE='''<!doctype html><html><head><meta charset="utf-8"><title>Exact constant-defect family search</title>
<style>body{font:17px system-ui;background:#101823;color:#e3ecf5;max-width:1080px;margin:36px auto;padding:20px}h1{font-size:28px}.cards{display:flex;gap:16px;flex-wrap:wrap}.card{padding:20px;background:#1a293a;border-radius:12px;min-width:200px}.value{font-size:30px;color:#75e4c2}table{width:100%;border-collapse:collapse;margin:24px 0}th,td{text-align:left;padding:8px;border-bottom:1px solid #304053}small,p{color:#bbccde}.alert{color:#ffd36d}a{color:#75e4c2}</style></head>
<body><h1>Exact constant-defect family search</h1><p>Higher-degree Pell families. Every generated partner has its through-edge diagonal exactly integral. The search tests whether the defect is a constant identity—not whether a large example looks close.</p>
<div class="cards"><div class="card">Status<div id="state" class="value">Loading</div></div><div class="card">Completed templates<div id="jobs" class="value">—</div></div><div class="card">Exact symbolic pair tests<div id="pairs" class="value">—</div></div><div class="card">Constant identities<div id="matches" class="value">—</div></div></div>
<p id="time"></p><p id="scope"></p><p class="alert">A constant nonzero defect is not a perfect cuboid. Any zero identity requires independent positive-integer reconstruction. These counters are not odd-edge coverage or a proof of nonexistence.</p>
<table><thead><tr><th>Job</th><th>CPU</th><th>Field D</th><th>Root indices</th></tr></thead><tbody id="workers"></tbody></table><pre id="errors"></pre><p><a href="/status.json">Exact status JSON</a></p>
<script>async function update(){try{let r=await fetch('/status.json',{cache:'no-store'});if(!r.ok)throw Error(r.status);let s=await r.json();state.textContent=s.status;jobs.textContent=s.complete_jobs+' / '+s.planned_jobs;pairs.textContent=String(s.completed_pair_slots).replace(/\\B(?=(\\d{3})+(?!\\d))/g,',');matches.textContent=s.constant_identities;document.getElementById('time').textContent='Updated '+s.updated_at+' · '+s.workers+' configured CPU workers · elapsed '+Math.round(s.elapsed_seconds)+' seconds';scope.textContent=s.coverage;workers.replaceChildren();for(let w of s.running){let tr=document.createElement('tr');for(let v of [w.id,w.cpu,w.D,w.indices.join(',')]){let td=document.createElement('td');td.textContent=v;tr.appendChild(td)}workers.appendChild(tr)}errors.textContent=s.errors.length?JSON.stringify(s.errors,null,2):''}catch(e){state.textContent='Status unavailable';errors.textContent=String(e)}}update();setInterval(update,3000);</script></body></html>'''

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--status',type=Path,required=True)
    ap.add_argument('--port',type=int,default=8798);ap.add_argument('--bind',default='0.0.0.0');a=ap.parse_args()
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path in ('/','/index.html'):body=PAGE.encode();kind='text/html; charset=utf-8'
            elif self.path.split('?')[0]=='/status.json':
                try:body=a.status.read_bytes();json.loads(body)
                except (OSError,ValueError):self.send_error(503,'No verified status yet');return
                kind='application/json'
            else:self.send_error(404);return
            self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store')
            self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        def log_message(self,*args):pass
    ThreadingHTTPServer((a.bind,a.port),Handler).serve_forever()

if __name__=='__main__':main()
