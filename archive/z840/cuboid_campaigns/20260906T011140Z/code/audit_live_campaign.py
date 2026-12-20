#!/usr/bin/env python3
"""Read-only launch audit plus an online SQLite backup; never launches GPU work."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import subprocess

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def command(args):
    r = subprocess.run(args, capture_output=True, text=True, timeout=15)
    return dict(exit=r.returncode, stdout=r.stdout.strip(), stderr=r.stderr.strip())

def check_log(path, receipt):
    raw = Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == receipt['log_sha256'], 'raw log hash differs'
    rows = [json.loads(line) for line in raw.splitlines()]
    stdout = [r['text'].strip() for r in rows if r['stream'] == 'stdout']
    assert all(line.startswith('P ') for line in stdout), 'flag or unexpected stdout in credited chunk'
    assert len(stdout) == receipt['probes'], 'probe count differs from preserved output'
    final = [r['text'] for r in rows if r['stream'] == 'stderr' and r['text'].startswith('searched ')]
    assert len(final) == 1, 'missing unique final summary'
    match = re.fullmatch(r'searched\s+(\d+)\s+odd x in\s+\[(\d+),(\d+)\).*?:\s*(\d+)\s+probe hits.*?,\s*(\d+)\s+flagged for CPU(?:\s.*)?', final[0].strip())
    expected=(receipt['count'],receipt['x0'],receipt['x1'],receipt['probes'],0)
    assert match and tuple(map(int, match.groups())) == expected, 'summary range/count/probe/flag mismatch'
    return dict(log_path=str(path), log_sha256=receipt['log_sha256'], summary=final[0].strip(), raw_probe_records=len(stdout))

def check_receipt(receipt,cfg,job=None):
    assert receipt['status']=='complete' and receipt['device_id']==cfg['device_id'], 'receipt status/device mismatch'
    for key in ('config_hash','exe_sha256','source_sha256'):
        assert receipt[key]==cfg[key], 'receipt '+key+' differs from pinned config'
    assert type(receipt['x0']) is int and type(receipt['x1']) is int
    x0,x1=receipt['x0'],receipt['x1']
    assert 3<=x0<x1<1<<47 and x0%2 and x1%2, 'receipt invalid odd interval'
    assert type(receipt['count']) is int and receipt['count']==(x1-x0)//2, 'receipt count mismatch'
    assert type(receipt['seconds']) in (int,float) and math.isfinite(receipt['seconds']) and receipt['seconds']>0
    assert receipt['flagged']==0 and receipt['fallbacks']==0, 'unresolved receipt flags/fallbacks'
    if job is not None:
        assert (receipt['job_id'],x0,x1,receipt['device_id'])==(job['id'],int(job['x0']),int(job['x1']),job['device_id']), 'receipt disagrees with ledger job'

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base',default='/home/researcher/cuboid_campaigns/20260906T011140Z')
    ap.add_argument('--local',action='store_true')
    args=ap.parse_args();base=Path(args.base)
    names=['rtx3050'] if args.local else ['v100-1','v100-2','v100-3','p600']
    prefix='cuboid-20260906t011140z-'
    report=dict(audited_at=datetime.now(timezone.utc).isoformat(), devices=[], errors=[])
    database=None
    if not args.local:
        # Copy the live WAL database first, then use only that immutable snapshot
        # for allocation and per-device receipt queries throughout this audit.
        backup=base/'audit'/('launch_ledger_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.sqlite3')
        backup.parent.mkdir(parents=True,exist_ok=True)
        if backup.exists():raise FileExistsError(backup)
        source=sqlite3.connect('file:'+str(base/'work/coordinator/coordinator.sqlite3')+'?mode=ro',uri=True)
        dest=sqlite3.connect(backup)
        try:source.backup(dest)
        finally:dest.close();source.close()
        report['ledger_backup']=dict(path=str(backup),sha256=sha(backup))
        database=sqlite3.connect('file:'+str(backup)+'?mode=ro&immutable=1',uri=True)
        database.row_factory=sqlite3.Row
        jobs=database.execute('SELECT * FROM jobs ORDER BY id').fetchall()
        cfg=json.loads((base/'private/coordinator.json').read_text())
        position=int(cfg['start_odd']);credited=0
        for job in jobs:
            x0,x1=int(job['x0']),int(job['x1'])
            assert x0 == position and x0%2 and x1%2 and x1>x0, 'allocated ranges overlap or leave a gap'
            position=x1
            assert position<=int(cfg['end_odd']), 'allocated range exceeds campaign end'
            if job['status']=='complete':credited+=(x1-x0)//2
        report['allocation_audit']=dict(jobs=len(jobs),disjoint=True,start=cfg['start_odd'],allocated_end=position,credited_odd_inputs=credited)
    for ident in names:
        cfg=json.loads((base/'private'/(ident+'.json')).read_text())
        entry=dict(id=ident,gpu_uuid=cfg['gpu_uuid'],engine_hash_matches=sha(cfg['exe'])==cfg['exe_sha256'],
                   verifier_hash_matches=sha(cfg['verifier'])==cfg['verifier_sha256'])
        assert entry['engine_hash_matches'] and entry['verifier_hash_matches']
        if database:
            row=database.execute("SELECT * FROM jobs WHERE status='complete' AND device_id=? ORDER BY id LIMIT 1",(ident,)).fetchone()
            if row is None:raise RuntimeError(ident+' has no completed chunk yet')
            receipt=json.loads(row['completion_json'])
        else:
            receipts=[json.loads(p.read_text())['payload'] for p in (base/'work'/ident/'outbox').glob('complete-*.json.acked')]
            receipts=[r for r in receipts if r['status']=='complete']
            if not receipts:raise RuntimeError(ident+' has no completed chunk yet')
            receipt=min(receipts,key=lambda r:r['job_id'])
        check_receipt(receipt,cfg,row if database else None)
        entry['first_completion']=dict(job_id=receipt['job_id'],x0=receipt['x0'],x1=receipt['x1'],count=receipt['count'],seconds=receipt['seconds'],probes=receipt['probes'])
        entry['raw_evidence']=check_log(receipt['log_path'],receipt)
        entry['service']=command(['systemctl','--user','show',prefix+ident+'.service','-p','ActiveState','-p','SubState','-p','MainPID','-p','NRestarts','-p','MemoryCurrent'])
        assert 'ActiveState=active' in entry['service']['stdout'], ident+' service not active'
        entry['gpu']=command(['nvidia-smi','-i',cfg['gpu_uuid'],'--query-gpu=uuid,name,utilization.gpu,temperature.gpu,memory.used,memory.total,power.draw','--format=csv,noheader'])
        assert cfg['gpu_uuid'] in entry['gpu']['stdout']
        report['devices'].append(entry)
    report['status']='PASS'
    if database:database.close()
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
