#!/usr/bin/env bash
HI=${1:-60000000}; W=${2:-24}; OUT=${3:-$HOME/nmsearch/u}
mkdir -p "$OUT"; cd "$HOME/nmsearch"
STEP=$(( (HI + W - 1) / W ))
for i in $(seq 0 $((W-1))); do
  LO=$(( 3 + i*STEP )); HH=$(( LO + STEP )); [ $HH -gt $HI ] && HH=$HI
  [ $LO -ge $HI ] && break
  nohup nice -n 5 python3 ucheck.py $LO $HH "$OUT/u_$i.txt" > "$OUT/log_$i.txt" 2>&1 &
done
echo "launched (U) verification to a<$HI with $W workers"
