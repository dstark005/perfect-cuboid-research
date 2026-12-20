#!/bin/bash
cd ~/cuboid_c9c15; mkdir -p done5 logs5
python3 - <<'PY' > shards5.txt
N=40; X=100000000
# equal CF-work ~ integral of sqrt(D): boundaries X*(i/N)^{2/3}
b=[2]+[max(2,int(X*(i/N)**(2/3))) for i in range(1,N+1)]
for i in range(N): print(b[i], b[i+1])
PY
i=0
while read LO HI; do
  nohup nice -n 10 bash -c "python3 cpell_scan.py $LO $HI; echo \$? > done5/cp_$i.ec; touch done5/cp_$i.DONE" > logs5/cp_$i.log 2>&1 &
  i=$((i+1))
done < shards5.txt
sleep 2; pgrep -fc cpell_scan
