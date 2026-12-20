#!/bin/bash
# wait for the old-binary benchmark to finish, install the 64-bit-mulmod build, re-run the (22,1) 1500^2 box on CUDA 0
while pgrep -f "^python3 code/trackC/gpu/mwsieve.py" >/dev/null; do sleep 10; done
cp ~/cuboid_gpu/trackC/mwsieve ~/cuboid_gpu/ratsieve/code/trackC/gpu/mwsieve && echo "installed optimized build"
cd ~/cuboid_gpu/ratsieve; export GP=/home/researcher/miniforge3/envs/sage106/bin/gp
echo "== V100 optimized (22,1) 1500^2:"; python3 code/trackC/gpu/mwsieve.py 22 1 --box 1500 1500 --gpu 0 2>&1 | grep -E "mwsieve\]" | cut -c1-200
echo "== V100 optimized (17,16) rank1 n<=2e7:"; python3 code/trackC/gpu/mwsieve.py 17 16 --box 20000000 --gpu 0 2>&1 | grep -E "mwsieve\]" | cut -c1-200
echo "== V100 optimized (63,38) rank3 200^3:"; python3 code/trackC/gpu/mwsieve.py 63 38 --box 200 200 200 --gpu 0 2>&1 | grep -E "mwsieve\]|survivors\"" | cut -c1-250
echo V100REBENCH DONE
