#!/bin/bash
cd ~/dc20260911
mkdir -p work/A work/B logs
nohup python3 -u code/dc_runner.py --queue work/queue.jsonl --arm B_breadth \
  --out work/B --bin ./bin/dcscan --budget 30 --threads 1 --top 16 \
  --host z840-broadwell > logs/B.log 2>&1 &
echo "B lane pid $!"
nohup python3 -u code/dc_runner.py --queue work/queue.jsonl --arm A_depth \
  --out work/A --bin ./bin/dcscan --budget 14 --threads 14 --top 24 \
  --host z840-broadwell > logs/A.log 2>&1 &
echo "A lane pid $!"
