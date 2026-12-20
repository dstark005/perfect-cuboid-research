#!/bin/bash
cd ~/dc20260911
/usr/local/cuda/bin/nvcc -O3 -arch=sm_70 -std=c++17 -Xcompiler -fopenmp code/dcscan_gpu.cu -o bin/dcscan_gpu 2>&1 | grep -i error | head -5
echo BUILD_DONE
export CUDA_VISIBLE_DEVICES=GPU-00000000-0000-0000-0000-000000000000
echo "=== V100 L=4 r=10 (expect 74.188362 45.073451 42.873414) ==="
./bin/dcscan_gpu "3,5,7,11,43,53,109,409,13,17" --top 3 | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['device'],'limbs',d['limbs_y'],'%.3fs %.4f ns/step'%(d['scan_seconds'],d['ns_per_step']),[round(t['bits'],6) for t in d['top']])"
echo "=== V100 L=6 B10_00096 (expect 48.079563) ==="
./bin/dcscan_gpu "83,163,191,311,383,647,769,787,919,947" --top 3 | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['device'],'limbs',d['limbs_y'],'%.3fs %.4f ns/step'%(d['scan_seconds'],d['ns_per_step']),[round(t['bits'],6) for t in d['top']])"
echo "=== V100 r=12 nested (expect 74.188362 50.529971 50.283835) ==="
./bin/dcscan_gpu "3,5,7,11,43,53,109,409,13,17,19,23" --top 3 | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['device'],'limbs',d['limbs_y'],'%.3fs %.4f ns/step'%(d['scan_seconds'],d['ns_per_step']),[round(t['bits'],6) for t in d['top']])"
echo "=== V100 r=13 nested full (CPU: 74.1884 53.6986 52.3425 in 179 s on 44 cores) ==="
./bin/dcscan_gpu "3,5,7,11,43,53,109,409,13,17,19,23,29" --top 3 | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['device'],'limbs',d['limbs_y'],'n',d['partners'],'%.3fs %.4f ns/step'%(d['scan_seconds'],d['ns_per_step']),[round(t['bits'],6) for t in d['top']])"
