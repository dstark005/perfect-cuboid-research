#!/bin/bash
# Broadwell: H2 sextic sweep at B=1e7 on the 241 remaining live fibers (12 shards, nice 15); rank>=9 fibers run on the laptop
cd ~/kroute/trackB; for i in 00 01 02 03 04 05 06 07 08 09 10 11; do nohup nice -n 15 python3 h2_sextic_sweep.py bw_shard_$i 10000000 out/h2sweep_B1e7_shard$i.jsonl > out/h2sweep_1e7_shard$i.log 2>&1 & done
sleep 3; echo "launched $(pgrep -fc h2_sextic_sweep)"; uptime | sed "s/.*average: //"
