#!/bin/bash
cd ~/cuboid_ryzen/gpu
if pgrep -f "bash dgame_runner5.sh" >/dev/null; then echo "runner alive"; exit 0; fi
cp genmap_queue_dgame.txt gpu_queue_dgame_phase5.txt
nohup bash dgame_runner5.sh > dgame_runner_genmap.log 2>&1 &
sleep 5; cat dgame_runner_genmap.log | cut -c1-100
