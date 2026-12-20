#!/bin/bash
# wait for pass 1 to finish, then run pass 2 over all shard rows (12 procs)
export GP=/home/researcher/miniforge3/envs/sage106/bin/gp; cd ~/kroute/twistcover
while pgrep -f "^python3 twistcover.py" >/dev/null; do sleep 30; done
for i in $(seq -w 0 11); do nohup nice -n 15 python3 twistcover_pass2.py rows_shard_$i.jsonl pass2_shard_$i.jsonl > pass2_shard_$i.log 2>&1 & done
nohup nice -n 15 python3 twistcover_pass2.py rows_controls.jsonl pass2_controls.jsonl > pass2_controls.log 2>&1 &
echo "pass2 launched $(date -u +%FT%TZ)"
