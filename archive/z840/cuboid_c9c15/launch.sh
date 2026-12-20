#!/bin/bash
cd ~/cuboid_c9c15
date > STAMP
# 40 c9 shards over [17, 1e11)
W=2500000000
for i in $(seq 0 39); do
  LO=$(( 17 + i*W )); HI=$(( 17 + (i+1)*W ))
  if [ $i -eq 39 ]; then HI=100000000000; fi
  nohup nice -n 10 bash -c "python3 c9_scan_fast.py $LO $HI; echo \$? > done/c9_$i.ec; touch done/c9_$i.DONE" > logs/c9_$i.log 2>&1 &
done
# 4 c15 shards over [17, 3.2e7)
V=8000000
for i in $(seq 0 3); do
  LO=$(( 17 + i*V )); HI=$(( 17 + (i+1)*V ))
  if [ $i -eq 3 ]; then HI=32000000; fi
  nohup nice -n 10 bash -c "python3 c15_sf_scan.py $LO $HI; echo \$? > done/c15_$i.ec; touch done/c15_$i.DONE" > logs/c15_$i.log 2>&1 &
done
sleep 3
echo "launched: $(pgrep -fc 'c9_scan_fast|c15_sf_scan') scanner procs"
