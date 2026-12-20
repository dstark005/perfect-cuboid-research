#!/bin/bash
cd ~/pc1000/glob/anrank || exit 1
source ~/miniforge3/bin/activate sage106
for i in 0 1 2 3 4 5 6 7; do sed "s|readstr(ARGSFILE)|readstr(\"anrank_big_sh$i.txt\")|" anrank_big.gp > anrank_big_s$i.gp; setsid nohup gp -q anrank_big_s$i.gp > anrank_big_s$i.out 2>&1 < /dev/null & done
sleep 3; echo "anrank shards: $(pgrep -f anrank_big_s | wc -l); load $(cut -d' ' -f1 /proc/loadavg)"
