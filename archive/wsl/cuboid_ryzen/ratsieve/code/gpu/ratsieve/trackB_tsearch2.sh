#!/bin/bash
# Track B constructive search v2: GPU double-square sieve for t=b/a on fibers (m,n) up to bound B (a,b <= B, a>b>=1, coprime).
# FRONTIER GATE: before EVERY fiber the canonical live list (data/trackB/live_fibers.txt, synced from the ledger) is re-read; a fiber
# not in it is skipped (logged, no coverage row).  ratsieve.py applies the same gate independently (fail closed).
# usage: trackB_tsearch2.sh gpu B "m n" ["m n" ...]
REPO=/home/researcher/cuboid_ryzen/ratsieve; gpu=$1; B=$2; shift 2; LIVE=$REPO/data/trackB/live_fibers.txt
for f in "$@"; do set -- $f; m=$1; n=$2
  if [ ! -f "$LIVE" ]; then echo "$(date -u +%FT%TZ) FRONTIER FILE MISSING -> stopping before ($m,$n)"; exit 3; fi
  if ! grep -qx "$m $n" "$LIVE"; then echo "$(date -u +%FT%TZ) SKIP ($m,$n): not live per $(head -1 $LIVE | cut -c1-60)"; continue; fi
  U=$((m*m-n*n)); V=$((2*m*n)); W=$((m*m+n*n)); D=$((U*U-V*V))
  out=$REPO/data/trackB/runs/tsearch_${m}_${n}_B${B}.txt; t0=$(date +%s)
  python3 $REPO/code/gpu/ratsieve/ratsieve.py --forms "$((V*V)),0,$((4*U*U-2*V*V)),0,$((V*V))" "$((W*W)),0,$((2*D)),0,$((W*W))" --B $B --gpu $gpu --sym even --c69 $m $n --out $out 2> $out.log; rc=$?
  if [ $rc -eq 3 ]; then echo "$(date -u +%FT%TZ) SKIP ($m,$n): ratsieve frontier gate"; continue; fi
  hits=$(grep -c . $out 2>/dev/null); hits=${hits:-0}; rate=$(grep -o '[0-9.e+]* pairs/s' $out.log | head -1)
  echo "{\"m\":$m,\"n\":$n,\"B\":$B,\"hits\":$hits,\"rate\":\"$rate\",\"secs\":$(( $(date +%s)-t0 )),\"host\":\"$(hostname)\",\"gpu\":$gpu,\"time\":\"$(date -u +%FT%TZ)\",\"frontier\":\"$(head -1 $LIVE | cut -c25-60)\"}" >> $REPO/data/trackB/coverage.jsonl
  if [ "$hits" != "0" ]; then while read a b; do [ -n "$a" ] && python3 $REPO/code/gpu/ratsieve/lift_verify.py $m $n $a $b; done < $out | tee -a $REPO/data/trackB/CANDIDATES.txt; fi
done
