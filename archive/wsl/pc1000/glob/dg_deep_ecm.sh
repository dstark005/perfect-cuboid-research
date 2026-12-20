#!/bin/bash
# workstation: deeper factoring pass (alarm 7200 s per number) on the still-unresolved (q, beta, fam) triples of the Test A ECM stage.
cd ~/pc1000/glob/bodydiag || exit 1
grep -h "timed out for\|STILL UNRESOLVED" ../out/pari4_dg_s*.out ../out/pari4_[246]00_*_s?.out | sed 's/.*timed out for //; s/STILL UNRESOLVED //; s/ (factors.*//' | awk '{print $1, $2, $3}' | sort -u > u_still.txt
n=$(wc -l < u_still.txt); echo "still-unresolved triples: $n"
split -n l/2 -d u_still.txt u_still_sh
for k in 0 1; do
  sed "s|alarm(3600, factorint(cof))|alarm(7200, factorint(cof, 8))|; s|/home/researcher/pc1000/glob/bodydiag/u200_400_sh00|/home/researcher/pc1000/glob/bodydiag/u_still_sh0$k|" pari4_200_400_s0.gp > pari4_deep_s$k.gp
  nohup /usr/bin/gp -q pari4_deep_s$k.gp > ../out/pari4_deep_s$k.out 2>&1 &
done
sleep 2; echo "deep ECM shards launched: $(pgrep -f pari4_deep | wc -l); load $(cut -d' ' -f1 /proc/loadavg)"; head -3 u_still.txt
