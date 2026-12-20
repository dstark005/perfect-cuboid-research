#!/usr/bin/env python3
"""Resumable controller for the exact constraint-atlas collection run.

Tasks are contiguous x ranges run in ascending order by pinned single-core
workers. A task counts only after the binary exits 0 with done.json present;
its outputs are then gzipped and hashed into COMPLETE.json. Exit code 7
(perfect-cuboid candidate) stops new launches and marks the run for audit.
Coverage statement maintained: every x below `contiguous_frontier` is complete.
"""
import argparse,gzip,hashlib,json,os,shutil,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path


def now():return datetime.now(timezone.utc).isoformat()


def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()


def write_json(path,obj):
    tmp=Path(str(path)+'.tmp');tmp.write_text(json.dumps(obj,indent=1)+'\n');os.replace(tmp,path)


def make_tasks(xhi,target_core_seconds,seed):
    # empirical cost model from pilots: seconds per x ~ 3.1e-5*(x/1e5)^0.24 (floor 2e-6)
    tasks=[];lo=1;i=0
    while lo<xhi:
        per=max(2e-6,3.1e-5*(max(lo,1)/1e5)**0.24)
        n=max(1,int(target_core_seconds/per));n=min(n,1<<24);hi=min(xhi,lo+n)
        tasks.append({'id':f't{i:05d}','xlo':lo,'xhi':hi,'seed':(seed*1000003+i)&((1<<63)-1)});lo=hi;i+=1
    return tasks


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--base',required=True);ap.add_argument('--binary',required=True)
    ap.add_argument('--cpus',required=True);ap.add_argument('--deadline-hours',type=float,required=True)
    a=ap.parse_args();base=Path(a.base);cfg=json.loads((base/'CONFIG.json').read_text())
    cpus=[int(c) for c in a.cpus.split(',')];deadline=time.time()+a.deadline_hours*3600
    if (base/'RUN.json').exists():run=json.loads((base/'RUN.json').read_text());deadline=run['deadline_epoch']
    else:
        run={'started_utc':now(),'deadline_epoch':deadline,'binary_sha256':sha(a.binary),'cpus':cpus};write_json(base/'RUN.json',run)
    assert sha(a.binary)==run['binary_sha256']==cfg['binary_sha256'],'binary pin mismatch'
    tasks=cfg['tasks'];tdir=base/'tasks';tdir.mkdir(exist_ok=True)
    def complete(t):return (tdir/t['id']/'COMPLETE.json').exists()
    pending=[t for t in tasks if not complete(t)];running={};errors=[];alerts=[]
    totals={'pairs':0,'partners':0,'x_count':0,'B':0,'F':0,'E':0,'I':0,'nB':0,'nF':0,'nE':0,'nI':0,'neg':0,'hard':0,'elapsed':0}
    done_ids=set();bands={}
    def absorb(t,d):
        totals['pairs']+=int(d['pairs']);totals['partners']+=int(d['partners']);totals['x_count']+=d['x_count']
        for k,c in zip(d['primitive_hits_BFEI'],'BFEI'):totals[c]+=int(k)
        for k,c in zip(d['nonprimitive_hits_BFEI'],'BFEI'):totals['n'+c]+=int(k)
        totals['neg']+=int(d['negative_samples']);totals['hard']+=int(d['hard_negative_rows']);totals['elapsed']+=d['elapsed_seconds']
        done_ids.add(t['id'])
    for t in tasks:
        if complete(t):absorb(t,json.loads((tdir/t['id']/'COMPLETE.json').read_text())['done'])
    recent=[];started=time.time();x_done_start=totals['x_count']
    free=list(cpus);last_status=0;done_model=None
    while pending or running:
        stop=bool(alerts) or time.time()>deadline or (base/'STOP').exists()
        while free and pending and not stop:
            t=pending.pop(0);cpu=free.pop(0)
            att=tdir/t['id']/f'attempt-{int(time.time()*1000)}';att.mkdir(parents=True)
            pre=att/'out'
            cmd=['taskset','-c',str(cpu),'nice','-n','5',a.binary,str(t['xlo']),str(t['xhi']),str(pre),
                 str(cfg['sample_shift']),str(t['seed']),str(cfg['hard_shift']),str(cfg['x_shift'])]
            log=open(att/'stderr.log','w')
            running[t['id']]=(subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT),t,att,cpu,time.time(),log)
        for tid,(p,t,att,cpu,t0,log) in list(running.items()):
            rc=p.poll()
            if rc is None:continue
            log.close();del running[tid];free.append(cpu)
            pre=att/'out'
            if rc in (0,7) and (att/'out.done.json').exists():
                d=json.loads((att/'out.done.json').read_text())
                files={}
                for suf in ('hits.csv','neg.csv','xsum.csv','hist.csv'):
                    src=Path(str(pre)+'.'+suf);dst=Path(str(src)+'.gz')
                    with open(src,'rb') as fi,gzip.open(dst,'wb',compresslevel=6) as fo:shutil.copyfileobj(fi,fo)
                    files[suf+'.gz']={'sha256':sha(dst),'bytes':dst.stat().st_size,'raw_sha256':sha(src)};src.unlink()
                if rc==7:
                    alert=(att/'out.ALERT').read_text() if (att/'out.ALERT').exists() else 'exit 7 without ALERT file'
                    alerts.append({'task':tid,'alert':alert,'attempt':str(att),'utc':now()})
                receipt={'status':'COMPLETE','task':t,'attempt':att.name,'done':d,'files':files,
                         'binary_sha256':run['binary_sha256'],'finished_utc':now(),'wall_seconds':time.time()-t0}
                write_json(att/'COMPLETE.json',receipt);write_json(tdir/tid/'COMPLETE.json',receipt)
                absorb(t,d)
                if sum(int(v) for v in d['primitive_hits_BFEI']) or rc==7:
                    with gzip.open(att/'out.hits.csv.gz','rt') as f:
                        next(f)
                        for line in f:recent.append(line.strip())
                    recent=recent[-12:]
            else:
                errors.append({'task':tid,'rc':rc,'attempt':str(att),'utc':now(),
                               'log':(att/'stderr.log').read_text()[-500:]})
                if len([e for e in errors if e['task']==tid])<3:pending.insert(0,t)
        if stop and not running:break
        if time.time()-last_status>5 or (not pending and not running):
            last_status=time.time()
            frontier=1
            for t in tasks:
                if t['id'] in done_ids:frontier=t['xhi']
                else:break
            bands={}
            for t in tasks:
                k=max(0,t['xlo'].bit_length()-1)
                b=bands.setdefault(k,{'tasks':0,'done':0});b['tasks']+=1;b['done']+=t['id'] in done_ids
            el=time.time()-started;rate=(totals['x_count']-x_done_start)/el if el>30 else None
            model=lambda t:max(2e-6,3.1e-5*(max(t['xlo'],1)/1e5)**0.24)*(t['xhi']-t['xlo'])
            if done_model is None:done_model=sum(model(t) for t in tasks if t['id'] in done_ids)
            session_model=sum(model(t) for t in tasks if t['id'] in done_ids)-done_model
            remaining_model=sum(model(t) for t in tasks if t['id'] not in done_ids)
            remaining_cost=remaining_model*el/session_model*len(cpus) if session_model>0 and el>60 else None
            state=('CANDIDATE_AUDIT_REQUIRED' if alerts else 'COMPLETE' if not pending and not running and not errors
                   else 'STOPPED_DEADLINE' if stop and not running else 'RUNNING')
            write_json(base/'STATUS.json',{
                'state':state,'updated_utc':now(),'started_utc':run['started_utc'],
                'deadline_utc':datetime.fromtimestamp(deadline,timezone.utc).isoformat(),
                'tasks_total':len(tasks),'tasks_complete':len(done_ids),'tasks_running':len(running),
                'x_target':cfg['xhi'],'contiguous_frontier':frontier,'x_complete':totals['x_count'],
                'totals':{k:(str(v) if isinstance(v,int) else v) for k,v in totals.items()},
                'x_per_second':rate,'est_remaining_seconds':(remaining_cost/len(cpus) if remaining_cost else None),
                'bands':{str(k):v for k,v in sorted(bands.items())},'recent_hits':recent,
                'errors':errors[-10:],'alerts':alerts,'workers':len(cpus),
                'sampling':{k:cfg[k] for k in ('sample_shift','hard_shift','x_shift')}})
        time.sleep(0.5)
    print('controller exit',len(done_ids),'complete',len(errors),'errors',len(alerts),'alerts')


if __name__=='__main__':main()
