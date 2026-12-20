#!/usr/bin/env bash
# Start the congruent-number lane on the workstation 5070 Ti. Run AFTER a WSL restart has cleared the
# wedged GPU channel. Verifies CUDA is actually alive before committing to a long run.
cd ~/cnsieve || exit 1
echo "== pre-flight: is CUDA alive? =="
if ! timeout 90 ./cnsieve2 300 --gpu 0 --check --out pre.txt 2>&1 | grep -q "IDENTICAL -- OK"; then
  echo "!! CUDA still wedged (or the angle-double cross-check failed) -- NOT starting the long run"
  exit 1
fi
python3 cnverify.py pre.txt | grep -E "DIAGONAL CONTROL|VERIFIED CUBOIDS" || exit 1
echo "== pre-flight passed; starting partners m in (1e7, 2e7] against all angle-doubles m <= 2e7 =="
setsid nohup ./cn_run.sh dgame5070cn 20000000 10000001 2 20000000 0 48 \
  > cn_dgame.log 2>&1 < /dev/null &
sleep 3
echo "launched. watch with:  tail -f ~/cnsieve/cn_dgame.log"
echo "ledger:               ~/cnsieve/cn_ledger_dgame5070cn.jsonl"
