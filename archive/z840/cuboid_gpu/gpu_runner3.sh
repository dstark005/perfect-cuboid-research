#!/bin/bash
# Z840 phase 3 (2026-08-29 08:15Z): waits for the phase-2 runner to exit, then INDEPENDENTLY recomputes the workstation-only results
# (cross-checks; separate results file so nothing is masked). 3 V100s, kfac 8.
cd ~/cuboid_gpu
while pgrep -f gpu_runner2.sh >/dev/null || pgrep -f "gpu_runner.sh" >/dev/null; do sleep 120; done
echo "=== phase 3 (cross-checks of workstation-only results) start $(date -u) ==="
mkdir -p runs_xcheck
while read m n axis; do
  [ -z "$m" ] && continue
  if grep "\"m\": $m, \"n\": $n, \"axis\": \"$axis\"" runs/gpu_results_xcheck.jsonl 2>/dev/null | grep -qE "rank0_Lnonzero|analytic_rank_ge1|rank1_Lprime_nonzero"; then echo "skip ($m,$n)"; continue; fi
  echo "=== $(date -u +%H:%M:%SZ) Z840 XCHECK START ($m,$n) $axis ==="
  before=$(wc -l < runs_xcheck/gpu_results.jsonl 2>/dev/null || echo 0)
  python3 gpu_lvalue.py $m $n $axis 0,1,2 8 runs_xcheck 2>&1 | tail -1
  tail -n +$((before+1)) runs_xcheck/gpu_results.jsonl 2>/dev/null >> runs/gpu_results_xcheck.jsonl
  echo "=== $(date -u +%H:%M:%SZ) Z840 XCHECK END ($m,$n) ==="
done < gpu_queue_phase3.txt
echo "Z840 PHASE 3 COMPLETE $(date -u)"
