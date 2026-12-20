#!/usr/bin/env python3
"""Read-only trusted-home audit; returns laptop receipt for local raw-log replay."""
import json,sqlite3,sys,subprocess
from pathlib import Path

BASE=Path('/home/researcher/cuboid_campaigns/20260906T011140Z')
sys.path.insert(0,str(BASE/'code'))
from audit_live_campaign import check_log,check_receipt,sha
from audit_build_revision import audit

db=sqlite3.connect('file:'+str(BASE/'work/coordinator/coordinator.sqlite3')+'?mode=ro',uri=True)
db.row_factory=sqlite3.Row;db.execute('BEGIN')
configs={i:json.loads((BASE/'private'/(i+'.json')).read_text()) for i in ('v100-1','v100-2','v100-3','p600')}
central=json.loads((BASE/'rental_20260906/private/coordinator_enrolled.json').read_text())
roster={d['id']:d for d in central['devices']}
found={}
for row in db.execute("SELECT * FROM jobs WHERE id>13122 AND status='complete' ORDER BY id"):
    r=json.loads(row['completion_json']);ident=r['device_id']
    if ident not in ('v100-1','v100-2','v100-3','p600','rtx3050') or ident in found:continue
    if r['exe_sha256']!=roster[ident]['exe_sha256']:continue
    if ident=='rtx3050':found[ident]=dict(receipt=r);continue
    cfg=configs[ident]
    check_receipt(r,cfg,row)
    assert sha(cfg['exe'])==cfg['exe_sha256'] and sha(cfg['verifier'])==cfg['verifier_sha256']
    log=check_log(r['log_path'],r)
    state=subprocess.check_output(['systemctl','--user','show','cuboid-20260906t011140z-'+ident+'.service','-p','ActiveState','-p','MainPID'],text=True)
    assert 'ActiveState=active' in state
    found[ident]=dict(id=ident,job_id=r['job_id'],x0=r['x0'],x1=r['x1'],count=r['count'],seconds=r['seconds'],probes=r['probes'],exe_sha256=r['exe_sha256'],source_sha256=r['source_sha256'],raw_evidence=log,service=state)
db.close()
ledger=audit(BASE/'rental_20260906/private/coordinator_enrolled.json')
print(json.dumps(dict(status='PASS' if len(found)==5 else 'WAITING_FOR_RECEIPTS',devices=found,ledger=ledger)))
