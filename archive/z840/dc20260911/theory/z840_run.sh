#!/bin/bash
# launch the sharpened e=1 certificate on this host.  usage: z840_run.sh M0 WORKERS MODE
M0=$1; W=$2; MODE=${3:-full}
cd ~/dc20260911/theory || exit 1
ulimit -v 4000000
TAG=$M0; [ "$MODE" = "large" ] && TAG=${M0}_large
nohup python3 decide_e1_sharp.py $M0 --workers $W --mode $MODE --out decide_e1_sharp_$TAG.json --progress decide_e1_sharp_$TAG.progress.jsonl > decide_e1_sharp_$TAG.log 2>&1 &
echo "launched pid $! M0=$M0 workers=$W mode=$MODE"
