#!/bin/bash
# Broadwell: higher-effort generator searches for the 87 no-generator MW curves (8 shards, nice 15)
export GP=/home/researcher/miniforge3/envs/sage106/bin/gp; mkdir -p ~/kroute/trackC; cd ~/kroute/trackC
for i in 00 01 02 03 04 05 06 07; do nohup nice -n 15 python3 mw_gensearch.py nog_shard_$i gensearch_$i.jsonl > gensearch_$i.log 2>&1 & done
sleep 2; echo "launched $(pgrep -fc mw_gensearch)"
