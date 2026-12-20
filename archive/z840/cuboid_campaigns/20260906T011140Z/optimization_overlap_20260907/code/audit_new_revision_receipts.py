#!/usr/bin/env python3
"""Read-only receipt selection by exact revision pins, including low-ID retries."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from migrate_build_revision import (HASH_KEYS, complete_receipts, file_sha, identity,
    meta, read_config, sha)

def need(ok,why):
    if not ok:raise ValueError(why)

def check_raw(receipt):
    digest=hashlib.sha256();probes=0;summaries=[]
    with Path(receipt['log_path']).open('rb') as stream:
        for line in stream:
            digest.update(line);row=json.loads(line)
            if row['stream']=='stdout':
                need(row['text'].strip().startswith('P '),'credited stdout contains flag/unexpected record')
                probes+=1
            elif row['stream']=='stderr' and row['text'].startswith('searched '):
                need(len(summaries)<1,'multiple successful summaries')
                summaries.append(row['text'].strip())
    need(digest.hexdigest()==receipt['log_sha256'],'raw log hash mismatch')
    need(probes==receipt['probes'] and len(summaries)==1,'raw probe/summary count mismatch')
    match=re.fullmatch(r'searched\s+(\d+)\s+odd x in\s+\[(\d+),(\d+)\).*?:\s*(\d+)\s+probe hits.*?,\s*(\d+)\s+flagged for CPU(?:\s.*)?',summaries[0])
    need(match and tuple(map(int,match.groups()))==(receipt['count'],receipt['x0'],receipt['x1'],receipt['probes'],0),'raw range/count mismatch')
    return dict(status='PASS',log_path=receipt['log_path'],log_sha256=receipt['log_sha256'],summary=summaries[0])

def audit(config_path,revision,worker_paths=None):
    config=read_config(config_path);expected=identity(config)
    path=Path(config['work_dir']).resolve()/'coordinator.sqlite3'
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
    try:
        db.execute('BEGIN');need(meta(db,'identity')==expected,'current config/DB mismatch')
        row=db.execute('SELECT * FROM build_revisions WHERE id=?',(revision,)).fetchone()
        need(row is not None and json.loads(row['new_identity_json'])==expected,'requested revision is not the current identity')
        report=json.loads(row['report_json']);wanted=set(report['changed_devices'])
        roster={d['id']:d for d in expected['devices']};complete_receipts(db,expected)
        found={}
        # A retried job may predate the revision and have a very small job ID.
        for job in db.execute("SELECT * FROM jobs WHERE status='complete' AND completed_at>=? ORDER BY completed_at,id",(row['created_at'],)):
            receipt=json.loads(job['completion_json']);ident=receipt['device_id']
            if ident not in wanted or ident in found:continue
            if any(receipt[k]!=roster[ident][k] for k in HASH_KEYS):continue
            found[ident]=dict(receipt=receipt,raw_evidence='REQUIRES_LOCAL_REPLAY')
        for ident,worker_path in (worker_paths or {}).items():
            need(ident in wanted,'local worker is not part of requested revision')
            worker=read_config(worker_path)
            need(worker['device_id']==ident and all(worker[k]==roster[ident][k] for k in HASH_KEYS),'worker config pins mismatch')
            for name in ('exe','verifier'):need(file_sha(worker[name])==worker[name+'_sha256'],'local binary/verifier hash mismatch')
            if ident in found:found[ident]['raw_evidence']=check_raw(found[ident]['receipt'])
        return dict(status='PASS' if set(found)==wanted else 'WAITING_FOR_RECEIPTS',
                    revision=revision,identity_sha256=sha(expected),devices=found,
                    waiting=sorted(wanted-set(found)),read_only=True,
                    scope='Single-snapshot ledger/pin validation. Raw logs replayed only for explicitly supplied local worker configs; no GPU replay.')
    finally:db.close()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',type=Path,required=True);p.add_argument('--revision',type=int,required=True)
    p.add_argument('--local-worker',action='append',default=[],metavar='ID=CONFIG')
    a=p.parse_args();workers={}
    for entry in a.local_worker:
        ident,sep,path=entry.partition('=');need(sep and ident and path and ident not in workers,'unique ID=CONFIG required');workers[ident]=path
    print(json.dumps(audit(a.config,a.revision,workers),indent=2))

if __name__=='__main__':main()
