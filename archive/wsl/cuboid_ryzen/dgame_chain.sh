#!/bin/bash
# workstation: after the rank>=9 B=3e7 batch ends, run B=1e8 on the same 17 fibers (new territory 3e7 -> 1e8 on the most promising fibers)
cd ~/cuboid_ryzen/ratsieve/code/gpu/ratsieve; F=$(awk '{printf "\"%s %s\" ", $1, $2}' ~/cuboid_ryzen/ratsieve/rank9_fibers.txt)
nohup bash -c "while pgrep -f 'trackB_tsearch.sh 0 30000000' >/dev/null; do sleep 60; done; cd ~/cuboid_ryzen/ratsieve/code/gpu/ratsieve; bash trackB_tsearch.sh 0 100000000 $F" > ~/cuboid_ryzen/ratsieve/data/trackB/runs/dgame_rank9_B1e8.log 2>&1 &
# also: untimed ellheegner scaling probe on (32,7) E1 (N=2.2e12) on a second Zen 5 core
mkdir -p ~/cuboid_ryzen/heegner; cd ~/cuboid_ryzen/heegner
printf 'default(parisizemax, 6000000000);\nE=ellinit([0,5945396259856,0,-54937165861533108142080000,83853558466441236822447724953600000000]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;\n' > e1_32_7.gp
(ulimit -v 9000000; nohup nice -n 5 gp -q -s 500000000 -f e1_32_7.gp > e1_32_7.log 2>&1 &)
sleep 3; echo "chain armed; gp procs: $(pgrep -xc gp)"
