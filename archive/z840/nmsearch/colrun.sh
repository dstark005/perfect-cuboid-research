#!/usr/bin/env bash
SHI=${1:-120}; K=${2:-5}; W=${3:-24}; OUT=${4:-$HOME/nmsearch/col}
mkdir -p "$OUT"; cd "$HOME/nmsearch"
STEP=$(( (SHI + W - 1) / W ))
for i in $(seq 0 $((W-1))); do
  LO=$(( 3 + i*STEP )); HH=$(( 3 + (i+1)*STEP - 1 )); [ $HH -gt $SHI ] && HH=$SHI
  [ $LO -gt $SHI ] && break
  nohup nice -n 10 python3 collide.py $LO $HH $K > "$OUT/c_$i.txt" 2>&1 &
done
echo "launched collision hunt s<=$SHI K=$K"
