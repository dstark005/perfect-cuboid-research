#!/bin/bash
# Z840 Broadwell (idle cores): Idea A twist-covering criterion over all live fibers (12 shards) + eliminated controls; PARI from the sage env
export GP=/home/researcher/miniforge3/envs/sage106/bin/gp; cd ~/kroute/twistcover
$GP --version 2>&1 | head -1
for i in $(seq -w 0 11); do nohup nice -n 15 bash -c "while read m n; do timeout 7200 python3 twistcover.py \$m \$n --out=rows2_shard_$i.jsonl >> shard2_$i.log 2>&1; done < tc_shard_$i.txt" > /dev/null 2>&1 & done
nohup nice -n 15 bash -c "while read m n; do timeout 7200 python3 twistcover.py \$m \$n --out=rows2_controls.jsonl >> controls2.log 2>&1; done < tc_controls.txt" > /dev/null 2>&1 &
sleep 2; echo "launched: $(pgrep -fc 'twistcover.py')"; uptime | sed 's/.*average: //'
