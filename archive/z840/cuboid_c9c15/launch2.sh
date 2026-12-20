#!/bin/bash
cd ~/cuboid_c9c15
mkdir -p done2 logs2
# 32 c15-ext shards over [3.2e7, 1.28e8), B=4e6
LO0=32000017; HI0=128000000; W=$(( (HI0-LO0)/32 ))
for i in $(seq 0 31); do
  LO=$(( LO0 + i*W )); HI=$(( LO0 + (i+1)*W ))
  if [ $i -eq 31 ]; then HI=$HI0; fi
  nohup nice -n 10 bash -c "python3 c15_sf_scan.py $LO $HI 4000000; echo \$? > done2/c15x_$i.ec; touch done2/c15x_$i.DONE" > logs2/c15x_$i.log 2>&1 &
done
# 12 c19 shards over q in [300, 10000)
QW=810
for i in $(seq 0 11); do
  QLO=$(( 300 + i*QW )); QHI=$(( 300 + (i+1)*QW ))
  if [ $i -eq 11 ]; then QHI=10000; fi
  nohup nice -n 10 bash -c "python3 c19_hp_scan.py $QLO $QHI; echo \$? > done2/c19_$i.ec; touch done2/c19_$i.DONE" > logs2/c19_$i.log 2>&1 &
done
sleep 2; ls done2 | wc -l; pgrep -fc 'c15_sf_scan|c19_hp_scan'
