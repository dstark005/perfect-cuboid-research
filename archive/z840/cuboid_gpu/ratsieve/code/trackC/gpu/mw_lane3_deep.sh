#!/bin/bash
# Track C GPU lane v3: periodic-table MW sieve over live fibers (both curves); boxes: rank1 n<=1e10, rank2 30000^2, rank3 1000^3 (x torsion)
REPO=${REPO:-/home/researcher/perfect_cuboid_1000}; gpu=$1; list=$2; tag=$3; export GP=${GP:-gp}
while read m n; do for c in P Q; do
  timeout 7200 python3 $REPO/code/trackC/gpu/mwsieve3.py $m $n --curve $c --gpu $gpu --box 1000000000000 300000 10000 --out=$REPO/data/trackC/mwsieve3_lane_$tag.jsonl >> $REPO/data/trackC/mw_lane3_$tag.log 2>&1
  grep -h "HIT" $REPO/data/trackC/mw_lane3_$tag.log | tail -1 | grep -q "PERFECT CUBOID (exact)" && echo "$(date -u +%FT%TZ) CANDIDATE on ($m,$n) $c" >> $REPO/data/trackC/CANDIDATES.txt
done; done < $list
echo "$(date -u +%FT%TZ) lane $tag done" >> $REPO/data/trackC/mw_lane3_$tag.log
