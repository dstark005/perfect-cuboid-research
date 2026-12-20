#!/bin/bash
cd ~/cuboid_ryzen/gpu
if pgrep -f "bash dgame_runner5.sh" >/dev/null; then echo "a runner is alive"; exit 0; fi
printf '71 12 epq xcheck\n73 50 epq xcheck\n97 66 epq xcheck\n' > gpu_queue_dgame_phase5.txt
nohup bash dgame_runner5.sh > dgame_runner7.log 2>&1 &
sleep 6; echo "runner7 pid $(pgrep -f 'bash dgame_runner5.sh' | tr '\n' ' ')"; cat dgame_runner7.log | cut -c1-80
