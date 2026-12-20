#!/bin/bash
# Z840 Broadwell: certified MW bases (Sage, 8 shards, nice 15)
mkdir -p ~/kroute/trackC/cert; cd ~/kroute/trackC/cert
for i in 00 01 02 03 04 05 06 07; do nohup nice -n 15 /home/researcher/miniforge3/envs/sage106/bin/sage -python ../mw_certify.py cert_shard_$i cert_$i.jsonl > cert_$i.log 2>&1 & done
sleep 3; echo "launched $(pgrep -fc mw_certify)"
