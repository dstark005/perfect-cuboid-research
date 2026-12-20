#!/usr/bin/env bash
SHI=${1:-60}; K=${2:-3}; W=${3:-30}; OUT=${4:-$HOME/nmsearch/mw}
mkdir -p "$OUT"; cd "$HOME/nmsearch"
STEP=$(( (SHI + W - 1) / W ))
for i in $(seq 0 $((W-1))); do
  LO=$(( 3 + i*STEP )); HH=$(( 3 + (i+1)*STEP - 1 )); [ $HH -gt $SHI ] && HH=$SHI
  [ $LO -gt $SHI ] && break
  nohup nice -n 5 python3 mwsearch.py $LO $HH $K > "$OUT/mw_$i.txt" 2>&1 &
done
echo "launched mw search s<=$SHI K=$K"
