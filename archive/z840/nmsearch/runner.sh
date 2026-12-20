#!/usr/bin/env bash
# split [3, HI) into W chunks, one worker each
HI=${1:-20000000}; W=${2:-40}; OUT=${3:-$HOME/nmsearch/out}
mkdir -p "$OUT"; cd "$HOME/nmsearch"
STEP=$(( (HI + W - 1) / W ))
for i in $(seq 0 $((W-1))); do
  LO=$(( 3 + i*STEP )); HH=$(( LO + STEP )); [ $HH -gt $HI ] && HH=$HI
  [ $LO -ge $HI ] && break
  nohup nice -n 5 python3 dblscan.py $LO $HH "$OUT/d_$i.txt" > "$OUT/log_$i.txt" 2>&1 &
done
echo "launched $W workers up to $HI"
