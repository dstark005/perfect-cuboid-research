#!/bin/bash
cd ~/cuboid_r3cert
PY=/home/researcher/miniforge3/envs/sage106/bin/python
for i in $(seq 0 31); do nohup nice -n 4 $PY -u code/breakthrough/embed_round3_certify_r3.py $i 32 > logs/r3c_$i.log 2>&1 & done
wait
grep -h 'CERTIFIED-SHARD' logs/r3c_*.log > R3C_SUMMARY.txt
touch R3C_DONE
