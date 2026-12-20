#!/bin/bash
cd ~/pc1000/glob/anrank || exit 1
source ~/miniforge3/bin/activate sage106
for i in 0 1 2 3; do sed "s|readstr(ARGSFILE)|readstr(\"anrank_big3_sh$i.txt\")|; s|parisizemax, 8000000000|parisizemax, 16000000000|" anrank_big.gp > anrank_big3_s$i.gp; setsid nohup nice -n 15 gp -q anrank_big3_s$i.gp > anrank_big3_s$i.out 2>&1 < /dev/null & done
sleep 3; echo "anrank3 shards: $(pgrep -f anrank_big3_s | wc -l); load $(cut -d' ' -f1 /proc/loadavg)"
