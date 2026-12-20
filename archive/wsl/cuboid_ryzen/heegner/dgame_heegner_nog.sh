#!/bin/bash
# workstation Zen 5: PARI ellheegner on the three smallest-conductor no-generator MW curves (untimed, capped 6 h, 9 GB virtual each)
mkdir -p ~/cuboid_ryzen/heegner; cd ~/cuboid_ryzen/heegner
while read m n c; do U=$((m*m-n*n)); V=$((2*m*n)); W=$((m*m+n*n)); D=$((U*U-V*V)); if [ "$c" = "P" ]; then A=$V; cc=$((4*U*U-2*V*V)); else A=$W; cc=$((2*D)); fi; a=$((2*A))
  python3 - "$m" "$n" "$c" "$A" "$cc" <<'PY'
import sys
m,n,c,A,cc=map(int,sys.argv[1:4]+sys.argv[4:6]) if False else (int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]))
a=2*A; E=[0,cc,0,a*(-2*A**3),a*a*(-A*A*cc)]
open(f"nog_{m}_{n}_{c}.gp","w").write(f"default(parisizemax, 6000000000);\nE=ellinit({E}); print(\"N=\",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print(\"height \",ellheight(E,P),\" order \",ellorder(E,P),\" secs \",(getabstime()-t0)/1000.0); quit;\n")
PY
  (ulimit -v 9000000; nohup timeout 108000 nice -n 5 gp -q -s 500000000 -f nog_${m}_${n}_${c}.gp > nog_${m}_${n}_${c}.log 2>&1 &)
done < heegner_targets.txt
sleep 3; echo "heegner gp procs: $(pgrep -xc gp)"
