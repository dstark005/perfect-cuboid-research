#!/usr/bin/env python3
"""Dashboard for the sieve evolution campaign. Serves one page; no state of its own."""
import argparse,collections,glob,html,json,os,sys,time
from http.server import BaseHTTPRequestHandler,HTTPServer
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import charts

# Baselines belong to the family being swept, not to the dashboard. They are read from <run>/baselines.json so they
# cannot drift out of step with the evaluator's reference again - which is exactly what happened when this run was
# repointed from the HK family to dGH-2 and kept quoting HK's numbers.
# Scores are now RATIOS to the hand-written sieve measured in the same evaluation, so the reference is 1.0 by
# construction and cannot drift with load or hardware. The rows below are for orientation only: they are ratios
# measured on the Z840 while the fleet was running.
DEFAULT_BASELINES={'reference':1.0,
    'rows':[['no sieve (exact test on everything)',0.070,0.405],
            ['5 small moduli',0.97,0.015],
            ['hand-written 10-modulus set (reference)',1.00,0.0018],
            ['16-modulus set (rejects more, runs slower)',0.88,0.000031]]}


def scoring_of(run):
    """a run's score is either a ratio to a concurrently measured reference (the CPU runs) or an absolute rate in
    parameters per second (the GPU runs). The dashboard must not guess: it reads what the run declares."""
    try:
        s=json.loads(open(os.path.join(run,'SCORING.json')).read()).get('scoring','')
        return 'rate' if 'per-second' in s or 'rate' in s else 'ratio'
    except Exception:return 'ratio'


def fmt_score(v,kind):
    if kind=='rate':return '%.3e'%v if v else '-'
    return '%.2fx'%v if v else '-'


def baselines(run):
    try:
        d=json.load(open(os.path.join(run,'baselines.json')))
        return float(d['reference']),[(r[0],float(r[1]),float(r[2])) for r in d['rows']]
    except Exception:
        d=DEFAULT_BASELINES
        return d['reference'],[(r[0],r[1],r[2]) for r in d['rows']]

def load_hunt(hunt):
    """the production sweep: coverage per family, a sample of live candidates, and any perfect cuboid"""
    fams=[];cands=[];hits=[]
    if not os.path.isdir(hunt):return fams,cands,hits
    for d in sorted(os.listdir(hunt)):
        base=os.path.join(hunt,d)
        if not os.path.isdir(base) or d.startswith('_'):continue
        try:fams.append(json.load(open(os.path.join(base,'coverage.json'))))
        except Exception:continue
        p=os.path.join(base,'candidates.jsonl')
        if os.path.exists(p):
            sz=os.path.getsize(p)
            with open(p) as fh:
                if sz>600000:fh.seek(sz-600000);fh.readline()
                for line in fh:
                    try:cands.append(json.loads(line))
                    except Exception:pass
        p=os.path.join(base,'hits.jsonl')
        if os.path.exists(p):
            for line in open(p):
                try:hits.append(json.loads(line))
                except Exception:pass
    cands.sort(key=lambda c:c.get('utc',''))
    # shards of one family are one sweep, not many: fold them into a single row
    agg={}
    for f in fams:
        k=f.get('family','?')
        a=agg.setdefault(k,{'family':k,'params_done':0,'live':0,'live_rate':0.0,'rate':0.0,'next':0,'shards':0,
                            'device':'','published_bound':f.get('published_bound'),'note':f.get('note','')})
        a['params_done']+=f.get('params_done',0);a['live']+=f.get('live',0)
        a['live_rate']+=f.get('live_rate',0.0);a['rate']+=f.get('rate',0.0)
        a['next']=max(a['next'],f.get('next',0));a['shards']+=1
        a['device']=f.get('device','') or a.get('device','')
    return list(agg.values()),cands,hits


def load_llm(run):
    """model attribution: OpenEvolve stores no authorship, so programs are matched to the reply that proposed them
    by their normalised modulus list"""
    p=os.path.join(run,'llm_calls.jsonl')
    by_mods={};per={}
    if os.path.exists(p):
        sz=os.path.getsize(p)
        with open(p) as fh:
            if sz>8_000_000:fh.seek(sz-8_000_000);fh.readline()
            for line in fh:
                try:r=json.loads(line)
                except Exception:continue
                m=r.get('model') or '?'
                s=per.setdefault(m,{'model':m,'calls':0,'code':0,'secs':[]})
                s['calls']+=1
                if r.get('ok'):
                    if r.get('code_block'):s['code']+=1
                    if r.get('seconds') is not None:s['secs'].append(r['seconds'])
                    mods=r.get('moduli')
                    if mods:by_mods.setdefault(tuple(mods),m)
    return by_mods,per


