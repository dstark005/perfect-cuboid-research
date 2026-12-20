#!/bin/bash
# Z840: lane 3 (CUDA device 0 = V100 #1) on the 38 rank-7 fibers at B=3e7; when lanes 1/2 finish the rank-8 list they continue with the rank-6 halves (no overlap)
cd ~/cuboid_gpu/ratsieve/code/gpu/ratsieve
F7=$(awk '{printf "\"%s %s\" ", $1, $2}' ~/cuboid_gpu/ratsieve/rank7_fibers.txt)
eval nohup nice -n 5 bash trackB_tsearch.sh 0 30000000 $F7 > ~/cuboid_gpu/ratsieve/data/trackB/runs/z840_lane3_rank7_B3e7.log 2>&1 &
for lane in 0 1; do F6=$(awk '{printf "\"%s %s\" ", $1, $2}' ~/cuboid_gpu/ratsieve/rank6_half_0$lane); LOG=~/cuboid_gpu/ratsieve/data/trackB/runs/z840_lane${lane}_B3e7.log
  nohup bash -c "while pgrep -f 'trackB_tsearch.sh $((lane+1)) 30000000' >/dev/null; do sleep 60; done; cd ~/cuboid_gpu/ratsieve/code/gpu/ratsieve; nice -n 5 bash trackB_tsearch.sh $((lane+1)) 30000000 $F6" > ~/cuboid_gpu/ratsieve/data/trackB/runs/z840_lane${lane}_rank6_B3e7.log 2>&1 &
done
sleep 5; pgrep -fc "trackB_tsearch"; nvidia-smi --query-gpu=index,utilization.gpu --format=csv,noheader | tr "\n" ";"
