#!/bin/bash
# workstation phase 3: after phase 2, INDEPENDENTLY recompute Z840-only eliminations (N <= 4e17) so every
# elimination has two sources. Writes to a SEPARATE results file so it never masks phase-1/2 rows.
cd ~/cuboid_ryzen/gpu
export PATH=/usr/local/cuda-12.9/bin:$PATH OMP_NUM_THREADS=8
while pgrep -f dgame_runner.sh >/dev/null; do sleep 60; done
echo "=== phase 3 (cross-checks) start $(date -u) ==="
while read m n axis; do
  [ -z "$m" ] && continue
  if grep -q "\"m\": $m, \"n\": $n, \"axis\": \"$axis\"" runs/gpu_results_xcheck.jsonl 2>/dev/null; then continue; fi
  echo "=== $(date -u +%H:%M:%SZ) workstation XCHECK START ($m,$n) ==="
  python3 gpu_lvalue.py $m $n $axis 0 8 runs_xcheck 2>&1 | tail -1
  cat runs_xcheck/gpu_results.jsonl 2>/dev/null | tail -1 >> runs/gpu_results_xcheck.jsonl
  echo "=== $(date -u +%H:%M:%SZ) workstation XCHECK END ($m,$n) ==="
done < gpu_queue_dgame_phase3.txt
echo "workstation PHASE 3 COMPLETE $(date -u)"