def load(run):
    d={'status':{},'evals':[],'best_code':'','hits':[],'log':''}
    try:d['status']=json.load(open(os.path.join(run,'SIEVE_STATUS.json')))
    except Exception:pass
    p=os.path.join(run,'evaluations.jsonl')
    if os.path.exists(p):
        sz=os.path.getsize(p)
        with open(p) as fh:
            if sz>4_000_000:fh.seek(sz-4_000_000);fh.readline()
            for line in fh:
                try:d['evals'].append(json.loads(line))
                except Exception:pass
    for e in d['evals']:
        if e.get('hits'):d['hits'].append(e)
    b=(d['status'].get('best') or {}).get('id')
    if b:
        for ck in sorted(glob.glob(os.path.join(run,'openevolve','checkpoints','checkpoint_*')),key=os.path.getmtime,reverse=True):
            f=os.path.join(ck,'programs',b+'.json')
            if os.path.exists(f):
                try:d['best_code']=json.load(open(f)).get('code','')
                except Exception:pass
                break
    lg=os.path.join(run,'evolve.log')
    if os.path.exists(lg):
        sz=os.path.getsize(lg)
        with open(lg) as fh:
            if sz>200000:fh.seek(sz-200000);fh.readline()
            d['log']=''.join(fh.readlines()[-14:])
    return d

