#!/usr/bin/env python3
"""Job hub that lets other machines run exact-search judge runs for the OpenEvolve campaign (port 8805).

OpenEvolve has no multi-machine evaluation, so the campaign adds it underneath: an evaluator that holds a remote slot
writes <run>/remote/job_<id>.json; a remote worker (oe_remote_worker.py) pulls it over HTTP, runs the judge on its own
cores and posts the result, which lands as result_<id>.json. Every request needs the shared token.

  GET  /claim?worker=NAME&token=T   claim the oldest job (204 if none); also records the worker's heartbeat
  GET  /ping?worker=NAME&token=T    heartbeat only
  POST /result?worker=NAME&token=T  JSON {"id", "fit", "info", "error"}
"""
import argparse,json,os,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs,urlparse

A=None


class H(BaseHTTPRequestHandler):
    def reply(s,code,obj=None):
        b=json.dumps(obj).encode() if obj is not None else b''
        s.send_response(code);s.send_header('Content-Type','application/json');s.send_header('Content-Length',str(len(b)));s.end_headers()
        if b:s.wfile.write(b)

    def auth(s):
        u=urlparse(s.path);q={k:v[0] for k,v in parse_qs(u.query).items()}
        if q.get('token')!=A.token or not q.get('worker','').isidentifier():
            s.reply(403,{'error':'forbidden'});return None,None
        (Path(A.run)/'remote'/f"worker_{q['worker']}.json").write_text(json.dumps({'utc':time.time(),'path':u.path}))
        return u.path,q['worker']

    def do_GET(s):
        path,worker=s.auth()
        if not path:return
        q=Path(A.run)/'remote'
        if path=='/ping':return s.reply(200,{'ok':True})
        if path=='/claim':
            for jp in sorted(q.glob('job_*.json'),key=lambda p:p.stat().st_mtime):
                cp=q/('claimed_'+worker+'_'+jp.name[4:])
                try:os.rename(jp,cp)
                except OSError:continue
                return s.reply(200,json.loads(cp.read_text()))
            return s.reply(204)
        s.reply(404,{'error':'unknown'})

    def do_POST(s):
        path,worker=s.auth()
        if not path:return
        if path!='/result':return s.reply(404,{'error':'unknown'})
        d=json.loads(s.rfile.read(int(s.headers['Content-Length'])))
        q=Path(A.run)/'remote';jid=str(d['id'])
        if not all(c.isalnum() or c=='_' for c in jid):return s.reply(400,{'error':'bad id'})
        tmp=q/f'.result_{jid}.tmp';tmp.write_text(json.dumps(d));tmp.replace(q/f'result_{jid}.json')
        try:(q/f'claimed_{worker}_{jid}.json').unlink()
        except FileNotFoundError:pass
        # results nobody collects (the evaluator gave up) are removed after an hour
        for old in q.glob('result_*.json'):
            if time.time()-old.stat().st_mtime>3600:old.unlink(missing_ok=True)
        s.reply(200,{'ok':True})

    def log_message(s,*a):pass


def main():
    global A
    ap=argparse.ArgumentParser();ap.add_argument('--run',required=True);ap.add_argument('--port',type=int,default=8805)
    ap.add_argument('--token-file',required=True)
    A=ap.parse_args();A.token=Path(A.token_file).read_text().strip()
    (Path(A.run)/'remote').mkdir(parents=True,exist_ok=True)
    ThreadingHTTPServer(('0.0.0.0',A.port),H).serve_forever()


if __name__=='__main__':main()
