#!/usr/bin/env python3
"""Read-only current-roster receipt audit; optional copied new-node raw log."""
import argparse,hashlib,json,re,sqlite3
from pathlib import Path
from migrate_build_revision import HASH_KEYS,complete_receipts,identity,meta,read_config,sha
from migrate_trusted_roster import need

def audit(config_path,ident,raw_log=None):
    config=read_config(config_path);expected=identity(config);roster={d['id']:d for d in expected['devices']}
    need(ident in roster,'unknown current device');path=Path(config['work_dir']).resolve()/'coordinator.sqlite3'
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
    try:
        db.execute('BEGIN');need(meta(db,'identity')==expected,'current config/DB mismatch')
        records=complete_receipts(db,expected)
        found=next((p for p in records if p['device_id']==ident and all(p[k]==roster[ident][k] for k in HASH_KEYS)),None)
        revisions=db.execute('SELECT count(*) FROM build_revisions').fetchone()[0]
    finally:db.close()
    result=dict(status='WAITING_FOR_RECEIPT' if found is None else 'PASS_LEDGER',identity_sha256=sha(expected),device_id=ident,
                roster_size=len(roster),validated_receipts=len(records),build_revisions=revisions,receipt=found,
                raw_log_replayed=False,GPU_replayed=False)
    if raw_log is not None:
        need(found is not None,'no pinned receipt to compare with raw log')
        digest=hashlib.sha256();probes=0;summary=None
        with Path(raw_log).open('rb') as stream:
            for line in stream:
                digest.update(line);row=json.loads(line)
                if row['stream']=='stdout':need(row['text'].startswith('P '),'unexpected stdout/flag in completed raw log');probes+=1
                elif row['stream']=='stderr' and row['text'].startswith('searched '):
                    need(summary is None,'duplicate native summary');summary=row['text'].strip()
        need(digest.hexdigest()==found['log_sha256'] and probes==found['probes'],'raw log hash/probe mismatch')
        match=re.fullmatch(r'searched\s+(\d+)\s+odd x in\s+\[(\d+),(\d+)\).*?:\s*(\d+)\s+probe hits.*?,\s*(\d+)\s+flagged for CPU(?:\s.*)?',summary or '')
        need(match and tuple(map(int,match.groups()))==(found['count'],found['x0'],found['x1'],found['probes'],0),'raw range/count/flag mismatch')
        result.update(status='PASS_LEDGER_AND_RAW_LOG',raw_log_replayed=True,raw_log=str(raw_log))
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',type=Path,required=True)
    p.add_argument('--device-id',required=True);p.add_argument('--raw-log',type=Path)
    a=p.parse_args();print(json.dumps(audit(a.config,a.device_id,a.raw_log),indent=2))

if __name__=='__main__':main()
