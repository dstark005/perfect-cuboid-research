#!/bin/bash
# workstation Zen 5: Track C1 MW enumeration over all live fibers, curves P and Q, 4 shards (N=400 for rank 1; box for rank>=2), frontier-gated
mkdir -p ~/cuboid_ryzen/trackC; cd ~/cuboid_ryzen/trackC; cp ~/cuboid_ryzen/ratsieve/data/trackB/live_fibers.txt .
for i in 0 1 2 3; do awk -v i=$i 'NR%4==i && !/^#/' live_fibers.txt > shard_$i.txt
  nohup nice -n 10 bash -c "while read m n; do for c in P Q; do timeout 3600 python3 mw_enum.py \$m \$n 400 --curve \$c --out=mw_shard_$i.jsonl >> mw_shard_$i.log 2>&1; done; done < shard_$i.txt" > /dev/null 2>&1 &
done
sleep 3; echo "launched $(pgrep -fc 'mw_enum.py') ; gp: $(gp --version 2>&1 | head -1 | cut -c1-40)"
