#!/bin/bash
cd ~/cuboid_r3cert
PY=/home/researcher/miniforge3/envs/sage106/bin/python
for i in $(seq 0 15); do nohup nice -n 5 $PY -u wieferich_scan_full.py $i 16 120 > logs/wief2_$i.log 2>&1 & done
wait
grep -h 'FULLFACT\|HIT' logs/wief2_*.log > WIEF2_RESULT.txt
touch WIEF2_DONE
