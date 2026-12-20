#!/bin/bash
cd ~/cuboid_r3cert
PY=/home/researcher/miniforge3/envs/sage106/bin/python
for i in $(seq 0 15); do nohup nice -n 5 $PY -u wieferich_scan.py $i 16 200 > logs/wief_$i.log 2>&1 & done
wait
grep -h 'shard\|HIT' logs/wief_*.log > WIEF_RESULT.txt
touch WIEF_DONE
