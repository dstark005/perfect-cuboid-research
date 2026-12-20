#!/bin/bash
cd ~/dc20260911
/usr/local/cuda/bin/nvcc -O3 -arch=sm_70 -std=c++17 code/dcscan_gpu.cu -o bin/dcscan_gpu 2>&1 | grep -iv "warning" | head -5
echo "BUILD_DONE"
export CUDA_VISIBLE_DEVICES=1
for SET in "3,5,7,11,43,53,109,409,13,17" "3,5,7,11,43,53,109,409,13,17,19" "3,5,7,11,43,53,109,409,13,17,19,23"; do
  taskset -c 0 ./bin/dcscan_gpu "$SET" --top 3 | python3 -c "
import json,sys;d=json.load(sys.stdin);print('V100 n=%-7d gpu scan %7.3fs  %.3f ns/step  zeros %d'%(d['partners'],d['gpu_scan_seconds'],d['ns_per_step_gpu'],d['exact_zeros']),[round(t['bits'],6) for t in d['top']])"
done
