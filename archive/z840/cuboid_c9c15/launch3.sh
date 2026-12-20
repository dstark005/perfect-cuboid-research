#!/bin/bash
cd ~/cuboid_c9c15; mkdir -p done3 logs3
W=2500000000
for i in $(seq 0 39); do
  LO=$(( 17 + i*W )); HI=$(( 17 + (i+1)*W ))
  if [ $i -eq 39 ]; then HI=100000000000; fi
  nohup nice -n 10 bash -c "python3 c16_lift_scan.py $LO $HI; echo \$? > done3/c16_$i.ec; touch done3/c16_$i.DONE" > logs3/c16_$i.log 2>&1 &
done
sleep 2; pgrep -fc c16_lift_scan
