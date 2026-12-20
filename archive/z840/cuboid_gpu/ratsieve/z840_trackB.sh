#!/bin/bash
# Z840: Track B t-searches at B=3e7 on the rank-8 fibers, two V100 lanes (CUDA devices 1 and 2; runner D shares the GPUs in bursts)
cd ~/cuboid_gpu/ratsieve/code/gpu/ratsieve; mkdir -p ~/cuboid_gpu/ratsieve/data/trackB/runs
for lane in 0 1; do FIBERS=$(awk '{printf "\"%s %s\" ", $1, $2}' ~/cuboid_gpu/ratsieve/z840_tb_0$lane); eval nohup nice -n 5 bash trackB_tsearch.sh $((lane+1)) 30000000 $FIBERS > ~/cuboid_gpu/ratsieve/data/trackB/runs/z840_lane${lane}_B3e7.log 2>&1 & done
sleep 15; ls ~/cuboid_gpu/ratsieve/data/trackB/runs/ | head; pgrep -fc "ratsieve4 "; nvidia-smi --query-gpu=index,utilization.gpu --format=csv,noheader | tr "\n" ";"
