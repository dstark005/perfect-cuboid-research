#!/bin/bash
cd ~/cuboid_r3cert
PY=/home/researcher/miniforge3/envs/sage106/bin/python
for i in $(seq 0 31); do
  nohup nice -n 4 $PY -u code/breakthrough/embed_round3_certify.py $i 32 > logs/shard_$i.log 2>&1 &
done
wait
grep -h 'CERTIFIED-SHARD' logs/shard_*.log > CERT_SUMMARY.txt
touch DONE_MARKER
