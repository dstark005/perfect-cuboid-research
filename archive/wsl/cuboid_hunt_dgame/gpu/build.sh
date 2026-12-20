#!/bin/bash
# Builds hunt256_gpu (CUDA, sm_86 + sm_120) and the reference hunt256_cpu from ../hunt256.c into this directory.
# Usage: ./build.sh            (both)      ./build.sh gpu | cpu      NVCC=/path/to/nvcc ./build.sh
set -euo pipefail
cd "$(dirname "$0")"
NVCC=${NVCC:-/usr/local/cuda/bin/nvcc}
GENCODE=${GENCODE:-"-gencode arch=compute_86,code=sm_86 -gencode arch=compute_120,code=sm_120"}
what=${1:-all}
if [[ $what == all || $what == gpu ]]; then
    echo "+ $NVCC -O3 -std=c++17 $GENCODE -o hunt256_gpu hunt256_gpu.cu"
    $NVCC -O3 -std=c++17 $GENCODE -o hunt256_gpu hunt256_gpu.cu
fi
if [[ $what == all || $what == cpu ]]; then
    echo "+ gcc -O3 -march=native -o hunt256_cpu ../hunt256.c -lm"
    gcc -O3 -march=native -o hunt256_cpu ../hunt256.c -lm
fi
