#!/bin/bash
# Track B on Broadwell: PARI hyperellratpoints sweep of the H2 sextics of all live fibers at B=1e6 (8 shards, nice 15)
mkdir -p ~/kroute/trackB/out ~/kroute/gpu/ratsieve; cd ~/kroute/trackB
for i in 0 1 2 3 4 5 6 7; do nohup nice -n 15 python3 h2_sextic_sweep.py h2sweep_shard_0$i 1000000 out/h2sweep_B1e6_shard$i.jsonl > out/h2sweep_shard$i.log 2>&1 & done
sleep 3; pgrep -fc h2_sextic_sweep; which python3; python3 -c "import fractions; print('ok')"
