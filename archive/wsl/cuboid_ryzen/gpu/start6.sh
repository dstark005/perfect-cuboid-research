#!/bin/bash
cd ~/cuboid_ryzen/gpu
if pgrep -f "bash dgame_runner5.sh" >/dev/null; then echo "runner5 still alive: $(pgrep -f 'bash dgame_runner5.sh' | tr '\n' ' ')"; exit 0; fi
printf '71 12 epq main\n73 50 epq main\n97 66 epq main\n' > gpu_queue_dgame_phase5.txt
nohup bash dgame_runner5.sh > dgame_runner6.log 2>&1 &
sleep 6; echo "runner6 pid $(pgrep -f 'bash dgame_runner5.sh' | tr '\n' ' ')"; cat dgame_runner6.log | cut -c1-80
