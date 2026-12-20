#!/usr/bin/env bash
# GPU hunt on workstation's RTX 5070 Ti: the same hunt driver and data collection, with hunt256_gpu as a drop-in kernel.
# Arms weighted toward what performs best at hunt scale (mutate perturbs edges that already produced finds; its edges have
# ~49k partners and cost 11 s each on a CPU thread, where the GPU pays off most). Band starts at the frontier and runs up to
# 1e14 so a growing share of pair tests is beyond all published bounds. Two driver threads keep the GPU fed.
# Mode 4 (2026-09-18): test every pair in live territory, in every congruence class. Mode 3 additionally demanded the
# would-be perfect cuboid's congruences and found 0 objects in 1.22e12 pair tests (mode 1's rate predicted ~8.5): a
# 6-of-7 near miss does not have to satisfy conditions that only a perfect cuboid must satisfy.
D=/home/researcher/cuboid_hunt_dgame
cd $D && mkdir -p $D/hunt_gpu && ulimit -v 16000000 && exec python3 -B hunt_loop.py --base $D/hunt_gpu --band frontier_gpu --lo 500000000000 --hi 100000000000000 --cpus 0,8 --no-pin --mode 4 --binary $D/gpu/hunt256_gpu --seeds $D/data/hunt_seeds.json --rathbun-keys $D/data/rathbun_keys.json --hours 96 --W 3 --budget 300000000 --champion $D/CHAMPION.json --share $D/hunt_far_dgame,$D/hunt_far_dgame_filler --arms random:0.05,smooth:0.15,seedpattern:0.10,mutate:0.55,evolved:0.15 --seed 491 >> $D/hunt_gpu/hunt.log 2>&1
