#!/bin/bash
# Fire the full 297-fiber pure-GP rank-0 batch on the Z840.
cd ~/trackB
# seed the full TSV from the verified 3-fiber test rows (skip those 3)
if [ -s data/trackB_test3.tsv ]; then cp data/trackB_test3.tsv data/trackB_gp.tsv; else : > data/trackB_gp.tsv; fi
setsid bash -c "cd ~/trackB && python3 code/uv328_gp_worker.py data/trackB_gp_retry.txt data/trackB_gp.tsv 40 > data/trackB_gp.log 2>&1" < /dev/null &
echo "297-batch launched (40 workers); log=~/trackB/data/trackB_gp.log"
