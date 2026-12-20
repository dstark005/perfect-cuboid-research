#!/bin/bash
cd ~/cuboid_r3cert
PY=/home/researcher/miniforge3/envs/sage106/bin/python
for i in $(seq 0 15); do nohup nice -n 5 $PY -u code/breakthrough/difq_bounds.py $i 16 > logs/difq_$i.log 2>&1 & done
wait
grep -h DIFQ logs/difq_*.log > DIFQ_RESULT.txt
touch DIFQ_DONE
