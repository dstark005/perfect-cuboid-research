#!/bin/bash
# Track C GPU lane: MW modular sieve over all live fibers (both curves), rank-dependent boxes; frontier gate inside mwsieve.py
# usage: mw_lane.sh gpu list.txt tag   ; boxes: rank1 n<=1e8, rank2 3000^2, rank3 300^3 (all x torsion), 64 primes
REPO=${REPO:-/home/researcher/perfect_cuboid_1000}; gpu=$1; list=$2; tag=$3; export GP=${GP:-gp}
while read m n; do for c in P Q; do
  timeout 7200 python3 $REPO/code/trackC/gpu/mwsieve.py $m $n --curve $c --gpu $gpu --box 100000000 3000 300 >> $REPO/data/trackC/mw_lane_$tag.log 2>&1
  grep -h "HIT" $REPO/data/trackC/mw_lane_$tag.log | tail -1 | grep -q "PERFECT CUBOID (exact)" && echo "$(date -u +%FT%TZ) CANDIDATE on ($m,$n) $c" >> $REPO/data/trackC/CANDIDATES.txt
done; done < $list
echo "$(date -u +%FT%TZ) lane $tag done" >> $REPO/data/trackC/mw_lane_$tag.log
