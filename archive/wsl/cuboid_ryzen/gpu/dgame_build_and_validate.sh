#!/bin/bash
# runs ON workstation: wait for the CUDA toolkit, build for Blackwell (sm_120), validate vs PARI, benchmark
cd ~/cuboid_ryzen/gpu
while ! grep -q INSTALL_DONE /tmp/cuda_install.log 2>/dev/null; do sleep 15; done
export PATH=/usr/local/cuda-12.9/bin:$PATH
echo "=== nvcc: $(nvcc --version | tail -1) ==="
nvcc -O3 -arch=sm_120 -o apgpu apgpu.cu 2>&1 | grep -iE "error|warning" | head -5
gcc -O3 -o psieve psieve.c -lm && gcc -O3 -fopenmp -o lsum2 lsum2.c -lm && ls -la apgpu psieve lsum2 | awk '{print $5, $9}'
echo "=== RTX 5070 Ti validation+benchmark: (47,46) E_uV step 16 ==="
echo "--- p ~ 1e9 ---";  python3 ap_gpu_driver.py 47 46 euv 1000000000 1030000000 16 0 3000 2>&1 | grep -E "gpu\]|validate"
echo "--- p ~ 1e10 ---"; python3 ap_gpu_driver.py 47 46 euv 10000000000 10020000000 16 0 3000 2>&1 | grep -E "gpu\]|validate"
echo "--- p ~ 1e6 (small, J(C_P) step 8) ---"; python3 ap_gpu_driver.py 92 13 cp 1000000 3000000 8 0 3000 2>&1 | grep -E "gpu\]|validate"
echo "BENCH_DONE $(date -u)"
