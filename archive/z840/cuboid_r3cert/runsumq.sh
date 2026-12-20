#!/bin/bash
cd ~/cuboid_r3cert
PY=/home/researcher/miniforge3/envs/sage106/bin/python
for i in $(seq 0 15); do nohup nice -n 5 $PY -u code/breakthrough/sumq_bounds.py $i 16 > logs/sumq_$i.log 2>&1 & done
wait
grep -h SUMQ logs/sumq_*.log > SUMQ_RESULT.txt
touch SUMQ_DONE
