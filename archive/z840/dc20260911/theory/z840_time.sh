#!/bin/bash
# timing samples for the sharpened procedure on this host (single worker each)
cd ~/dc20260911/theory || exit 1
ulimit -v 4000000
for R in "3 3000" "999001 999999" "4849845 4849845" "9999001 9999999"; do
  set -- $R
  /usr/bin/time -f "range $1..$2 wall %e s maxrss %M KB" python3 decide_e1_sharp.py $2 --lo $1 --workers 1 --out /tmp/e1_t_$2.json 2>&1 | grep -E "odd m|wall|prime-square"
done
