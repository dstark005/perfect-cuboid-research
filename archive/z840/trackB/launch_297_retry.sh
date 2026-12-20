#!/bin/bash
# RE-PASS for the timeout-failures (nz=-1) of the 297-batch.
# The worker auto-selects jobs = rows with nz==-1 in the TSV (resumable), so this
# picks up EXACTLY the timed-out fibers and nothing else. Runs in parallel with the
# first supervisor (whose imap jobs for those fibers are already done — no overlap,
# no /tmp name collision). Longer timeout for the hard vanishing-L fibers.
cd ~/trackB
setsid bash -c "cd ~/trackB && GP_TIMEOUT=14400 python3 code/uv328_gp_worker.py data/trackB_gp_retry.txt data/trackB_gp.tsv 36 > data/trackB_gp_retry.log 2>&1" < /dev/null &
echo "retry launched (36 workers, GP_TIMEOUT=14400); log=~/trackB/data/trackB_gp_retry.log"
