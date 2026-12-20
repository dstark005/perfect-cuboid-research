#!/bin/bash
cd ~/cuboid_c9c15; mkdir -p done4 logs4
python3 - <<'PY' > shards4.txt
import math
N=40; X=1000000
b=[3]+[max(3,int(X*math.sqrt(i/N))) for i in range(1,N+1)]
for i in range(N): print(b[i], b[i+1])
PY
i=0
while read LO HI; do
  nohup nice -n 10 bash -c "python3 c21_fiber.py $LO $HI; echo \$? > done4/c21_$i.ec; touch done4/c21_$i.DONE" > logs4/c21_$i.log 2>&1 &
  i=$((i+1))
done < shards4.txt
sleep 2; pgrep -fc c21_fiber