def page(run,hunt=''):
    d=load(run);st=d['status'];best=st.get('best') or {}
    fams,cands,fhits=load_hunt(hunt)
    by_mods,per_model=load_llm(run)
    REF,BASELINES=baselines(run)
    KIND=scoring_of(run)
    ev=[e for e in d['evals'] if e.get('ok')]
    score=best.get('score') or 0
    tot_decided=sum(e.get('decided',0) for e in ev)
    tot_exact=sum(e.get('exact',0) for e in ev)
    kmax=max([e.get('k_reached',0) for e in ev] or [0])
    alert=''
    if fhits:
        alert+='<div class="card hit"><h2>PERFECT CUBOID</h2><pre>%s</pre><p>A family parameter where the body diagonal came out a perfect square. Verify exactly before believing it.</p></div>'%html.escape(json.dumps(fhits[-3:],indent=1))
    if d['hits']:
        alert='<div class="card hit"><h2>PERFECT CUBOID CANDIDATE</h2><pre>%s</pre><p>D(h,k) came out a perfect square. Verify exactly before believing it.</p></div>'%html.escape(json.dumps(d['hits'][-3:],indent=1))
    def author(e):
        mods=e.get('moduli')
        return by_mods.get(tuple(mods),'unattributed') if mods else 'unattributed'
    ranked=sorted([e for e in ev if (e.get('score') or 0)>0],key=lambda e:-e['score'])[:12]
    leaderrows=''.join('<tr><td class=n>%d</td><td class=n>%s</td><td class=n>%.2fx</td><td class=n>%.5f%%</td><td class=n>%s</td><td>%s</td><td class=mono>%s</td></tr>'%(
        i+1,fmt_score(e['score'],KIND),e['score']/REF if REF else 0,100*e.get('keep',0),e.get('n_moduli',''),html.escape(author(e)),
        html.escape(str(e.get('moduli',''))[:52])) for i,e in enumerate(ranked))
    if not leaderrows:leaderrows='<tr><td colspan=7 class=muted>no programs scored yet</td></tr>'
    prog=collections.defaultdict(list)
    for e in ev:
        if (e.get('score') or 0)>0:prog[author(e)].append(e['score'])
    modelrows=''
    for m,s in sorted(per_model.items(),key=lambda t:-t[1]['calls']):
        secs=sorted(s['secs']);scores=prog.get(m,[])
        modelrows+='<tr><td class=mono>%s</td><td class=n>%d</td><td class=n>%d%%</td><td class=n>%s</td><td class=n>%d</td><td class=n>%s</td></tr>'%(
            html.escape(m),s['calls'],round(100*s['code']/max(s['calls'],1)),
            ('%.0fs'%secs[len(secs)//2]) if secs else '-',len(scores),
            ('%.3e'%max(scores)) if scores else '-')
    if prog.get('unattributed'):
        u=prog['unattributed']
        modelrows+='<tr><td class=mono>unattributed</td><td class=n>-</td><td class=n>-</td><td class=n>-</td><td class=n>%d</td><td class=n>%.3e</td></tr>'%(len(u),max(u))
    if not modelrows:modelrows='<tr><td colspan=6 class=muted>no model calls recorded yet</td></tr>'
    famrows=''.join('<tr><td class=mono>%s</td><td>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td><td>%s</td></tr>'%(
        html.escape(f.get('family','')),html.escape(f.get('device','') or 'CPU'),'{:,}'.format(f.get('params_done',0)),'{:,}'.format(f.get('live',0)),
        '{:,}'.format(int(f.get('rate',0))),'{:,}'.format(f.get('next',0)),
        ('past the published k=%s'%'{:,}'.format(f['published_bound'])) if f.get('published_bound')
         else ('%s &middot; %d shards'%(f.get('note','open'),f.get('shards',1)) if f.get('shards',1)>1 else f.get('note','open')))
        for f in fams)
    def edges(c):
        s='%s, %s, %s'%(c.get('x',''),c.get('y',''),c.get('z',''))
        return s if len(s)<=96 else s[:93]+'...'
    candrows=''.join('<tr><td>%s</td><td class=mono>%s</td><td class=mono>%s</td><td class=n>%s</td><td class=mono>%s</td><td class=mono>%s</td></tr>'%(
        html.escape(c.get('utc','')[11:19]),html.escape(c.get('family','')),html.escape(str(c.get('param',''))),
        c.get('digits',''),html.escape(c.get('smallest_edge','')),html.escape(edges(c))) for c in cands[-14:][::-1])
    if not candrows:candrows='<tr><td colspan=6 class=muted>no candidates recorded yet</td></tr>'
    if not famrows:famrows='<tr><td colspan=6 class=muted>sweeps starting</td></tr>'
    rows=''.join('<tr><td>%s</td><td class=n>%.2e</td><td class=n>%.2f%%</td><td class=n>%s</td><td class=n>%s</td><td class=mono>%s</td></tr>'%(
        html.escape(e.get('utc','')[11:19]),e.get('score',0),100*e.get('keep',0),e.get('n_moduli',''),e.get('build',''),
        html.escape(str(e.get('moduli',''))[:70])) for e in ev[-18:][::-1])
    bl=''.join('<tr><td>%s</td><td class=n>%.2e</td><td class=n>%.2f%%</td><td class=n>%s</td></tr>'%(
        n,r,100*k,('%.2fx'%(score/r) if score and r else '-')) for n,r,k in BASELINES)
    until=st.get('until_utc') or ''
    return """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Sieve evolution</title><style>
:root{color-scheme:dark}body{background:#0d0d0d;color:#ffffff;font:14px/1.5 ui-sans-serif,system-ui,sans-serif;margin:0;padding:18px}
h1{font-size:19px;margin:0 0 2px}h2{font-size:15px;margin:0 0 10px}
.muted{color:#898781;font-size:12px}.n{text-align:right;font-variant-numeric:tabular-nums}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin:14px 0}
.card{background:#1a1a19;border:1px solid #2c2c2a;border-radius:10px;padding:14px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:14px;margin:14px 0}
.big{font-size:27px;font-weight:600;font-variant-numeric:tabular-nums}
.hit{border-color:#d03b3b;background:#2a1a1a}.up{color:#0ca30c}.down{color:#d95926}
table{width:100%%;border-collapse:collapse;font-size:12.5px}th{text-align:left;color:#898781;font-weight:500;padding:5px 7px;border-bottom:1px solid #2c2c2a}
td{padding:5px 7px;border-bottom:1px solid #232322}.mono{font-family:ui-monospace,monospace;font-size:11.5px}
pre{background:#0d0d0d;border:1px solid #2c2c2a;border-radius:7px;padding:11px;overflow-x:auto;font-size:11.5px;margin:0}
</style>
<h1>Sieve evolution &mdash; perfect cuboid search</h1>
<div class=muted>Evolving the residue sieve for the HK family's open condition. Score = parameters decided per core-second, measured. Updated %s &middot; runs until %s</div>
%s
<div class=grid>
 <div class=card><div class=muted>best measured</div><div class="big">%s</div><div class=muted>%s</div></div>
 <div class=card><div class=muted>versus hand-written sieve</div><div class="big %s">%.2fx</div><div class=muted>reference is 1.00 by construction</div></div>
 <div class=card><div class=muted>kept by best sieve</div><div class="big">%.3f%%</div><div class=muted>the rest is rejected without an exact test</div></div>
 <div class=card><div class=muted>moduli in best</div><div class="big">%s</div><div class=muted>iteration %s &middot; %s programs</div></div>
</div>
<div class=grid>
 <div class=card><div class=muted>parameters decided, all evaluations</div><div class="big">%.3e</div><div class=muted>%.2e exact big-integer tests done</div></div>
 <div class=card><div class=muted>furthest k reached in one run</div><div class="big">%s</div><div class=muted>Raines swept this family to k = 700,000</div></div>
 <div class=card><div class=muted>evaluations</div><div class="big">%d</div><div class=muted>%d failed to run</div></div>
 <div class=card><div class=muted>live candidates produced</div><div class="big">%s</div><div class=muted>%s parameters swept across six families</div></div>
</div>
<div class=card><h2>parameters decided per core-second, over the run</h2>%s</div>
<div class=grid2>
 <div class=card><h2>the trade-off</h2><div class=muted>keeping less of the space means fewer exact tests - until the sieve itself costs more than it saves</div>%s</div>
 <div class=card><h2>moduli the best programs rely on</h2><div class=muted>how often each appears among the top scorers</div>%s</div>
 <div class=card><h2>how many moduli is too many</h2><div class=muted>each one costs time on every row</div>%s</div>
 <div class=card><h2>baselines</h2><table><tr><th>sieve</th><th class=n>rate</th><th class=n>kept</th><th class=n>best vs</th></tr>%s</table></div>
</div>
<div class=grid2>
 <div class=card><h2>leaderboard</h2><div class=muted>best programs by measured rate, and the model that wrote each</div>
 <table><tr><th class=n>#</th><th class=n>decided/core-s</th><th class=n>vs ref</th><th class=n>kept</th><th class=n>mods</th><th>model</th><th>moduli</th></tr>%s</table></div>
 <div class=card><h2>models</h2><div class=muted>who is writing the programs, how fast, and how often the reply is usable</div>
 <table><tr><th>model</th><th class=n>calls</th><th class=n>usable</th><th class=n>median</th><th class=n>programs</th><th class=n>best</th></tr>%s</table>
 <div class=muted style="margin-top:8px">&ldquo;usable&rdquo; = the reply contained a code block. A fast model that often replies without one is not actually faster.</div></div>
</div>
<div class=card><h2>candidate generation &mdash; the six open families</h2>
<div class=muted>Each parameter yields an Euler brick with nothing tested; these are the ones no proven rule excludes. HK starts at k=700,001, past Raines' published sweep.</div>
<table><tr><th>family</th><th>device</th><th class=n>parameters swept</th><th class=n>live candidates</th><th class=n>per second</th><th class=n>at parameter</th><th>coverage</th></tr>%s</table></div>
<div class=card><h2>live candidates</h2><div class=muted>newest first &middot; every one is an exact Euler brick beyond the published bounds that no proven rule excludes</div>
<table><tr><th>utc</th><th>family</th><th>parameters</th><th class=n>digits</th><th>smallest edge</th><th>edges</th></tr>%s</table></div>
<div class=card><h2>recent evaluations</h2><table><tr><th>utc</th><th class=n>rate</th><th class=n>kept</th><th class=n>mods</th><th class=n>build</th><th>moduli</th></tr>%s</table></div>
<div class=card><h2>best program</h2><pre>%s</pre></div>
<div class=card><h2>loop</h2><pre>%s</pre></div>
<script>setTimeout(()=>location.reload(),20000)</script>
"""%(html.escape((st.get('utc') or '')[11:19]),html.escape(until[:16]),alert,
     fmt_score(score,KIND),('parameters decided per second, end to end' if KIND=='rate' else 'the hand-written sieve, measured under the same load'),
     'up' if score>REF else 'down',(score/REF if REF else 0),
     100*(best.get('keep') or 0),best.get('n_moduli') or '-',st.get('iteration'),st.get('programs'),
     tot_decided,tot_exact,kmax or '-',len(ev),len(d['evals'])-len(ev),
     '{:,}'.format(sum(f.get('live',0) for f in fams)),'{:,}'.format(sum(f.get('params_done',0) for f in fams)),
     charts.line_scatter(ev,REF),charts.tradeoff(ev),charts.moduli_bars(ev),charts.count_vs_score(ev,REF),bl,
     leaderrows,modelrows,famrows,candrows,rows,
     html.escape(d['best_code'] or 'no checkpoint yet'),html.escape(d['log'] or ''))

class H(BaseHTTPRequestHandler):
    run='';hunt=''
    def do_GET(self):
        try:body=page(self.run,self.hunt).encode()
        except Exception as e:body=('<pre>dashboard error: %s</pre>'%html.escape(repr(e))).encode()
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def log_message(self,*a):pass

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--run',required=True);ap.add_argument('--hunt',default='');ap.add_argument('--port',type=int,default=8807)
    a=ap.parse_args();H.run=a.run;H.hunt=a.hunt
    HTTPServer(('0.0.0.0',a.port),H).serve_forever()
