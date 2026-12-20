#!/bin/bash
# list fibers whose sieve log shows the gate fired while the live list was missing (must be re-queued), and current lane state
D=$1; cd $D/data/trackB/runs 2>/dev/null || exit 0
for f in tsearch_*_B*.txt.log; do if grep -q "FRONTIER FILE MISSING" $f 2>/dev/null; then echo "MISSING-GATE $f"; elif grep -q "SKIPPED fiber" $f 2>/dev/null; then echo "SKIPPED $f"; fi; done
echo "coverage rows with empty rate: $(grep -c '"rate":""' $D/data/trackB/coverage.jsonl 2>/dev/null)"
