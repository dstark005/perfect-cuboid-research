#!/bin/bash
cd ~/cuboid_r3cert
PY=/home/researcher/miniforge3/envs/sage106/bin/python
for i in $(seq 0 31); do nohup nice -n 4 $PY -u code/breakthrough/embed_round3_survivors.py $i 32 > logs/surv_$i.log 2>&1 & done
wait
cat logs/surv_*.log | grep SURV > SURV_LIST.txt
touch SURV_DONE
