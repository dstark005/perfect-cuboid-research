#!/bin/bash
# Relative benchmark on hyperthread sibling core 44 (shares a physical core with a B worker on core 0).
cd ~/dc20260911
g++ -O3 -march=native -fopenmp -std=c++17 -DNDEBUG code/dcscan_v2.cpp -o bin/dcscan_v2 || exit 1
SET10="3,5,7,11,43,53,109,409,13,17"
run(){ taskset -c 44 "$@" | python3 -c "
import json,sys;d=json.load(sys.stdin);print('%-34s scan=%7.2fs  %6.2f ns/step  best=%.6f' % ('$1 $*'[-60:], d['scan_seconds'], d['scan_seconds']/d['partners']**2*1e9, d['top'][0]['bits']))"; }
echo "== r=10 (n=29524), sibling core 44 =="
run ./bin/dcscan    "$SET10" --threads 1 --top 1 --tag old
run ./bin/dcscan_v2 "$SET10" --threads 1 --top 1 --tag v2 --exact-walk --lanes 1
run ./bin/dcscan_v2 "$SET10" --threads 1 --top 1 --tag v2 --exact-walk --lanes 8
run ./bin/dcscan_v2 "$SET10" --threads 1 --top 1 --tag v2 --exact-walk --lanes 16
run ./bin/dcscan_v2 "$SET10" --threads 1 --top 1 --tag v2 --exact-walk --lanes 32
run ./bin/dcscan_v2 "$SET10" --threads 1 --top 1 --tag v2 --prefilter  --lanes 16
echo "== r=11 (n=88573) =="
SET11="$SET10,19"
run ./bin/dcscan    "$SET11" --threads 1 --top 1 --tag old
run ./bin/dcscan_v2 "$SET11" --threads 1 --top 1 --tag v2 --exact-walk --lanes 16
run ./bin/dcscan_v2 "$SET11" --threads 1 --top 1 --tag v2 --prefilter  --lanes 16
echo BENCH_DONE
