#!/bin/bash
cd ${OE_DIR:-/home/researcher/perfect_cuboid_1000}; EXE=${OE_PY:-code/oddedge/oddedge.py}
for W in 2000000 20000000; do echo "== width $W at 2.5e13 (gpu ${OE_GPU:-0}):"; python3 $EXE 25000000000000 $((25000000000000+W)) --gpu ${OE_GPU:-0} --mode 0 --chunk $W --tag bench 2>&1 | tail -1 | grep -oE '"status": "[a-z]*"|"probes": [0-9]*|"flagged": [0-9]*|"secs": [0-9.]*|searched [^)]*\)' | tr '\n' ' '; echo; done; echo OEBENCH DONE
