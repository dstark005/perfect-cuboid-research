#!/bin/bash
# Track B constructive search: GPU double-square sieve for t=b/a on fibers (m,n) up to bound B (a,b <= B, a>b>=1, coprime): both N_P and N_Q squares.
# usage: trackB_tsearch.sh gpu B "m n" ["m n" ...]   -> data/trackB/runs/tsearch_m_n_B.txt (hits) + coverage.jsonl
REPO=/home/researcher/cuboid_ryzen/ratsieve; gpu=$1; B=$2; shift 2
for f in "$@"; do set -- $f; m=$1; n=$2; U=$((m*m-n*n)); V=$((2*m*n)); W=$((m*m+n*n)); D=$((U*U-V*V))
  out=$REPO/data/trackB/runs/tsearch_${m}_${n}_B${B}.txt; t0=$(date +%s)
  python3 $REPO/code/gpu/ratsieve/ratsieve.py --forms "$((V*V)),0,$((4*U*U-2*V*V)),0,$((V*V))" "$((W*W)),0,$((2*D)),0,$((W*W))" --B $B --gpu $gpu --sym even --c69 $m $n --out $out 2> $out.log
  hits=$(grep -c . $out 2>/dev/null); hits=${hits:-0}; rate=$(grep -o '[0-9.e+]* pairs/s' $out.log | head -1)
  echo "{\"m\":$m,\"n\":$n,\"B\":$B,\"hits\":$hits,\"rate\":\"$rate\",\"secs\":$(( $(date +%s)-t0 )),\"host\":\"$(hostname)\",\"gpu\":$gpu,\"time\":\"$(date -u +%FT%TZ)\"}" >> $REPO/data/trackB/coverage.jsonl
  if [ "$hits" != "0" ]; then while read a b; do python3 $REPO/code/gpu/ratsieve/lift_verify.py $m $n $a $b; done < $out | tee -a $REPO/data/trackB/CANDIDATES.txt; fi
done
