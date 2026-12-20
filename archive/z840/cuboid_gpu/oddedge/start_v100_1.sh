#!/bin/bash
# start odd-edge lane v100_1 on Z840 GPU 1 if not already running (script file, anchored pattern, stdin detached)
if pgrep -f "^python3 /home/researcher/cuboid_gpu/oddedge/oddedge.py 27100000000001" >/dev/null; then echo "lane v100_1 already running"; else
  P=$(pgrep -f "^python3 /home/researcher/cuboid_gpu/oddedge/oddedge.py" | head -1); CWD=$(readlink /proc/$P/cwd 2>/dev/null); [ -z "$CWD" ] && CWD=/home/researcher/cuboid_gpu/oddedge
  echo "template pid $P cwd $CWD"; tr "\0" " " < /proc/$P/cmdline 2>/dev/null; echo
  cd "$CWD" && setsid nohup nice -n 5 python3 /home/researcher/cuboid_gpu/oddedge/oddedge.py 27100000000001 27500000000001 --gpu 0 --mode 0 --chunk 2000000000 --tag v100_1 >> /home/researcher/cuboid_gpu/oddedge/data/lane_v100_1.log 2>&1 < /dev/null &
  sleep 12; echo "started:"; pgrep -af "oddedge2 271" | grep -v pgrep | cut -c1-120
fi
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader
