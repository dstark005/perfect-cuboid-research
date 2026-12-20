#!/usr/bin/env python3
"""Read-only, single-snapshot ledger audit aware of exact historical build pins."""
import argparse
import json
from pathlib import Path
import sqlite3

from migrate_build_revision import complete_receipts, identity, meta, read_config, sha, table_exists


def audit(config_path, database=None):
    config=read_config(config_path)
    path=Path(database).resolve() if database else Path(config["work_dir"]).resolve()/"coordinator.sqlite3"
    db=sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)
    db.row_factory=sqlite3.Row
    try:
        db.execute("BEGIN")
        current=meta(db,"identity")
        if current!=identity(config):raise ValueError("current config does not match ledger identity")
        records=complete_receipts(db,current)
        position=current["start_odd"];next_contiguous=position;gap=False;active=0
        for row in db.execute("SELECT * FROM jobs ORDER BY id"):
            lo,hi=int(row["x0"]),int(row["x1"])
            if lo!=position or not lo%2 or not hi%2 or not lo<hi<=current["end_odd"]:
                raise ValueError("allocated coverage has an overlap or gap")
            position=hi
            if row["status"]=="complete":
                if not gap:next_contiguous=hi
            elif row["status"] in ("leased","pending","blocked"):
                gap=True;active+=row["status"]=="leased"
            else:raise ValueError("unexpected job status")
        if meta(db,"next_odd")!=position:raise ValueError("allocation cursor mismatch")
        archived=db.execute("SELECT count(*) FROM build_receipt_pins").fetchone()[0] if table_exists(db,"build_receipt_pins") else 0
        return dict(status="PASS",read_only=True,identity_sha256=sha(current),
                    complete_receipts=len(records),historically_pinned_receipts=archived,
                    completed_odd_inputs=sum(p["count"] for p in records),allocated_next_odd=position,
                    contiguous_next_odd=next_contiguous,active_leases=active,
                    revisions=db.execute("SELECT count(*) FROM build_revisions").fetchone()[0] if table_exists(db,"build_revisions") else 0,
                    scope="Exact ledger/receipt/build-pin audit; does not replay remote raw logs or GPU work")
    finally:db.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path,required=True)
    p.add_argument("--database",type=Path)
    a=p.parse_args();print(json.dumps(audit(a.config,a.database),indent=2))


if __name__=="__main__":main()
