#!/bin/bash
# Z840: push the sweep workers to nice 19 so the analytic-rank gp shards (nice 10/15) get CPU. Pattern only inside this file.
n=0; for p in $(pgrep -f "al_mu4h.py --boundary"); do renice -n 19 -p $p > /dev/null 2>&1 && n=$((n+1)); done
for p in $(pgrep -f "run_bnd_z840_p.sh"); do renice -n 19 -p $p > /dev/null 2>&1; done
echo "reniced $n sweep workers; anrank gp procs $(pgrep -f 'anrank_big' | wc -l) at nice: $(ps -o ni= -p $(pgrep -f 'gp -q anrank_big' | head -3 | tr '\n' ',' | sed 's/,$//') 2>/dev/null | tr '\n' ' '); load $(cut -d' ' -f1 /proc/loadavg)"
