#!/bin/bash
cd ~/cuboid_c9c15; mkdir -p done5b logs5b
FAILS="0 1 2 3 5 6 9 13 19 33"
for i in $FAILS; do
  LO=$(sed -n "$((i+1))p" shards5.txt | awk '{print $1}')
  HI=$(sed -n "$((i+1))p" shards5.txt | awk '{print $2}')
  nohup nice -n 15 bash -c "python3 cpell_scan.py $LO $HI; echo \$? > done5b/cp_$i.ec; touch done5b/cp_$i.DONE" > logs5b/cp_$i.log 2>&1 &
done
sleep 2; pgrep -fc cpell_scan
