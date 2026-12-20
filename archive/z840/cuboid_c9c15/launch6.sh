#!/bin/bash
cd ~/cuboid_c9c15; mkdir -p done6 logs6
python3 - <<'PY' > shards6.txt
import math
N=40; LO=1000000; HI=2000000
b=[int(math.sqrt(LO*LO + (HI*HI-LO*LO)*i/N)) for i in range(N+1)]
for i in range(N): print(max(LO,b[i]), b[i+1])
PY
i=0
while read A Z; do
  nohup nice -n 10 bash -c "python3 c21_fiber.py $A $Z; echo \$? > done6/c21x_$i.ec; touch done6/c21x_$i.DONE" > logs6/c21x_$i.log 2>&1 &
  i=$((i+1))
done < shards6.txt
sleep 2; pgrep -fc c21_fiber
