#!/bin/bash
# P600 lane (CUDA device 3, sm_61 build, blocking sync => ~0 host CPU): independent low-priority Track B queue on the 27 rank-None live fibers
# at B=$1 (default 1e7). Frontier gate applies (trackB_tsearch2.sh + ratsieve.py re-read the live list before every fiber).
B=${1:-10000000}; cd ~/cuboid_gpu/ratsieve/code/gpu/ratsieve; F=$(awk '{printf "\"%s %s\" ", $1, $2}' ~/cuboid_gpu/ratsieve/rankNone_fibers.txt)
eval RATSIEVE_EXE=/home/researcher/cuboid_gpu/ratsieve/code/gpu/ratsieve/ratsieve4_p600 nohup nice -n 19 bash trackB_tsearch2.sh 3 $B $F > ~/cuboid_gpu/ratsieve/data/trackB/runs/p600_rankNone_B${B}.log 2>&1 &
sleep 20; tail -2 ~/cuboid_gpu/ratsieve/data/trackB/runs/p600_rankNone_B${B}.log | cut -c1-120; ls -t ~/cuboid_gpu/ratsieve/data/trackB/runs/ | head -2; nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader | grep "^0,"
