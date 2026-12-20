#!/usr/bin/env bash
D=/home/researcher/cuboid_hunt_dgame
cd $D && exec python3 -B $D/gpu_dashboard.py --hunt $D/hunt_gpu --port 8806 --collect >> $D/gpu_dashboard.out 2>&1
